import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from "vitest";

import { http, HttpResponse } from "msw";
import { server } from "@/mocks/server";

import {
  ApiError,
  NetworkError,
  TimeoutError,
  del,
  get,
  patch,
  post,
  put,
  request,
} from "../httpClient";

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

const BASE = "http://localhost/api/v1";

// ---------------------------------------------------------------------------
// Setup / teardown
// ---------------------------------------------------------------------------

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

beforeEach(() => {
  vi.stubGlobal("localStorage", {
    getItem: vi.fn().mockReturnValue("fake-token"),
    setItem: vi.fn(),
    removeItem: vi.fn(),
  });
});

// ---------------------------------------------------------------------------
// Normal requests
// ---------------------------------------------------------------------------

describe("request() - normal responses", () => {
  it("returns parsed JSON on success (GET)", async () => {
    server.use(
      http.get(`${BASE}/items`, () =>
        HttpResponse.json({ success: true, data: [{ id: 1 }] }),
      ),
    );
    const result = await get(`${BASE}/items`);
    expect(result).toEqual({ success: true, data: [{ id: 1 }] });
  });

  it("returns parsed JSON on success (POST)", async () => {
    server.use(
      http.post(`${BASE}/items`, async ({ request }) => {
        const body = (await request.json()) as Record<string, unknown>;
        return HttpResponse.json({ success: true, data: body }, { status: 201 });
      }),
    );
    const result = await post(`${BASE}/items`, { name: "x" });
    expect(result).toEqual({ success: true, data: { name: "x" } });
  });

  it("returns parsed JSON on success (PUT)", async () => {
    server.use(
      http.put(`${BASE}/items/1`, async ({ request }) => {
        const body = (await request.json()) as Record<string, unknown>;
        return HttpResponse.json({ success: true, data: body });
      }),
    );
    const result = await put(`${BASE}/items/1`, { name: "y" });
    expect(result).toEqual({ success: true, data: { name: "y" } });
  });

  it("returns parsed JSON on success (PATCH)", async () => {
    server.use(
      http.patch(`${BASE}/items/1`, async ({ request }) => {
        const body = (await request.json()) as Record<string, unknown>;
        return HttpResponse.json({ success: true, data: body });
      }),
    );
    const result = await patch(`${BASE}/items/1`, { name: "z" });
    expect(result).toEqual({ success: true, data: { name: "z" } });
  });

  it("returns undefined on 204 No Content (DELETE)", async () => {
    server.use(
      http.delete(`${BASE}/items/1`, () => new HttpResponse(null, { status: 204 })),
    );
    const result = await del(`${BASE}/items/1`);
    expect(result).toBeUndefined();
  });

  it("injects Bearer token from localStorage", async () => {
    let authHeader = "";
    server.use(
      http.get(`${BASE}/protected`, ({ request }) => {
        authHeader = request.headers.get("Authorization") ?? "";
        return HttpResponse.json({ ok: true });
      }),
    );
    await get(`${BASE}/protected`);
    expect(authHeader).toBe("Bearer fake-token");
  });

  it("skips auth when skipAuth is true", async () => {
    let authHeader = "";
    server.use(
      http.get(`${BASE}/public`, ({ request }) => {
        authHeader = request.headers.get("Authorization") ?? "";
        return HttpResponse.json({ ok: true });
      }),
    );
    await get(`${BASE}/public`, { skipAuth: true });
    expect(authHeader).toBe("");
  });
});

// ---------------------------------------------------------------------------
// Timeout
// ---------------------------------------------------------------------------

describe("request() - timeout", () => {
  it("throws TimeoutError when request exceeds timeoutMs", async () => {
    server.use(
      http.get(`${BASE}/slow`, async () => {
        await new Promise((resolve) => setTimeout(resolve, 500));
        return HttpResponse.json({ ok: true });
      }),
    );

    await expect(get(`${BASE}/slow`, { timeoutMs: 10, retries: 0 })).rejects.toThrow(
      TimeoutError,
    );
    await expect(get(`${BASE}/slow`, { timeoutMs: 10, retries: 0 })).rejects.toThrow(
      "Request timeout",
    );
  });
});

// ---------------------------------------------------------------------------
// Retry logic
// ---------------------------------------------------------------------------

