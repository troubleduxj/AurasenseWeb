<template>
  <div class="mock-data-container">
    <!-- 页面标题和全局控制 -->
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <the-icon icon="material-symbols:database" size="28" />
          Mock 数据管理中心
        </h1>
        <p class="page-description">模拟 API 响应数据，支持演示模式和开发调试</p>
      </div>
      <div class="header-actions">
        <!-- 模式切换开关 -->
        <div class="mode-switcher">
          <span class="mode-label" :class="{ active: !mockEnabled }">真实 API</span>
          <n-switch
            v-model:value="mockEnabled"
            :loading="toggling"
            size="large"
            @update:value="toggleMockMode"
          >
            <template #checked>Mock 模式</template>
            <template #unchecked>真实模式</template>
          </n-switch>
          <span class="mode-label" :class="{ active: mockEnabled }">Mock API</span>
        </div>
        <n-divider vertical />
        <n-space>
          <n-button type="primary" @click="handleAdd" class="action-btn">
            <template #icon>
              <the-icon icon="material-symbols:add" size="18" />
            </template>
            新增规则
          </n-button>
          <n-button @click="showTemplateDrawer = true" class="action-btn">
            <template #icon>
              <the-icon icon="material-symbols:library-books" size="18" />
            </template>
            模板库
          </n-button>
          <n-button @click="showStatsDrawer = true" class="action-btn">
            <template #icon>
              <the-icon icon="material-symbols:analytics" size="18" />
            </template>
            数据统计
          </n-button>
          <n-button @click="showExport" class="action-btn">
            <template #icon>
              <the-icon icon="material-symbols:download" size="18" />
            </template>
            导出
          </n-button>
          <n-button @click="showImport" class="action-btn">
            <template #icon>
              <the-icon icon="material-symbols:upload" size="18" />
            </template>
            导入
          </n-button>
        </n-space>
      </div>
    </div>

    <!-- 统计概览卡片 -->
    <div class="stats-overview">
      <n-grid :x-gap="16" :y-gap="16" :cols="4">
        <n-gi>
          <n-card class="stat-card" :bordered="false">
            <div class="stat-content">
              <the-icon icon="material-symbols:rule" size="32" class="stat-icon" />
              <div class="stat-info">
                <div class="stat-value">{{ globalStats.totalRules }}</div>
                <div class="stat-label">规则总数</div>
              </div>
            </div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card class="stat-card" :bordered="false">
            <div class="stat-content">
              <the-icon icon="material-symbols:play-circle" size="32" class="stat-icon active" />
              <div class="stat-info">
                <div class="stat-value">{{ globalStats.activeRules }}</div>
                <div class="stat-label">启用规则</div>
              </div>
            </div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card class="stat-card" :bordered="false">
            <div class="stat-content">
              <the-icon icon="material-symbols:touch-app" size="32" class="stat-icon" />
              <div class="stat-info">
                <div class="stat-value">{{ globalStats.todayHits }}</div>
                <div class="stat-label">今日命中</div>
              </div>
            </div>
          </n-card>
        </n-gi>
        <n-gi>
          <n-card class="stat-card" :bordered="false">
            <div class="stat-content">
              <the-icon icon="material-symbols:save-clock" size="32" class="stat-icon" />
              <div class="stat-info">
                <div class="stat-value">{{ globalStats.savedRequests }}</div>
                <div class="stat-label">节省请求</div>
              </div>
            </div>
          </n-card>
        </n-gi>
      </n-grid>
    </div>

    <!-- 搜索和筛选 -->
    <n-card class="filter-card" :bordered="false">
      <n-space vertical :size="16">
        <n-space>
          <n-input
            v-model:value="searchText"
            placeholder="搜索 URL 路径或规则名称"
            clearable
            style="width: 320px"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <the-icon icon="material-symbols:search" />
            </template>
          </n-input>
          <n-select
            v-model:value="searchMethod"
            :options="methodOptions"
            placeholder="HTTP 方法"
            clearable
            style="width: 140px"
          />
          <n-select
            v-model:value="searchStatus"
            :options="statusOptions"
            placeholder="启用状态"
            clearable
            style="width: 140px"
          />
          <n-button @click="handleSearch" type="primary">查询</n-button>
          <n-button @click="handleReset">重置</n-button>
        </n-space>

        <!-- 批量操作工具栏 -->
        <n-collapse-transition>
          <div v-if="showBatchToolbar" class="batch-toolbar">
            <n-space align="center" justify="space-between">
              <n-space align="center">
                <n-tag type="info" size="large">
                  已选择 {{ selectedRowKeys.length }} 条规则
                </n-tag>
                <n-button size="small" @click="clearSelection">
                  取消选择
                </n-button>
                <n-button size="small" type="primary" @click="selectAllCurrentPage">
                  全选当前页
                </n-button>
              </n-space>
              <n-space>
                <n-button size="small" type="success" :loading="batchOperating" @click="batchEnable">
                  <template #icon>
                    <the-icon icon="material-symbols:play-arrow" size="16" />
                  </template>
                  批量启用
                </n-button>
                <n-button size="small" type="warning" :loading="batchOperating" @click="batchDisable">
                  <template #icon>
                    <the-icon icon="material-symbols:pause" size="16" />
                  </template>
                  批量禁用
                </n-button>
                <n-button size="small" type="error" :loading="batchOperating" @click="batchDelete">
                  <template #icon>
                    <the-icon icon="material-symbols:delete" size="16" />
                  </template>
                  批量删除
                </n-button>
              </n-space>
            </n-space>
          </div>
        </n-collapse-transition>

        <!-- 数据表格 -->
        <div style="overflow-x: auto;">
          <n-data-table
            :columns="columns"
            :data="filteredData"
            :loading="loading"
            :remote="true"
            :bordered="false"
            :row-key="(row) => row.id"
            :checked-row-keys="selectedRowKeys"
            :pagination="false"
            style="min-width: 1400px;"
            @update:checked-row-keys="handleSelectionChange"
          />
        </div>
        
        <!-- 分页组件（在滚动容器外部） -->
        <div style="margin-top: 16px; display: flex; justify-content: flex-end;">
          <n-pagination
            v-model:page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :item-count="pagination.itemCount"
            :page-sizes="pagination.pageSizes"
            :show-size-picker="pagination.showSizePicker"
            :show-quick-jumper="pagination.showQuickJumper"
            @update:page="handlePageChange"
            @update:page-size="handlePageSizeChange"
          />
        </div>
      </n-space>
    </n-card>

    <!-- 添加/编辑对话框 -->
    <n-modal
      v-model:show="showModal"
      :title="isEditing ? '编辑 Mock 规则' : '新增 Mock 规则'"
      preset="card"
      style="width: 900px"
      :mask-closable="false"
      class="mock-modal"
    >
      <n-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-placement="left"
        label-width="100"
        class="mock-form"
      >
        <n-grid :x-gap="16" :cols="2">
          <n-form-item-gi :span="1" label="规则名称" path="name">
            <n-input v-model:value="formData.name" placeholder="例如：获取用户列表" />
          </n-form-item-gi>
          <n-form-item-gi :span="1" label="请求方法" path="method">
            <n-select v-model:value="formData.method" :options="methodOptions" />
          </n-form-item-gi>
        </n-grid>

        <n-form-item label="URL 匹配路径" path="url_pattern">
          <n-input
            v-model:value="formData.url_pattern"
            placeholder="支持正则表达式，例如：/api/v2/users 或 /api/v2/users/.*"
          >
            <template #prefix>{{ baseUrl }}</template>
          </n-input>
        </n-form-item>

        <n-grid :x-gap="16" :cols="3">
          <n-form-item-gi :span="1" label="响应状态" path="response_status">
            <n-input-number v-model:value="formData.response_status" :min="100" :max="599" />
          </n-form-item-gi>
          <n-form-item-gi :span="1" label="延迟(ms)" path="delay">
            <n-input-number v-model:value="formData.delay" :min="0" :max="10000" />
          </n-form-item-gi>
          <n-form-item-gi :span="1" label="优先级" path="priority">
            <n-input-number v-model:value="formData.priority" :min="0" :max="100" />
          </n-form-item-gi>
        </n-grid>

        <!-- JSON 编辑器 -->
        <n-form-item label="响应数据" path="response_data" class="json-editor-item"
        >
          <div class="json-editor-toolbar">
            <n-space>
              <n-button size="small" @click="formatJSON">
                <template #icon><the-icon icon="material-symbols:format-align-left" size="14" /></template>
                格式化
              </n-button>
              <n-button size="small" @click="compressJSON">
                <template #icon><the-icon icon="material-symbols:compress" size="14" /></template>
                压缩
              </n-button>
              <n-button size="small" type="info" @click="showDataGenerator = true">
                <template #icon><the-icon icon="material-symbols:magic-button" size="14" /></template>
                AI 生成数据
              </n-button>
              <n-button size="small" @click="showTemplateDrawer = true">
                <template #icon><the-icon icon="material-symbols:library-books" size="14" /></template>
                使用模板
              </n-button>
            </n-space>
            <n-tag v-if="jsonValid" type="success" size="small">JSON 格式正确</n-tag>
            <n-tag v-else type="error" size="small">JSON 格式错误</n-tag>
          </div>
          <div class="monaco-editor-wrapper">
            <vue-monaco-editor
              v-model:value="formData.response_data"
              theme="vs"
              language="json"
              :options="monacoOptions"
              @change="validateJSON"
              @mount="handleEditorMount"
            />
          </div>
        </n-form-item>

        <n-form-item label="规则描述" path="description">
          <n-input
            v-model:value="formData.description"
            type="textarea"
            placeholder="描述此 Mock 规则的用途"
            :rows="2"
          />
        </n-form-item>

        <n-form-item label="启用状态" path="enabled">
          <n-switch v-model:value="formData.enabled" />
        </n-form-item>
      </n-form>

      <template #footer>
        <n-space justify="end">
          <n-button @click="showModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleSubmit">保存</n-button>
        </n-space>
      </template>
    </n-modal>

    <!-- 模板库抽屉 -->
    <n-drawer v-model:show="showTemplateDrawer" width="600px" title="Mock 数据模板库"
