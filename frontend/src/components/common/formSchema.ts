export interface SchemaFormOption {
  label: string;
  value: string;
}

export interface SchemaFormRemoteOptions {
  enabled: boolean;
  searchValue?: string;
  searchPlaceholder?: string;
  loading?: boolean;
  hint?: string;
  onSearch?: (keyword: string) => void;
}

export type SchemaFormModelValue = string | number | boolean | null | undefined;

export interface SchemaFormConditionRule {
  key: string;
  equals?: SchemaFormModelValue;
  notEquals?: SchemaFormModelValue;
  in?: SchemaFormModelValue[];
  notIn?: SchemaFormModelValue[];
  truthy?: boolean;
  falsy?: boolean;
}

export type SchemaFormCondition =
  | SchemaFormConditionRule
  | SchemaFormConditionRule[]
  | ((model: Record<string, unknown>) => boolean);

export type SchemaFormFieldType =
  | "custom"
  | "text"
  | "email"
  | "password"
  | "number"
  | "textarea"
  | "select"
  | "date"
  | "datetime-local"
  | "checkbox";

export interface SchemaFormField {
  key: string;
  label: string;
  type?: SchemaFormFieldType;
  placeholder?: string;
  options?: SchemaFormOption[];
  remoteOptions?: SchemaFormRemoteOptions;
  multiple?: boolean;
  size?: number;
  fullWidth?: boolean;
  disabled?: boolean;
  required?: boolean;
  rows?: number;
  min?: string | number;
  step?: string | number;
  hint?: string;
  variant?: "default" | "code";
  visibleWhen?: SchemaFormCondition;
  disabledWhen?: SchemaFormCondition;
  requiredWhen?: SchemaFormCondition;
}

export interface SchemaFormSection {
  key: string;
  title?: string;
  description?: string;
  fields: SchemaFormField[];
  visibleWhen?: SchemaFormCondition;
}