describe("request() - retry logic", () => {
  it("retries 3 times on 503 and succeeds when 200 is returned on 4th attempt", async () => {
    let attempts = 0;
    server.use(
      http.get(`${BASE}/flaky`, () => {
        attempts += 1;
        if (attempts < 4) {
          return HttpResponse.json(
            { success: false, code: "internal_server_error", message: "boom" },
            { status: 503 },
          );
        }
        return HttpResponse.json({ success: true, data: "ok" });
      }),
    );

    const result = await get(`${BASE}/flaky`, { retryDelayMs: 10 });
    expect(result).toEqual({ success: true, data: "ok" });
    expect(attempts).toBe(4);
  });

  it("throws ApiError after exhausting retries on 503", async () => {
    server.use(
      http.get(`${BASE}/always-down`, () =>
        HttpResponse.json(
          { success: false, code: "service_unavailable", message: "down" },
          { status: 503 },
        ),
      ),
    );

    await expect(get(`${BASE}/always-down`, { retries: 2, retryDelayMs: 10 })).rejects.toThrow(
      ApiError,
    );
    try {
      await get(`${BASE}/always-down`, { retries: 2, retryDelayMs: 10 });
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      expect((err as ApiError).status).toBe(503);
      expect((err as ApiError).code).toBe("service_unavailable");
      expect((err as ApiError).message).toBe("down");
    }
  });

  it("retries on 429 Too Many Requests", async () => {
    let attempts = 0;
    server.use(
      http.get(`${BASE}/rate-limited`, () => {
        attempts += 1;
        if (attempts < 2) {
          return new HttpResponse(null, { status: 429 });
        }
        return HttpResponse.json({ ok: true });
      }),
    );

    const result = await get(`${BASE}/rate-limited`, { retryDelayMs: 10 });
    expect(result).toEqual({ ok: true });
    expect(attempts).toBe(2);
  });

  it("does NOT retry on 400 / 401 / 404 errors", async () => {
    let attempts = 0;
    server.use(
      http.get(`${BASE}/bad-request`, () => {
        attempts += 1;
        return HttpResponse.json(
          { success: false, code: "bad_request", message: "invalid" },
          { status: 400 },
        );
      }),
    );

    await expect(get(`${BASE}/bad-request`, { retries: 3 })).rejects.toThrow(ApiError);
    expect(attempts).toBe(1);
  });

  it("does NOT retry on 401 Unauthorized", async () => {
    let attempts = 0;
    server.use(
      http.get(`${BASE}/unauthorized`, () => {
        attempts += 1;
        return HttpResponse.json(
          { success: false, code: "unauthorized", message: "no" },
          { status: 401 },
        );
      }),
    );

    await expect(get(`${BASE}/unauthorized`, { retries: 3 })).rejects.toThrow(ApiError);
    expect(attempts).toBe(1);
  });

  it("retries on network failures (fetch throws)", async () => {
    let attempts = 0;
    server.use(
      http.get(`${BASE}/network-error`, () => {
        attempts += 1;
        if (attempts < 2) {
          return HttpResponse.error();
        }
        return HttpResponse.json({ ok: true });
      }),
    );

    const result = await get(`${BASE}/network-error`, { retryDelayMs: 10 });
    expect(result).toEqual({ ok: true });
    expect(attempts).toBe(2);
  });
});

// ---------------------------------------------------------------------------
// Auth / events
// ---------------------------------------------------------------------------

describe("request() - auth handling", () => {
  it("dispatches aurasenseweb-auth-invalid event on 401", async () => {
    const spy = vi.fn();
    window.addEventListener("aurasenseweb-auth-invalid", spy);

    server.use(
      http.get(`${BASE}/me`, () =>
        HttpResponse.json(
          { success: false, code: "unauthorized", message: "expired" },
          { status: 401 },
        ),
      ),
    );

    await expect(get(`${BASE}/me`, { retries: 0 })).rejects.toThrow(ApiError);

    expect(spy).toHaveBeenCalledOnce();
    const detail = (spy.mock.calls[0][0] as CustomEvent).detail;
    expect(detail).toEqual({ reason: "auth_invalid", message: "expired" });

    window.removeEventListener("aurasenseweb-auth-invalid", spy);
  });

  it("dispatches session_revoked reason when message matches", async () => {
    const spy = vi.fn();
    window.addEventListener("aurasenseweb-auth-invalid", spy);

    server.use(
      http.get(`${BASE}/me`, () =>
        HttpResponse.json(
          { success: false, code: "session_revoked", message: "Session expired or revoked" },
          { status: 401 },
        ),
      ),
    );

    await expect(get(`${BASE}/me`, { retries: 0 })).rejects.toThrow(ApiError);

    expect(spy).toHaveBeenCalledOnce();
    const detail = (spy.mock.calls[0][0] as CustomEvent).detail;
    expect(detail.reason).toBe("session_revoked");

    window.removeEventListener("aurasenseweb-auth-invalid", spy);
  });
});

// ---------------------------------------------------------------------------
// Error parsing
// ---------------------------------------------------------------------------

describe("request() - error body parsing", () => {
  it("exposes backend error code and message from ApiResponse envelope", async () => {
    server.use(
      http.get(`${BASE}/fail`, () =>
        HttpResponse.json(
          { success: false, code: "not_found", message: "找不到" },
          { status: 404 },
        ),
      ),
    );

    try {
      await get(`${BASE}/fail`, { retries: 0 });
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      expect((err as ApiError).status).toBe(404);
      expect((err as ApiError).code).toBe("not_found");
      expect((err as ApiError).message).toBe("找不到");
      expect((err as ApiError).responseBody).toEqual({
        success: false,
        code: "not_found",
        message: "找不到",
      });
    }
  });

  it("falls back to HTTP status when body is not an ApiResponse", async () => {
    server.use(http.get(`${BASE}/plain-fail`, () => new HttpResponse("Oops", { status: 500 })));

    try {
      await get(`${BASE}/plain-fail`, { retries: 0 });
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      expect((err as ApiError).code).toBe("http_500");
      expect((err as ApiError).responseBody).toBeUndefined();
    }
  });
});

// ---------------------------------------------------------------------------
// AbortController cancellation
// ---------------------------------------------------------------------------

describe("request() - cancellation", () => {
  it("throws an error when the request is aborted via an external AbortController", async () => {
    server.use(
      http.get(`${BASE}/slow`, async () => {
        await new Promise((resolve) => setTimeout(resolve, 500));
        return HttpResponse.json({ ok: true });
      }),
    );

    const controller = new AbortController();
    const promise = request(`${BASE}/slow`, {
      method: "GET",
      retries: 0,
      timeoutMs: 100_000,
      signal: controller.signal,
    });

    controller.abort();

    await expect(promise).rejects.toThrow();
  });
});

// ---------------------------------------------------------------------------
// Convenience wrappers
// ---------------------------------------------------------------------------

describe("convenience wrappers", () => {
  it("del is aliased correctly", async () => {
    server.use(
      http.delete(`${BASE}/items/99`, () => new HttpResponse(null, { status: 204 })),
    );
    await expect(del(`${BASE}/items/99`)).resolves.toBeUndefined();
  });
});