>
      <n-space vertical :size="16">
        <n-input
          v-model:value="templateSearch"
          placeholder="搜索模板"
          clearable
        >
          <template #prefix>
            <the-icon icon="material-symbols:search" />
          </template>
        </n-input>

        <n-collapse>
          <n-collapse-item
            v-for="category in filteredTemplates"
            :key="category.name"
            :title="category.name"
          >
            <n-list>
              <n-list-item
                v-for="template in category.templates"
                :key="template.name"
              >
                <n-thing
                  :title="template.name"
                  :description="template.description"
                >
                  <template #header-extra>
                    <n-button size="small" type="primary" @click="applyTemplate(template)">应用</n-button>
                  </template>
                </n-thing>
              </n-list-item>
            </n-list>
          </n-collapse-item>
        </n-collapse>
      </n-space>
    </n-drawer>

    <!-- 数据统计抽屉 -->
    <n-drawer v-model:show="showStatsDrawer" width="700px" title="Mock 数据统计"
>
      <n-space vertical :size="24">
        <!-- 使用趋势图 -->
        <n-card title="24小时使用趋势" :bordered="false">
          <div class="chart-placeholder">
            <!-- 这里可以集成 ECharts -->
            <n-empty description="暂无数据" />
          </div>
        </n-card>

        <!-- 热门规则 -->
        <n-card title="热门 Mock 规则 Top 10" :bordered="false">
          <n-list>
            <n-list-item v-for="(rule, index) in hotRules" :key="rule.id">
              <n-space align="center">
                <n-tag :type="index < 3 ? 'error' : 'default'">{{ index + 1 }}</n-tag>
                <span>{{ rule.name }}</span>
                <n-tag type="success">{{ rule.hit_count }} 次命中</n-tag>
              </n-space>
            </n-list-item>
          </n-list>
        </n-card>

        <!-- 实时日志 -->
        <n-card title="实时请求日志" :bordered="false">
          <n-space vertical :size="8" style="max-height: 300px; overflow-y: auto">
            <n-alert
              v-for="log in requestLogs"
              :key="log.id"
              :type="log.type"
              :title="log.title"
              closable
            >
              {{ log.content }}
            </n-alert>
          </n-space>
        </n-card>
      </n-space>
    </n-drawer>

    <!-- AI 数据生成器 -->
    <n-modal
      v-model:show="showDataGenerator"
      title="AI 辅助生成 Mock 数据"
      preset="card"
      style="width: 600px"
    >
      <n-space vertical :size="16">
        <n-form-item label="描述你需要的 JSON 数据结构">
          <n-input
            v-model:value="aiPrompt"
            type="textarea"
            :rows="4"
            placeholder="例如：生成一个包含用户信息的列表，每个用户有id、name、email、avatar字段，需要10条数据"
          />
        </n-form-item>

        <n-space>
          <n-button type="primary" :loading="generating" @click="generateData">生成数据</n-button>
          <n-button @click="showDataGenerator = false">取消</n-button>
        </n-space>

        <n-divider v-if="generatedData" />

        <div v-if="generatedData" class="generated-preview"
