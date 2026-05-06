import { hasPermission } from "@/features/system/access";

export const IMPORT_BATCH_PERMISSIONS = {
  view: "system:import-batch:view",
  downloadReport: "system:import-batch:download-report",
  downloadSource: "system:import-batch:download-source",
  cancel: "system:import-batch:cancel",
  retry: "system:import-batch:retry",
  cleanup: "system:import-batch:cleanup",
} as const;

export function canViewImportBatches(): boolean {
  return hasPermission(IMPORT_BATCH_PERMISSIONS.view);
}

export function canDownloadImportBatchReport(): boolean {
  return hasPermission(IMPORT_BATCH_PERMISSIONS.downloadReport);
}

export function canDownloadImportBatchSource(): boolean {
  return hasPermission(IMPORT_BATCH_PERMISSIONS.downloadSource);
}

export function canCancelImportBatch(): boolean {
  return hasPermission(IMPORT_BATCH_PERMISSIONS.cancel);
}

export function canRetryImportBatch(): boolean {
  return hasPermission(IMPORT_BATCH_PERMISSIONS.retry);
}

export function canCleanupImportBatch(): boolean {
  return hasPermission(IMPORT_BATCH_PERMISSIONS.cleanup);
}
