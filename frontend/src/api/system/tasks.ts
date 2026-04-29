import { getJson, postJson } from "@/api/http";

export interface TaskRecord {
  id: string;
  name: string;
  status: "pending" | "running" | "completed" | "failed";
  progress: number;
  result?: string | null;
  error?: string | null;
  created_at: string;
  updated_at: string;
}

export interface TaskQuery {
  status?: string;
  keyword?: string;
}

function buildQuery(params: Record<string, string>): string {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== "") search.set(key, value);
  });
  const query = search.toString();
  return query ? `?${query}` : "";
}

export function fetchTasks(query: TaskQuery = {}): Promise<TaskRecord[]> {
  return getJson<TaskRecord[]>(
    `/api/v1/system/tasks${buildQuery({
      status: query.status ?? "",
      keyword: query.keyword ?? "",
    })}`,
  );
}

export function cancelTask(taskId: string): Promise<TaskRecord> {
  return postJson<TaskRecord, object>(`/api/v1/system/tasks/${taskId}/cancel`, {});
}
