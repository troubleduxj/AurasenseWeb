import type { AdminResourceImportResponse } from "@/features/admin/resourceTypes";

export type AdminImportResultTone = "success" | "warning" | "danger" | "info";

export interface AdminImportResultView {
  title: string;
  description: string;
  tone: AdminImportResultTone;
  bannerTitle: string;
  bannerMessage: string;
  summaryItems: Array<{ key: string; label: string; value: string | number }>;
  errors: AdminResourceImportResponse["errors"];
  sourceItems: Record<number, Record<string, unknown>>;
}

export interface AdminImportErrorReport {
  resource: string;
  generated_at: string;
  total_errors: number;
  errors: Array<
    AdminResourceImportResponse["errors"][number] & {
      source_item: Record<string, unknown> | null;
    }
  >;
}

export function formatImportErrorSummary(errors: AdminResourceImportResponse["errors"]): string {
  const first = errors[0];
  if (!first) {
    return "未知错误";
  }

  const fieldError = first.fields?.[0];
  if (fieldError) {
    const fieldLabel = fieldError.field ? `字段 ${fieldError.field}` : "字段";
    return `第 ${first.index + 1} 行，${fieldLabel}：${fieldError.message}`;
  }

  return `第 ${first.index + 1} 行：${first.message}`;
}

export function buildImportResultView(
  result: AdminResourceImportResponse,
  totalItems: number,
  stage: "dry-run" | "commit",
  resourceLabel: string,
  sourceItems: Record<string, unknown>[] = [],
): AdminImportResultView {
  const hasErrors = result.failed > 0;
  const dryRun = stage === "dry-run";
  const title = dryRun ? "导入预检结果" : "导入执行结果";
  const tone: AdminImportResultTone = hasErrors ? (dryRun ? "danger" : "warning") : "success";
  const successCount = dryRun ? result.valid : result.created;
  const total = result.total ?? totalItems;

  return {
    title,
    description: `${resourceLabel} JSON 导入${dryRun ? "预检" : "执行"}结果`,
    tone,
    bannerTitle: hasErrors ? "存在需要修正的记录" : "导入检查通过",
    bannerMessage: hasErrors
      ? `共 ${result.failed} 项失败，首条错误：${formatImportErrorSummary(result.errors)}`
      : dryRun
        ? `预检通过 ${result.valid} 项，可以继续写入。`
        : `成功新增 ${result.created} 项。`,
    summaryItems: [
      { key: "total", label: "文件记录", value: total },
      { key: "valid", label: dryRun ? "预检通过" : "成功新增", value: successCount },
      { key: "failed", label: "失败记录", value: result.failed },
      { key: "mode", label: "模式", value: dryRun ? "Dry-run" : "Commit" },
      ...(result.status ? [{ key: "status", label: "批次状态", value: formatImportBatchStatus(result.status) }] : []),
      ...(result.batch_id ? [{ key: "batch", label: "批次号", value: result.batch_id }] : []),
      ...(result.task_id ? [{ key: "task", label: "任务号", value: result.task_id }] : []),
    ],
    errors: result.errors,
    sourceItems: buildSourceItemMap(sourceItems),
  };
}

export function formatImportBatchStatus(status: string): string {
  const labels: Record<string, string> = {
    validated: "预检通过",
    failed: "预检失败",
    completed: "已完成",
    completed_with_errors: "部分完成",
  };
  return labels[status] ?? status;
}

function buildSourceItemMap(sourceItems: Record<string, unknown>[]): Record<number, Record<string, unknown>> {
  return sourceItems.reduce<Record<number, Record<string, unknown>>>((accumulator, item, index) => {
    accumulator[index] = item;
    return accumulator;
  }, {});
}

function flattenImportErrorFields(error: AdminResourceImportResponse["errors"][number]): string {
  if (!error.fields || error.fields.length === 0) {
    return "";
  }

  return error.fields
    .map((fieldError) => {
      const field = fieldError.field || "row";
      const type = fieldError.type ? ` (${fieldError.type})` : "";
      return `${field}: ${fieldError.message}${type}`;
    })
    .join("; ");
}

function escapeCsvCell(value: string | number | null | undefined): string {
  const text = value === null || value === undefined ? "" : String(value);
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

export function formatImportSourceItem(
  sourceItem: Record<string, unknown> | null | undefined,
): string {
  if (!sourceItem) {
    return "";
  }

  return JSON.stringify(sourceItem);
}

export function buildImportErrorReport(
  result: AdminImportResultView,
  resource: string,
  generatedAt = new Date(),
): AdminImportErrorReport {
  return {
    resource,
    generated_at: generatedAt.toISOString(),
    total_errors: result.errors.length,
    errors: result.errors.map((error) => ({
      ...error,
      source_item: result.sourceItems[error.index] ?? null,
    })),
  };
}

export function buildImportErrorReportJson(
  result: AdminImportResultView,
  resource: string,
  generatedAt = new Date(),
): string {
  return JSON.stringify(buildImportErrorReport(result, resource, generatedAt), null, 2);
}

export function buildImportErrorReportCsv(result: AdminImportResultView): string {
  const rows = [
    ["row_number", "message", "field_errors", "source_item"],
    ...result.errors.map((error) => [
      String(error.index + 1),
      error.message,
      flattenImportErrorFields(error),
      formatImportSourceItem(result.sourceItems[error.index]),
    ]),
  ];

  return rows.map((row) => row.map(escapeCsvCell).join(",")).join("\r\n");
}
