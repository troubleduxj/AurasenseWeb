import { promises as fs } from "node:fs";
import path from "node:path";

/**
 * Generate a business module skeleton aligned with the current framework
 * contract:
 * - backend plugin metadata drives route/menu/permission discovery
 * - frontend feature provides local componentMap + i18n resources
 * - project .env PLUGINS is auto-updated so the plugin can be loaded
 */
export async function generatePlugin({ pluginName, cwd }) {
  const naming = createNaming(pluginName);
  const targets = createTargets(cwd, naming);

  await ensureProjectShape(targets);
  await ensurePluginNotExists(targets);

  await fs.mkdir(targets.backendDir, { recursive: true });
  await fs.mkdir(targets.frontendFeatureDir, { recursive: true });
  await fs.mkdir(targets.frontendLocalesDir, { recursive: true });
  await fs.mkdir(targets.frontendApiDir, { recursive: true });
  await fs.mkdir(targets.frontendViewDir, { recursive: true });
  await fs.mkdir(targets.backendTestDir, { recursive: true });
  await fs.mkdir(targets.backendIntegrationTestDir, { recursive: true });
  await fs.mkdir(targets.frontendTestDir, { recursive: true });

  await writeFile(targets.backendInitFile, buildBackendPluginSource(naming));
  await writeFile(targets.backendRouterFile, buildBackendRouterSource(naming));
  await writeFile(targets.frontendNavigationFile, buildFrontendNavigationSource(naming));
  await writeFile(targets.frontendApiFile, buildFrontendApiSource(naming));
  await writeFile(targets.frontendWorkflowExampleFile, buildFrontendWorkflowExampleSource(naming));
  await writeFile(targets.frontendViewFile, buildFrontendViewSource(naming));
  await writeFile(targets.frontendLocaleZhFile, buildLocaleSource(naming, "zh-CN"));
  await writeFile(targets.frontendLocaleEnFile, buildLocaleSource(naming, "en-US"));
  await writeFile(targets.frontendFeatureReadmeFile, buildFeatureReadmeSource(naming));
  await writeFile(targets.backendTestFile, buildBackendTestSource(naming));
  await writeFile(targets.backendApiSmokeTestFile, buildBackendApiSmokeTestSource(naming));
  await writeFile(
    targets.backendWorkflowTestFile,
    buildBackendWorkflowTestSource(naming),
  );
  await writeFile(targets.frontendTestFile, buildFrontendTestSource(naming));
  await writeFile(
    targets.frontendWorkflowTestFile,
    buildFrontendWorkflowTestSource(naming),
  );

  await ensureEnvPluginEnabled(targets.backendEnvFile, naming.snakeName);
  await ensureEnvPluginEnabled(targets.backendEnvExampleFile, naming.snakeName);

  return {
    ...naming,
    files: [
      targets.backendInitFile,
      targets.backendRouterFile,
      targets.frontendNavigationFile,
      targets.frontendApiFile,
      targets.frontendWorkflowExampleFile,
      targets.frontendViewFile,
      targets.frontendLocaleZhFile,
      targets.frontendLocaleEnFile,
      targets.frontendFeatureReadmeFile,
      targets.backendTestFile,
      targets.backendApiSmokeTestFile,
      targets.backendWorkflowTestFile,
      targets.frontendTestFile,
      targets.frontendWorkflowTestFile,
    ],
  };
}

function createTargets(cwd, naming) {
  const backendPluginDir = path.join(cwd, "backend", "app", "plugins", naming.snakeName);
  const frontendFeatureDir = path.join(cwd, "frontend", "src", "features", naming.kebabName);
  const frontendViewDir = path.join(cwd, "frontend", "src", "views", naming.kebabName);

  return {
    backendDir: backendPluginDir,
    backendInitFile: path.join(backendPluginDir, "__init__.py"),
    backendRouterFile: path.join(backendPluginDir, "router.py"),
    backendTestDir: path.join(cwd, "backend", "tests", "unit"),
    backendIntegrationTestDir: path.join(cwd, "backend", "tests", "integration"),
    backendTestFile: path.join(
      cwd,
      "backend",
      "tests",
      "unit",
      `test_${naming.snakeName}_plugin.py`,
    ),
    backendApiSmokeTestFile: path.join(
      cwd,
      "backend",
      "tests",
      "integration",
      `test_${naming.snakeName}_api_smoke.py`,
    ),
    backendWorkflowTestFile: path.join(
      cwd,
      "backend",
      "tests",
      "integration",
      `test_${naming.snakeName}_workflow_example.py`,
    ),
    backendEnvFile: path.join(cwd, "backend", ".env"),
    backendEnvExampleFile: path.join(cwd, "backend", ".env.example"),
    frontendFeatureDir,
    frontendNavigationFile: path.join(frontendFeatureDir, "navigation.ts"),
    frontendApiDir: path.join(cwd, "frontend", "src", "api", naming.kebabName),
    frontendApiFile: path.join(cwd, "frontend", "src", "api", naming.kebabName, "index.ts"),
    frontendWorkflowExampleFile: path.join(frontendFeatureDir, "workflow-example.ts"),
    frontendLocalesDir: path.join(frontendFeatureDir, "locales"),
    frontendLocaleZhFile: path.join(frontendFeatureDir, "locales", "zh-CN.ts"),
    frontendLocaleEnFile: path.join(frontendFeatureDir, "locales", "en-US.ts"),
    frontendFeatureReadmeFile: path.join(frontendFeatureDir, "README.md"),
    frontendTestDir: path.join(frontendFeatureDir, "__tests__"),
    frontendTestFile: path.join(frontendFeatureDir, "__tests__", "navigation.spec.ts"),
    frontendWorkflowTestFile: path.join(
      frontendFeatureDir,
      "__tests__",
      "workflow-example.spec.ts",
    ),
    frontendViewDir,
    frontendViewFile: path.join(frontendViewDir, "index.vue"),
  };
}