>
          <label>生成结果预览：</label>
          <pre>{{ generatedData }}</pre>
          <n-space>
            <n-button type="success" @click="applyGeneratedData">应用到编辑器</n-button>
            <n-button @click="generateData">重新生成</n-button>
          </n-space>
        </div>
      </n-space>
    </n-modal>

    <!-- 导入对话框 -->
    <n-modal
      v-model:show="showImportDialog"
      title="导入 Mock 规则"
      preset="card"
      style="width: 600px"
      :mask-closable="false"
    >
      <n-space vertical :size="24">
        <!-- 文件上传 -->
        <n-form-item label="选择文件">
          <n-upload
            accept=".json"
            :max="1"
            :default-upload="false"
            @change="handleFileSelect"
            style="width: 100%"
          >
            <n-button block dashed>
              <template #icon>
                <the-icon icon="material-symbols:upload-file" />
              </template>
              {{ importFile ? '重新选择文件' : '点击或拖拽上传 JSON 文件' }}
            </n-button>
          </n-upload>
        </n-form-item>

        <!-- 格式选择 -->
        <n-form-item label="导入格式">
          <n-radio-group v-model:value="importFormat">
            <n-space>
              <n-radio value="auto">自动检测</n-radio>
              <n-radio value="json">标准 JSON</n-radio>
              <n-radio value="postman">Postman Collection</n-radio>
            </n-space>
          </n-radio-group>
        </n-form-item>

        <!-- 文件预览 -->
        <n-alert v-if="importPreview" type="info" :show-icon="false">
          <n-descriptions :column="1" size="small" label-placement="left">
            <n-descriptions-item label="文件名">{{ importPreview.name }}</n-descriptions-item>
            <n-descriptions-item label="文件大小">{{ importPreview.size }}</n-descriptions-item>
            <n-descriptions-item label="检测到格式">{{ importPreview.type }}</n-descriptions-item>
            <n-descriptions-item label="包含规则">{{ importPreview.count }} 条</n-descriptions-item>
          </n-descriptions>
        </n-alert>

        <!-- 操作按钮 -->
        <n-space justify="end">
          <n-button @click="showImportDialog = false">取消</n-button>
          <n-button type="primary" :loading="importLoading" :disabled="!importFile" @click="confirmImport">
            开始导入
          </n-button>
        </n-space>
      </n-space>
    </n-modal>

    <!-- 导出对话框 -->
    <n-modal
      v-model:show="showExportDialog"
      title="导出 Mock 规则"
      preset="card"
      style="width: 500px"
    >
      <n-space vertical :size="24">
        <n-alert type="info">
          当前共有 {{ globalStats.totalRules }} 条规则，其中 {{ globalStats.activeRules }} 条已启用
        </n-alert>

        <n-form-item label="导出格式">
          <n-radio-group v-model:value="exportFormat">
            <n-space vertical>
              <n-radio value="json">
                <n-space align="center">
                  <strong>标准 JSON 格式</strong>
                  <n-tag size="small" type="success">推荐</n-tag>
                </n-space>
                <div style="color: #999; font-size: 12px; margin-top: 4px">
                  适合备份和迁移，包含完整的规则信息
                </div>
              </n-radio>
              <n-radio value="postman">
                <strong>Postman Collection</strong>
                <div style="color: #999; font-size: 12px; margin-top: 4px">
                  可导入到 Postman 进行 API 测试
                </div>
              </n-radio>
            </n-space>
          </n-radio-group>
        </n-form-item>

        <n-space justify="end">
          <n-button @click="showExportDialog = false">取消</n-button>
          <n-button type="primary" :loading="exportLoading" @click="confirmExport">
            <template #icon>
              <the-icon icon="material-symbols:download" />
            </template>
            导出
          </n-button>
        </n-space>
      </n-space>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, h } from "vue";
import {
  NButton,
  NSpace,
  NSwitch,
  NTag,
  NInput,
  NInputNumber,
  NSelect,
  NForm,
  NFormItem,
  NFormItemGi,
  NDataTable,
  NPagination,
  NModal,
  NDrawer,
  NCard,
  NGrid,
  NGi,
  NDivider,
  NList,
  NListItem,
  NThing,
  NCollapse,
  NCollapseItem,
  NAlert,
  NEmpty,
  NUpload,
  NRadio,
  NRadioGroup,
  NDescriptions,
  NDescriptionsItem,
  NCollapseTransition,
  useMessage,
  useDialog,
} from "naive-ui";
import { VueMonacoEditor } from "@guolao/vue-monaco-editor";
import TheIcon from "@/components/icon/TheIcon.vue";
import { requestV2 } from "@/utils/http/v2-interceptors";

const message = useMessage();
const dialog = useDialog();

// 状态
const loading = ref(false);
const submitting = ref(false);
const toggling = ref(false);
const showModal = ref(false);
const showTemplateDrawer = ref(false);
const showStatsDrawer = ref(false);
const showDataGenerator = ref(false);
const isEditing = ref(false);
const mockEnabled = ref(false);
const jsonValid = ref(true);

