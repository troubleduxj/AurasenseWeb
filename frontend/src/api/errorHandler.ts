/**
 * Centralised error-code → user-action mapping.
 *
 * This module translates backend error codes into concrete UI behaviours
 * (toast messages, redirects, modals, etc.).
 */

import { ApiError } from "./httpClient";

export type ErrorSeverity = "info" | "warning" | "error" | "fatal";

export interface ErrorAction {
  severity: ErrorSeverity;
  message: string;
  autoDismiss?: boolean;
  redirectTo?: string;
}

const DEFAULT_ACTION: ErrorAction = {
  severity: "error",
  message: "操作失败，请稍后重试",
  autoDismiss: true,
};

const CODE_MAP: Record<string, ErrorAction> = {
  bad_request: {
    severity: "warning",
    message: "请求参数有误，请检查后重试",
    autoDismiss: true,
  },
  unauthorized: {
    severity: "error",
    message: "登录已过期，请重新登录",
    autoDismiss: false,
    redirectTo: "/login",
  },
  forbidden: {
    severity: "warning",
    message: "您没有权限执行此操作",
    autoDismiss: true,
  },
  not_found: {
    severity: "warning",
    message: "请求的资源不存在",
    autoDismiss: true,
  },
  conflict: {
    severity: "warning",
    message: "数据冲突，请刷新后重试",
    autoDismiss: true,
  },
  unprocessable_entity: {
    severity: "warning",
    message: "提交的数据验证失败，请检查后重试",
    autoDismiss: true,
  },
  too_many_requests: {
    severity: "warning",
    message: "请求过于频繁，请稍后再试",
    autoDismiss: true,
  },
  internal_server_error: {
    severity: "error",
    message: "服务器内部错误，请稍后重试",
    autoDismiss: true,
  },
  service_unavailable: {
    severity: "error",
    message: "服务暂时不可用，请稍后重试",
    autoDismiss: true,
  },
};

/**
 * Map an ApiError (or any Error) to a user-facing ErrorAction.
 */
export function mapErrorToAction(error: unknown): ErrorAction {
  if (error instanceof ApiError) {
    const mapped = CODE_MAP[error.code];
    if (mapped) return mapped;

    // Fallback for HTTP status codes without a specific code mapping
    if (error.status >= 500) {
      return { severity: "error", message: "服务器错误，请稍后重试", autoDismiss: true };
    }
    if (error.status === 429) {
      return { severity: "warning", message: "请求过于频繁，请稍后再试", autoDismiss: true };
    }
    if (error.status === 404) {
      return { severity: "warning", message: "请求的资源不存在", autoDismiss: true };
    }
  }

  if (error instanceof Error) {
    if (error.name === "TimeoutError") {
      return { severity: "warning", message: "请求超时，请检查网络后重试", autoDismiss: true };
    }
    if (error.name === "NetworkError") {
      return { severity: "error", message: "网络连接失败，请检查网络设置", autoDismiss: true };
    }
  }

  return DEFAULT_ACTION;
}

/**
 * Extract a display-friendly message from any error.
 */
export function getErrorMessage(error: unknown): string {
  return mapErrorToAction(error).message;
}
