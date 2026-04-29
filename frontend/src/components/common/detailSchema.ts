import type { SchemaActionButtonType } from "@/components/common/displaySchema";

export type SchemaDetailValue = string | number | boolean | null | undefined;

export interface SchemaDetailSummaryItem {
  key: string;
  label: string;
  value: SchemaDetailValue;
}

export interface SchemaDetailField {
  key: string;
  label: string;
  value: SchemaDetailValue;
  preformatted?: boolean;
}

export interface SchemaDetailSection {
  key: string;
  title: string;
  fields: SchemaDetailField[];
}

export interface SchemaDetailTimelineItem {
  key: string;
  label: string;
  value: SchemaDetailValue;
  description?: SchemaDetailValue;
  meta?: SchemaDetailValue;
  tone?: "default" | "info" | "success" | "warning" | "alarm";
  actions?: SchemaDetailTimelineAction[];
}

export interface SchemaDetailTimelineAction {
  key: string;
  label: string;
  loadingLabel?: string;
  buttonType?: SchemaActionButtonType;
  disabled?: boolean;
  loading?: boolean;
  onClick: () => void | Promise<void>;
}
