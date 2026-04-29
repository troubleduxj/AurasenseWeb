/**
 * Schema Templates Library
 *
 * Pre-defined field templates for common data types used in CRUD pages.
 * Provides consistent form and display configurations across the application.
 *
 * Usage:
 *   import { textField, selectField, statusColumn } from "@/components/common/schemaTemplates";
 *
 *   const formFields = [
 *     textField("name", "名称", { required: true }),
 *     selectField("status", "状态", [
 *       { label: "启用", value: "active" },
 *       { label: "停用", value: "inactive" },
 *     ]),
 *   ];
 *
 *   const tableColumns = [
 *     textColumn("name", "名称"),
 *     statusColumn("status", "状态", {
 *       active: { label: "启用", tone: "success" },
 *       inactive: { label: "停用", tone: "neutral" },
 *     }),
 *   ];
 */

import type { SchemaTableColumn, SchemaAction } from "./displaySchema";
import type { SchemaFormField, SchemaFormOption } from "./formSchema";

// ---------------------------------------------------------------------------
// Form Field Templates
// ---------------------------------------------------------------------------

export interface TextFieldOptions {
  required?: boolean;
  placeholder?: string;
  disabled?: boolean;
  fullWidth?: boolean;
}

export function textField(
  key: string,
  label: string,
  options: TextFieldOptions = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "text",
    required: options.required,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth,
  };
}

export function emailField(
  key: string,
  label: string,
  options: TextFieldOptions = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "email",
    required: options.required ?? true,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth,
  };
}

export function passwordField(
  key: string,
  label: string,
  options: TextFieldOptions = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "password",
    required: options.required ?? true,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth,
  };
}

export function numberField(
  key: string,
  label: string,
  options: TextFieldOptions & { min?: number; step?: number } = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "number",
    required: options.required,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth,
    min: options.min,
    step: options.step,
  };
}

export function textareaField(
  key: string,
  label: string,
  options: TextFieldOptions & { rows?: number } = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "textarea",
    required: options.required,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth ?? true,
    rows: options.rows ?? 3,
  };
}

export function selectField(
  key: string,
  label: string,
  options: SchemaFormOption[],
  config: TextFieldOptions & { multiple?: boolean } = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "select",
    required: config.required,
    disabled: config.disabled,
    fullWidth: config.fullWidth,
    options,
    multiple: config.multiple,
  };
}

export function dateField(
  key: string,
  label: string,
  options: TextFieldOptions = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "date",
    required: options.required,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth,
  };
}

export function datetimeField(
  key: string,
  label: string,
  options: TextFieldOptions = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "datetime-local",
    required: options.required,
    placeholder: options.placeholder,
    disabled: options.disabled,
    fullWidth: options.fullWidth,
  };
}

export function checkboxField(
  key: string,
  label: string,
  options: Pick<TextFieldOptions, "disabled"> = {}
): SchemaFormField {
  return {
    key,
    label,
    type: "checkbox",
    disabled: options.disabled,
  };
}

// ---------------------------------------------------------------------------
// Table Column Templates
// ---------------------------------------------------------------------------

export interface StatusMapping {
  [key: string]: { label: string; tone: string };
}

export function textColumn<Row extends Record<string, unknown>>(
  key: string,
  label: string,
  options: { width?: string; strong?: boolean } = {}
): SchemaTableColumn<Row> {
  return {
    key,
    label,
    kind: "text",
    value: (row: Row) => (row[key] as string | number | boolean | null | undefined) ?? "",
    width: options.width,
    strong: options.strong,
  };
}

export function metaColumn<Row extends Record<string, unknown>>(
  key: string,
  label: string,
  options: { width?: string } = {}
): SchemaTableColumn<Row> {
  return {
    key,
    label,
    kind: "meta",
    value: (row: Row) => (row[key] as string | number | boolean | null | undefined) ?? "",
    width: options.width,
  };
}

export function statusColumn<Row extends Record<string, unknown>>(
  key: string,
  label: string,
  mapping: StatusMapping,
  options: { width?: string } = {}
): SchemaTableColumn<Row> {
  return {
    key,
    label,
    kind: "status",
    value: (row: Row) => {
      const value = String(row[key] ?? "");
      return mapping[value]?.label ?? value;
    },
    tone: (row: Row) => {
      const value = String(row[key] ?? "");
      return mapping[value]?.tone ?? "neutral";
    },
    width: options.width,
  };
}

