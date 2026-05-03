import { deleteJson, getJson, postJson, putJson } from "@/api/http";

export interface WorkflowTransitionRule {
  from_state: string;
  to_state: string;
  trigger: string;
  permissions: string[];
  guard_expression: string | null;
}

export interface WorkflowDefinition {
  id: string;
  name: string;
  description: string | null;
  entity_type: string;
  default_state: string;
  states: string[];
  transitions: WorkflowTransitionRule[];
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

export interface WorkflowDefinitionPayload {
  name: string;
  description: string | null;
  entity_type: string;
  default_state: string;
  states: string[];
  transitions: WorkflowTransitionRule[];
  enabled: boolean;
}

export interface WorkflowInstance {
  id: string;
  definition_id: string;
  entity_type: string;
  entity_id: string;
  current_state: string;
  context: Record<string, unknown>;
  completed_at: string | null;
  started_at: string;
  created_at: string;
  updated_at: string;
}

export interface WorkflowInstancePayload {
  entity_type: string;
  entity_id: string;
  initial_state?: string | null;
  context: Record<string, unknown>;
}

export interface WorkflowAvailableTransition {
  from_state: string;
  to_state: string;
  trigger: string;
  permissions: string[];
}

export interface WorkflowHistoryRecord {
  id: string;
  instance_id: string;
  from_state: string;
  to_state: string;
  trigger: string;
  actor_user_id: string | null;
  actor_username: string | null;
  reason: string | null;
  created_at: string;
}

export interface WorkflowTransitionPayload {
  trigger: string;
  reason?: string | null;
}

export interface WorkflowTransitionResult {
  success: boolean;
  old_state: string | null;
  new_state: string | null;
  trigger: string;
  entity_type: string;
  entity_id: string | null;
  error: string | null;
}

function buildQuery(params: Record<string, string>): string {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== "") {
      search.set(key, value);
    }
  });
  const query = search.toString();
  return query ? `?${query}` : "";
}

export function fetchWorkflowDefinitions(): Promise<WorkflowDefinition[]> {
  return getJson<WorkflowDefinition[]>("/api/v1/system/workflows");
}

export function createWorkflowDefinition(
  payload: WorkflowDefinitionPayload,
): Promise<WorkflowDefinition> {
  return postJson<WorkflowDefinition, WorkflowDefinitionPayload>(
    "/api/v1/system/workflows",
    payload,
  );
}

export function updateWorkflowDefinition(
  definitionId: string,
  payload: Partial<WorkflowDefinitionPayload>,
): Promise<WorkflowDefinition> {
  return putJson<WorkflowDefinition, Partial<WorkflowDefinitionPayload>>(
    `/api/v1/system/workflows/${definitionId}`,
    payload,
  );
}

export function deleteWorkflowDefinition(definitionId: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/workflows/${definitionId}`);
}

export function fetchWorkflowInstances(query: {
  entity_type?: string;
  entity_id?: string;
} = {}): Promise<WorkflowInstance[]> {
  return getJson<WorkflowInstance[]>(
    `/api/v1/system/workflows/instances${buildQuery({
      entity_type: query.entity_type ?? "",
      entity_id: query.entity_id ?? "",
    })}`,
  );
}

export function createWorkflowInstance(
  payload: WorkflowInstancePayload,
): Promise<WorkflowInstance> {
  return postJson<WorkflowInstance, WorkflowInstancePayload>(
    "/api/v1/system/workflows/instances",
    payload,
  );
}

export function fetchWorkflowInstance(instanceId: string): Promise<WorkflowInstance> {
  return getJson<WorkflowInstance>(`/api/v1/system/workflows/instances/${instanceId}`);
}

export function fetchWorkflowAvailableTransitions(
  instanceId: string,
): Promise<WorkflowAvailableTransition[]> {
  return getJson<WorkflowAvailableTransition[]>(
    `/api/v1/system/workflows/instances/${instanceId}/available-transitions`,
  );
}

export function transitionWorkflowInstance(
  instanceId: string,
  payload: WorkflowTransitionPayload,
): Promise<WorkflowTransitionResult> {
  return postJson<WorkflowTransitionResult, WorkflowTransitionPayload>(
    `/api/v1/system/workflows/instances/${instanceId}/transitions`,
    payload,
  );
}

export function fetchWorkflowHistory(instanceId: string): Promise<WorkflowHistoryRecord[]> {
  return getJson<WorkflowHistoryRecord[]>(
    `/api/v1/system/workflows/instances/${instanceId}/history`,
  );
}