// 搜索和分页
const searchText = ref("");
const searchMethod = ref(null);
const searchStatus = ref(null);
const templateSearch = ref("");
const pagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50, 100],
  showQuickJumper: true,
});

// 数据
const dataList = ref([]);
const hotRules = ref([]);
const requestLogs = ref([]);
const aiPrompt = ref("");
const generatedData = ref("");
const generatinng = ref(false);

// 批量操作
const selectedRowKeys = ref([]);
const showBatchToolbar = computed(() => selectedRowKeys.value.length > 0);
const batchOperating = ref(false);

// 统计数据
const stats = ref({
  totalRules: 0,
  activeRules: 0,
  todayHits: 0,
  savedRequests: 0,
});

// 全局统计数据（用于统计卡片，不受分页影响）
const globalStats = ref({
  totalRules: 0,
  activeRules: 0,
  todayHits: 0,
  savedRequests: 0,
});

// 编辑器实例
let monacoEditor = null;

// Monaco 编辑器配置
const monacoOptions = {
  automaticLayout: true,
  formatOnPaste: true,
  formatOnType: true,
  minimap: { enabled: false },
  scrollBeyondLastLine: false,
  fontSize: 14,
  lineNumbers: "on",
  roundedSelection: false,
  scrollbar: {
    vertical: "auto",
    horizontal: "auto",
  },
};

// 表单
const formRef = ref(null);
const formData = ref({
  name: "",
  url_pattern: "",
  method: "GET",
  response_status: 200,
  response_data: '{\n  "success": true,\n  "code": 200,\n  "message": "操作成功",\n  "data": {}\n}',
  delay: 0,
  priority: 0,
  enabled: true,
  description: "",
});

// 基础 URL
const baseUrl = computed(() => {
  return import.meta.env.VITE_API_BASE_URL || "/api/v2";
});

// 表单验证规则
const formRules = {
  name: [{ required: true, message: "请输入规则名称", trigger: "blur" }],
  url_pattern: [{ required: true, message: "请输入 URL 匹配路径", trigger: "blur" }],
  method: [{ required: true, message: "请选择请求方法", trigger: "change" }],
  response_status: [{ required: true, type: "number", message: "请输入响应状态码", trigger: "blur" }],
  response_data: [
    { required: true, message: "请输入响应数据", trigger: "blur" },
    {
      validator: (rule, value) => {
        try {
          JSON.parse(value);
          return true;
        } catch (e) {
          return false;
        }
      },
      message: "响应数据必须是有效的 JSON 格式",
      trigger: "blur",
    },
  ],
};

// 选项数据
const methodOptions = [
  { label: "GET", value: "GET" },
  { label: "POST", value: "POST" },
  { label: "PUT", value: "PUT" },
  { label: "DELETE", value: "DELETE" },
  { label: "PATCH", value: "PATCH" },
];

const statusOptions = [
  { label: "已启用", value: true },
  { label: "已禁用", value: false },
];

// Mock 模板数据
const mockTemplates = ref([
  {
    name: "常用 CRUD",
    templates: [
      {
        name: "分页列表查询",
        description: "标准的分页列表响应结构",
        data: {
          method: "GET",
          response_status: 200,
          response_data: JSON.stringify({
            success: true,
            code: 200,
            message: "查询成功",
            data: {
              items: [
                { id: 1, name: "示例数据1", status: "active", createTime: "2024-01-01" },
                { id: 2, name: "示例数据2", status: "inactive", createTime: "2024-01-02" },
              ],
              total: 100,
              page: 1,
              pageSize: 20,
            },
          }, null, 2),
        },
      },
      {
        name: "单条数据详情",
        description: "单条记录的详细信息",
        data: {
          method: "GET",
          response_status: 200,
          response_data: JSON.stringify({
            success: true,
            code: 200,
            message: "查询成功",
            data: {
              id: 1,
              name: "示例名称",
              description: "示例描述",
              status: "active",
              createTime: "2024-01-01 10:00:00",
              updateTime: "2024-01-02 15:30:00",
            },
          }, null, 2),
        },
      },
      {
        name: "创建成功响应",
        description: "新增操作的成功响应",
        data: {
          method: "POST",
          response_status: 201,
          response_data: JSON.stringify({
            success: true,
            code: 201,
            message: "创建成功",
            data: {
              id: 100,
              name: "新创建的数据",
              createTime: "2024-01-03 09:00:00",
            },
          }, null, 2),
        },
      },
      {
        name: "更新成功响应",
        description: "编辑操作的成功响应",
        data: {
          method: "PUT",
          response_status: 200,
          response_data: JSON.stringify({
            success: true,
            code: 200,
            message: "更新成功",
            data: {
              id: 1,
              name: "更新后的名称",
              updateTime: "2024-01-03 16:00:00",
            },
          }, null, 2),
        },
      },
      {
        name: "删除成功响应",
        description: "删除操作的成功响应",
        data: {
          method: "DELETE",
          response_status: 200,
          response_data: JSON.stringify({
            success: true,
            code: 200,
            message: "删除成功",
            data: null,
          }, null, 2),
        },
      },
    ],
  },
  {
    name: "用户认证",
    templates: [
      {
        name: "登录成功",
        description: "用户登录成功响应",
        data: {
          method: "POST",
          response_status: 200,
          response_data: JSON.stringify({
            success: true,
            code: 200,
            message: "登录成功",
            data: {
              token: "eyJhbGciOiJIUzI1NiIs...",
              user: {
                id: 1,
                username: "admin",
                nickname: "管理员",
                avatar: "https://example.com/avatar.jpg",
                roles: ["admin", "user"],
              },
            },
          }, null, 2),
        },
      },
      {
        name: "登录失败",
        description: "用户名或密码错误",
        data: {
          method: "POST",
          response_status: 401,
          response_data: JSON.stringify({
            success: false,
            code: 401,
            message: "用户名或密码错误",
            data: null,
          }, null, 2),
        },
      },
      {
        name: "获取用户信息",
        description: "当前登录用户信息",
        data: {
          method: "GET",
          response_status: 200,
          response_data: JSON.stringify({
            success: true,
            code: 200,
            message: "获取成功",
            data: {
              id: 1,
              username: "admin",
              nickname: "管理员",
              email: "admin@example.com",
              phone: "13800138000",
              avatar: "https://example.com/avatar.jpg",
              roles: ["admin"],
              permissions: ["user:read", "user:write"],
            },
          }, null, 2),
        },
      },
    ],
  },
  {
    name: "错误场景",
    templates: [
      {
        name: "400 参数错误",
        description: "请求参数校验失败",
        data: {
          method: "POST",
          response_status: 400,
          response_data: JSON.stringify({
            success: false,
            code: 400,
            message: "请求参数错误",
            data: {
              errors: [
                { field: "name", message: "名称不能为空" },
                { field: "email", message: "邮箱格式不正确" },
              ],
            },
          }, null, 2),
        },
      },
      {
        name: "403 权限不足",
        description: "无权限访问",
        data: {
          method: "GET",
          response_status: 403,
          response_data: JSON.stringify({
            success: false,
            code: 403,
            message: "无权访问此资源",
            data: null,
          }, null, 2),
        },
      },
      {
        name: "404 资源不存在",
        description: "请求的资源不存在",
        data: {
          method: "GET",
          response_status: 404,
          response_data: JSON.stringify({
            success: false,
            code: 404,
            message: "资源不存在",
            data: null,
          }, null, 2),
        },
      },
      {
        name: "500 服务器错误",
        description: "服务器内部错误",
        data: {
          method: "GET",
          response_status: 500,
          response_data: JSON.stringify({
            success: false,
            code: 500,
            message: "服务器内部错误",
            data: null,
          }, null, 2),
        },
      },
    ],
  },
]);