function createNaming(pluginName) {
  const normalized = String(pluginName || "").trim();
  if (!normalized) {
    throw new Error("Plugin name is required");
  }

  const kebabName = toKebabCase(normalized);
  const snakeName = kebabName.replace(/-/g, "_");
  const camelName = toCamelCase(kebabName);
  const pascalName = camelName.charAt(0).toUpperCase() + camelName.slice(1);
  const title = pascalName
    .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
    .trim();

  return {
    rawName: normalized,
    kebabName,
    snakeName,
    camelName,
    pascalName,
    pluginClassName: `${pascalName}Plugin`,
    pageName: `${pascalName}List`,
    title,
    titleSuffixList: `${title} List`,
    rootPath: `/${kebabName}`,
    listPath: `/${kebabName}/list`,
    sectionKey: camelName,
    permissionView: `${snakeName}:list:view`,
    permissionCreate: `${snakeName}:list:create`,
    permissionUpdate: `${snakeName}:list:update`,
    featureI18nNamespace: camelName,
  };
}

async function ensureProjectShape(targets) {
  const requiredPaths = [
    path.dirname(targets.backendDir),
    path.dirname(targets.frontendFeatureDir),
    path.dirname(targets.frontendViewDir),
  ];

  for (const requiredPath of requiredPaths) {
    try {
      const stat = await fs.stat(requiredPath);
      if (!stat.isDirectory()) {
        throw new Error();
      }
    } catch {
      throw new Error(
        `Target project structure is incomplete. Expected directory not found: ${requiredPath}`,
      );
    }
  }
}

async function ensurePluginNotExists(targets) {
  const conflictPaths = [
    targets.backendDir,
    targets.frontendFeatureDir,
    targets.frontendViewDir,
  ];

  for (const conflictPath of conflictPaths) {
    try {
      await fs.access(conflictPath);
      throw new Error(`Plugin skeleton already exists: ${conflictPath}`);
    } catch (error) {
      if (error?.code === "ENOENT") {
        continue;
      }
      throw error;
    }
  }
}

function buildBackendPluginSource(naming) {
  return `"""${naming.title} plugin.

Generated by create-monitor-platform plugin:create.
"""

from __future__ import annotations

from typing import Any

from app.platform.plugin import Plugin
from fastapi import APIRouter


class ${naming.pluginClassName}(Plugin):
    name = "${naming.snakeName}"
    version = "0.1.0"
    description = "${naming.title} business module"
    dependencies: list[str] = []
    migration_branch = "${naming.snakeName}"

    def register_routes(self, router: APIRouter) -> None:
        from .router import router as plugin_router

        router.include_router(plugin_router)

    def register_permissions(self) -> list[str]:
        return [
            "${naming.permissionView}",
            "${naming.permissionCreate}",
            "${naming.permissionUpdate}",
        ]

    def register_menus(self) -> list[dict[str, Any]]:
        return [
            {
                "code": "${naming.snakeName}:root",
                "title": "${naming.title}",
                "path": "${naming.rootPath}",
                "route_name": "${naming.pascalName}Root",
                "component": "layout/${naming.kebabName}",
                "icon": "plugin",
                "permission_code": "${naming.permissionView}",
                "menu_type": "directory",
                "sort": 500,
                "children": [
                    {
                        "code": "${naming.snakeName}:list",
                        "title": "${naming.titleSuffixList}",
                        "path": "${naming.listPath}",
                        "route_name": "${naming.pageName}",
                        "component": "${naming.kebabName}/index",
                        "icon": "plugin",
                        "permission_code": "${naming.permissionView}",
                        "menu_type": "page",
                        "sort": 1,
                    },
                ],
            },
        ]

    def register_pages(self) -> list[dict[str, object]]:
        return [
            {
                "path": "list",
                "name": "${naming.pageName}",
                "title_key": "${naming.featureI18nNamespace}.pages.list.title",
                "nav_title_key": "${naming.featureI18nNamespace}.pages.list.title",
                "nav_description_key": "${naming.featureI18nNamespace}.pages.list.description",
                "page_code": "${buildPageCode(naming.pascalName)}",
                "permission_code": "${naming.permissionView}",
                "section_title_key": "${naming.featureI18nNamespace}.section.title",
                "section_description_key": "${naming.featureI18nNamespace}.section.description",
                "section_path": "${naming.listPath}",
                "nav_icon": "plugin",
            },
        ]

    async def seed_data(self, session: Any) -> None:
        # Add baseline rows for this module here when needed.
        return None


plugin = ${naming.pluginClassName}()
`;
}