export function tagColumn<Row extends Record<string, unknown>>(
  key: string,
  label: string,
  options: { width?: string } = {}
): SchemaTableColumn<Row> {
  return {
    key,
    label,
    kind: "tag",
    value: (row: Row) => (row[key] as string | number | boolean | null | undefined) ?? "",
    width: options.width,
  };
}

export function actionsColumn<Row extends Record<string, unknown>>(
  label: string,
  actions: SchemaAction<Row>[],
  options: { width?: string } = {}
): SchemaTableColumn<Row> {
  return {
    key: "actions",
    label,
    kind: "actions",
    width: options.width ?? "120px",
    actions,
  };
}

// ---------------------------------------------------------------------------
// Common Option Sets
// ---------------------------------------------------------------------------

export const STATUS_OPTIONS: SchemaFormOption[] = [
  { label: "启用", value: "active" },
  { label: "停用", value: "inactive" },
];

export const BOOLEAN_OPTIONS: SchemaFormOption[] = [
  { label: "是", value: "true" },
  { label: "否", value: "false" },
];

export const GENDER_OPTIONS: SchemaFormOption[] = [
  { label: "男", value: "male" },
  { label: "女", value: "female" },
  { label: "其他", value: "other" },
];

// ---------------------------------------------------------------------------
// Common Status Mappings
// ---------------------------------------------------------------------------

export const ACTIVE_STATUS_MAPPING: StatusMapping = {
  active: { label: "启用", tone: "success" },
  inactive: { label: "停用", tone: "neutral" },
};

export const YES_NO_MAPPING: StatusMapping = {
  true: { label: "是", tone: "success" },
  false: { label: "否", tone: "neutral" },
};

export const AUDIT_STATUS_MAPPING: StatusMapping = {
  success: { label: "成功", tone: "success" },
  failed: { label: "失败", tone: "danger" },
  pending: { label: "处理中", tone: "warning" },
};

// ---------------------------------------------------------------------------
// Preset Form Sections
// ---------------------------------------------------------------------------

import type { SchemaFormSection } from "./formSchema";

export function basicInfoSection(fields: SchemaFormField[]): SchemaFormSection {
  return {
    key: "basic",
    title: "基本信息",
    fields,
  };
}

export function configSection(fields: SchemaFormField[]): SchemaFormSection {
  return {
    key: "config",
    title: "配置信息",
    fields,
  };
}

export function permissionSection(fields: SchemaFormField[]): SchemaFormSection {
  return {
    key: "permissions",
    title: "权限设置",
    fields,
  };
}

// ---------------------------------------------------------------------------
// CRUD Page Preset Combinations
// ---------------------------------------------------------------------------

export interface CrudFieldPreset {
  key: string;
  label: string;
  type: "text" | "textarea" | "select" | "number" | "date" | "datetime" | "checkbox" | "email";
  required?: boolean;
  options?: SchemaFormOption[];
  tableWidth?: string;
  statusMapping?: StatusMapping;
}

export function buildFormFields(presets: CrudFieldPreset[]): SchemaFormField[] {
  return presets.map((preset) => {
    switch (preset.type) {
      case "text":
        return textField(preset.key, preset.label, { required: preset.required });
      case "textarea":
        return textareaField(preset.key, preset.label, { required: preset.required });
      case "select":
        return selectField(preset.key, preset.label, preset.options ?? [], {
          required: preset.required,
        });
      case "number":
        return numberField(preset.key, preset.label, { required: preset.required });
      case "date":
        return dateField(preset.key, preset.label, { required: preset.required });
      case "datetime":
        return datetimeField(preset.key, preset.label, { required: preset.required });
      case "checkbox":
        return checkboxField(preset.key, preset.label);
      case "email":
        return emailField(preset.key, preset.label, { required: preset.required });
      default:
        return textField(preset.key, preset.label, { required: preset.required });
    }
  });
}

export function buildTableColumns<Row extends Record<string, unknown>>(
  presets: CrudFieldPreset[],
  actionActions: SchemaAction<Row>[]
): SchemaTableColumn<Row>[] {
  const columns: SchemaTableColumn<Row>[] = presets.map((preset) => {
    if (preset.statusMapping) {
      return statusColumn(preset.key, preset.label, preset.statusMapping, {
        width: preset.tableWidth,
      });
    }
    return textColumn(preset.key, preset.label, { width: preset.tableWidth });
  });

  columns.push(actionsColumn("操作", actionActions));

  return columns;
}