// 表格列配置
const columns = [
  { title: "ID", key: "id", width: 60, align: "center", fixed: "left" },
  {
    title: "规则名称",
    key: "name",
    width: 220,
    fixed: "left",
    ellipsis: { tooltip: true },
  },
  {
    title: "URL 匹配路径",
    key: "url_pattern",
    width: 500,
    ellipsis: { tooltip: true },
  },
  {
    title: "方法",
    key: "method",
    width: 80,
    align: "center",
    render: (row) => {
      const typeMap = { GET: "info", POST: "success", PUT: "warning", DELETE: "error", PATCH: "default" };
      return h(NTag, { type: typeMap[row.method] || "default", size: "small" }, { default: () => row.method });
    },
  },
  { title: "状态码", key: "response_status", width: 80, align: "center" },
  { title: "延迟(ms)", key: "delay", width: 90, align: "center" },
  { title: "命中次数", key: "hit_count", width: 90, align: "center" },
  {
    title: "状态",
    key: "enabled",
    width: 80,
    align: "center",
    render: (row) => h(NSwitch, { value: row.enabled, onUpdateValue: () => handleToggleStatus(row) }),
  },
  {
    title: "操作",
    key: "actions",
    width: 200,
    align: "center",
    fixed: "right",
    render: (row) => {
      return h(NSpace, { justify: "center" }, {
        default: () => [
          h(NButton, { size: "small", type: "primary", text: true, onClick: () => handleEdit(row) }, { default: () => "编辑" }),
          h(NButton, { size: "small", type: "info", text: true, onClick: () => handleTest(row) }, { default: () => "测试" }),
          h(NButton, { size: "small", type: "error", text: true, onClick: () => handleDelete(row) }, { default: () => "删除" }),
        ],
      });
    },
  },
];

// 计算属性
const filteredData = computed(() => {
  return dataList.value;
});

const filteredTemplates = computed(() => {
  if (!templateSearch.value) return mockTemplates.value;
  const search = templateSearch.value.toLowerCase();
  return mockTemplates.value
    .map((cat) => ({
      ...cat,
      templates: cat.templates.filter(
        (t) => t.name.toLowerCase().includes(search) || t.description.toLowerCase().includes(search)
      ),
    }))
    .filter((cat) => cat.templates.length > 0);
});

// 方法
const loadData = async () => {
  loading.value = true;
  try {
    // 构建请求参数，只传递有值的参数
    const params = {
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
    };
    
    // 只在有值时添加参数
    if (searchText.value) {
      params.keyword = searchText.value;
    }
    if (searchMethod.value) {
      params.method = searchMethod.value;
    }
    if (searchStatus.value !== null && searchStatus.value !== undefined) {
      params.enabled = searchStatus.value;
    }
    
    const response = await requestV2.get("/mock-data", { params });
    if (response.success) {
      dataList.value = response.data.items || [];
      pagination.value.itemCount = response.data.total || 0;
      updateStats();
    }
  } catch (error) {
    console.error("加载数据失败:", error);
    message.error("加载数据失败");
  } finally {
    loading.value = false;
  }
};

const updateStats = () => {
  // 表格内的统计使用当前页数据
  stats.value.totalRules = dataList.value.length;
  stats.value.activeRules = dataList.value.filter((r) => r.enabled).length;
  stats.value.todayHits = dataList.value.reduce((sum, r) => sum + (r.hit_count || 0), 0);
  stats.value.savedRequests = stats.value.todayHits * 3;
};

// 加载全局统计数据（用于统计卡片）
const loadGlobalStats = async () => {
  try {
    // 使用专门的统计API获取准确数据
    const response = await requestV2.get("/mock-data/statistics/overview");
    if (response.success) {
      globalStats.value.totalRules = response.data.total_rules || 0;
      globalStats.value.activeRules = response.data.active_rules || 0;
      globalStats.value.todayHits = response.data.total_hits || 0;
      globalStats.value.savedRequests = globalStats.value.todayHits * 3;
    }
  } catch (error) {
    console.error("加载全局统计数据失败:", error);
    // 降级：使用列表API获取总数
    try {
      const response = await requestV2.get("/mock-data", {
        params: { page: 1, page_size: 1 },
      });
      if (response.success) {
        globalStats.value.totalRules = response.data.total || 0;
      }
    } catch (e) {
      console.error("降级获取统计失败:", e);
    }
  }
};

const checkMockStatus = () => {
  if (window.__mockInterceptor) {
    const stats = window.__mockInterceptor.getStats();
    mockEnabled.value = stats.enabled;
  }
};

