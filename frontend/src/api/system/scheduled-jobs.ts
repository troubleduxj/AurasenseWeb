import { getJson, postJson, putJson, deleteJson } from "@/api/http";

export interface ScheduledJobEntry {
  id: string;
  name: string;
  description: string | null;
  task_name: string;
  trigger_type: string;
  trigger_config: Record<string, unknown>;
  args: unknown[];
  kwargs: Record<string, unknown>;
  enabled: boolean;
  last_run_at: string | null;
  last_status: string | null;
  last_error: string | null;
  next_run_at: string | null;
  run_count: number;
  max_runs: number | null;
  created_at: string;
  updated_at: string;
}

export interface ScheduledJobCreatePayload {
  name: string;
  task_name: string;
  trigger_type: string;
  trigger_config: Record<string, unknown>;
  args?: unknown[];
  kwargs?: Record<string, unknown>;
  description?: string;
  enabled?: boolean;
  max_runs?: number | null;
}

export interface ScheduledJobUpdatePayload {
  name?: string;
  task_name?: string;
  trigger_type?: string;
  trigger_config?: Record<string, unknown>;
  args?: unknown[];
  kwargs?: Record<string, unknown>;
  description?: string;
  enabled?: boolean;
  max_runs?: number | null;
}

export function fetchScheduledJobs(): Promise<ScheduledJobEntry[]> {
  return getJson<ScheduledJobEntry[]>("/api/v1/system/scheduled-jobs");
}

export function createScheduledJob(
  payload: ScheduledJobCreatePayload,
): Promise<{ id: string; message: string }> {
  return postJson<{ id: string; message: string }, ScheduledJobCreatePayload>(
    "/api/v1/system/scheduled-jobs",
    payload,
  );
}

export function updateScheduledJob(
  jobId: string,
  payload: ScheduledJobUpdatePayload,
): Promise<{ id: string; message: string }> {
  return putJson<{ id: string; message: string }, ScheduledJobUpdatePayload>(
    `/api/v1/system/scheduled-jobs/${jobId}`,
    payload,
  );
}

export function deleteScheduledJob(jobId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/scheduled-jobs/${jobId}`);
}

export function runScheduledJobNow(jobId: string): Promise<{ task_id: string; message: string }> {
  return postJson<{ task_id: string; message: string }, object>(
    `/api/v1/system/scheduled-jobs/${jobId}/run-now`,
    {},
  );
}