function buildBackendRouterSource(naming) {
  return `"""API routes for ${naming.title} plugin."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.core.security import require_permission

router = APIRouter(prefix="${naming.rootPath}", tags=["${naming.title}"])

_SAMPLE_ITEMS = [
    {
        "id": "sample-${naming.kebabName}-001",
        "name": "${naming.title} Sample Item",
        "status": "enabled",
    }
]


class ${naming.pascalName}Payload(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    status: str = Field(default="enabled")


def _find_${naming.camelName}_item(item_id: str) -> dict[str, str] | None:
    return next((item for item in _SAMPLE_ITEMS if item["id"] == item_id), None)


@router.get("/list")
async def list_${naming.camelName}_items(
    current_user=Depends(require_permission("${naming.permissionView}")),
):
    return _SAMPLE_ITEMS


@router.post("/list", status_code=201)
async def create_${naming.camelName}_item(
    payload: ${naming.pascalName}Payload,
    current_user=Depends(require_permission("${naming.permissionCreate}")),
):
    next_item = {
        "id": f"${naming.snakeName}-{len(_SAMPLE_ITEMS) + 1:03d}",
        "name": payload.name.strip(),
        "status": "disabled" if payload.status == "disabled" else "enabled",
    }
    _SAMPLE_ITEMS.insert(0, next_item)
    return next_item


@router.put("/list/{item_id}")
async def update_${naming.camelName}_item(
    item_id: str,
    payload: ${naming.pascalName}Payload,
    current_user=Depends(require_permission("${naming.permissionUpdate}")),
):
    current = _find_${naming.camelName}_item(item_id)
    if current is None:
        raise HTTPException(status_code=404, detail="${naming.title} item not found")

    current["name"] = payload.name.strip()
    current["status"] = "disabled" if payload.status == "disabled" else "enabled"
    return current
`;
}

function buildFrontendNavigationSource(naming) {
  return `import type { RouteRecordRaw } from "vue-router";
import type { PluginRouteConfig } from "@/router/dynamic";

export interface ${naming.pascalName}PageDefinition {
  path: string;
  name: string;
  titleKey: string;
  navTitleKey: string;
  navDescriptionKey: string;
  pageCode: string;
  permissionCode: string;
  sectionTitleKey: string;
  sectionDescriptionKey: string;
  navIcon: string;
  component: NonNullable<RouteRecordRaw["component"]>;
}

export const ${naming.camelName}PageDefinitions: ${naming.pascalName}PageDefinition[] = [
  {
    path: "list",
    name: "${naming.pageName}",
    titleKey: "${naming.featureI18nNamespace}.pages.list.title",
    navTitleKey: "${naming.featureI18nNamespace}.pages.list.title",
    navDescriptionKey: "${naming.featureI18nNamespace}.pages.list.description",
    pageCode: "${buildPageCode(naming.pascalName)}",
    permissionCode: "${naming.permissionView}",
    sectionTitleKey: "${naming.featureI18nNamespace}.section.title",
    sectionDescriptionKey: "${naming.featureI18nNamespace}.section.description",
    navIcon: "plugin",
    component: () => import("@/views/${naming.kebabName}/index.vue"),
  },
];

export const pluginRouteConfig: PluginRouteConfig = {
  plugin: "${naming.snakeName}",
  rootPath: "${naming.rootPath}",
  pages: ${naming.camelName}PageDefinitions.map((item) => ({
    path: item.path,
    name: item.name,
    titleKey: item.titleKey,
    navTitleKey: item.navTitleKey,
    navDescriptionKey: item.navDescriptionKey,
    pageCode: item.pageCode,
    permissionCode: item.permissionCode,
    component: item.component as () => Promise<unknown>,
    sectionTitleKey: item.sectionTitleKey,
    sectionDescriptionKey: item.sectionDescriptionKey,
    sectionPath: "${naming.listPath}",
    navIcon: item.navIcon,
  })),
};

export const componentMap: Record<string, unknown> = Object.fromEntries(
  ${naming.camelName}PageDefinitions.map((item) => [item.name, item.component]),
);
`;
}

function buildFrontendApiSource(naming) {
  return `import { getJson, postJson, putJson } from "@/api/http";

export interface ${naming.pascalName}ListItem {
  id: string;
  name: string;
  status: string;
}

export interface ${naming.pascalName}MutationPayload {
  name: string;
  status: string;
}

export function fetch${naming.pascalName}List(): Promise<${naming.pascalName}ListItem[]> {
  return getJson<${naming.pascalName}ListItem[]>("/api/v1${naming.rootPath}/list");
}

export function create${naming.pascalName}Item(
  payload: ${naming.pascalName}MutationPayload,
): Promise<${naming.pascalName}ListItem> {
  return postJson<${naming.pascalName}ListItem, ${naming.pascalName}MutationPayload>(
    "/api/v1${naming.rootPath}/list",
    payload,
  );
}

export function update${naming.pascalName}Item(
  itemId: string,
  payload: ${naming.pascalName}MutationPayload,
): Promise<${naming.pascalName}ListItem> {
  return putJson<${naming.pascalName}ListItem, ${naming.pascalName}MutationPayload>(
    \`/api/v1${naming.rootPath}/list/\${itemId}\`,
    payload,
  );
}
`;
}