const toggleMockMode = async () => {
  toggling.value = true;
  try {
    if (window.__mockInterceptor) {
      const newState = window.__mockInterceptor.toggle();
      mockEnabled.value = newState;
      message.success(newState ? "已切换到 Mock 模式" : "已切换到真实 API 模式");
    } else {
      message.error("Mock 拦截器未初始化");
      mockEnabled.value = false;
    }
  } catch (error) {
    console.error("切换失败:", error);
    message.error("切换失败");
  } finally {
    toggling.value = false;
  }
};

const handleSearch = () => {
  pagination.value.page = 1;
  loadData();
};

const handleReset = () => {
  searchText.value = "";
  searchMethod.value = null;
  searchStatus.value = null;
  handleSearch();
};

const handlePageChange = (page) => {
  pagination.value.page = page;
  loadData();
};

const handlePageSizeChange = (size) => {
  pagination.value.pageSize = size;
  pagination.value.page = 1;
  loadData();
};

const handleAdd = () => {
  isEditing.value = false;
  formData.value = {
    name: "",
    url_pattern: "",
    method: "GET",
    response_status: 200,
    response_data: '{\n  "success": true,\n  "code": 200,\n  "message": "操作成功",\n  "data": {}\n}',
    delay: 0,
    priority: 0,
    enabled: true,
    description: "",
  };
  showModal.value = true;
};

const handleEdit = (row) => {
  isEditing.value = true;
  // 处理 response_data，可能是字符串或对象
  let responseDataStr = "";
  if (typeof row.response_data === "string") {
    try {
      responseDataStr = JSON.stringify(JSON.parse(row.response_data), null, 2);
    } catch (e) {
      responseDataStr = row.response_data;
    }
  } else if (typeof row.response_data === "object" && row.response_data !== null) {
    responseDataStr = JSON.stringify(row.response_data, null, 2);
  }
  
  formData.value = {
    id: row.id,
    name: row.name,
    url_pattern: row.url_pattern,
    method: row.method,
    response_status: row.response_status,
    response_data: responseDataStr,
    delay: row.delay,
    priority: row.priority,
    enabled: row.enabled,
    description: row.description || "",
  };
  showModal.value = true;
};

const handleSubmit = async () => {
  try {
    await formRef.value?.validate();
  } catch (error) {
    return;
  }

  submitting.value = true;
  try {
    const data = {
      ...formData.value,
      response_data: JSON.stringify(JSON.parse(formData.value.response_data)),
    };

    let response;
    if (isEditing.value) {
      response = await requestV2.put(`/mock-data/${data.id}`, data);
    } else {
      response = await requestV2.post("/mock-data", data);
    }

    if (response.success) {
      message.success(isEditing.value ? "更新成功" : "创建成功");
      showModal.value = false;
      await loadData();
      if (window.__mockInterceptor) {
        await window.__mockInterceptor.reload();
      }
    } else {
      message.error(response.message || "操作失败");
    }
  } catch (error) {
    console.error("提交失败:", error);
    message.error("操作失败");
  } finally {
    submitting.value = false;
  }
};

const handleToggleStatus = async (row) => {
  try {
    const response = await requestV2.post(`/mock-data/${row.id}/toggle`, {
      enabled: !row.enabled,
    });
    if (response.success) {
      message.success("状态更新成功");
      await loadData();
      if (window.__mockInterceptor) {
        await window.__mockInterceptor.reload();
      }
    }
  } catch (error) {
    console.error("切换状态失败:", error);
    message.error("操作失败");
  }
};

const handleDelete = (row) => {
  dialog.warning({
    title: "确认删除",
    content: `确定要删除规则 "${row.name}" 吗？`,
    positiveText: "确定",
    negativeText: "取消",
    onPositiveClick: async () => {
      try {
        const response = await requestV2.delete(`/mock-data/${row.id}`);
        if (response.success) {
          message.success("删除成功");
          await loadData();
          if (window.__mockInterceptor) {
            await window.__mockInterceptor.reload();
          }
        }
      } catch (error) {
        console.error("删除失败:", error);
        message.error("删除失败");
      }
    },
  });
};

const handleTest = (row) => {
  // 处理 response_data，可能是字符串或对象
  let responseDataStr = "";
  if (typeof row.response_data === "string") {
    try {
      responseDataStr = JSON.stringify(JSON.parse(row.response_data), null, 2);
    } catch (e) {
      responseDataStr = row.response_data;
    }
  } else if (typeof row.response_data === "object" && row.response_data !== null) {
    responseDataStr = JSON.stringify(row.response_data, null, 2);
  }
  
  dialog.info({
    title: `测试 Mock 规则: ${row.name}`,
    content: () => {
      return h("div", [
        h("p", `请求方法: ${row.method}`),
        h("p", `URL 匹配: ${row.url_pattern}`),
        h("p", `响应状态: ${row.response_status}`),
        h("p", `延迟: ${row.delay}ms`),
        h("div", { style: "margin-top: 12px" }, [
          h("strong", "响应数据:"),
          h(
            "pre",
            { style: "background: #f5f5f5; padding: 12px; border-radius: 4px; overflow: auto; max-height: 300px; margin-top: 8px;" },
            responseDataStr
          ),
        ]),
      ]);
    },
    positiveText: "关闭",
  });
};

const handleEditorMount = (editor) => {
  monacoEditor = editor;
};

const validateJSON = () => {
  try {
    JSON.parse(formData.value.response_data);
    jsonValid.value = true;
  } catch (e) {
    jsonValid.value = false;
  }
};

const formatJSON = () => {
  try {
    const parsed = JSON.parse(formData.value.response_data);
    formData.value.response_data = JSON.stringify(parsed, null, 2);
    jsonValid.value = true;
    message.success("格式化成功");
  } catch (e) {
    message.error("JSON 格式错误，无法格式化");
  }
};

const compressJSON = () => {
  try {
    const parsed = JSON.parse(formData.value.response_data);
    formData.value.response_data = JSON.stringify(parsed);
    jsonValid.value = true;
    message.success("压缩成功");
  } catch (e) {
    message.error("JSON 格式错误，无法压缩");
  }
};

