import { del, get, post, put, request } from "@/api/httpClient";
import type {
  AdminImportBatch,
  AdminImportBatchEvent,
  AdminImportBatchListResponse,
  AdminImportBatchMetrics,
  AdminImportBatchQuery,
  AdminImportBatchRecoverResponse,
  AdminResourceBulkActionResponse,
  AdminResourceImportJobResponse,
  AdminResourceImportResponse,
  AdminResourceListQuery,
  AdminResourceListResponse,
  AdminResourceMeta,
} from "@/features/admin/resourceTypes";
import { getAccessToken } from "@/utils/authStorage";

function withQuery(path: string, query: AdminResourceListQuery = {}): string {
  const search = new URLSearchParams();

  Object.entries(query).forEach(([key, value]) => {
    if (value === undefined || value === null || value === "") {
      return;
    }
    search.set(key, String(value));
  });

  const suffix = search.toString();
  return suffix ? `${path}?${suffix}` : path;
}

export function fetchAdminResourceRegistry(): Promise<AdminResourceMeta[]> {
  return get<AdminResourceMeta[]>("/api/v1/auto/registry");
}

export function fetchAdminResourceList<TItem extends Record<string, unknown> = Record<string, unknown>>(
  basePath: string,
  query: AdminResourceListQuery = {},
): Promise<AdminResourceListResponse<TItem>> {
  return get<AdminResourceListResponse<TItem>>(withQuery(basePath, query));
}

export function createAdminResourceItem<TResponse, TPayload>(
  basePath: string,
  payload: TPayload,
): Promise<TResponse> {
  return post<TResponse, TPayload>(basePath, payload);
}

export function updateAdminResourceItem<TResponse, TPayload>(
  basePath: string,
  itemId: string,
  payload: TPayload,
): Promise<TResponse> {
  return put<TResponse, TPayload>(`${basePath}/${itemId}`, payload);
}

export function deleteAdminResourceItem(basePath: string, itemId: string): Promise<void> {
  return del<void>(`${basePath}/${itemId}`);
}

export async function exportAdminResource(
  basePath: string,
  query: AdminResourceListQuery = {},
  format: "json" | "csv" = "json",
): Promise<Blob> {
  const path = withQuery(`${basePath}/export`, { ...query, format });
  const headers = new Headers({ Accept: format === "csv" ? "text/csv" : "application/json" });
  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(path, { headers, method: "GET" });
  if (!response.ok) {
    throw new Error(`导出失败：${response.status} ${response.statusText}`);
  }
  return response.blob();
}

export function importAdminResource(
  basePath: string,
  items: Record<string, unknown>[],
  dryRun = false,
): Promise<AdminResourceImportResponse> {
  return post<AdminResourceImportResponse, { items: Record<string, unknown>[] }>(
    withQuery(`${basePath}/import`, { dry_run: dryRun }),
    { items },
  );
}

export function createAdminResourceImportJob(
  basePath: string,
  file: File,
  dryRun = false,
  idempotencyKey?: string,
): Promise<AdminResourceImportJobResponse> {
  const formData = new FormData();
  formData.append("file", file);
  return request<AdminResourceImportJobResponse>(withQuery(`${basePath}/import-jobs`, {
    dry_run: dryRun,
    idempotency_key: idempotencyKey,
  }), {
    method: "POST",
    body: formData,
    timeoutMs: 30_000,
    retries: 0,
  });
}

export function fetchAdminImportBatches(
  query: AdminImportBatchQuery = {},
): Promise<AdminImportBatchListResponse> {
  return get<AdminImportBatchListResponse>(
    withQuery("/api/v1/system/import-batches", {
      resource: query.resource,
      status: query.status,
      dry_run: query.dry_run,
      actor: query.actor,
      keyword: query.keyword,
      page: query.page,
      page_size: query.page_size,
    }),
  );
}

export function fetchAdminImportBatch(batchId: string): Promise<AdminImportBatch> {
  return get<AdminImportBatch>(`/api/v1/system/import-batches/${encodeURIComponent(batchId)}`);
}

export function fetchAdminImportBatchEvents(batchId: string): Promise<AdminImportBatchEvent[]> {
  return get<AdminImportBatchEvent[]>(
    `/api/v1/system/import-batches/${encodeURIComponent(batchId)}/events`,
  );
}

export function fetchAdminImportBatchMetrics(): Promise<AdminImportBatchMetrics> {
  return get<AdminImportBatchMetrics>("/api/v1/system/import-batches/metrics");
}

export function cancelAdminImportBatch(batchId: string): Promise<AdminImportBatch> {
  return post<AdminImportBatch, Record<string, never>>(
    `/api/v1/system/import-batches/${encodeURIComponent(batchId)}/cancel`,
    {},
  );
}

export function retryAdminImportBatch(batchId: string): Promise<AdminImportBatch> {
  return post<AdminImportBatch, Record<string, never>>(
    `/api/v1/system/import-batches/${encodeURIComponent(batchId)}/retry`,
    {},
  );
}

export function cleanupAdminImportBatchFiles(): Promise<{ removed: number }> {
  return post<{ removed: number }, Record<string, never>>("/api/v1/system/import-batches/cleanup", {});
}

export function recoverStaleAdminImportBatches(): Promise<AdminImportBatchRecoverResponse> {
  return post<AdminImportBatchRecoverResponse, Record<string, never>>(
    "/api/v1/system/import-batches/recover-stale",
    {},
  );
}

export async function downloadAdminImportBatchReport(
  batchId: string,
  format: "json" | "csv",
): Promise<Blob> {
  const headers = new Headers({ Accept: format === "csv" ? "text/csv" : "application/json" });
  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(
    `/api/v1/system/import-batches/${encodeURIComponent(batchId)}/report?format=${format}`,
    { headers, method: "GET" },
  );
  if (!response.ok) {
    throw new Error(`下载导入批次报告失败：${response.status} ${response.statusText}`);
  }
  return response.blob();
}

export async function downloadAdminImportBatchSource(batchId: string): Promise<Blob> {
  const headers = new Headers({ Accept: "application/octet-stream" });
  const token = getAccessToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(
    `/api/v1/system/import-batches/${encodeURIComponent(batchId)}/source`,
    { headers, method: "GET" },
  );
  if (!response.ok) {
    throw new Error(`下载导入源文件失败：${response.status} ${response.statusText}`);
  }
  return response.blob();
}

export function bulkDeleteAdminResource(
  basePath: string,
  ids: string[],
): Promise<AdminResourceBulkActionResponse> {
  return post<AdminResourceBulkActionResponse, { ids: string[] }>(
    `${basePath}/bulk-delete`,
    { ids },
  );
}
