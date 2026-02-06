<template>
  <CommonPage
    show-footer
    title="组件管理"
    class="system-management-page standard-page system-components-page"
  >
    <template #action>
      <div class="flex items-center gap-3">
        <NButton
          v-if="activeTab === 'scanner'"
          type="primary"
          @click="refreshComponents"
        >
          <TheIcon icon="material-symbols:refresh" :size="18" class="mr-1" />
          刷新组件
        </NButton>
        <NButton
          v-if="activeTab === 'scanner'"
          type="info"
          @click="checkComponentHealth"
        >
          <TheIcon
            icon="material-symbols:health-and-safety"
            :size="18"
            class="mr-1"
          />
          健康检查
        </NButton>
        <NButton
          v-if="activeTab === 'bindable'"
          type="primary"
          @click="handleAddBindable"
        >
          <TheIcon icon="material-symbols:add" :size="18" class="mr-1" />
          添加组件
        </NButton>
      </div>
    </template>

    <!-- Tab切换 -->
    <NTabs v-model:value="activeTab" type="line" class="mb-4">
      <NTab name="scanner">
        <template #tab>
          <div class="flex items-center gap-2">
            <TheIcon icon="material-symbols:widgets" :size="16" />
            <span>组件扫描</span>
          </div>
        </template>
      </NTab>
      <NTab name="bindable">
        <template #tab>
          <div class="flex items-center gap-2">
            <TheIcon icon="material-symbols:link" :size="16" />
            <span>可绑定组件</span>
            <NTag size="small" type="info">{{ bindableStats.total }}</NTag>
          </div>
        </template>
      </NTab>
    </NTabs>

    <!-- 组件扫描 Tab -->
    <template v-if="activeTab === 'scanner'">
      <!-- 组件统计卡片 -->
      <div class="stats-grid">
        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="primary stats-number">{{ componentStats.total }}</div>
              <div class="stats-label">总组件数</div>
            </div>
            <TheIcon
              icon="material-symbols:widgets"
              :size="32"
              class="primary stats-icon"
            />
          </div>
        </NCard>

        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="stats-number success">
                {{ componentStats.active }}
              </div>
              <div class="stats-label">活跃组件</div>
            </div>
            <TheIcon
              icon="material-symbols:check-circle"
              :size="32"
              class="stats-icon success"
            />
          </div>
        </NCard>

        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="stats-number warning">
                {{ componentStats.deprecated }}
              </div>
              <div class="stats-label">已废弃</div>
            </div>
            <TheIcon
              icon="material-symbols:warning"
              :size="32"
              class="stats-icon warning"
            />
          </div>
        </NCard>

        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="stats-number error">{{ componentStats.errors }}</div>
              <div class="stats-label">错误组件</div>
            </div>
            <TheIcon
              icon="material-symbols:error"
              :size="32"
              class="stats-icon error"
            />
          </div>
        </NCard>
      </div>

      <!-- 组件列表表格 -->
      <CrudTable
        ref="$table"
        v-model:query-items="queryItems"
        :columns="columns"
        :data="filteredComponents"
        :loading="loading"
        :pagination="false"
      >
        <template #queryBar>
          <QueryBarItem label="组件名称" :label-width="80">
            <NInput
              v-model:value="queryItems.name"
              clearable
              type="text"
              placeholder="请输入组件名称"
              @input="filterComponents"
            />
          </QueryBarItem>
          <QueryBarItem label="组件类型" :label-width="80">
            <NSelect
              v-model:value="queryItems.type"
              clearable
              placeholder="请选择类型"
              :options="typeOptions"
              @update:value="filterComponents"
            />
          </QueryBarItem>
          <QueryBarItem label="组件分类" :label-width="80">
            <NSelect
              v-model:value="queryItems.category"
              clearable
              placeholder="请选择分类"
              :options="categoryOptions"
              @update:value="filterComponents"
            />
          </QueryBarItem>
          <QueryBarItem label="组件状态" :label-width="80">
            <NSelect
              v-model:value="queryItems.status"
              clearable
              placeholder="请选择状态"
              :options="statusOptions"
              @update:value="filterComponents"
            />
          </QueryBarItem>
        </template>
      </CrudTable>
    </template>

    <!-- 可绑定组件 Tab -->
    <template v-if="activeTab === 'bindable'">
      <!-- 可绑定组件统计 -->
      <div class="stats-grid">
        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="primary stats-number">{{ bindableStats.total }}</div>
              <div class="stats-label">总组件数</div>
            </div>
            <TheIcon
              icon="material-symbols:link"
              :size="32"
              class="primary stats-icon"
            />
          </div>
        </NCard>

        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="stats-number success">{{ bindableStats.active }}</div>
              <div class="stats-label">已激活</div>
            </div>
            <TheIcon
              icon="material-symbols:check-circle"
              :size="32"
              class="stats-icon success"
            />
          </div>
        </NCard>

        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="stats-number info">{{ bindableStats.system }}</div>
              <div class="stats-label">系统内置</div>
            </div>
            <TheIcon
              icon="material-symbols:verified"
              :size="32"
              class="stats-icon info"
            />
          </div>
        </NCard>

        <NCard class="stats-card">
          <div class="stats-content">
            <div class="stats-info">
              <div class="stats-number warning">{{ bindableStats.custom }}</div>
              <div class="stats-label">自定义</div>
            </div>
            <TheIcon
              icon="material-symbols:extension"
              :size="32"
              class="stats-icon warning"
            />
          </div>
        </NCard>
      </div>

      <!-- 可绑定组件列表 -->
      <CrudTable
        ref="$bindableTable"
        v-model:query-items="bindableQueryItems"
        :columns="bindableColumns"
        :data="bindableComponents"
        :loading="bindableLoading"
        :pagination="bindablePagination"
        @update:page="handleBindablePageChange"
      >
        <template #queryBar>
          <QueryBarItem label="组件名称" :label-width="80">
            <NInput
              v-model:value="bindableQueryItems.keyword"
              clearable
              type="text"
              placeholder="请输入组件名称或编码"
              @keyup.enter="fetchBindableComponents"
            />
          </QueryBarItem>
          <QueryBarItem label="组件类型" :label-width="80">
            <NSelect
              v-model:value="bindableQueryItems.component_type"
              clearable
              placeholder="请选择类型"
              :options="bindableTypeOptions"
              @update:value="fetchBindableComponents"
            />
          </QueryBarItem>
          <QueryBarItem label="状态" :label-width="80">
            <NSelect
              v-model:value="bindableQueryItems.is_active"
              clearable
              placeholder="请选择状态"
              :options="[
                { label: '已激活', value: true },
                { label: '已禁用', value: false },
              ]"
              @update:value="fetchBindableComponents"
            />
          </QueryBarItem>
          <QueryBarItem>
            <NButton type="primary" @click="fetchBindableComponents">
              <TheIcon icon="material-symbols:search" :size="16" class="mr-1" />
              搜索
            </NButton>
          </QueryBarItem>
        </template>
      </CrudTable>
    </template>

    <!-- 组件详情抽屉 (扫描组件) -->
    <NDrawer v-model:show="drawerVisible" :width="700" placement="right">
      <NDrawerContent title="组件详情">
        <div v-if="selectedComponent" class="component-detail">
          <NCard title="基本信息" size="small" class="detail-card">
            <div class="detail-grid">
              <div class="detail-item">
                <div class="detail-label">组件名称</div>
                <div class="detail-value">{{ selectedComponent.name }}</div>
              </div>
              <div class="detail-item">
                <div class="detail-label">组件类型</div>
                <NTag :type="getComponentTypeColor(selectedComponent.type)">
                  {{ selectedComponent.type }}
                </NTag>
              </div>
              <div class="detail-item">
                <div class="detail-label">版本</div>
                <div class="detail-value">{{ selectedComponent.version }}</div>
              </div>
              <div class="detail-item">
                <div class="detail-label">状态</div>
                <NTag :type="getStatusColor(selectedComponent.status)">
                  {{ getStatusText(selectedComponent.status) }}
                </NTag>
              </div>
              <div class="detail-item">
                <div class="detail-label">使用次数</div>
                <div class="detail-value">
                  {{ selectedComponent.usageCount }}
                </div>
              </div>
              <div class="detail-item">
                <div class="detail-label">分类</div>
                <div class="detail-value">{{ selectedComponent.category }}</div>
              </div>
            </div>
          </NCard>

          <NCard title="组件描述" size="small" class="detail-card">
            <p class="component-description">
              {{ selectedComponent.description }}
            </p>
          </NCard>

          <NCard title="使用统计" size="small" class="detail-card">
            <div class="usage-stats">
              <div class="usage-item">
                <div class="usage-label">总使用次数</div>
                <div class="usage-value">
                  {{ selectedComponent.usageCount }}
                </div>
              </div>
              <div class="usage-item">
                <div class="usage-label">最后更新</div>
                <div class="usage-value">
                  {{ formatDate(selectedComponent.lastUpdated) }}
                </div>
              </div>
              <div class="usage-item">
                <div class="usage-label">文件大小</div>
                <div class="usage-value">
                  {{ selectedComponent.fileSize || "未知" }}
                </div>
              </div>
            </div>
          </NCard>
        </div>
      </NDrawerContent>
    </NDrawer>

    <!-- 可绑定组件编辑模态框 -->
    <NModal
      v-model:show="bindableModalVisible"
      preset="card"
      :title="
        bindableModalMode === 'create' ? '添加可绑定组件' : '编辑可绑定组件'
      "
      style="width: 700px"
    >
      <NForm
        ref="bindableFormRef"
        :model="bindableFormData"
        :rules="bindableFormRules"
        label-placement="left"
        :label-width="100"
      >
        <NFormItem label="组件编码" path="component_code">
          <NInput
            v-model:value="bindableFormData.component_code"
            :disabled="bindableModalMode === 'edit'"
            placeholder="请输入组件编码，如: device_info_card"
          />
        </NFormItem>
        <NFormItem label="组件名称" path="component_name">
          <NInput
            v-model:value="bindableFormData.component_name"
            placeholder="请输入组件名称"
          />
        </NFormItem>
        <NFormItem label="组件类型" path="component_type">
          <NSelect
            v-model:value="bindableFormData.component_type"
            placeholder="请选择组件类型"
            :options="[
              { label: '卡片组件', value: 'card' },
              { label: '图表组件', value: 'chart' },
              { label: '表格组件', value: 'table' },
              { label: '表单组件', value: 'form' },
              { label: '自定义组件', value: 'custom' },
            ]"
          />
        </NFormItem>
        <NFormItem label="Vue组件路径" path="vue_component">
          <NInput
            v-model:value="bindableFormData.vue_component"
            placeholder="如: @/components/card/DeviceInfoCard.vue"
          />
        </NFormItem>
        <NFormItem label="组件图标" path="icon">
          <NInput
            v-model:value="bindableFormData.icon"
            placeholder="如: material-symbols:credit-card"
          />
        </NFormItem>
        <NFormItem label="组件描述" path="description">
          <NInput
            v-model:value="bindableFormData.description"
            type="textarea"
            :rows="3"
            placeholder="请输入组件描述"
          />
        </NFormItem>
        <NFormItem label="是否激活" path="is_active">
          <NSwitch v-model:value="bindableFormData.is_active" />
        </NFormItem>

        <!-- 可绑定属性配置 -->
        <NFormItem label="可绑定属性">
          <div class="bindable-props-editor">
            <div
              v-for="(prop, index) in bindableFormData.bindable_props"
              :key="index"
              class="prop-item"
            >
              <NInput
                v-model:value="prop.name"
                placeholder="属性名"
                style="width: 100px"
              />
              <NInput
                v-model:value="prop.label"
                placeholder="标签"
                style="width: 100px"
              />
              <NSelect
                v-model:value="prop.type"
                placeholder="类型"
                style="width: 100px"
                :options="[
                  { label: '字符串', value: 'string' },
                  { label: '数字', value: 'number' },
                  { label: '布尔', value: 'boolean' },
                  { label: '日期时间', value: 'datetime' },
                  { label: '状态', value: 'status' },
                  { label: '百分比', value: 'percentage' },
                ]"
              />
              <NInput
                v-model:value="prop.unit"
                placeholder="单位"
                style="width: 60px"
              />
              <NButton
                type="error"
                size="small"
                @click="removeBindableProp(index)"
              >
                <TheIcon icon="material-symbols:delete" :size="14" />
              </NButton>
            </div>
            <NButton type="primary" dashed @click="addBindableProp">
              <TheIcon icon="material-symbols:add" :size="14" class="mr-1" />
              添加属性
            </NButton>
          </div>
        </NFormItem>
      </NForm>

      <template #footer>
        <div class="flex justify-end gap-2">
          <NButton @click="bindableModalVisible = false">取消</NButton>
          <NButton
            type="primary"
            :loading="bindableSaving"
            @click="handleSaveBindable"
          >
            保存
          </NButton>
        </div>
      </template>
    </NModal>

    <!-- 可绑定组件详情抽屉 -->
    <NDrawer
      v-model:show="bindableDetailVisible"
      :width="700"
      placement="right"
    >
      <NDrawerContent title="可绑定组件详情">
        <div v-if="selectedBindable" class="component-detail">
          <NCard title="基本信息" size="small" class="detail-card">
            <div class="detail-grid">
              <div class="detail-item">
                <div class="detail-label">组件编码</div>
                <div class="detail-value">
                  {{ selectedBindable.component_code }}
                </div>
              </div>
              <div class="detail-item">
                <div class="detail-label">组件名称</div>
                <div class="detail-value">
                  {{ selectedBindable.component_name }}
                </div>
              </div>
              <div class="detail-item">
                <div class="detail-label">组件类型</div>
                <NTag
                  :type="getBindableTypeColor(selectedBindable.component_type)"
                >
                  {{ getBindableTypeLabel(selectedBindable.component_type) }}
                </NTag>
              </div>
              <div class="detail-item">
                <div class="detail-label">状态</div>
                <NTag
                  :type="selectedBindable.is_active ? 'success' : 'default'"
                >
                  {{ selectedBindable.is_active ? "已激活" : "已禁用" }}
                </NTag>
              </div>
              <div class="detail-item">
                <div class="detail-label">系统内置</div>
                <NTag :type="selectedBindable.is_system ? 'info' : 'default'">
                  {{ selectedBindable.is_system ? "是" : "否" }}
                </NTag>
              </div>
              <div class="detail-item">
                <div class="detail-label">使用次数</div>
                <div class="detail-value">
                  {{ selectedBindable.usage_count || 0 }}
                </div>
              </div>
            </div>
          </NCard>

          <NCard title="Vue组件路径" size="small" class="detail-card">
            <NCode
              :code="selectedBindable.vue_component || '未配置'"
              language="text"
            />
          </NCard>

          <NCard title="组件描述" size="small" class="detail-card">
            <p class="component-description">
              {{ selectedBindable.description || "暂无描述" }}
            </p>
          </NCard>

          <NCard title="可绑定属性" size="small" class="detail-card">
            <NTable :bordered="false" :single-line="false" size="small">
              <thead>
                <tr>
                  <th>属性名</th>
                  <th>标签</th>
                  <th>类型</th>
                  <th>单位</th>
                  <th>必填</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="prop in selectedBindable.bindable_props"
                  :key="prop.name"
                >
                  <td>{{ prop.name }}</td>
                  <td>{{ prop.label }}</td>
                  <td>
                    <NTag size="small">{{ prop.type }}</NTag>
                  </td>
                  <td>{{ prop.unit || "-" }}</td>
                  <td>{{ prop.required ? "是" : "否" }}</td>
                </tr>
                <tr v-if="!selectedBindable.bindable_props?.length">
                  <td colspan="5" class="text-center text-gray-400">
                    暂无可绑定属性
                  </td>
                </tr>
              </tbody>
            </NTable>
          </NCard>

          <NCard title="创建信息" size="small" class="detail-card">
            <div class="detail-grid">
              <div class="detail-item">
                <div class="detail-label">创建时间</div>
                <div class="detail-value">
                  {{ formatDate(selectedBindable.created_at) }}
                </div>
              </div>
              <div class="detail-item">
                <div class="detail-label">更新时间</div>
                <div class="detail-value">
                  {{ formatDate(selectedBindable.updated_at) }}
                </div>
              </div>
            </div>
          </NCard>
        </div>
      </NDrawerContent>
    </NDrawer>

    <!-- 健康检查结果模态框 -->
    <NModal
      v-model:show="healthCheckVisible"
      preset="card"
      title="组件健康检查报告"
      style="width: 900px"
    >
      <div v-if="healthCheckResults" class="health-check-report">
        <NAlert
          :type="
            healthCheckResults.overall === 'healthy' ? 'success' : 'warning'
          "
          :title="`整体状态: ${
            healthCheckResults.overall === 'healthy' ? '健康' : '需要关注'
          }`"
          class="mb-4"
        />

        <NCard title="分类统计" size="small" class="mb-4">
          <div class="category-stats">
            <div
              v-for="(count, category) in categoryStats"
              :key="category"
              class="category-item"
            >
              <span class="category-name">{{
                getCategoryLabel(category)
              }}</span>
              <span class="category-count">{{ count }} 个组件</span>
            </div>
          </div>
        </NCard>

        <NCard title="使用频率分析" size="small" class="mb-4">
          <div class="usage-analysis">
            <div class="usage-item">
              <span class="usage-label">高频使用 (>50次)</span>
              <span class="usage-value"
                >{{ highUsageComponents.length }} 个</span
              >
            </div>
            <div class="usage-item">
              <span class="usage-label">中频使用 (20-50次)</span>
              <span class="usage-value"
                >{{ mediumUsageComponents.length }} 个</span
              >
            </div>
            <div class="usage-item">
              <span class="usage-label">低频使用 (&lt;20次)</span>
              <span class="usage-value"
                >{{ lowUsageComponents.length }} 个</span
              >
            </div>
          </div>
        </NCard>

        <NCard title="需要关注的组件" size="small">
          <div class="attention-components">
            <div
              v-if="deprecatedComponents.length > 0"
              class="attention-section"
            >
              <h4>已废弃组件 ({{ deprecatedComponents.length }})</h4>
              <div class="component-list">
                <NTag
                  v-for="comp in deprecatedComponents"
                  :key="comp.id"
                  type="warning"
                  size="small"
                >
                  {{ comp.name }}
                </NTag>
              </div>
            </div>
            <div v-if="errorComponents.length > 0" class="attention-section">
              <h4>错误组件 ({{ errorComponents.length }})</h4>
              <div class="component-list">
                <NTag
                  v-for="comp in errorComponents"
                  :key="comp.id"
                  type="error"
                  size="small"
                >
                  {{ comp.name }}
                </NTag>
              </div>
            </div>
          </div>
        </NCard>
      </div>
    </NModal>
  </CommonPage>
</template>

<script setup>
import { ref, computed, h, onMounted, watch } from "vue";
import {
  NButton,
  NCard,
  NTag,
  NInput,
  NSelect,
  NDrawer,
  NDrawerContent,
  NModal,
  NAlert,
  NTabs,
  NTab,
  NForm,
  NFormItem,
  NSwitch,
  NTable,
  NCode,
  useMessage,
  useDialog,
} from "naive-ui";

import CommonPage from "@/components/page/CommonPage.vue";
import QueryBarItem from "@/components/page/QueryBarItem.vue";
import CrudTable from "@/components/table/CrudTable.vue";
import TheIcon from "@/components/icon/TheIcon.vue";
import { generateComponentData } from "@/utils/component-scanner.js";
import { uiComponentApi } from "@/api/v2/ui-component.js";

defineOptions({ name: "ComponentManagement" });

const $message = useMessage();
const $dialog = useDialog();
const $table = ref(null);
const $bindableTable = ref(null);
const bindableFormRef = ref(null);

// Tab状态
const activeTab = ref("scanner");

// ==================== 组件扫描相关 ====================
const queryItems = ref({});
const loading = ref(false);
const drawerVisible = ref(false);
const healthCheckVisible = ref(false);
const selectedComponent = ref(null);
const healthCheckResults = ref(null);
const components = ref([]);

onMounted(() => {
  components.value = generateComponentData();
  fetchBindableComponents();
});

// 组件统计
const componentStats = computed(() => {
  const total = components.value.length;
  const active = components.value.filter((c) => c.status === "active").length;
  const deprecated = components.value.filter(
    (c) => c.status === "deprecated"
  ).length;
  const errors = components.value.filter((c) => c.status === "error").length;
  return { total, active, deprecated, errors };
});

// 过滤后的组件
const filteredComponents = computed(() => {
  let filtered = components.value;
  if (queryItems.value.name) {
    filtered = filtered.filter(
      (c) =>
        c.name.toLowerCase().includes(queryItems.value.name.toLowerCase()) ||
        c.description
          .toLowerCase()
          .includes(queryItems.value.name.toLowerCase())
    );
  }
  if (queryItems.value.type) {
    filtered = filtered.filter((c) => c.type === queryItems.value.type);
  }
  if (queryItems.value.category) {
    filtered = filtered.filter((c) => c.category === queryItems.value.category);
  }
  if (queryItems.value.status) {
    filtered = filtered.filter((c) => c.status === queryItems.value.status);
  }
  return filtered;
});

// 动态生成选项
const typeOptions = computed(() => {
  const types = [...new Set(components.value.map((c) => c.type))];
  return types.map((type) => ({ label: type, value: type }));
});

const categoryOptions = computed(() => {
  const categories = [...new Set(components.value.map((c) => c.category))];
  return categories.map((category) => ({
    label: getCategoryLabel(category),
    value: category,
  }));
});

const statusOptions = [
  { label: "活跃", value: "active" },
  { label: "已废弃", value: "deprecated" },
  { label: "错误", value: "error" },
];

// 表格列定义
const columns = [
  {
    title: "组件名称",
    key: "name",
    width: 200,
    render: (row) => {
      return h("div", { class: "flex items-center component-name-cell" }, [
        h(TheIcon, {
          icon: getComponentIcon(row.type),
          size: 18,
          class: "component-icon",
          style: { color: getComponentColor(row.type) },
        }),
        h("div", { class: "component-info" }, [
          h("div", { class: "component-name" }, row.name),
          h("div", { class: "component-category" }, row.category),
        ]),
      ]);
    },
  },
  {
    title: "类型",
    key: "type",
    width: 100,
    render: (row) =>
      h(
        NTag,
        { type: getComponentTypeColor(row.type), size: "small" },
        { default: () => row.type }
      ),
  },
  {
    title: "版本",
    key: "version",
    width: 100,
    align: "center",
  },
  {
    title: "状态",
    key: "status",
    width: 100,
    render: (row) =>
      h(
        NTag,
        { type: getStatusColor(row.status), size: "small" },
        { default: () => getStatusText(row.status) }
      ),
  },
  {
    title: "使用次数",
    key: "usageCount",
    width: 100,
    align: "center",
  },
  {
    title: "操作",
    key: "actions",
    width: 120,
    align: "center",
    render: (row) => {
      return h(
        NButton,
        { size: "small", type: "primary", onClick: () => viewComponent(row) },
        {
          default: () => "查看详情",
          icon: () =>
            h(TheIcon, { icon: "material-symbols:visibility", size: 14 }),
        }
      );
    },
  },
];

// 健康检查相关
const categoryStats = computed(() => {
  const stats = {};
  components.value.forEach((comp) => {
    stats[comp.category] = (stats[comp.category] || 0) + 1;
  });
  return stats;
});

const highUsageComponents = computed(() =>
  components.value.filter((c) => c.usageCount > 50)
);
const mediumUsageComponents = computed(() =>
  components.value.filter((c) => c.usageCount >= 20 && c.usageCount <= 50)
);
const lowUsageComponents = computed(() =>
  components.value.filter((c) => c.usageCount < 20 && c.usageCount > 0)
);
const deprecatedComponents = computed(() =>
  components.value.filter((c) => c.status === "deprecated")
);
const errorComponents = computed(() =>
  components.value.filter((c) => c.status === "error")
);

const filterComponents = () => {};

const refreshComponents = () => {
  loading.value = true;
  setTimeout(() => {
    loading.value = false;
    $message.success("组件列表已刷新");
  }, 1000);
};

const checkComponentHealth = () => {
  const stats = componentStats.value;
  const hasIssues = stats.deprecated > 0 || stats.errors > 0;
  healthCheckResults.value = {
    overall: hasIssues ? "warning" : "healthy",
    timestamp: new Date().toISOString(),
  };
  healthCheckVisible.value = true;
  $message.success("组件健康检查完成");
};

const viewComponent = (component) => {
  selectedComponent.value = component;
  drawerVisible.value = true;
};

// ==================== 可绑定组件相关 ====================
const bindableQueryItems = ref({
  keyword: "",
  component_type: null,
  is_active: null,
});
const bindableLoading = ref(false);
const bindableComponents = ref([]);
const bindablePagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 0,
});
const bindableModalVisible = ref(false);
const bindableModalMode = ref("create");
const bindableSaving = ref(false);
const bindableDetailVisible = ref(false);
const selectedBindable = ref(null);
const bindableTypeOptions = ref([]);

const bindableFormData = ref({
  component_code: "",
  component_name: "",
  component_type: "card",
  vue_component: "",
  icon: "",
  description: "",
  is_active: true,
  bindable_props: [],
});

const bindableFormRules = {
  component_code: {
    required: true,
    message: "请输入组件编码",
    trigger: "blur",
  },
  component_name: {
    required: true,
    message: "请输入组件名称",
    trigger: "blur",
  },
  component_type: {
    required: true,
    message: "请选择组件类型",
    trigger: "change",
  },
};

// 可绑定组件统计
const bindableStats = computed(() => {
  const total = bindablePagination.value.itemCount;
  const active = bindableComponents.value.filter((c) => c.is_active).length;
  const system = bindableComponents.value.filter((c) => c.is_system).length;
  const custom = bindableComponents.value.filter((c) => !c.is_system).length;
  return { total, active, system, custom };
});

// 可绑定组件表格列
const bindableColumns = [
  {
    title: "组件编码",
    key: "component_code",
    width: 150,
    render: (row) => {
      return h("div", { class: "flex items-center gap-2" }, [
        h(TheIcon, { icon: row.icon || "material-symbols:widgets", size: 18 }),
        h("span", { class: "font-medium" }, row.component_code),
      ]);
    },
  },
  {
    title: "组件名称",
    key: "component_name",
    width: 150,
  },
  {
    title: "类型",
    key: "component_type",
    width: 100,
    render: (row) =>
      h(
        NTag,
        { type: getBindableTypeColor(row.component_type), size: "small" },
        { default: () => getBindableTypeLabel(row.component_type) }
      ),
  },
  {
    title: "可绑定属性",
    key: "bindable_props",
    width: 120,
    render: (row) =>
      h(
        NTag,
        { size: "small" },
        { default: () => `${row.bindable_props?.length || 0} 个属性` }
      ),
  },
  {
    title: "状态",
    key: "is_active",
    width: 80,
    render: (row) =>
      h(
        NTag,
        { type: row.is_active ? "success" : "default", size: "small" },
        { default: () => (row.is_active ? "激活" : "禁用") }
      ),
  },
  {
    title: "系统内置",
    key: "is_system",
    width: 80,
    render: (row) =>
      h(
        NTag,
        { type: row.is_system ? "info" : "default", size: "small" },
        { default: () => (row.is_system ? "是" : "否") }
      ),
  },
  {
    title: "操作",
    key: "actions",
    width: 180,
    align: "center",
    render: (row) => {
      return h("div", { class: "flex gap-2 justify-center" }, [
        h(
          NButton,
          { size: "small", type: "info", onClick: () => viewBindable(row) },
          { default: () => "详情" }
        ),
        h(
          NButton,
          { size: "small", type: "primary", onClick: () => editBindable(row) },
          { default: () => "编辑" }
        ),
        !row.is_system &&
          h(
            NButton,
            {
              size: "small",
              type: "error",
              onClick: () => deleteBindable(row),
            },
            { default: () => "删除" }
          ),
      ]);
    },
  },
];

// 获取可绑定组件列表
const fetchBindableComponents = async () => {
  bindableLoading.value = true;
  try {
    const params = {
      page: bindablePagination.value.page,
      page_size: bindablePagination.value.pageSize,
      ...bindableQueryItems.value,
    };
    // 清理空值
    Object.keys(params).forEach((key) => {
      if (
        params[key] === "" ||
        params[key] === null ||
        params[key] === undefined
      ) {
        delete params[key];
      }
    });

    const res = await uiComponentApi.getList(params);
    if (res.success) {
      bindableComponents.value = res.data || [];
      bindablePagination.value.itemCount = res.pagination?.total || 0;
    } else {
      $message.error(res.message || "获取组件列表失败");
    }
  } catch (error) {
    console.error("获取可绑定组件失败:", error);
    $message.error("获取组件列表失败");
  } finally {
    bindableLoading.value = false;
  }
};

// 获取组件类型选项
const fetchBindableTypes = async () => {
  try {
    const res = await uiComponentApi.getTypes();
    if (res.success) {
      bindableTypeOptions.value = res.data || [];
    }
  } catch (error) {
    console.error("获取组件类型失败:", error);
  }
};

// 分页变化
const handleBindablePageChange = (page) => {
  bindablePagination.value.page = page;
  fetchBindableComponents();
};

// 添加组件
const handleAddBindable = () => {
  bindableModalMode.value = "create";
  bindableFormData.value = {
    component_code: "",
    component_name: "",
    component_type: "card",
    vue_component: "",
    icon: "",
    description: "",
    is_active: true,
    bindable_props: [],
  };
  bindableModalVisible.value = true;
};

// 编辑组件
const editBindable = (row) => {
  bindableModalMode.value = "edit";
  bindableFormData.value = {
    component_code: row.component_code,
    component_name: row.component_name,
    component_type: row.component_type,
    vue_component: row.vue_component || "",
    icon: row.icon || "",
    description: row.description || "",
    is_active: row.is_active,
    bindable_props: row.bindable_props || [],
  };
  bindableModalVisible.value = true;
};

// 查看组件详情
const viewBindable = (row) => {
  selectedBindable.value = row;
  bindableDetailVisible.value = true;
};

// 删除组件
const deleteBindable = (row) => {
  $dialog.warning({
    title: "确认删除",
    content: `确定要删除组件 "${row.component_name}" 吗？`,
    positiveText: "确定",
    negativeText: "取消",
    onPositiveClick: async () => {
      try {
        const res = await uiComponentApi.delete(row.component_code);
        if (res.success) {
          $message.success("删除成功");
          fetchBindableComponents();
        } else {
          $message.error(res.message || "删除失败");
        }
      } catch (error) {
        console.error("删除组件失败:", error);
        $message.error("删除失败");
      }
    },
  });
};

// 保存组件
const handleSaveBindable = async () => {
  try {
    await bindableFormRef.value?.validate();
  } catch {
    return;
  }

  bindableSaving.value = true;
  try {
    const data = { ...bindableFormData.value };
    let res;
    if (bindableModalMode.value === "create") {
      res = await uiComponentApi.create(data);
    } else {
      res = await uiComponentApi.update(data.component_code, data);
    }

    if (res.success) {
      $message.success(
        bindableModalMode.value === "create" ? "创建成功" : "更新成功"
      );
      bindableModalVisible.value = false;
      fetchBindableComponents();
    } else {
      $message.error(res.message || "保存失败");
    }
  } catch (error) {
    console.error("保存组件失败:", error);
    $message.error("保存失败");
  } finally {
    bindableSaving.value = false;
  }
};

// 添加可绑定属性
const addBindableProp = () => {
  bindableFormData.value.bindable_props.push({
    name: "",
    label: "",
    type: "string",
    unit: "",
    required: false,
  });
};

// 移除可绑定属性
const removeBindableProp = (index) => {
  bindableFormData.value.bindable_props.splice(index, 1);
};

// 监听Tab切换
watch(activeTab, (newTab) => {
  if (newTab === "bindable") {
    fetchBindableComponents();
    fetchBindableTypes();
  }
});

// ==================== 辅助函数 ====================
const getCategoryLabel = (category) => {
  const labelMap = {
    "ai-monitor": "AI监控",
    business: "业务组件",
    card: "卡片组件",
    chart: "图表组件",
    "chat-widget": "聊天组件",
    common: "通用组件",
    form: "表单组件",
    icon: "图标组件",
    layout: "布局组件",
    page: "页面组件",
    table: "表格组件",
    theme: "主题组件",
    deprecated: "已废弃",
    error: "错误组件",
  };
  return labelMap[category] || category;
};

const getComponentIcon = (type) => {
  const iconMap = {
    Layout: "material-symbols:view-quilt",
    Data: "material-symbols:table-chart",
    Feedback: "material-symbols:feedback",
    Action: "material-symbols:touch-app",
    Unknown: "material-symbols:help",
  };
  return iconMap[type] || "material-symbols:widgets";
};

const getComponentTypeColor = (type) => {
  const colorMap = {
    Layout: "info",
    Data: "success",
    Feedback: "warning",
    Action: "error",
    Unknown: "default",
  };
  return colorMap[type] || "default";
};

const getStatusColor = (status) => {
  const colorMap = {
    active: "success",
    deprecated: "warning",
    error: "error",
  };
  return colorMap[status] || "default";
};

const getStatusText = (status) => {
  const textMap = {
    active: "活跃",
    deprecated: "已废弃",
    error: "错误",
  };
  return textMap[status] || status;
};

const getComponentColor = (type) => {
  const colorMap = {
    Layout: "var(--info-color)",
    Data: "var(--success-color)",
    Feedback: "var(--warning-color)",
    Action: "var(--error-color)",
    Display: "var(--primary-color)",
    Form: "var(--info-color)",
    Unknown: "var(--text-color-secondary)",
  };
  return colorMap[type] || "var(--text-color-secondary)";
};

const getBindableTypeColor = (type) => {
  const colorMap = {
    card: "info",
    chart: "success",
    table: "warning",
    form: "primary",
    custom: "default",
  };
  return colorMap[type] || "default";
};

const getBindableTypeLabel = (type) => {
  const labelMap = {
    card: "卡片组件",
    chart: "图表组件",
    table: "表格组件",
    form: "表单组件",
    custom: "自定义组件",
  };
  return labelMap[type] || type;
};

const formatDate = (dateString) => {
  if (!dateString) return "未知";
  try {
    const date = new Date(dateString);
    return date.toLocaleDateString("zh-CN", {
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return "日期格式错误";
  }
};
</script>

<style scoped>
/* 统计卡片网格 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(1, 1fr);
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-xl);
}

@media (min-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (min-width: 1024px) {
  .stats-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

/* 统计卡片样式 */
.stats-card {
  transition: all var(--transition-fast);
  border: var(--border-base);
  border-radius: var(--border-radius-base);
}

.stats-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}

.stats-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.stats-info {
  display: flex;
  flex-direction: column;
}

.stats-number {
  font-size: 28px;
  font-weight: 600;
  line-height: 1.2;
}

.stats-number.primary {
  color: var(--primary-color);
}
.stats-number.success {
  color: var(--success-color);
}
.stats-number.warning {
  color: var(--warning-color);
}
.stats-number.error {
  color: var(--error-color);
}
.stats-number.info {
  color: var(--info-color);
}

.stats-label {
  font-size: 14px;
  color: var(--text-color-secondary);
  margin-top: 4px;
}

.stats-icon {
  opacity: 0.8;
}

.stats-icon.primary {
  color: var(--primary-color);
}
.stats-icon.success {
  color: var(--success-color);
}
.stats-icon.warning {
  color: var(--warning-color);
}
.stats-icon.error {
  color: var(--error-color);
}
.stats-icon.info {
  color: var(--info-color);
}

/* 组件详情 */
.component-detail {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-card {
  margin-bottom: 0;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.detail-label {
  font-size: 12px;
  color: var(--text-color-secondary);
}

.detail-value {
  font-size: 14px;
  font-weight: 500;
}

.component-description {
  color: var(--text-color-secondary);
  line-height: 1.6;
  margin: 0;
}

.usage-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.usage-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.usage-label {
  font-size: 12px;
  color: var(--text-color-secondary);
}

.usage-value {
  font-size: 16px;
  font-weight: 600;
}

/* 可绑定属性编辑器 */
.bindable-props-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
  width: 100%;
}

.prop-item {
  display: flex;
  gap: 8px;
  align-items: center;
}

/* 健康检查报告 */
.health-check-report {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.category-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.category-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 12px;
  background: var(--bg-color-secondary);
  border-radius: var(--border-radius-sm);
}

.category-name {
  font-weight: 500;
}

.category-count {
  color: var(--text-color-secondary);
}

.usage-analysis {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.attention-components {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.attention-section h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: var(--text-color-secondary);
}

.component-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

/* 组件名称单元格 */
.component-name-cell {
  gap: 12px;
}

.component-icon {
  flex-shrink: 0;
}

.component-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.component-name {
  font-weight: 500;
}

.component-category {
  font-size: 12px;
  color: var(--text-color-secondary);
}
</style>