const applyTemplate = (template) => {
  if (!isEditing.value && !formData.value.name) {
    formData.value.name = template.name;
  }
  formData.value.method = template.data.method;
  formData.value.response_status = template.data.response_status;
  formData.value.response_data = template.data.response_data;
  showTemplateDrawer.value = false;
  message.success(`已应用模板: ${template.name}`);
};

const generateData = async () => {
  if (!aiPrompt.value.trim()) {
    message.warning("请输入数据描述");
    return;
  }

  generatinng.value = true;
  try {
    // 这里调用 AI 生成接口
    // const response = await requestV2.post("/ai/generate-mock", { prompt: aiPrompt.value });
    // 模拟生成
    await new Promise((resolve) => setTimeout(resolve, 2000));

    // 模拟生成的数据
    generatedData.value = JSON.stringify(
      {
        success: true,
        code: 200,
        message: "AI 生成的模拟数据",
        data: {
          items: Array.from({ length: 5 }, (_, i) => ({
            id: i + 1,
            name: `示例数据 ${i + 1}`,
            description: "由 AI 根据描述自动生成",
            status: i % 2 === 0 ? "active" : "inactive",
            createTime: new Date().toISOString(),
          })),
          total: 5,
        },
      },
      null,
      2
    );

    message.success("数据生成成功");
  } catch (error) {
    console.error("生成失败:", error);
    message.error("数据生成失败");
  } finally {
    generatinng.value = false;
  }
};

const applyGeneratedData = () => {
  formData.value.response_data = generatedData.value;
  showDataGenerator.value = false;
  message.success("已应用到编辑器");
};

// 导入导出相关状态
const showImportDialog = ref(false);
const showExportDialog = ref(false);
const importFile = ref(null);
const importFormat = ref("auto");
const importLoading = ref(false);
const exportFormat = ref("json");
const exportLoading = ref(false);
const importPreview = ref(null);

// 导入格式选项
const importFormatOptions = [
  { label: "自动检测", value: "auto" },
  { label: "标准 JSON", value: "json" },
  { label: "Postman Collection", value: "postman" }
];

// 导出格式选项
const exportFormatOptions = [
  { label: "标准 JSON 格式", value: "json" },
  { label: "Postman Collection", value: "postman" }
];

// 显示导入对话框
const showImport = () => {
  showImportDialog.value = true;
  importFile.value = null;
  importFormat.value = "auto";
  importPreview.value = null;
};

// 显示导出对话框
const showExport = () => {
  showExportDialog.value = true;
  exportFormat.value = "json";
};

// 处理文件选择
const handleFileSelect = (options) => {
  const file = options.file;
  if (file) {
    importFile.value = file;
    // 读取文件预览
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const content = JSON.parse(e.target.result);
        importPreview.value = {
          name: file.name,
          size: (file.size / 1024).toFixed(2) + " KB",
          type: content.info ? "Postman Collection" : "标准 JSON",
          count: content.item?.length || content.mocks?.length || 0
        };
      } catch (err) {
        message.error("文件格式错误，请上传有效的 JSON 文件");
        importFile.value = null;
        importPreview.value = null;
      }
    };
    reader.readAsText(file.file || file);
  }
};

// 确认导入
const confirmImport = async () => {
  if (!importFile.value) {
    message.warning("请选择要导入的文件");
    return;
  }

  importLoading.value = true;
  try {
    const reader = new FileReader();
    reader.onload = async (e) => {
      try {
        const content = JSON.parse(e.target.result);
        
        const response = await requestV2.post("/mock-data/import", content);
        
        if (response.success) {
          const { imported_count, failed_count, errors } = response.data;
          
          if (failed_count === 0) {
            message.success(`成功导入 ${imported_count} 条规则`);
          } else {
            message.warning(`导入完成：成功 ${imported_count} 条，失败 ${failed_count} 条`);
            if (errors && errors.length > 0) {
              console.warn("导入错误:", errors);
            }
          }
          
          showImportDialog.value = false;
          await loadData();
          
          // 重新加载Mock规则
          if (window.__mockInterceptor) {
            await window.__mockInterceptor.reload();
          }
        } else {
          message.error(response.message || "导入失败");
        }
      } catch (err) {
        console.error("导入失败:", err);
        message.error("导入失败：" + err.message);
      } finally {
        importLoading.value = false;
      }
    };
    reader.readAsText(importFile.value.file || importFile.value);
  } catch (error) {
    console.error("导入失败:", error);
    message.error("导入失败");
    importLoading.value = false;
  }
};

// 确认导出
const confirmExport = async () => {
  exportLoading.value = true;
  try {
    const response = await requestV2.get("/mock-data/export/all", {
      params: { format: exportFormat.value }
    });
    
    if (response.success) {
      const data = response.data;
      const blob = new Blob([JSON.stringify(data, null, 2)], { 
        type: "application/json" 
      });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      
      const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, "-");
      const filename = exportFormat.value === "postman" 
        ? `mock-rules-postman-${timestamp}.json`
        : `mock-rules-${timestamp}.json`;
      
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
      
      const count = exportFormat.value === "postman" 
        ? (data.item?.length || 0)
        : (data.mocks?.length || 0);
      
      message.success(`成功导出 ${count} 条规则`);
      showExportDialog.value = false;
    } else {
      message.error(response.message || "导出失败");
    }
  } catch (error) {
    console.error("导出失败:", error);
    message.error("导出失败");
  } finally {
    exportLoading.value = false;
  }
};

// 原有的导入导出按钮处理（现在分别调用showImport和showExport）
const handleImportExport = () => {
  // 这个方法保留但不使用，按钮已改为分别调用 showImport 和 showExport
  showImport();
};

// ========== 批量操作 ==========

// 选择变化
const handleSelectionChange = (keys) => {
  selectedRowKeys.value = keys;
};

// 取消选择
const clearSelection = () => {
  selectedRowKeys.value = [];
};

