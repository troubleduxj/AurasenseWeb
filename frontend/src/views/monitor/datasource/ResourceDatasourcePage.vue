<template>
  <ResourcePage
    v-if="resource"
    :resource="resource"
    title="数据源管理"
    description="统一维护监测平台的数据接入节点，包括协议类型、连接参数和轮询策略。"
    list-title="数据源目录"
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
    <div class="state-banner state-banner-error">{{ errorMessage || "资源注册表中未找到数据源定义。" }}</div>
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
  createDictionaryLabelMap,
  loadDictionaryOptions,
  type DictionaryOption,
} from "@/features/system/dictionaries";
import type { DatasourceType } from "@/types/monitor";
import { parseJsonObjectInput, toOptionalString } from "@/utils/monitorForms";

const fallbackDatasourceTypeOptions: Array<DictionaryOption<DatasourceType>> = [
  { label: "TDengine", value: "tdengine" },
  { label: "MQTT", value: "mqtt" },
  { label: "OPC UA", value: "opc_ua" },
  { label: "Modbus TCP", value: "modbus_tcp" },
  { label: "HTTP Pull", value: "http_pull" },
];

const resource = ref<AdminResourceMeta | null>(null);
const errorMessage = ref("");
const datasourceTypeOptions = ref<Array<DictionaryOption<DatasourceType>>>(fallbackDatasourceTypeOptions);
const registry = useAdminResourceRegistry();

const datasourceTypeLabelMap = computed(() => createDictionaryLabelMap(datasourceTypeOptions.value));
const filterFields = computed(() =>
  resource.value ? buildResourceFilterFields(resource.value) : [],
);
const tableColumns = computed(() => {
  if (!resource.value) {
    return [];
  }

  return buildResourceTableColumns(resource.value).map((column) =>
    column.key === "type"
      ? {
          ...column,
          value: (row) => datasourceTypeLabelMap.value[String(row.type)] ?? String(row.type ?? "-"),
        }
      : column,
  );
});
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
      title: "基础信息",
      description: "定义数据源编码、名称和协议类型。",
      fields: defaultSection.fields.map((field) => {
        if (field.key === "type") {
          return {
            ...field,
            type: "select" as const,
            options: datasourceTypeOptions.value,
          };
        }

        if (field.key === "connection_config" || field.key === "polling_config") {
          return {
            ...field,
            variant: "code" as const,
            rows: 8,
          };
        }

        return field;
      }),
    },
  ];
});

function buildCreatePayload(model: Record<string, unknown>) {
  return {
    code: String(model.code ?? "").trim(),
    name: String(model.name ?? "").trim(),
    type: String(model.type ?? "tdengine"),
    description: toOptionalString(model.description),
    enabled: Boolean(model.enabled),
    connection_config: parseJsonObjectInput("连接配置", String(model.connection_config ?? "{}")),
    polling_config: parseJsonObjectInput("轮询配置", String(model.polling_config ?? "{}")),
  };
}

function buildUpdatePayload(model: Record<string, unknown>) {
  return {
    name: String(model.name ?? "").trim(),
    description: toOptionalString(model.description),
    enabled: Boolean(model.enabled),
    connection_config: parseJsonObjectInput("连接配置", String(model.connection_config ?? "{}")),
    polling_config: parseJsonObjectInput("轮询配置", String(model.polling_config ?? "{}")),
  };
}

function buildSummaryItems(rows: Record<string, unknown>[], total: number) {
  return buildResourceSummaryItems(rows, total, [
    {
      kind: "total",
      label: "数据源总数",
      note: "当前已登记的采集连接节点数量。",
      tone: "accent" as const,
    },
    {
      kind: "truthy-count",
      field: "enabled",
      label: "启用节点",
      note: "当前页可参与实际采集轮询的数据源数量。",
    },
    {
      key: "types",
      kind: "distinct-count",
      field: "type",
      label: "协议类型",
      note: "当前页覆盖的数据源协议家族数量。",
      tone: "warning" as const,
      ignoreEmpty: true,
    },
  ]);
}

function resolveDetailTitle(row: Record<string, unknown>): string {
  return String(row.name ?? "数据源详情");
}

function resolveDetailDescription(row: Record<string, unknown>): string {
  const type = datasourceTypeLabelMap.value[String(row.type)] ?? String(row.type ?? "-");
  return `${String(row.code ?? "-")} / ${type}`;
}

function buildDetailSummaryItems(row: Record<string, unknown>): SchemaDetailSummaryItem[] {
  return [
    {
      key: "status",
      label: "状态",
      value: row.enabled ? "启用" : "停用",
    },
    {
      key: "type",
      label: "协议类型",
      value: datasourceTypeLabelMap.value[String(row.type)] ?? String(row.type ?? "-"),
    },
    {
      key: "host",
      label: "连接主机",
      value: connectionHostLabel(row.connection_config),
    },
  ];
}

function buildDetailSections(row: Record<string, unknown>): SchemaDetailSection[] {
  const connectionConfig = formatJsonObject(row.connection_config);
  const pollingConfig = formatJsonObject(row.polling_config);
  return [
    {
      key: "basic",
      title: "基础信息",
      fields: [
        { key: "code", label: "编码", value: String(row.code ?? "-") },
        { key: "name", label: "名称", value: String(row.name ?? "-") },
        {
          key: "type",
          label: "协议类型",
          value: datasourceTypeLabelMap.value[String(row.type)] ?? String(row.type ?? "-"),
        },
        { key: "description", label: "说明", value: String(row.description ?? "-") },
      ],
    },
    {
      key: "config",
      title: "连接与轮询配置",
      fields: [
        {
          key: "connection_config",
          label: "连接配置",
          value: connectionConfig,
          preformatted: true,
        },
        {
          key: "polling_config",
          label: "轮询配置",
          value: pollingConfig,
          preformatted: true,
        },
      ],
    },
  ];
}

function formatJsonObject(value: unknown): string {
  return value && typeof value === "object" ? JSON.stringify(value, null, 2) : "{}";
}

function connectionHostLabel(value: unknown): string {
  if (!value || typeof value !== "object") {
    return "-";
  }

  const config = value as Record<string, unknown>;
  const host = config.host ?? config.url ?? config.server;
  return host ? String(host) : "-";
}

onMounted(async () => {
  try {
    const [resources, options] = await Promise.all([
      registry.ensureLoaded(),
      loadDictionaryOptions<DatasourceType>("datasource_protocol", fallbackDatasourceTypeOptions),
    ]);
    datasourceTypeOptions.value = options;
    resource.value = resources.find((item) => item.model === "Datasource") ?? null;
    if (!resource.value) {
      errorMessage.value = "资源注册表中未找到 Datasource。";
    }
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "加载资源注册表失败。";
  }
});
</script>
