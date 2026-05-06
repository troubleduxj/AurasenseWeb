import { deleteJson, getJson, postJson, putJson } from "@/api/http";

export interface NotificationChannelConfig {
  id: string;
  code: string;
  name: string;
  channel_type: string;
  enabled: boolean;
  is_system: boolean;
  config_json: Record<string, unknown>;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface NotificationDeliveryLog {
  id: string;
  notification_id: string | null;
  channel_config_id: string | null;
  channel_type: string;
  recipient: string;
  status: string;
  title: string | null;
  content: string;
  error_message: string | null;
  retry_count: number;
  sent_at: string | null;
  meta: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface NotificationChannelPayload {
  code: string;
  name: string;
  channel_type: string;
  enabled: boolean;
  is_system?: boolean;
  config_json: Record<string, unknown>;
  description?: string | null;
}

export interface NotificationChannelTestPayload {
  recipient: string;
  title?: string;
  content: string;
}

export interface NotificationChannelTestResponse {
  success: boolean;
  message: string;
}

export function fetchNotificationChannels(keyword?: string): Promise<NotificationChannelConfig[]> {
  const params = new URLSearchParams();
  if (keyword) params.append("keyword", keyword);
  const query = params.toString();
  return getJson<NotificationChannelConfig[]>(
    `/api/v1/system/notification-channels${query ? `?${query}` : ""}`,
  );
}

export function createNotificationChannel(
  payload: NotificationChannelPayload,
): Promise<NotificationChannelConfig> {
  return postJson<NotificationChannelConfig, NotificationChannelPayload>(
    "/api/v1/system/notification-channels",
    payload,
  );
}

export function updateNotificationChannel(
  id: string,
  payload: Partial<NotificationChannelPayload>,
): Promise<NotificationChannelConfig> {
  return putJson<NotificationChannelConfig, Partial<NotificationChannelPayload>>(
    `/api/v1/system/notification-channels/${id}`,
    payload,
  );
}

export function deleteNotificationChannel(id: string): Promise<void> {
  return deleteJson<void>(`/api/v1/system/notification-channels/${id}`);
}

export function testNotificationChannel(
  id: string,
  payload: NotificationChannelTestPayload,
): Promise<NotificationChannelTestResponse> {
  return postJson<NotificationChannelTestResponse, NotificationChannelTestPayload>(
    `/api/v1/system/notification-channels/${id}/test`,
    payload,
  );
}

export function fetchNotificationDeliveryLogs(params?: {
  keyword?: string;
  channel_type?: string;
  status?: string;
  limit?: number;
}): Promise<NotificationDeliveryLog[]> {
  const search = new URLSearchParams();
  if (params?.keyword) search.append("keyword", params.keyword);
  if (params?.channel_type) search.append("channel_type", params.channel_type);
  if (params?.status) search.append("status", params.status);
  if (params?.limit) search.append("limit", String(params.limit));
  const query = search.toString();
  return getJson<NotificationDeliveryLog[]>(
    `/api/v1/system/notification-channels/delivery-logs${query ? `?${query}` : ""}`,
  );
}

export function retryNotificationDelivery(id: string): Promise<NotificationDeliveryLog> {
  return postJson<NotificationDeliveryLog, Record<string, never>>(
    `/api/v1/system/notification-channels/delivery-logs/${id}/retry`,
    {},
  );
}
