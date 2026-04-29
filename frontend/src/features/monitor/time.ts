import { formatDateTime } from "@/features/monitor/formatters";

export function toDateTimeLocalValue(date: Date): string {
  const pad = (input: number) => String(input).padStart(2, "0");

  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(
    date.getMinutes(),
  )}`;
}

export function parseDateTimeInput(value: string): number | null {
  if (!value) {
    return null;
  }

  const parsed = Date.parse(value);
  return Number.isNaN(parsed) ? null : parsed;
}

export function formatDateTimeInputLabel(value: string): string {
  const parsed = parseDateTimeInput(value);
  return parsed === null ? value : formatDateTime(new Date(parsed));
}

export function toApiDateTime(value: string): string | undefined {
  const parsed = parseDateTimeInput(value);
  return parsed === null ? undefined : new Date(parsed).toISOString();
}