function buildFrontendWorkflowExampleSource(naming) {
  return `import {
  createWorkflowDefinition,
  createWorkflowInstance,
  transitionWorkflowInstance,
  type WorkflowDefinitionPayload,
  type WorkflowInstancePayload,
  type WorkflowTransitionResult,
} from "@/api/system/workflows";

export const ${naming.camelName}WorkflowEntityType = "${naming.snakeName}_item";

export function build${naming.pascalName}WorkflowDefinition(): WorkflowDefinitionPayload {
  return {
    name: "${naming.title} Approval Workflow",
    description: "Sample workflow definition generated for the ${naming.title} module.",
    entity_type: ${naming.camelName}WorkflowEntityType,
    default_state: "draft",
    states: ["draft", "pending", "approved"],
    transitions: [
      {
        from_state: "draft",
        to_state: "pending",
        trigger: "submit",
        permissions: ["${naming.permissionUpdate}"],
        guard_expression: null,
      },
      {
        from_state: "pending",
        to_state: "approved",
        trigger: "approve",
        permissions: ["${naming.permissionUpdate}"],
        guard_expression: null,
      },
    ],
    enabled: true,
  };
}

export function build${naming.pascalName}WorkflowInstance(
  entityId: string,
  context: Record<string, unknown> = {},
): WorkflowInstancePayload {
  return {
    entity_type: ${naming.camelName}WorkflowEntityType,
    entity_id: entityId,
    initial_state: "draft",
    context: {
      source: "${naming.snakeName}",
      ...context,
    },
  };
}

export function create${naming.pascalName}WorkflowDefinition() {
  return createWorkflowDefinition(build${naming.pascalName}WorkflowDefinition());
}

export function create${naming.pascalName}WorkflowInstance(
  entityId: string,
  context: Record<string, unknown> = {},
) {
  return createWorkflowInstance(build${naming.pascalName}WorkflowInstance(entityId, context));
}

export function submit${naming.pascalName}WorkflowInstance(
  instanceId: string,
): Promise<WorkflowTransitionResult> {
  return transitionWorkflowInstance(instanceId, {
    trigger: "submit",
    reason: "submit from generated ${naming.title} workflow helper",
  });
}
`;
}

