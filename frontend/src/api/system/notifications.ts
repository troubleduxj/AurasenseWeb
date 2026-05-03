export interface NotificationItem {
  id: string;
  recipient_user_id: string | null;
  recipient_identifier: string;
  template_code: string | null;
  title: string | null;
  content: string;
  priority: string;
  channel: string;
  category: string;
  source_type: string;
  target_route: string | null;
  target_id: string | null;
  target_label: string | null;
  handled_state: string;
  handled_at: string | null;
  read_at: string | null;
  clicked_at: string | null;
  action_url: string | null;
  meta: Record<string, unknown> | null;
  is_read: boolean;
  created_at: string;
  updated_at: string;
}

export interface NotificationUnreadCount {
  count: number;
}

import { getJson, postJson, deleteJson } from "@/api/http";

export function fetchNotifications(
  unreadOnly = false,
  handledState?: string,
  limit = 50,
  offset = 0,
): Promise<NotificationItem[]> {
  const params = new URLSearchParams();
  if (unreadOnly) params.append("unread_only", "true");
  if (handledState) params.append("handled_state", handledState);
  params.append("limit", String(limit));
  params.append("offset", String(offset));
  return getJson<NotificationItem[]>(`/api/v1/system/notifications?${params.toString()}`);
}

export function fetchUnreadCount(): Promise<NotificationUnreadCount> {
  return getJson<NotificationUnreadCount>("/api/v1/system/notifications/unread-count");
}

export function markNotificationRead(id: string): Promise<NotificationItem> {
  return postJson<NotificationItem, object>(`/api/v1/system/notifications/${id}/mark-read`, {});
}

export function markAllNotificationsRead(): Promise<void> {
  return postJson<void, object>("/api/v1/system/notifications/mark-all-read", {});
}

export function markNotificationHandled(id: string): Promise<NotificationItem> {
  return postJson<NotificationItem, object>(`/api/v1/system/notifications/${id}/mark-handled`, {});
}

export function deleteNotification(id: string): Promise<void> {
  return deleteJson(`/api/v1/system/notifications/${id}`);
}
