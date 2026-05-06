import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormSection } from "@/components/common/formSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";

export interface AdminResourceFieldChoice {
  label: string;
  value: string | number | boolean;
}

export interface AdminResourceFieldMeta {
  name: string;
  label: string;
  kind: string;
  nullable: boolean;
  required: boolean;
  read_only: boolean;
  visible_in_list: boolean;
  visible_in_detail: boolean;
  visible_in_form: boolean;
  filterable: boolean;
  searchable: boolean;
  sortable: boolean;
  choices: AdminResourceFieldChoice[] | null;
  relation: {
    resource?: string;
    label_field?: string;
    value_field?: string;
    remote_options_path?: string;
  } | null;
  placeholder: string | null;
  help_text: string | null;
}

export interface AdminResourceActionMeta {
  key: string;
  label: string;
  kind: string;
  method: string;
  permission: string | null;
  confirmation: string | null;
}

export interface AdminResourceCapabilitySet {
  create: boolean;
  update: boolean;
  delete: boolean;
  detail: boolean;
  importable: boolean;
  exportable: boolean;
  bulk_actions: boolean;
}

export interface AdminResourceMeta {
  name: string;
  model: string;
  label: string;
  group: string;
  icon: string | null;
  path: string;
  base_path: string;
  description: string | null;
  list_fields: string[];
  detail_fields: string[];
  form_fields: string[];
  filter_fields: string[];
  search_fields: string[];
  sort_fields: string[];
  readonly_fields: string[];
  permissions: string[];
  permission_codes: Record<string, string>;
  default_sort: string;
  page_size: number;
  page_size_options: number[];
  capabilities: AdminResourceCapabilitySet;
  fields: AdminResourceFieldMeta[];
  actions: AdminResourceActionMeta[];
  bulk_actions: AdminResourceActionMeta[];
}

export interface AdminResourceListResponse<TItem = Record<string, unknown>> {
  items: TItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface AdminResourceListQuery {
  page?: number;
  page_size?: number;
  q?: string;
  sort?: string;
  [key: string]: string | number | boolean | null | undefined;
}

export interface AdminResourceImportResponse {
  batch_id?: string;
  task_id?: string | null;
  status?: "validated" | "failed" | "completed" | "completed_with_errors" | string;
  total?: number;
  processed?: number;
  progress?: number;
  created: number;
  failed: number;
  can_cancel?: boolean;
  can_retry?: boolean;
  dry_run: boolean;
  valid: number;
  errors: Array<{
    index: number;
    row_number?: number | null;
    sheet_name?: string | null;
    message: string;
    fields?: Array<{
      field: string | null;
      message: string;
      type: string | null;
    }>;
  }>;
}

export interface AdminResourceImportJobResponse {
  batch_id: string;
  task_id: string | null;
  status: string;
  total: number;
  processed: number;
  progress: number;
  can_cancel: boolean;
  can_retry: boolean;
  dry_run: boolean;
  mode: string;
}

export interface AdminImportBatch {
  id: string;
  batch_id: string;
  task_id: string | null;
  resource: string;
  path: string;
  status: string;
  mode: string;
  dry_run: boolean;
  total: number;
  processed: number;
  progress: number;
  valid: number;
  created: number;
  failed: number;
  can_cancel: boolean;
  can_retry: boolean;
  actor_user_id: string | null;
  actor_username: string | null;
  error_summary: Array<{
    index?: number | null;
    row_number?: number | null;
    sheet_name?: string | null;
    message?: string | null;
    fields?: Array<{
      field?: string | null;
      message?: string | null;
      type?: string | null;
    }>;
  }>;
  report_snapshot: Record<string, unknown>;
  message: string | null;
  source_type: string | null;
  source_artifact_path: string | null;
  source_filename: string | null;
  source_size: number;
  source_hash: string | null;
  idempotency_key: string | null;
  report_artifact_path: string | null;
  csv_report_artifact_path: string | null;
  retry_of_batch_id: string | null;
  execution_attempt: number;
  max_attempts: number;
  locked_by: string | null;
  locked_at: string | null;
  heartbeat_at: string | null;
  recovery_action: string | null;
  last_recovered_at: string | null;
  cancel_requested_at: string | null;
  started_at: string | null;
  finished_at: string | null;
  expires_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface AdminImportBatchEvent {
  id: string;
  batch_id: string;
  event_type: string;
  message: string | null;
  detail: Record<string, unknown>;
  actor_user_id: string | null;
  actor_username: string | null;
  created_at: string;
  updated_at: string;
}

export interface AdminImportBatchListResponse {
  items: AdminImportBatch[];
  total: number;
  page: number;
  page_size: number;
}

export interface AdminImportBatchQuery {
  resource?: string;
  status?: string;
  dry_run?: boolean | null;
  actor?: string;
  keyword?: string;
  page?: number;
  page_size?: number;
}

export interface AdminImportBatchMetricsRecentFailure {
  batch_id: string;
  resource: string;
  status: string;
  message: string | null;
  created_at: string;
}

export interface AdminImportBatchMetrics {
  total: number;
  queued: number;
  processing: number;
  cancelling: number;
  cancelled: number;
  validated: number;
  failed: number;
  completed: number;
  completed_with_errors: number;
  retryable: number;
  stale_processing: number;
  failure_rate: number;
  average_duration_seconds: number;
  p95_duration_seconds: number;
  recent_failures: AdminImportBatchMetricsRecentFailure[];
}

export interface AdminImportBatchRecoverResponse {
  scanned: number;
  recovered: number;
  failed: number;
  requeued: number;
  cancelled: number;
}

export interface AdminResourceBulkActionResponse {
  action: string;
  total: number;
  succeeded: number;
  failed: number;
  task_id: string | null;
  items: Array<{
    id: string;
    status: "success" | "failed";
    name?: string | null;
    message?: string;
  }>;
}

export interface ResourceSummaryItem {
  key: string;
  label: string;
  value: string | number;
  note?: string;
  tone?: "default" | "accent" | "warning" | "danger" | "success";
}

export interface AdminResourceViewModel<Row extends Record<string, unknown> = Record<string, unknown>> {
  resource: AdminResourceMeta;
  title: string;
  description: string;
  filterFields: SchemaFilterField[];
  tableColumns: SchemaTableColumn<Row>[];
  formSections: SchemaFormSection[];
}