function buildFrontendViewSource(naming) {
  return `<template>
  <div class="page-container page-stack ${naming.kebabName}-page">
    <section class="page-card">
      <BaseSectionHeader
        :title="t("${naming.featureI18nNamespace}.pages.list.title")"
        :description="t("${naming.featureI18nNamespace}.pages.list.description")"
        :meta="filteredItems.length"
      />
    </section>

    <SchemaFilterBar
      :fields="filterFields"
      :model-value="filters"
      @update:model-value="updateFilters"
      @submit="applyFilters"
      @reset="resetFilters"
    />

    <SchemaListSection
      :rows="filteredItems"
      :columns="columns"
      row-key="id"
      :loading="loading"
      :toolbar-title="t("${naming.featureI18nNamespace}.widgets.overviewTitle")"
      :toolbar-description="t("${naming.featureI18nNamespace}.widgets.overviewDescription")"
      :on-row-click="openDetail"
    >
      <template #toolbarActions>
        <BaseButton variant="secondary" size="sm" @click="loadItems">
          {{ t("${naming.featureI18nNamespace}.actions.refresh") }}
        </BaseButton>
        <BaseButton variant="primary" size="sm" @click="openCreate">
          {{ t("${naming.featureI18nNamespace}.actions.create") }}
        </BaseButton>
      </template>
    </SchemaListSection>

    <section class="page-card">
      <BaseSectionHeader
        :title="t("${naming.featureI18nNamespace}.widgets.workflowTitle")"
        :description="t("${naming.featureI18nNamespace}.widgets.workflowDescription")"
        level="3"
      />

      <div class="${naming.kebabName}-workflow-grid">
        <article class="${naming.kebabName}-workflow-card">
          <span class="${naming.kebabName}-workflow-label">
            {{ t("${naming.featureI18nNamespace}.workflow.definitionName") }}
          </span>
          <strong>{{ workflowDefinition.name }}</strong>
        </article>
        <article class="${naming.kebabName}-workflow-card">
          <span class="${naming.kebabName}-workflow-label">
            {{ t("${naming.featureI18nNamespace}.workflow.entityType") }}
          </span>
          <strong>{{ workflowEntityType }}</strong>
        </article>
        <article class="${naming.kebabName}-workflow-card">
          <span class="${naming.kebabName}-workflow-label">
            {{ t("${naming.featureI18nNamespace}.workflow.transitionPath") }}
          </span>
          <BaseStatusPill kind="tag" tone="info" :show-dot="false" label="draft -> pending -> approved" />
        </article>
      </div>
    </section>

    <SchemaCrudModal
      :open="modalOpen"
      :loading="submitting"
      :is-editing="isEditing"
      :model-value="formModel"
      :fields="formFields"
      :error-message="submitError"
      :create-title="t("${naming.featureI18nNamespace}.dialogs.createTitle")"
      :edit-title="t("${naming.featureI18nNamespace}.dialogs.editTitle")"
      :create-description="t("${naming.featureI18nNamespace}.dialogs.createDescription")"
      :edit-description="t("${naming.featureI18nNamespace}.dialogs.editDescription")"
      @update:model-value="updateFormModel"
      @submit="submitForm"
      @reset="resetForm"
      @close="closeModal"
    />

    <SchemaDetailModal
      :open="Boolean(detailItem)"
      :title="t("${naming.featureI18nNamespace}.dialogs.detailTitle")"
      :description="t("${naming.featureI18nNamespace}.dialogs.detailDescription")"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useI18n } from "vue-i18n";

import {
  create${naming.pascalName}Item,
  fetch${naming.pascalName}List,
  update${naming.pascalName}Item,
  type ${naming.pascalName}ListItem,
  type ${naming.pascalName}MutationPayload,
} from "@/api/${naming.kebabName}";
import BaseButton from "@/components/common/BaseButton.vue";
import BaseSectionHeader from "@/components/common/BaseSectionHeader.vue";
import BaseStatusPill from "@/components/common/BaseStatusPill.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import type { SchemaFormField } from "@/components/common/formSchema";
import SchemaCrudModal from "@/components/common/SchemaCrudModal.vue";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import {
  build${naming.pascalName}WorkflowDefinition,
  ${naming.camelName}WorkflowEntityType,
} from "@/features/${naming.kebabName}/workflow-example";

type ${naming.pascalName}FormModel = {
  id?: string;
  name: string;
  status: string;
};

const { t } = useI18n();
const items = ref<${naming.pascalName}ListItem[]>([]);
const loading = ref(false);
const submitting = ref(false);
const submitError = ref("");
const filters = ref<Record<string, string>>({
  keyword: "",
  status: "",
});
const modalOpen = ref(false);
const isEditing = ref(false);
const editingItemId = ref<string | null>(null);
const detailItem = ref<${naming.pascalName}ListItem | null>(null);
const formModel = ref<Record<string, unknown>>(createEmptyFormModel());
const workflowDefinition = build${naming.pascalName}WorkflowDefinition();
const workflowEntityType = ${naming.camelName}WorkflowEntityType;

const filterFields: SchemaFilterField[] = [
  {
    key: "keyword",
    label: t("${naming.featureI18nNamespace}.filters.keyword"),
    placeholder: t("${naming.featureI18nNamespace}.filters.keywordPlaceholder"),
  },
  {
    key: "status",
    label: t("${naming.featureI18nNamespace}.filters.status"),
    type: "select",
    options: [
      { label: t("${naming.featureI18nNamespace}.statuses.enabled"), value: "enabled" },
      { label: t("${naming.featureI18nNamespace}.statuses.disabled"), value: "disabled" },
    ],
  },
];

const formFields: SchemaFormField[] = [
  {
    key: "name",
    label: t("${naming.featureI18nNamespace}.fields.name"),
    placeholder: t("${naming.featureI18nNamespace}.fields.namePlaceholder"),
    required: true,
    fullWidth: true,
  },
  {
    key: "status",
    label: t("${naming.featureI18nNamespace}.fields.status"),
    type: "select",
    options: [
      { label: t("${naming.featureI18nNamespace}.statuses.enabled"), value: "enabled" },
      { label: t("${naming.featureI18nNamespace}.statuses.disabled"), value: "disabled" },
    ],
    required: true,
  },
];

const columns = computed<SchemaTableColumn<${naming.pascalName}ListItem>[]>(() => [
  {
    key: "name",
    label: t("${naming.featureI18nNamespace}.columns.name"),
    kind: "meta",
    strong: true,
    meta: (row) => row.id,
  },
  {
    key: "status",
    label: t("${naming.featureI18nNamespace}.columns.status"),
    kind: "status",
    value: (row) => resolveStatusLabel(row.status),
    tone: (row) => (row.status === "enabled" ? "success" : "muted"),
    width: "160px",
  },
  {
    key: "actions",
    label: t("${naming.featureI18nNamespace}.columns.actions"),
    kind: "actions",
    width: "220px",
    actions: [
      {
        key: "view",
        label: t("${naming.featureI18nNamespace}.actions.view"),
        onClick: (row) => openDetail(row),
      },
      {
        key: "edit",
        label: t("${naming.featureI18nNamespace}.actions.edit"),
        buttonType: "primary",
        onClick: (row) => openEdit(row),
      },
    ],
  },
]);

const filteredItems = computed(() => {
  const keyword = filters.value.keyword.trim().toLowerCase();
  const status = filters.value.status;

  return items.value.filter((item) => {
    const matchesKeyword =
      keyword.length === 0 ||
      item.name.toLowerCase().includes(keyword) ||
      item.id.toLowerCase().includes(keyword);
    const matchesStatus = !status || item.status === status;
    return matchesKeyword && matchesStatus;
  });
});

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailItem.value) {
    return [];
  }

  return [
    { key: "name", label: t("${naming.featureI18nNamespace}.fields.name"), value: detailItem.value.name },
    { key: "status", label: t("${naming.featureI18nNamespace}.fields.status"), value: resolveStatusLabel(detailItem.value.status) },
    { key: "id", label: "ID", value: detailItem.value.id },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailItem.value) {
    return [];
  }

  return [
    {
      key: "basic",
      title: t("${naming.featureI18nNamespace}.dialogs.detailSectionTitle"),
      fields: [
        { key: "name", label: t("${naming.featureI18nNamespace}.fields.name"), value: detailItem.value.name },
        { key: "status", label: t("${naming.featureI18nNamespace}.fields.status"), value: resolveStatusLabel(detailItem.value.status) },
        { key: "source", label: t("${naming.featureI18nNamespace}.workflow.entityType"), value: workflowEntityType },
      ],
    },
  ];
});

function createEmptyFormModel(): ${naming.pascalName}FormModel {
  return {
    name: "",
    status: "enabled",
  };
}

function updateFilters(nextValue: Record<string, string>) {
  filters.value = nextValue;
}

function applyFilters() {
  return filteredItems.value;
}

function resetFilters() {
  filters.value = {
    keyword: "",
    status: "",
  };
}

function updateFormModel(nextValue: Record<string, unknown>) {
  formModel.value = nextValue;
}

function openCreate() {
  isEditing.value = false;
  editingItemId.value = null;
  submitError.value = "";
  formModel.value = createEmptyFormModel();
  modalOpen.value = true;
}

function openEdit(item: ${naming.pascalName}ListItem) {
  isEditing.value = true;
  editingItemId.value = item.id;
  submitError.value = "";
  formModel.value = {
    id: item.id,
    name: item.name,
    status: item.status,
  };
  modalOpen.value = true;
}

function openDetail(item: ${naming.pascalName}ListItem) {
  detailItem.value = item;
}

function closeDetail() {
  detailItem.value = null;
}

function closeModal() {
  modalOpen.value = false;
  submitError.value = "";
}

function resetForm() {
  if (isEditing.value) {
    const current = items.value.find((item) => item.id === editingItemId.value);
    formModel.value = current
      ? { id: current.id, name: current.name, status: current.status }
      : createEmptyFormModel();
    return;
  }

  formModel.value = createEmptyFormModel();
}

async function submitForm() {
  const payload = normalizeFormPayload(formModel.value);
  submitError.value = "";

  if (!payload.name) {
    submitError.value = t("${naming.featureI18nNamespace}.messages.nameRequired");
    return;
  }

  submitting.value = true;
  try {
    const savedItem =
      isEditing.value && editingItemId.value
        ? await update${naming.pascalName}Item(editingItemId.value, payload)
        : await create${naming.pascalName}Item(payload);

    await loadItems();
    if (detailItem.value?.id === savedItem.id) {
      detailItem.value = savedItem;
    }
    closeModal();
  } catch (error) {
    submitError.value =
      error instanceof Error
        ? error.message
        : t("${naming.featureI18nNamespace}.messages.saveFailed");
  } finally {
    submitting.value = false;
  }
}

function normalizeFormPayload(model: Record<string, unknown>): ${naming.pascalName}MutationPayload {
  return {
    name: typeof model.name === "string" ? model.name.trim() : "",
    status: model.status === "disabled" ? "disabled" : "enabled",
  };
}

function resolveStatusLabel(status: string) {
  return status === "disabled"
    ? t("${naming.featureI18nNamespace}.statuses.disabled")
    : t("${naming.featureI18nNamespace}.statuses.enabled");
}

async function loadItems() {
  loading.value = true;
  try {
    items.value = await fetch${naming.pascalName}List();
  } catch {
    items.value = [];
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadItems();
});
</script>

<style scoped>
.${naming.kebabName}-page {
  display: grid;
  gap: 20px;
}

.${naming.kebabName}-workflow-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
  margin-top: 16px;
}

.${naming.kebabName}-workflow-card {
  display: grid;
  gap: 10px;
  padding: 18px;
  border-radius: var(--card-radius, 16px);
  border: 1px dashed var(--card-border, var(--color-border-default));
  background: color-mix(in srgb, var(--color-bg-surface) 94%, var(--color-primary-100) 6%);
}

.${naming.kebabName}-workflow-card strong {
  color: var(--color-text-primary);
  font-size: 15px;
}

.${naming.kebabName}-workflow-label {
  color: var(--color-text-secondary);
  font-size: 12px;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}
</style>
`;
}

