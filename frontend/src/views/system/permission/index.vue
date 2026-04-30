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

      <div class="role-summary-strip">
        <div class="role-summary-card">
          <label>{{ t('system.permission.roleQueryView.pagePermissions') }}</label>
          <strong>{{ selectedRoleSummary.viewCount }}</strong>
          <p>{{ t('system.permission.roleQueryView.pagePermissionsNote') }}</p>
        </div>
        <div class="role-summary-card">
          <label>{{ t('system.permission.roleQueryView.actionPermissions') }}</label>
          <strong>{{ selectedRoleSummary.actionCount }}</strong>
          <p>{{ t('system.permission.roleQueryView.actionPermissionsNote') }}</p>
        </div>
        <div class="role-summary-card">
          <label>{{ t('system.permission.roleQueryView.missingActions') }}</label>
          <strong>{{ selectedRoleSummary.missingCount }}</strong>
          <p>{{ t('system.permission.roleQueryView.missingActionsNote') }}</p>
        </div>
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

    <SchemaDetailModal
      :open="Boolean(detailRow)"
      :title="t('system.permission.detailModal.title')"
      :description="t('system.permission.detailModal.description')"
      @close="closeDetail"
    >
      <template v-if="detailRow">
        <div class="detail-grid">
          <article class="detail-card">
            <span class="detail-label">{{ t('system.permission.detailModal.permissionCode') }}</span>
            <strong>{{ detailRow.permission_code }}</strong>
          </article>
          <article class="detail-card">
            <span class="detail-label">{{ t('system.permission.detailModal.module') }}</span>
            <strong>{{ detailRow.moduleLabel }}</strong>
          </article>
          <article class="detail-card">
            <span class="detail-label">{{ t('system.permission.detailModal.resource') }}</span>
            <strong>{{ detailRow.resourceLabel }}</strong>
          </article>
          <article class="detail-card">
            <span class="detail-label">{{ t('system.permission.detailModal.actionType') }}</span>
            <strong>{{ detailRow.actionLabel }}</strong>
          </article>
        </div>

        <div class="detail-stack">
          <section class="detail-section">
            <h3>{{ t('system.permission.detailModal.menuSource') }}</h3>
            <dl class="detail-list">
              <div>
                <dt>{{ t('system.permission.detailModal.menuTitle') }}</dt>
                <dd>{{ detailRow.menu_title }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.menuCode') }}</dt>
                <dd>{{ detailRow.menu_code }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.menuType') }}</dt>
                <dd>{{ labelPermissionMenuType(detailRow.menu_type) }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.routePath') }}</dt>
                <dd>{{ detailRow.path || "-" }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.routeName') }}</dt>
                <dd>{{ detailRow.route_name || "-" }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.componentPath') }}</dt>
                <dd>{{ detailRow.component || "-" }}</dd>
              </div>
            </dl>
          </section>

          <section class="detail-section">
            <h3>{{ t('system.permission.detailModal.grantCoverage') }}</h3>
            <dl class="detail-list">
              <div>
                <dt>{{ t('system.permission.detailModal.grantedRoles') }}</dt>
                <dd>{{ detailRow.role_names.join("、") || "-" }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.currentUser') }}</dt>
                <dd>{{ detailRow.current_user_has_permission ? t('system.permission.detailModal.currentUserHas') : t('system.permission.detailModal.currentUserLacks') }}</dd>
              </div>
              <div>
                <dt>{{ t('system.permission.detailModal.descriptionLabel') }}</dt>
                <dd>{{ detailRow.description || "-" }}</dd>
              </div>
            </dl>
          </section>
        </div>
      </template>
    </SchemaDetailModal>
  </section>
</template>

<script setup lang="ts">
import { computed, defineComponent, h, onMounted, reactive, ref } from "vue";
import { useI18n } from "vue-i18n";

import { fetchSystemMenus, fetchSystemRoles, type SystemMenu, type SystemRole } from "@/api/system/management";
import SchemaDetailModal from "@/components/common/SchemaDetailModal.vue";
import SchemaFilterBar from "@/components/common/SchemaFilterBar.vue";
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

<style scoped>
.permission-group-stack {
  display: grid;
  gap: 18px;
}

.permission-group-card {
  display: grid;
  gap: 16px;
  padding: 20px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
}

.permission-group-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.permission-group-header h3 {
  margin: 0 0 4px;
}

.permission-group-header p {
  margin: 0;
  color: var(--color-text-muted);
  font-size: 13px;
}

.permission-resource-table {
  overflow-x: auto;
}

.permission-cell {
  display: grid;
  gap: 2px;
  min-width: 150px;
  padding: 10px 12px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-alt);
  text-align: left;
}

.permission-cell strong {
  font-size: 13px;
}

.permission-cell span,
.permission-cell small {
  color: var(--color-text-muted);
}

.permission-chip-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.permission-chip {
  padding: 8px 10px;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  background: var(--color-surface-alt);
  font-size: 12px;
  font-weight: 700;
}

.permission-chip-missing {
  border-color: color-mix(in srgb, var(--color-danger) 40%, var(--color-border));
  background: color-mix(in srgb, var(--color-danger) 8%, white);
  color: var(--color-danger);
}

.permission-chip-complete {
  display: inline-flex;
  align-items: center;
  padding: 8px 10px;
  border: 1px solid color-mix(in srgb, var(--color-success) 40%, var(--color-border));
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-success) 8%, white);
  color: var(--color-success);
  font-size: 12px;
  font-weight: 700;
}

.role-summary-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

.role-summary-card {
  display: grid;
  gap: 6px;
  padding: 16px 18px;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface-alt);
}

.role-summary-card label {
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.role-summary-card strong {
  font-size: 28px;
  line-height: 1;
}

.role-summary-card p {
  margin: 0;
  color: var(--color-text-muted);
  font-size: 13px;
}
</style>

