/**
 * Enhanced HTTP client built on native fetch.
 *
 * Features:
 * - Configurable timeout (default 10s)
 * - Exponential backoff retry for 5xx / network errors (default 3 attempts)
 * - Request cancellation via AbortController
 * - Automatic Bearer token injection
 * - Structured error parsing matching the backend ApiResponse envelope
 */

import { getAccessToken } from "@/utils/authStorage";

const AUTH_INVALID_EVENT = "aurasenseweb-auth-invalid";

export interface ApiErrorBody {
  success: false;
  code: string;
  message: string;
  data?: Record<string, unknown> | null;
}

export class ApiError extends Error {
  public readonly status: number;
  public readonly code: string;
  public readonly responseBody?: ApiErrorBody;

  constructor(status: number, code: string, message: string, responseBody?: ApiErrorBody) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.responseBody = responseBody;
  }
}

export class NetworkError extends Error {
  constructor(message = "Network error") {
    super(message);
    this.name = "NetworkError";
  }
}

export class TimeoutError extends Error {
  constructor(message = "Request timeout") {
    super(message);
    this.name = "TimeoutError";
  }
}

export interface RequestConfig extends Omit<RequestInit, "signal"> {
  timeoutMs?: number;
  retries?: number;
  retryDelayMs?: number;
  skipAuth?: boolean;
  signal?: AbortSignal;
}

function isRetriableError(status: number | undefined): boolean {
  if (status === undefined) return true; // network failure
  return status >= 500 || status === 429;
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function attemptFetch(
  path: string,
  config: RequestConfig,
): Promise<Response> {
  const token = config.skipAuth ? null : getAccessToken();

  const headers = new Headers(config.headers);
  headers.set("Accept", "application/json");
  if (config.body && !(config.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  // Merge external AbortSignal with internal timeout controller
  const timeoutMs = config.timeoutMs ?? 10_000;
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  if (config.signal) {
    config.signal.addEventListener("abort", () => controller.abort());
  }

  try {
    const response = await fetch(path, {
      ...config,
      headers,
      signal: controller.signal,
    });
    return response;
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      throw new TimeoutError();
    }
    throw err;
  } finally {
    clearTimeout(timeoutId);
  }
}

async function parseErrorBody(response: Response): Promise<ApiErrorBody | undefined> {
  try {
    const payload = await response.json();
    if (payload && typeof payload === "object" && payload.success === false) {
      return payload as ApiErrorBody;
    }
  } catch {
    // not JSON or unexpected shape
  }
  return undefined;
}

function dispatchAuthInvalid(code: string, message: string): void {
  if (typeof window === "undefined") return;
  window.dispatchEvent(
    new CustomEvent(AUTH_INVALID_EVENT, {
      detail: {
        reason: code === "session_revoked" || message.includes("Session expired")
          ? "session_revoked"
          : "auth_invalid",
        message,
      },
    }),
  );
}

/**
 * Execute a single HTTP request with retry logic.
 */
export async function request<T>(
  path: string,
  config: RequestConfig = {},
): Promise<T> {
  const maxRetries = config.retries ?? 3;
  const retryDelayMs = config.retryDelayMs ?? 1000;
  let lastError: Error | undefined;

  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      const response = await attemptFetch(path, config);

      if (!response.ok) {
        const errorBody = await parseErrorBody(response);
        const message = errorBody?.message ?? `Request failed: ${response.status} ${response.statusText}`;
        const code = errorBody?.code ?? `http_${response.status}`;

        if (response.status === 401) {
          dispatchAuthInvalid(code, message);
        }

        throw new ApiError(response.status, code, message, errorBody);
      }

      // 204 No Content
      if (response.status === 204) {
        return undefined as T;
      }

      return (await response.json()) as T;
    } catch (err) {
      lastError = err instanceof Error ? err : new Error(String(err));

      const status = err instanceof ApiError ? err.status : undefined;
      const isRetriable = isRetriableError(status);
      const hasMoreAttempts = attempt < maxRetries;

      if (!isRetriable || !hasMoreAttempts) {
        throw lastError;
      }

      // Exponential backoff: 1s, 2s, 4s...
      await sleep(retryDelayMs * 2 ** attempt);
    }
  }

  throw lastError ?? new NetworkError();
}

/**
 * Convenience wrappers
 */
export function get<T>(path: string, config?: Omit<RequestConfig, "method" | "body">): Promise<T> {
  return request<T>(path, { ...config, method: "GET" });
}

export function post<TResponse, TBody>(
  path: string,
  body: TBody,
  config?: Omit<RequestConfig, "method" | "body">,
): Promise<TResponse> {
  return request<TResponse>(path, { ...config, method: "POST", body: JSON.stringify(body) });
}

export function put<TResponse, TBody>(
  path: string,
  body: TBody,
  config?: Omit<RequestConfig, "method" | "body">,
): Promise<TResponse> {
  return request<TResponse>(path, { ...config, method: "PUT", body: JSON.stringify(body) });
}

export function patch<TResponse, TBody>(
  path: string,
  body: TBody,
  config?: Omit<RequestConfig, "method" | "body">,
): Promise<TResponse> {
  return request<TResponse>(path, { ...config, method: "PATCH", body: JSON.stringify(body) });
}

export function del<T>(path: string, config?: Omit<RequestConfig, "method">): Promise<T> {
  return request<T>(path, { ...config, method: "DELETE" });
}

export { AUTH_INVALID_EVENT };