function buildLocaleSource(naming, locale) {
  if (locale === "zh-CN") {
    return `export default {
  ${naming.featureI18nNamespace}: {
    section: {
      title: "${naming.title}",
      description: "${naming.title} 模块工作区与最小业务骨架。",
    },
    pages: {
      list: {
        title: "${naming.titleSuffixList}",
        description: "查看 ${naming.title} 模块的最小闭环页面、接口与权限接入效果。",
      },
    },
    widgets: {
      overviewTitle: "模块概览",
      overviewDescription: "默认已接入标准筛选栏、列表区、详情弹窗与新增编辑弹窗骨架。",
      workflowTitle: "工作流接入示例",
      workflowDescription: "已生成最小工作流 helper 和测试模板，可直接参考当前实体类型与流转定义接入审批流。",
    },
    actions: {
      create: "新增",
      refresh: "刷新",
      view: "查看",
      edit: "编辑",
    },
    filters: {
      keyword: "关键词",
      keywordPlaceholder: "请输入名称或 ID",
      status: "状态",
    },
    columns: {
      name: "名称",
      status: "状态",
      actions: "操作",
    },
    fields: {
      name: "名称",
      namePlaceholder: "请输入名称",
      status: "状态",
    },
    dialogs: {
      createTitle: "新增${naming.title}",
      editTitle: "编辑${naming.title}",
      createDescription: "使用共享表单弹窗完成 ${naming.title} 新建。",
      editDescription: "使用共享表单弹窗完成 ${naming.title} 编辑。",
      detailTitle: "${naming.title}详情",
      detailDescription: "使用共享详情面板查看当前记录信息。",
      detailSectionTitle: "基础信息",
    },
    statuses: {
      enabled: "启用",
      disabled: "停用",
    },
    workflow: {
      definitionName: "示例流程定义",
      entityType: "流程实体类型",
      transitionPath: "示例流转路径",
    },
    messages: {
      nameRequired: "请先填写名称",
      saveFailed: "保存示例数据失败，请检查后端接口和权限配置。",
    },
  },
} as const;
`;
  }

  return `export default {
  ${naming.featureI18nNamespace}: {
    section: {
      title: "${naming.title}",
      description: "${naming.title} module workspace and minimum business skeleton.",
    },
    pages: {
      list: {
        title: "${naming.titleSuffixList}",
        description: "Review the minimum page, API, and permission integration for the ${naming.title} module.",
      },
    },
    widgets: {
      overviewTitle: "Module Overview",
      overviewDescription: "The generated page already includes shared filter, list, detail modal, and CRUD modal scaffolds.",
      workflowTitle: "Workflow Integration Example",
      workflowDescription: "A minimal workflow helper and test template have been generated for this module.",
    },
    actions: {
      create: "Create",
      refresh: "Refresh",
      view: "View",
      edit: "Edit",
    },
    filters: {
      keyword: "Keyword",
      keywordPlaceholder: "Search by name or ID",
      status: "Status",
    },
    columns: {
      name: "Name",
      status: "Status",
      actions: "Actions",
    },
    fields: {
      name: "Name",
      namePlaceholder: "Enter a name",
      status: "Status",
    },
    dialogs: {
      createTitle: "Create ${naming.title}",
      editTitle: "Edit ${naming.title}",
      createDescription: "Use the shared form modal to create ${naming.title} records.",
      editDescription: "Use the shared form modal to edit ${naming.title} records.",
      detailTitle: "${naming.title} Details",
      detailDescription: "Use the shared detail panel to inspect the current record.",
      detailSectionTitle: "Basic Information",
    },
    statuses: {
      enabled: "Enabled",
      disabled: "Disabled",
    },
    workflow: {
      definitionName: "Sample Workflow Definition",
      entityType: "Workflow Entity Type",
      transitionPath: "Sample Transition Path",
    },
    messages: {
      nameRequired: "Please enter a name before saving.",
      saveFailed: "Saving the sample record failed. Check the backend API and permissions.",
    },
  },
} as const;
`;
}