// 批量启用
const batchEnable = async () => {
  if (selectedRowKeys.value.length === 0) {
    message.warning("请先选择要启用的规则");
    return;
  }

  batchOperating.value = true;
  try {
    const response = await requestV2.post("/mock-data/batch/enable", {
      ids: selectedRowKeys.value,
      enabled: true,
    });

    if (response.success) {
      message.success(`成功启用 ${selectedRowKeys.value.length} 条规则`);
      selectedRowKeys.value = [];
      await loadData();
      if (window.__mockInterceptor) {
        await window.__mockInterceptor.reload();
      }
    } else {
      message.error(response.message || "批量启用失败");
    }
  } catch (error) {
    console.error("批量启用失败:", error);
    message.error("批量启用失败");
  } finally {
    batchOperating.value = false;
  }
};

// 批量禁用
const batchDisable = async () => {
  if (selectedRowKeys.value.length === 0) {
    message.warning("请先选择要禁用的规则");
    return;
  }

  batchOperating.value = true;
  try {
    const response = await requestV2.post("/mock-data/batch/enable", {
      ids: selectedRowKeys.value,
      enabled: false,
    });

    if (response.success) {
      message.success(`成功禁用 ${selectedRowKeys.value.length} 条规则`);
      selectedRowKeys.value = [];
      await loadData();
      if (window.__mockInterceptor) {
        await window.__mockInterceptor.reload();
      }
    } else {
      message.error(response.message || "批量禁用失败");
    }
  } catch (error) {
    console.error("批量禁用失败:", error);
    message.error("批量禁用失败");
  } finally {
    batchOperating.value = false;
  }
};

// 批量删除
const batchDelete = () => {
  if (selectedRowKeys.value.length === 0) {
    message.warning("请先选择要删除的规则");
    return;
  }

  dialog.warning({
    title: "确认批量删除",
    content: `确定要删除选中的 ${selectedRowKeys.value.length} 条规则吗？此操作不可恢复！`,
    positiveText: "确定删除",
    negativeText: "取消",
    positiveButtonProps: { type: "error" },
    onPositiveClick: async () => {
      batchOperating.value = true;
      try {
        const response = await requestV2.post("/mock-data/batch/delete", {
          ids: selectedRowKeys.value,
        });

        if (response.success) {
          message.success(`成功删除 ${selectedRowKeys.value.length} 条规则`);
          selectedRowKeys.value = [];
          await loadData();
          if (window.__mockInterceptor) {
            await window.__mockInterceptor.reload();
          }
        } else {
          message.error(response.message || "批量删除失败");
        }
      } catch (error) {
        console.error("批量删除失败:", error);
        message.error("批量删除失败");
      } finally {
        batchOperating.value = false;
      }
    },
  });
};

// 全选当前页
const selectAllCurrentPage = () => {
  selectedRowKeys.value = dataList.value.map((item) => item.id);
  message.info(`已选中当前页 ${selectedRowKeys.value.length} 条规则`);
};

onMounted(() => {
  loadData();
  loadGlobalStats();
  checkMockStatus();
});
</script>

<style scoped lang="scss">
.mock-data-container {
  padding: 24px;
  background: var(--background-color-light, #fafafa);
  min-height: 100vh;

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    flex-wrap: wrap;
    gap: 16px;

    .header-left {
      .page-title {
        font-size: 28px;
        font-weight: 700;
        color: var(--text-color-primary, #262626);
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .page-description {
        color: var(--text-color-secondary, #595959);
        font-size: 16px;
      }
    }

    .header-actions {
      display: flex;
      align-items: center;
      gap: 16px;
      flex-wrap: wrap;

      .mode-switcher {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 8px 16px;
        background: var(--background-color-base, #ffffff);
        border-radius: 8px;
        border: 1px solid var(--border-color-light, #e8e8e8);

        .mode-label {
          font-size: 14px;
          font-weight: 500;
          color: var(--text-color-secondary, #595959);
          transition: all 0.3s;

          &.active {
            color: var(--primary-color, #343434);
            font-weight: 600;
          }
        }
      }

      .action-btn {
        display: flex;
        align-items: center;
        gap: 6px;
      }
    }
  }

  .batch-toolbar {
    background: var(--primary-color-light, #e6f7ff);
    border: 1px solid var(--primary-color-hover, #91d5ff);
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 16px;
  }

  .stats-overview {
    margin-bottom: 24px;

    .stat-card {
      .stat-content {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 8px;

        .stat-icon {
          color: var(--text-color-secondary, #595959);

          &.active {
            color: var(--success-color, #52c41a);
          }
        }

        .stat-info {
          .stat-value {
            font-size: 28px;
            font-weight: 700;
            color: var(--text-color-primary, #262626);
            line-height: 1.2;
          }

          .stat-label {
            font-size: 14px;
            color: var(--text-color-secondary, #595959);
          }
        }
      }
    }
  }

  .filter-card {
    :deep(.n-card__content) {
      padding: 20px;
    }
  }

  .mock-modal {
    .mock-form {
      .json-editor-item {
        .json-editor-toolbar {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;
          padding: 8px 12px;
          background: var(--background-color-light, #fafafa);
          border-radius: 6px;
          border: 1px solid var(--border-color-light, #e8e8e8);
        }

        .monaco-editor-wrapper {
          border: 1px solid var(--border-color-light, #e8e8e8);
          border-radius: 6px;
          overflow: hidden;
          height: 450px;
        }
      }
    }
  }

  .generated-preview {
    background: var(--background-color-light, #fafafa);
    padding: 16px;
    border-radius: 8px;
    border: 1px solid var(--border-color-light, #e8e8e8);

    label {
      display: block;
      font-weight: 500;
      margin-bottom: 8px;
      color: var(--text-color-primary, #262626);
    }

    pre {
      background: #fff;
      padding: 12px;
      border-radius: 4px;
      border: 1px solid var(--border-color-light, #e8e8e8);
      max-height: 200px;
      overflow: auto;
      font-size: 13px;
      margin-bottom: 12px;
    }
  }
}

@media (max-width: 768px) {
  .mock-data-container {
    padding: 16px;

    .page-header {
      flex-direction: column;

      .header-actions {
        width: 100%;

        .mode-switcher {
          width: 100%;
          justify-content: center;
        }
      }
    }
  }
}
</style>