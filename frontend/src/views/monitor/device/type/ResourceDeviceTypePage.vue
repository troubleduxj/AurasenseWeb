<template>
  <ResourcePage
    v-if="resource"
    :resource="resource"
    title="设备类型"
    description="设备类型用于定义可复用的建模边界，统一支撑设备台账、监测字段和后续治理配置。"
    list-title="类型模板目录"
    :filter-fields="filterFields"
    :table-columns="tableColumns"
    :form-sections="formSections"
    :build-create-payload="buildCreatePayload"
    :build-update-payload="buildUpdatePayload"
    :build-summary-items="buildSummaryItems"
    :build-detail-sections="buildDetailSections"
    :build-detail-summary-items="buildDetailSummaryItems"
    :detail-title="resolveDetailTitle"
    :detail-description="resolveDetailDescription"
  />
  <section v-else class="page-container page-stack">
    <div class="state-banner state-banner-error">{{ errorMessage || "资源注册表中未找到设备类型定义。" }}</div>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import ResourcePage from "@/features/admin/ResourcePage.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import {
  buildResourceFilterFields,
  buildResourceFormSections,
  buildResourceSummaryItems,
  buildResourceTableColumns,
} from "@/features/admin/resourceAdapters";
import type { AdminResourceMeta } from "@/features/admin/resourceTypes";
import { useAdminResourceRegistry } from "@/features/admin/useAdminResourceRegistry";
import {
  parseJsonObjectInput,
  toNumberInput,
  toOptionalString,
} from "@/utils/monitorForms";

const resource = ref<AdminResourceMeta | null>(null);
const errorMessage = ref("");
const registry = useAdminResourceRegistry();

const filterFields = computed(() =>
  resource.value ? buildResourceFilterFields(resource.value) : [],
);
const tableColumns = computed(() =>
  resource.value ? buildResourceTableColumns(resource.value) : [],
);
const formSections = computed(() => {
  if (!resource.value) {
    return [];
  }

  const sections = buildResourceFormSections(resource.value);
  const defaultSection = sections[0];
  if (!defaultSection) {
    return sections;
  }

  return [
    {
      ...defaultSection,
      fields: defaultSection.fields.map((field) =>
        field.key === "metadata_config"
          ? {
              ...field,
              label: "元数据配置",
              hint: "使用 JSON 维护类型级扩展配置。",
              variant: "code" as const,
              rows: 8,
            }
          : field.key === "sort"
            ? {
                ...field,
                min: 0,
                step: 1,
              }
            : field,
      ),
    },
  ];
});

function buildCreatePayload(model: Record<string, unknown>) {
  return {
    code: String(model.code ?? "").trim(),
    name: String(model.name ?? "").trim(),
    category: String(model.category ?? "").trim(),
    description: toOptionalString(model.description),
    enabled: Boolean(model.enabled),
    sort: toNumberInput(model.sort),
    metadata_config: parseJsonObjectInput("元数据配置", String(model.metadata_config ?? "{}")),
  };
}

function buildUpdatePayload(model: Record<string, unknown>) {
  return {
    name: String(model.name ?? "").trim(),
    category: String(model.category ?? "").trim(),
    description: toOptionalString(model.description),
    enabled: Boolean(model.enabled),
    sort: toNumberInput(model.sort),
    metadata_config: parseJsonObjectInput("元数据配置", String(model.metadata_config ?? "{}")),
  };
}

function buildSummaryItems(rows: Record<string, unknown>[], total: number) {
  return buildResourceSummaryItems(rows, total, [
    {
      kind: "total",
      label: "类型模板",
      note: "当前可用于设备建模的模板数量。",
      tone: "accent" as const,
    },
    {
      kind: "truthy-count",
      field: "enabled",
      label: "启用类型",
      note: "当前页中可直接用于新增设备接入的类型数量。",
    },
    {
      kind: "distinct-count",
      field: "category",
      label: "业务分类",
      note: "当前页设备类型覆盖的业务分类数量。",
      tone: "warning" as const,
      ignoreEmpty: true,
    },
  ]);
}

function resolveDetailTitle(row: Record<string, unknown>): string {
  return String(row.name ?? "设备类型详情");
}

function resolveDetailDescription(row: Record<string, unknown>): string {
  return String(row.description ?? "查看设备类型的建模属性和扩展配置。");
}

function buildDetailSummaryItems(row: Record<string, unknown>): SchemaDetailSummaryItem[] {
  return [
    {
      key: "status",
      label: "状态",
      value: row.enabled ? "启用" : "停用",
    },
    {
      key: "category",
      label: "业务分类",
      value: String(row.category ?? "-"),
    },
    {
      key: "sort",
      label: "排序",
      value: Number(row.sort ?? 0),
    },
  ];
}

function buildDetailSections(row: Record<string, unknown>): SchemaDetailSection[] {
  const metadata = row.metadata_config && typeof row.metadata_config === "object"
    ? JSON.stringify(row.metadata_config, null, 2)
    : "{}";
  return [
    {
      key: "basic",
      title: "基础信息",
      fields: [
        { key: "code", label: "类型编码", value: String(row.code ?? "-") },
        { key: "name", label: "类型名称", value: String(row.name ?? "-") },
        { key: "category", label: "业务分类", value: String(row.category ?? "-") },
        { key: "description", label: "类型说明", value: String(row.description ?? "-") },
      ],
    },
    {
      key: "metadata",
      title: "元数据配置",
      fields: [
        {
          key: "metadata_config",
          label: "JSON",
          value: metadata,
          preformatted: true,
        },
      ],
    },
  ];
}

onMounted(async () => {
  try {
    await registry.ensureLoaded();
    resource.value = registry.findByModel("DeviceType") ?? null;
    if (!resource.value) {
      errorMessage.value = "资源注册表中未找到 DeviceType。";
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载资源注册表失败。";
  }
});
</script>