function buildBackendTestSource(naming) {
  return `"""Contract smoke tests for ${naming.title} plugin."""

from app.plugins.${naming.snakeName} import plugin
from tests.helpers.plugin_contracts import assert_plugin_contract


def test_${naming.camelName}_plugin_contract() -> None:
    assert_plugin_contract(plugin, require_menu_page_alignment=True)

    permissions = plugin.register_permissions()
    menus = plugin.register_menus()
    pages = plugin.register_pages()

    assert "${naming.permissionView}" in permissions
    assert any(menu["code"] == "${naming.snakeName}:root" for menu in menus)
    assert any(page["name"] == "${naming.pageName}" for page in pages)
`;
}

function buildFrontendTestSource(naming) {
  return `import { describe, expect, it } from "vitest";

import {
  componentMap,
  ${naming.camelName}PageDefinitions,
  pluginRouteConfig,
} from "../navigation";

describe("${naming.pascalName} navigation contract", () => {
  it("exposes pluginRouteConfig and componentMap for dynamic routing", () => {
    expect(pluginRouteConfig.plugin).toBe("${naming.snakeName}");
    expect(pluginRouteConfig.rootPath).toBe("${naming.rootPath}");
    expect(pluginRouteConfig.pages).toHaveLength(${naming.camelName}PageDefinitions.length);
    expect(componentMap["${naming.pageName}"]).toBeTypeOf("function");
  });
});
`;
}

function buildFrontendWorkflowTestSource(naming) {
  return `import { describe, expect, it } from "vitest";

import {
  build${naming.pascalName}WorkflowDefinition,
  build${naming.pascalName}WorkflowInstance,
  ${naming.camelName}WorkflowEntityType,
} from "../workflow-example";

describe("${naming.pascalName} workflow example", () => {
  it("builds a reusable workflow definition payload for the generated module", () => {
    const definition = build${naming.pascalName}WorkflowDefinition();

    expect(definition.entity_type).toBe(${naming.camelName}WorkflowEntityType);
    expect(definition.default_state).toBe("draft");
    expect(definition.transitions.map((item) => item.trigger)).toEqual(["submit", "approve"]);
  });

  it("builds a workflow instance payload with merged context", () => {
    const instance = build${naming.pascalName}WorkflowInstance("demo-001", {
      operator: "tester",
    });

    expect(instance.entity_type).toBe(${naming.camelName}WorkflowEntityType);
    expect(instance.entity_id).toBe("demo-001");
    expect(instance.context).toMatchObject({
      source: "${naming.snakeName}",
      operator: "tester",
    });
  });
});
`;
}

function buildBackendWorkflowTestSource(naming) {
  return `from __future__ import annotations


def test_${naming.camelName}_workflow_example(client, auth_headers):
    create_definition_response = client.post(
        "/api/v1/system/workflows",
        headers=auth_headers,
        json={
            "name": "${naming.title} Approval Workflow",
            "description": "Generated workflow example for ${naming.title}.",
            "entity_type": "${naming.snakeName}_item",
            "default_state": "draft",
            "states": ["draft", "pending", "approved"],
            "transitions": [
                {
                    "from_state": "draft",
                    "to_state": "pending",
                    "trigger": "submit",
                    "permissions": ["system:workflow:transition"],
                    "guard_expression": None,
                },
                {
                    "from_state": "pending",
                    "to_state": "approved",
                    "trigger": "approve",
                    "permissions": ["system:workflow:transition"],
                    "guard_expression": None,
                },
            ],
            "enabled": True,
        },
    )
    assert create_definition_response.status_code == 201

    create_instance_response = client.post(
        "/api/v1/system/workflows/instances",
        headers=auth_headers,
        json={
            "entity_type": "${naming.snakeName}_item",
            "entity_id": "${naming.snakeName}-001",
            "initial_state": "draft",
            "context": {
                "source": "${naming.snakeName}",
            },
        },
    )
    assert create_instance_response.status_code == 201
    instance_id = create_instance_response.json()["id"]

    transition_response = client.post(
        f"/api/v1/system/workflows/instances/{instance_id}/transitions",
        headers=auth_headers,
        json={
            "trigger": "submit",
            "reason": "submit from generated workflow example",
        },
    )
    assert transition_response.status_code == 200
    assert transition_response.json()["success"] is True
    assert transition_response.json()["new_state"] == "pending"
`;
}

