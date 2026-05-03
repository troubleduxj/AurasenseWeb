import { getAccessToken } from "@/utils/authStorage";

type JsonValue = Record<string, unknown> | unknown[] | string | number | boolean | null;

interface ApiErrorPayload {
  detail?: JsonValue;
}

const AUTH_INVALID_EVENT = "aurasenseweb-auth-invalid";

function formatErrorDetail(detail: JsonValue | undefined, fallback: string): string {
  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) => (typeof item === "string" ? item : JSON.stringify(item)))
      .join("; ");
  }

  if (detail && typeof detail === "object") {
    return JSON.stringify(detail);
  }

  return fallback;
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getAccessToken();

  const response = await fetch(path, {
    ...init,
    headers: {
      Accept: "application/json",
      ...(init?.body ? { "Content-Type": "application/json" } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init?.headers ?? {}),
    },
  });

  if (!response.ok) {
    let errorMessage = `Request failed: ${response.status} ${response.statusText}`;

    try {
      const payload = (await response.json()) as ApiErrorPayload;
      errorMessage = formatErrorDetail(payload.detail, errorMessage);
    } catch {
      errorMessage = `Request failed: ${response.status} ${response.statusText}`;
    }

    if (token && response.status === 401 && typeof window !== "undefined") {
      window.dispatchEvent(
        new CustomEvent(AUTH_INVALID_EVENT, {
          detail: {
            reason: errorMessage === "Session expired or revoked" ? "session_revoked" : "auth_invalid",
            message: errorMessage,
          },
        }),
      );
    }

    throw new Error(errorMessage);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const contentLength = response.headers.get("content-length");
  if (contentLength === "0") {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getJson<T>(path: string): Promise<T> {
  return requestJson<T>(path);
}

export function postJson<TResponse, TBody>(path: string, body: TBody): Promise<TResponse> {
  return requestJson<TResponse>(path, {
    method: "POST",
    body: JSON.stringify(body),
  });
}

export function putJson<TResponse, TBody>(path: string, body: TBody): Promise<TResponse> {
  return requestJson<TResponse>(path, {
    method: "PUT",
    body: JSON.stringify(body),
  });
}

export function deleteJson<TResponse>(path: string): Promise<TResponse> {
  return requestJson<TResponse>(path, { method: "DELETE" });
}

export { AUTH_INVALID_EVENT };
