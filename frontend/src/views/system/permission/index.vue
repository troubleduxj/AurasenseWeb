<template>
  <section class="page-container page-stack">
    <MonitorPageHeader
      :title="t('system.permission.title')"
      :description="t('system.permission.description')"
    >
      <template #actions>
        <div class="page-toolbar">
          <button class="ghost-button" type="button" :disabled="loading" @click="loadWorkspace">
            {{ loading ? t('common.loading') : t('common.refresh') }}
          </button>
        </div>
      </template>
    </MonitorPageHeader>

    <div v-if="showSummaryCards" class="summary-strip">
      <MonitorStatCard :label="t('system.permission.stats.total')" :value="permissionRows.length" :note="t('system.permission.stats.totalNote')" tone="accent" />
      <MonitorStatCard :label="t('system.permission.stats.moduleCount')" :value="moduleOptions.length" :note="t('system.permission.stats.moduleCountNote')" />
      <MonitorStatCard :label="t('system.permission.stats.grantedRoles')" :value="rolesWithGrantsCount" :note="t('system.permission.stats.grantedRolesNote')" tone="warning" />
    </div>

    <SchemaFilterBar
      class="page-card"
      :fields="filterFields"
      :loading="loading"
      :model-value="filters"
      @update:model-value="applyFilterState"
      @submit="applyFilters"
      @reset="resetFilters"
    />

    <section v-if="selectedRole" class="page-card">
      <MonitorSectionHeader
        :title="t('system.permission.roleQueryView.title')"
        :description="t('system.permission.roleQueryView.description', { role: selectedRole })"
        :meta="t('system.permission.roleQueryView.meta', { count: selectedRoleSummary.total })"
      />

      <div class="summary-strip permission-role-summary-strip">
        <MonitorStatCard
          :label="t('system.permission.roleQueryView.pagePermissions')"
          :value="selectedRoleSummary.viewCount"
          :note="t('system.permission.roleQueryView.pagePermissionsNote')"
          tone="accent"
        />
        <MonitorStatCard
          :label="t('system.permission.roleQueryView.actionPermissions')"
          :value="selectedRoleSummary.actionCount"
          :note="t('system.permission.roleQueryView.actionPermissionsNote')"
        />
        <MonitorStatCard
          :label="t('system.permission.roleQueryView.missingActions')"
          :value="selectedRoleSummary.missingCount"
          :note="t('system.permission.roleQueryView.missingActionsNote')"
          tone="warning"
        />
      </div>

      <div v-if="selectedRoleGroups.length === 0" class="state-banner">{{ t('system.permission.matrix.noData') }}</div>
      <div v-else class="permission-group-stack">
        <article v-for="group in selectedRoleGroups" :key="group.key" class="permission-group-card">
          <header class="permission-group-header">
            <div>
              <h3>{{ group.title }}</h3>
              <p>{{ group.description }}</p>
            </div>
            <span class="catalog-tag">{{ t('system.permission.roleQueryView.meta', { count: group.rows.length }) }}</span>
          </header>

          <div class="permission-resource-table">
            <table class="data-table">
              <thead>
                <tr>
                  <th>{{ t('system.permission.matrix.resource') }}</th>
                  <th>{{ t('system.permission.matrix.page') }}</th>
                  <th>{{ t('system.permission.roleQueryView.actionPermissions') }}</th>
                  <th>{{ t('system.permission.roleQueryView.missingActions') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="resource in group.resources" :key="resource.key">
                  <td>
                    <strong>{{ resource.label }}</strong>
                    <div class="table-meta">{{ resource.rows[0]?.menu_title ?? "-" }}</div>
                  </td>
                  <td>
                    <button
                      v-if="resource.actions.view"
                      class="permission-chip"
                      type="button"
                      @click="openDetail(resource.actions.view)"
                    >
                      {{ resource.actions.view.actionLabel }}
                    </button>
                    <span v-else class="table-action-placeholder">-</span>
                  </td>
                  <td>
                    <div v-if="resource.nonViewActions.length > 0" class="permission-chip-list">
                      <button
                        v-for="row in resource.nonViewActions"
                        :key="row.permission_code"
                        class="permission-chip"
                        type="button"
                        @click="openDetail(row)"
                      >
                        {{ row.actionLabel }}
                      </button>
                    </div>
                    <span v-else class="table-action-placeholder">-</span>
                  </td>
                  <td>
                    <div v-if="resource.missingActions.length > 0" class="permission-chip-list">
                      <span
                        v-for="action in resource.missingActions"
                        :key="`${resource.key}-${action}`"
                        class="permission-chip permission-chip-missing"
                      >
                        {{ labelPermissionAction(action) }}
                      </span>
                    </div>
                    <span v-else class="permission-chip permission-chip-complete">{{ t('system.permission.cell.currentUserHas') }}</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </article>
      </div>
    </section>

    <section class="page-card">
      <MonitorSectionHeader
        :title="t('system.permission.matrix.title')"
        :description="t('system.permission.matrix.description')"
        :meta="t('system.permission.matrix.moduleCount', { count: permissionGroups.length })"
      />

      <div v-if="errorMessage" class="state-banner state-banner-error">{{ errorMessage }}</div>
      <div v-else-if="loading" class="state-banner">{{ t('system.permission.loading') }}</div>
      <div v-else-if="permissionGroups.length === 0" class="state-banner">{{ t('system.permission.matrix.noPermissions') }}</div>

      <div v-else class="permission-group-stack">
        <article v-for="group in permissionGroups" :key="group.key" class="permission-group-card">
          <header class="permission-group-header">
            <div>
              <h3>{{ group.title }}</h3>
              <p>{{ group.description }}</p>
            </div>
            <span class="catalog-tag">{{ t('system.permission.roleQueryView.meta', { count: group.rows.length }) }}</span>
          </header>

          <div class="permission-resource-table">
            <table class="data-table">
              <thead>
                <tr>
                  <th>{{ t('system.permission.matrix.resource') }}</th>
                  <th>{{ t('common.detail') }}</th>
                  <th>{{ t('system.permission.matrix.create') }}</th>
                  <th>{{ t('system.permission.matrix.edit') }}</th>
                  <th>{{ t('system.permission.matrix.otherActions') }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="resource in group.resources" :key="resource.key">
                  <td>
                    <strong>{{ resource.label }}</strong>
                    <div class="table-meta">{{ resource.rows[0]?.menu_title ?? "-" }}</div>
                  </td>
                  <td><PermissionCell :row="resource.actions.view" @detail="openDetail" /></td>
                  <td><PermissionCell :row="resource.actions.create" @detail="openDetail" /></td>
                  <td><PermissionCell :row="resource.actions.update" @detail="openDetail" /></td>
                  <td>
                    <div v-if="resource.otherActions.length > 0" class="permission-chip-list">
                      <button
                        v-for="row in resource.otherActions"
                        :key="row.permission_code"
                        class="permission-chip"
                        type="button"
                        @click="openDetail(row)"
                      >
                        {{ row.actionLabel }}
                      </button>
                    </div>
                    <span v-else class="table-action-placeholder">-</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </article>
      </div>
    </section>

    <section class="page-card">
      <SchemaListSection
        :columns="permissionTableColumns"
        :rows="filteredRows"
        :loading="loading"
        :error-message="errorMessage"
        :loading-text="t('system.permission.loading')"
        :empty-text="t('system.permission.matrix.noPermissions')"
        :row-key="(item) => item.permission_code"
        headerless
        :toolbar-title="t('system.permission.matrix.title')"
        :toolbar-description="t('system.permission.matrix.description')"
        :toolbar-selection-count="selectedRole ? selectedRoleSummary.total : null"
        :toolbar-selection-unit="t('common.itemsUnit')"
      >
        <template #toolbarLeading>
          <span class="session-toolbar-leading">
            {{ t('system.permission.matrix.moduleCount', { count: permissionGroups.length }) }}
          </span>
        </template>
      </SchemaListSection>
    </section>

    <SchemaDetailModal
      :open="Boolean(detailRow)"
      :title="t('system.permission.detailModal.title')"
      :description="t('system.permission.detailModal.description')"
      :summary-items="detailSummaryItems"
      :sections="detailSections"
      @close="closeDetail"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, defineComponent, h, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchSystemMenus, fetchSystemRoles, type SystemMenu, type SystemRole } from "@/api/system/management";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
import SchemaListSection from "@/components/common/SchemaListSection.vue";
import type { SchemaDetailSection, SchemaDetailSummaryItem } from "@/components/common/detailSchema";
import type { SchemaTableColumn } from "@/components/common/displaySchema";
import type { SchemaFilterField } from "@/components/common/filterSchema";
import { useSummaryCardVisibility } from "@/composables/useSummaryCardVisibility";
import MonitorPageHeader from "@/features/monitor/components/MonitorPageHeader.vue";
import MonitorSectionHeader from "@/features/monitor/components/MonitorSectionHeader.vue";
import MonitorStatCard from "@/features/monitor/components/MonitorStatCard.vue";
import {
  formatPermissionFallbackLabel,
  labelPermissionAction,
  labelPermissionMenuType,
  labelPermissionModule,
  labelPermissionResource,
  orderPermissionAction,
  permissionPrimaryActions,
} from "@/features/system/permissionLabels";
import { useAccessStore } from "@/store/access";

const { t } = useI18n();

interface PermissionRow {
  permission_code: string;
  module: string;
  moduleLabel: string;
  resource: string;
  resourceLabel: string;
  action: string;
  actionLabel: string;
  menu_id: string;
  menu_code: string;
  menu_title: string;
  menu_type: string;
  description: string | null;
  path: string | null;
  route_name: string | null;
  component: string | null;
  role_names: string[];
  current_user_has_permission: boolean;
}

interface PermissionResourceGroup {
  key: string;
  label: string;
  rows: PermissionRow[];
  actions: {
    view?: PermissionRow;
    create?: PermissionRow;
    update?: PermissionRow;
  };
  otherActions: PermissionRow[];
  nonViewActions: PermissionRow[];
  missingActions: string[];
}

interface PermissionModuleGroup {
  key: string;
  title: string;
  description: string;
  rows: PermissionRow[];
  resources: PermissionResourceGroup[];
}

interface PermissionFilterState {
  keyword: string;
  module: string;
  action: string;
  role: string;
}

const PermissionCell = defineComponent({
  name: "PermissionCell",
  props: {
    row: {
      type: Object as () => PermissionRow | undefined,
      default: undefined,
    },
  },
  emits: ["detail"],
  setup(props, { emit }) {
    return () =>
      props.row
        ? h("button", { class: "permission-cell", type: "button", onClick: () => emit("detail", props.row) }, [
            h("strong", props.row.actionLabel),
            h("span", props.row.current_user_has_permission ? t("system.permission.cell.currentUserHas") : t("system.permission.cell.currentUserLacks")),
            h("small", props.row.role_names.join("、") || t("system.permission.cell.noGrants")),
          ])
        : h("span", { class: "table-action-placeholder" }, "-");
  },
});

const accessStore = useAccessStore();

const loading = ref(true);
const errorMessage = ref("");
const permissionRows = ref<PermissionRow[]>([]);
const roles = ref<SystemRole[]>([]);
const detailRow = ref<PermissionRow | null>(null);
const showSummaryCards = useSummaryCardVisibility("system.permission");

const filters = reactive<PermissionFilterState>({
  keyword: "",
  module: "",
  action: "",
  role: "",
});

const filteredRows = computed(() => {
  const normalizedKeyword = filters.keyword.trim().toLowerCase();

  return permissionRows.value.filter((row) => {
    if (filters.module && row.module !== filters.module) {
      return false;
    }

    if (filters.action && row.action !== filters.action) {
      return false;
    }

    if (filters.role && !row.role_names.includes(filters.role)) {
      return false;
    }

    if (!normalizedKeyword) {
      return true;
    }

    return [
      row.permission_code,
      row.menu_title,
      row.menu_code,
      row.resourceLabel,
      row.actionLabel,
      row.role_names.join(" "),
    ]
      .join(" ")
      .toLowerCase()
      .includes(normalizedKeyword);
  });
});

const resourceActionCatalog = computed<Record<string, string[]>>(() =>
  permissionRows.value.reduce<Record<string, string[]>>((result, row) => {
    const key = `${row.module}::${row.resource}`;
    const next = new Set(result[key] ?? []);
    next.add(row.action);
    result[key] = Array.from(next).sort((left, right) => orderPermissionAction(left) - orderPermissionAction(right));
    return result;
  }, {}),
);

const permissionGroups = computed<PermissionModuleGroup[]>(() => buildPermissionGroups(filteredRows.value, false));
const selectedRole = computed(() => filters.role);
const selectedRoleGroups = computed<PermissionModuleGroup[]>(() =>
  selectedRole.value ? buildPermissionGroups(filteredRows.value, true) : [],
);

const selectedRoleSummary = computed(() => {
  const rows = filteredRows.value;
  const groups = selectedRoleGroups.value;
  const viewCount = rows.filter((row) => row.action === "view").length;
  const missingCount = groups.reduce(
    (count, group) => count + group.resources.reduce((sum, resource) => sum + resource.missingActions.length, 0),
    0,
  );

  return {
    total: rows.length,
    viewCount,
    actionCount: rows.length - viewCount,
    missingCount,
  };
});

const moduleOptions = computed(() => Array.from(new Set(permissionRows.value.map((row) => row.module))).sort());
const actionOptions = computed(() =>
  Array.from(new Set(permissionRows.value.map((row) => row.action))).sort(
    (left, right) => orderPermissionAction(left) - orderPermissionAction(right),
  ),
);
const roleOptions = computed(() =>
  roles.value.filter((role) => role.enabled).sort((left, right) => left.name.localeCompare(right.name, "zh-CN")),
);
const rolesWithGrantsCount = computed(() => {
  const names = new Set<string>();
  permissionRows.value.forEach((row) => row.role_names.forEach((name) => names.add(name)));
  return names.size;
});

const filterFields = computed<SchemaFilterField[]>(() => [
  {
    key: "keyword",
    label: t("system.permission.field.keyword"),
    placeholder: t("system.permission.filterPlaceholder.keyword"),
  },
  {
    key: "module",
    label: t("system.permission.field.module"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...moduleOptions.value.map((moduleName) => ({ label: labelPermissionModule(moduleName), value: moduleName })),
    ],
  },
  {
    key: "action",
    label: t("system.permission.field.action"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...actionOptions.value.map((actionName) => ({ label: labelPermissionAction(actionName), value: actionName })),
    ],
  },
  {
    key: "role",
    label: t("system.permission.field.role"),
    type: "select",
    options: [
      { label: t("common.all"), value: "" },
      ...roleOptions.value.map((role) => ({ label: role.name, value: role.name })),
    ],
  },
]);

const permissionTableColumns = computed<SchemaTableColumn<PermissionRow>[]>(() => [
  {
    key: "permission_code",
    label: t("system.permission.detailModal.permissionCode"),
    kind: "meta",
    value: (row) => row.permission_code,
    meta: (row) => row.menu_title,
    width: "25%",
  },
  {
    key: "module",
    label: t("system.permission.detailModal.module"),
    value: (row) => row.moduleLabel,
    width: "12%",
  },
  {
    key: "resource",
    label: t("system.permission.detailModal.resource"),
    value: (row) => row.resourceLabel,
    width: "16%",
  },
  {
    key: "action",
    label: t("system.permission.detailModal.actionType"),
    kind: "tag",
    value: (row) => row.actionLabel,
    width: "12%",
  },
  {
    key: "coverage",
    label: t("system.permission.detailModal.grantedRoles"),
    value: (row) => row.role_names.join("、") || "-",
    width: "20%",
  },
  {
    key: "actions",
    label: t("common.action"),
    kind: "actions",
    width: "120px",
    actions: [
      {
        key: "detail",
        label: t("common.detail"),
        onClick: (row) => openDetail(row),
      },
    ],
  },
]);

const detailSummaryItems = computed<SchemaDetailSummaryItem[]>(() => {
  if (!detailRow.value) {
    return [];
  }

  return [
    { key: "permissionCode", label: t("system.permission.detailModal.permissionCode"), value: detailRow.value.permission_code },
    { key: "module", label: t("system.permission.detailModal.module"), value: detailRow.value.moduleLabel },
    { key: "resource", label: t("system.permission.detailModal.resource"), value: detailRow.value.resourceLabel },
    { key: "actionType", label: t("system.permission.detailModal.actionType"), value: detailRow.value.actionLabel },
  ];
});

const detailSections = computed<SchemaDetailSection[]>(() => {
  if (!detailRow.value) {
    return [];
  }

  return [
    {
      key: "menuSource",
      title: t("system.permission.detailModal.menuSource"),
      fields: [
        { key: "menuTitle", label: t("system.permission.detailModal.menuTitle"), value: detailRow.value.menu_title },
        { key: "menuCode", label: t("system.permission.detailModal.menuCode"), value: detailRow.value.menu_code },
        { key: "menuType", label: t("system.permission.detailModal.menuType"), value: labelPermissionMenuType(detailRow.value.menu_type) },
        { key: "routePath", label: t("system.permission.detailModal.routePath"), value: detailRow.value.path || "-" },
        { key: "routeName", label: t("system.permission.detailModal.routeName"), value: detailRow.value.route_name || "-" },
        { key: "componentPath", label: t("system.permission.detailModal.componentPath"), value: detailRow.value.component || "-" },
      ],
    },
    {
      key: "grantCoverage",
      title: t("system.permission.detailModal.grantCoverage"),
      fields: [
        { key: "grantedRoles", label: t("system.permission.detailModal.grantedRoles"), value: detailRow.value.role_names.join("、") || "-" },
        {
          key: "currentUser",
          label: t("system.permission.detailModal.currentUser"),
          value: detailRow.value.current_user_has_permission ? t("system.permission.detailModal.currentUserHas") : t("system.permission.detailModal.currentUserLacks"),
        },
        { key: "descriptionLabel", label: t("system.permission.detailModal.descriptionLabel"), value: detailRow.value.description || "-" },
      ],
    },
  ];
});

function applyFilterState(next: Record<string, string>) {
  filters.keyword = next.keyword ?? "";
  filters.module = next.module ?? "";
  filters.action = next.action ?? "";
  filters.role = next.role ?? "";
}

function applyFilters() {
  detailRow.value = null;
}

function resetFilters() {
  filters.keyword = "";
  filters.module = "";
  filters.action = "";
  filters.role = "";
  detailRow.value = null;
}

function openDetail(row: PermissionRow) {
  detailRow.value = row;
}

function closeDetail() {
  detailRow.value = null;
}

function normalizePermission(menu: SystemMenu, roleRows: SystemRole[]): PermissionRow {
  const permissionCode = menu.permission_code ?? "";
  const segments = permissionCode.split(":").filter(Boolean);
  const moduleKey = segments[0] || "unknown";
  const action = segments[segments.length - 1] || "view";
  const resourceSegments = segments.slice(1, Math.max(segments.length - 1, 1));
  const resource = resourceSegments.join(":") || menu.code;
  const roleNames = roleRows
    .filter((role) => role.enabled && role.menu_ids.includes(menu.id))
    .map((role) => role.name)
    .sort((left, right) => left.localeCompare(right, "zh-CN"));

  return {
    permission_code: permissionCode,
    module: moduleKey,
    moduleLabel: labelPermissionModule(moduleKey),
    resource,
    resourceLabel: labelPermissionResource(resource),
    action,
    actionLabel: labelPermissionAction(action),
    menu_id: menu.id,
    menu_code: menu.code,
    menu_title: menu.title,
    menu_type: menu.menu_type,
    description: menu.description,
    path: menu.path,
    route_name: menu.route_name,
    component: menu.component,
    role_names: roleNames,
    current_user_has_permission: accessStore.permissions.includes(permissionCode),
  };
}

function buildPermissionGroups(rows: PermissionRow[], includeMissing: boolean): PermissionModuleGroup[] {
  const groupedByModule = new Map<string, PermissionRow[]>();

  rows.forEach((row) => {
    const current = groupedByModule.get(row.module) ?? [];
    current.push(row);
    groupedByModule.set(row.module, current);
  });

  return Array.from(groupedByModule.entries())
    .map(([moduleKey, moduleRows]) => {
      const groupedByResource = new Map<string, PermissionRow[]>();

      moduleRows.forEach((row) => {
        const current = groupedByResource.get(row.resource) ?? [];
        current.push(row);
        groupedByResource.set(row.resource, current);
      });

      const resources = Array.from(groupedByResource.entries())
        .map(([resourceKey, resourceRows]) => {
          const catalogKey = `${moduleKey}::${resourceKey}`;
          const resourceActions = new Set(resourceRows.map((row) => row.action));
          const missingActions = includeMissing
            ? (resourceActionCatalog.value[catalogKey] ?? []).filter((action) => !resourceActions.has(action))
            : [];

          return {
            key: resourceKey,
            label: resourceRows[0]?.resourceLabel ?? resourceKey,
            rows: [...resourceRows].sort((left, right) => orderPermissionAction(left.action) - orderPermissionAction(right.action)),
            actions: {
              view: resourceRows.find((row) => row.action === "view"),
              create: resourceRows.find((row) => row.action === "create"),
              update: resourceRows.find((row) => row.action === "update"),
            },
            otherActions: resourceRows
              .filter((row) => !permissionPrimaryActions.includes(row.action))
              .sort((left, right) => orderPermissionAction(left.action) - orderPermissionAction(right.action)),
            nonViewActions: resourceRows
              .filter((row) => row.action !== "view")
              .sort((left, right) => orderPermissionAction(left.action) - orderPermissionAction(right.action)),
            missingActions,
          };
        })
        .sort((left, right) => left.label.localeCompare(right.label, "zh-CN"));

      return {
        key: moduleKey,
        title: labelPermissionModule(moduleKey),
        description: t("system.permission.roleQueryView.meta", { count: moduleRows.length }),
        rows: [...moduleRows].sort((left, right) => left.permission_code.localeCompare(right.permission_code, "zh-CN")),
        resources,
      };
    })
    .sort((left, right) => left.title.localeCompare(right.title, "zh-CN"));
}

async function loadWorkspace() {
  loading.value = true;
  errorMessage.value = "";

  try {
    const [menus, roleRows] = await Promise.all([
      fetchSystemMenus(),
      fetchSystemRoles(),
      accessStore.loaded ? Promise.resolve(null) : accessStore.refresh(),
    ]);

    roles.value = roleRows;
    permissionRows.value = menus
      .filter((menu) => menu.is_enabled && menu.permission_code)
      .map((menu) => normalizePermission(menu, roleRows))
      .sort((left, right) => left.permission_code.localeCompare(right.permission_code, "zh-CN"));
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : t("system.permission.loadError");
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  void loadWorkspace();
});
</script>