function buildBackendApiSmokeTestSource(naming) {
  return `from __future__ import annotations


def test_${naming.camelName}_list_api_smoke(client, auth_headers):
    list_response = client.get(
        "/api/v1${naming.rootPath}/list",
        headers=auth_headers,
    )
    assert list_response.status_code == 200

    payload = list_response.json()
    assert isinstance(payload, list)
    assert payload
    assert payload[0]["id"].startswith("sample-${naming.kebabName}")
    assert payload[0]["status"] in {"enabled", "disabled"}

    create_response = client.post(
        "/api/v1${naming.rootPath}/list",
        headers=auth_headers,
        json={
            "name": "${naming.title} Generated Item",
            "status": "enabled",
        },
    )
    assert create_response.status_code == 201
    created = create_response.json()
    assert created["name"] == "${naming.title} Generated Item"

    update_response = client.put(
        f"/api/v1${naming.rootPath}/list/{created['id']}",
        headers=auth_headers,
        json={
            "name": "${naming.title} Updated Item",
            "status": "disabled",
        },
    )
    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["id"] == created["id"]
    assert updated["name"] == "${naming.title} Updated Item"
    assert updated["status"] == "disabled"
`;
}

function buildFeatureReadmeSource(naming) {
  return `# ${naming.title} Feature

本目录由 \`create-monitor-platform plugin:create ${naming.kebabName}\` 自动生成。

## 生成内容

- \`navigation.ts\`：动态路由元数据与组件映射
- \`workflow-example.ts\`：最小工作流 helper
- \`locales/zh-CN.ts\`、\`locales/en-US.ts\`：模块独立文案
- \`__tests__/navigation.spec.ts\`：前端导航契约测试
- \`__tests__/workflow-example.spec.ts\`：工作流 helper 测试
- \`../../views/${naming.kebabName}/index.vue\`：标准治理页骨架，默认已接最小新增/编辑闭环
- \`../../api/${naming.kebabName}/index.ts\`：最小 CRUD API 请求封装

## 推荐落地顺序

1. 先改 \`backend/app/plugins/${naming.snakeName}/router.py\`
   将示例内存数据替换为真实模型、查询与新增编辑逻辑
2. 再改 \`frontend/src/api/${naming.kebabName}/index.ts\`
   让列表、新增、编辑接口字段和真实后端完全对齐
3. 再改 \`frontend/src/views/${naming.kebabName}/index.vue\`
   沿着已生成的 \`SchemaFilterBar + SchemaListSection + SchemaCrudModal + SchemaDetailModal\` 骨架补业务字段
4. 最后改 \`workflow-example.ts\`
   仅当当前模块需要工作流接入时，再将示例 definition / instance helper 替换为真实流程定义

## 推荐验证命令

\`\`\`bash
cd backend
python -m pytest tests/unit/test_${naming.snakeName}_plugin.py
python -m pytest tests/integration/test_${naming.snakeName}_api_smoke.py
python -m pytest tests/integration/test_${naming.snakeName}_workflow_example.py

cd ../frontend
npm run test:unit -- src/features/${naming.kebabName}/__tests__/navigation.spec.ts
npm run test:unit -- src/features/${naming.kebabName}/__tests__/workflow-example.spec.ts
\`\`\`

## 注意事项

- 新模块权限默认从 \`${naming.permissionView}\` 开始，请记得授予角色
- 如果要向首页 / Dashboard 注入 widget，先阅读 \`docs/10-ui-standards/framework-boundary-review-checklist.md\`
- 如果要把默认页升级为真实治理页，优先参考 \`docs/10-ui-standards/plugin-page-upgrade-recipes.md\`
`;
}

async function ensureEnvPluginEnabled(envFilePath, pluginName) {
  let content;
  try {
    content = await fs.readFile(envFilePath, "utf-8");
  } catch (error) {
    if (error?.code === "ENOENT") {
      return;
    }
    throw error;
  }

  const eol = content.includes("\r\n") ? "\r\n" : "\n";
  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const pluginsLineIndex = lines.findIndex((line) => line.startsWith("PLUGINS="));

  if (pluginsLineIndex === -1) {
    lines.push(`PLUGINS=${pluginName}`);
  } else {
    const currentValue = lines[pluginsLineIndex].slice("PLUGINS=".length).trim();
    const pluginSet = new Set(
      currentValue
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
    );
    pluginSet.add(pluginName);
    lines[pluginsLineIndex] = `PLUGINS=${Array.from(pluginSet).join(",")}`;
  }

  await fs.writeFile(envFilePath, lines.join("\n").replace(/\n/g, eol), "utf-8");
}

async function writeFile(targetPath, content) {
  await fs.mkdir(path.dirname(targetPath), { recursive: true });
  await fs.writeFile(targetPath, content, "utf-8");
}

function buildPageCode(value) {
  return value
    .replace(/[^A-Za-z]/g, "")
    .slice(0, 2)
    .toUpperCase()
    .padEnd(2, "X");
}

function toKebabCase(str) {
  return str
    .replace(/([a-z0-9])([A-Z])/g, "$1-$2")
    .replace(/[_\s]+/g, "-")
    .replace(/-+/g, "-")
    .replace(/^-|-$/g, "")
    .toLowerCase();
}

function toCamelCase(str) {
  return str
    .split(/[-_]+/)
    .filter(Boolean)
    .map((segment, index) =>
      index === 0
        ? segment.toLowerCase()
        : segment.charAt(0).toUpperCase() + segment.slice(1).toLowerCase(),
    )
    .join("");
}
