import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormField, SchemaFormSection } from "@/components/common/formSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type {
  AdminResourceFieldMeta,
  AdminResourceMeta,
  ResourceSummaryItem,
} from "@/features/admin/resourceTypes";

export type ResourceSummaryMetricConfig =
  | {
      key?: string;
      kind: "total";
      label: string;
      note?: string;
      tone?: ResourceSummaryItem["tone"];
    }
  | {
      key?: string;
      kind: "truthy-count";
      field: string;
      label: string;
      note?: string;
      tone?: ResourceSummaryItem["tone"];
    }
  | {
      key?: string;
      kind: "distinct-count";
      field: string;
      label: string;
      note?: string;
      tone?: ResourceSummaryItem["tone"];
      ignoreEmpty?: boolean;
    };

function resolveFieldByName(resource: AdminResourceMeta, fieldName: string): AdminResourceFieldMeta | undefined {
  return resource.fields.find((field) => field.name === fieldName);
}

function resolveFilterFieldType(field: AdminResourceFieldMeta): "text" | "select" {
  if (field.kind === "boolean" || field.kind === "enum") {
    return "select";
  }
  return "text";
}

function resolveFilterOptions(field: AdminResourceFieldMeta): Array<{ label: string; value: string }> | undefined {
  if (field.kind === "boolean") {
    return [
      { label: "全部", value: "" },
      { label: "是", value: "true" },
      { label: "否", value: "false" },
    ];
  }

  if (!field.choices || field.choices.length === 0) {
    return undefined;
  }

  return [
    { label: "全部", value: "" },
    ...field.choices.map((choice) => ({
      label: String(choice.label),
      value: String(choice.value),
    })),
  ];
}

export function buildResourceFilterFields(resource: AdminResourceMeta): SchemaFilterField[] {
  const fields: SchemaFilterField[] = [];

  if (resource.search_fields.length > 0) {
    fields.push({
      key: "q",
      label: "关键词",
      placeholder: "输入关键词搜索",
    });
  }

  for (const fieldName of resource.filter_fields) {
    const field = resolveFieldByName(resource, fieldName);
    if (!field) {
      continue;
    }

    fields.push({
      key: field.name,
      label: field.label,
      type: resolveFilterFieldType(field),
      placeholder: field.placeholder ?? undefined,
      options: resolveFilterOptions(field),
    });
  }

  return fields;
}

export function buildResourceSummaryItems(
  rows: Record<string, unknown>[],
  total: number,
  metrics: ResourceSummaryMetricConfig[],
): ResourceSummaryItem[] {
  return metrics.map((metric) => {
    if (metric.kind === "total") {
      return {
        key: metric.key ?? "total",
        label: metric.label,
        value: total,
        note: metric.note,
        tone: metric.tone,
      };
    }

    if (metric.kind === "truthy-count") {
      return {
        key: metric.key ?? metric.field,
        label: metric.label,
        value: rows.filter((item) => item[metric.field] === true).length,
        note: metric.note,
        tone: metric.tone,
      };
    }

    const values = rows
      .map((item) => item[metric.field])
      .filter((value) => !metric.ignoreEmpty || (value !== null && value !== undefined && value !== ""));

    return {
      key: metric.key ?? metric.field,
      label: metric.label,
      value: new Set(values.map((value) => String(value))).size,
      note: metric.note,
      tone: metric.tone,
    };
  });
}

function resolveTableColumnKind(field: AdminResourceFieldMeta): SchemaTableColumn<Record<string, unknown>>["kind"] {
  if (field.kind === "boolean") {
    return "status";
  }
  return "text";
}

export function buildResourceTableColumns(
  resource: AdminResourceMeta,
): SchemaTableColumn<Record<string, unknown>>[] {
  return resource.list_fields
    .map((fieldName) => resolveFieldByName(resource, fieldName))
    .filter((field): field is AdminResourceFieldMeta => Boolean(field))
    .map((field) => ({
      key: field.name,
      label: field.label,
      kind: resolveTableColumnKind(field),
      value: (row) => row[field.name] as string | number | boolean | null | undefined,
      tone:
        field.kind === "boolean"
          ? (row) => ((row[field.name] as boolean | undefined) ? "online" : "offline")
          : undefined,
    }));
}

function resolveFormFieldType(field: AdminResourceFieldMeta): SchemaFormField["type"] {
  if (field.kind === "boolean") {
    return "checkbox";
  }
  if (field.kind === "number") {
    return "number";
  }
  if (field.kind === "text" || field.kind === "json") {
    return "textarea";
  }
  if (field.kind === "enum" || field.kind === "fk" || field.relation) {
    return "select";
  }
  if (field.kind === "date") {
    return "date";
  }
  if (field.kind === "datetime") {
    return "datetime-local";
  }
  return "text";
}

export function buildResourceFormSections(resource: AdminResourceMeta): SchemaFormSection[] {
  const visibleFields: AdminResourceFieldMeta[] = [];
  for (const fieldName of resource.form_fields) {
    const field = resolveFieldByName(resource, fieldName);
    if (!field || field.read_only) {
      continue;
    }
    visibleFields.push(field);
  }

  const fields = visibleFields.map<SchemaFormField>((field) => ({
    key: field.name,
    label: field.label,
    type: resolveFormFieldType(field),
    required: field.required,
    placeholder: field.placeholder ?? undefined,
    hint: field.help_text ?? undefined,
    options: field.choices?.map((choice) => ({
      label: String(choice.label),
      value: String(choice.value),
    })),
    fullWidth: field.kind === "text" || field.kind === "json",
    rows: field.kind === "json" ? 8 : field.kind === "text" ? 4 : undefined,
    variant: field.kind === "json" ? "code" : "default",
    disabled: field.read_only,
  }));

  return [
    {
      key: "default",
      title: "资源信息",
      description: resource.description ?? "维护当前资源的基础字段。",
      fields,
    },
  ];
}

export function buildEmptyFormModel(resource: AdminResourceMeta): Record<string, unknown> {
  const model: Record<string, unknown> = {};
  for (const fieldName of resource.form_fields) {
    const field = resolveFieldByName(resource, fieldName);
    if (!field || field.read_only) {
      continue;
    }

    if (field.kind === "boolean") {
      model[field.name] = false;
      continue;
    }

    if (field.kind === "json") {
      model[field.name] = "{}";
      continue;
    }

    model[field.name] = "";
  }
  return model;
}

export function buildFormModelFromRow(
  resource: AdminResourceMeta,
  row: Record<string, unknown>,
): Record<string, unknown> {
  const model = buildEmptyFormModel(resource);
  for (const fieldName of resource.form_fields) {
    const field = resolveFieldByName(resource, fieldName);
    if (!field || field.read_only) {
      continue;
    }

    const value = row[field.name];
    if (field.kind === "json") {
      model[field.name] =
        value && typeof value === "object" ? JSON.stringify(value, null, 2) : "{}";
      continue;
    }

    model[field.name] = value ?? model[field.name];
  }
  return model;
}
