<template>
  <div class="data-view-config">
    <!-- 查询条件 -->
    <n-card :bordered="false" class="mb-4">
      <n-space>
        <n-input
          v-model:value="queryParams.keyword"
          placeholder="搜索视图名称或编码"
          clearable
          style="width: 250px"
        >
          <template #prefix>
            <n-icon :component="SearchOutline" />
          </template>
        </n-input>

        <n-select
          v-model:value="queryParams.device_type_code"
          placeholder="选择设备分类"
          clearable
          filterable
          style="width: 200px"
          :options="deviceTypeOptions"
        />

        <n-select
          v-model:value="queryParams.view_type"
          placeholder="选择视图类型"
          clearable
          style="width: 150px"
          :options="viewTypeOptions"
        />

        <n-select
          v-model:value="queryParams.is_active"
          placeholder="状态"
          clearable
          style="width: 120px"
          :options="statusOptions"
        />

        <n-button type="primary" @click="handleQuery">
          <template #icon>
            <n-icon :component="SearchOutline" />
          </template>
          查询
        </n-button>

        <n-button @click="handleReset">
          <template #icon>
            <n-icon :component="RefreshOutline" />
          </template>
          重置
        </n-button>

        <n-button type="success" @click="handleCreate">
          <template #icon>
            <n-icon :component="AddOutline" />
          </template>
          新建视图
        </n-button>
      </n-space>
    </n-card>

    <!-- 数据视图列表 -->
    <n-card :bordered="false">
      <n-data-table
        remote
        :columns="columns"
        :data="viewList"
        :loading="loading"
        :pagination="pagination"
        :row-key="(row) => row.id"
      />
    </n-card>

    <!-- 新建/编辑对话框 -->
    <n-modal
      v-model:show="showModal"
      :title="modalTitle"
      preset="card"
      style="width: 1000px"
      :segmented="{ content: 'soft', footer: 'soft' }"
    >
      <n-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-placement="left"
        label-width="120px"
      >
        <n-grid :cols="2" :x-gap="24">
          <n-gi>
            <n-form-item label="视图名称" path="view_name">
              <n-input
                v-model:value="formData.view_name"
                placeholder="请输入视图名称"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="视图编码" path="view_code">
              <n-input
                v-model:value="formData.view_code"
                placeholder="请输入视图编码（唯一标识）"
                :disabled="!!formData.id"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="设备分类" path="device_type_code">
              <n-select
                v-model:value="formData.device_type_code"
                placeholder="选择设备分类（可选）"
                clearable
                filterable
                :options="deviceTypeOptions"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="视图类型" path="view_type">
              <n-select
                v-model:value="formData.view_type"
                placeholder="选择视图类型"
                :options="viewTypeOptions"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="启用缓存" path="cache_enabled">
              <n-switch v-model:value="formData.cache_enabled" />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="缓存时间(秒)" path="cache_ttl">
              <n-input-number
                v-model:value="formData.cache_ttl"
                :min="0"
                :max="86400"
                :disabled="!formData.cache_enabled"
                style="width: 100%"
              />
            </n-form-item>
          </n-gi>
          <n-gi :span="2">
            <n-form-item label="视图描述" path="description">
              <n-input
                v-model:value="formData.description"
                type="textarea"
                placeholder="请输入视图描述"
                :rows="2"
              />
            </n-form-item>
          </n-gi>
        </n-grid>
      </n-form>

      <!-- 字段映射配置 - 移到 n-form 外面避免递归更新 -->
      <n-divider>字段映射配置</n-divider>
      <FieldMappingEditor v-model="fieldMappings" />

      <!-- 组件绑定配置 -->
      <n-divider>组件绑定配置</n-divider>
      <ComponentBindingEditor
        v-model:value="componentBindings"
        :view-fields="fieldMappings"
      />

      <template #footer>
        <n-space justify="end">
          <n-button @click="showModal = false">取消</n-button>
          <n-button type="primary" :loading="saving" @click="handleSave"
            >保存</n-button
          >
        </n-space>
      </template>
    </n-modal>

    <!-- 预览对话框 -->
    <n-modal
      v-model:show="showPreviewModal"
      title="视图预览"
      preset="card"
      style="width: 900px"
    >
      <n-tabs type="line" animated>
        <n-tab-pane name="basic" tab="基本信息">
          <n-descriptions bordered :column="2">
            <n-descriptions-item label="视图名称">{{
              previewData.view_name
            }}</n-descriptions-item>
            <n-descriptions-item label="视图编码">
              <n-tag :bordered="false">{{ previewData.view_code }}</n-tag>
            </n-descriptions-item>
            <n-descriptions-item label="设备分类">
              {{ previewData.device_type_code || "-" }}
            </n-descriptions-item>
            <n-descriptions-item label="视图类型">
              <n-tag :type="getViewTypeTag(previewData.view_type).type">
                {{ getViewTypeTag(previewData.view_type).label }}
              </n-tag>
            </n-descriptions-item>
            <n-descriptions-item label="缓存状态">
              <n-tag :type="previewData.cache_enabled ? 'success' : 'default'">
                {{
                  previewData.cache_enabled
                    ? `已启用 (${previewData.cache_ttl}秒)`
                    : "未启用"
                }}
              </n-tag>
            </n-descriptions-item>
            <n-descriptions-item label="激活状态">
              <n-tag :type="previewData.is_active ? 'success' : 'error'">
                {{ previewData.is_active ? "已激活" : "已停用" }}
              </n-tag>
            </n-descriptions-item>
            <n-descriptions-item label="描述" :span="2">{{
              previewData.description || "-"
            }}</n-descriptions-item>
          </n-descriptions>
        </n-tab-pane>
        <n-tab-pane name="fields" tab="字段映射">
          <n-data-table
            :columns="previewFieldColumns"
            :data="previewData.field_mappings || []"
            :pagination="false"
            max-height="400"
            size="small"
          />
        </n-tab-pane>
        <n-tab-pane name="test" tab="查询测试">
          <n-space vertical>
            <n-input
              v-model:value="testDeviceCode"
              placeholder="输入设备编码进行测试查询"
              style="width: 300px"
            />
            <n-button
              type="primary"
              :loading="testLoading"
              @click="handleTestQuery"
            >
              执行查询
            </n-button>
            <n-card v-if="testResult" title="查询结果" size="small">
              <n-code
                :code="JSON.stringify(testResult, null, 2)"
                language="json"
                word-wrap
              />
            </n-card>
          </n-space>
        </n-tab-pane>
        <n-tab-pane name="json" tab="JSON结构">
          <n-code
            :code="JSON.stringify(previewData, null, 2)"
            language="json"
            word-wrap
          />
        </n-tab-pane>
      </n-tabs>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showPreviewModal = false">关闭</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, h, nextTick } from "vue";
import {
  NButton,
  NTag,
  NSpace,
  NSwitch,
  useMessage,
  useDialog,
  NDescriptions,
  NDescriptionsItem,
  NCode,
  NDataTable,
  NModal,
  NTabs,
  NTabPane,
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NInputNumber,
  NGrid,
  NGi,
  NDivider,
  NCard,
  NIcon,
} from "naive-ui";
import {
  SearchOutline,
  RefreshOutline,
  AddOutline,
  CreateOutline,
  TrashOutline,
  EyeOutline,
} from "@vicons/ionicons5";
import { dataViewApi } from "@/api/v2/data-view";
import { deviceTypeApi } from "@/api/device-shared";
import FieldMappingEditor from "./components/FieldMappingEditor.vue";
import ComponentBindingEditor from "./components/ComponentBindingEditor.vue";

const message = useMessage();
const dialog = useDialog();

// 查询参数
const queryParams = reactive({
  keyword: "",
  device_type_code: null,
  view_type: null,
  is_active: null,
});

// 数据
const viewList = ref([]);
const loading = ref(false);
const pagination = reactive({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50, 100],
  onChange: (page) => {
    pagination.page = page;
    fetchViewList();
  },
  onUpdatePageSize: (pageSize) => {
    pagination.pageSize = pageSize;
    pagination.page = 1;
    fetchViewList();
  },
});

// 选项
const deviceTypeOptions = ref([]);
const viewTypeOptions = [
  { label: "简单视图", value: "simple" },
  { label: "组合视图", value: "composite" },
  { label: "计算视图", value: "computed" },
];
const statusOptions = [
  { label: "已激活", value: true },
  { label: "已停用", value: false },
];

// 获取设备分类列表
const fetchDeviceTypes = async () => {
  try {
    const res = await deviceTypeApi.list({ limit: 100, is_active: true });
    const list = res.data?.items || res.data?.data || res.data || [];
    if (Array.isArray(list)) {
      deviceTypeOptions.value = list.map((item) => ({
        label: `${item.type_name} (${item.type_code})`,
        value: item.type_code,
      }));
    }
  } catch (error) {
    console.error("获取设备分类失败", error);
  }
};

// 表格列定义
const columns = [
  { title: "ID", key: "id", width: 80 },
  { title: "视图名称", key: "view_name", width: 180 },
  {
    title: "视图编码",
    key: "view_code",
    width: 180,
    render: (row) =>
      h(
        NTag,
        { bordered: false, size: "small" },
        { default: () => row.view_code }
      ),
  },
  { title: "设备分类", key: "device_type_code", width: 120 },
  {
    title: "视图类型",
    key: "view_type",
    width: 100,
    render: (row) => {
      const config = getViewTypeTag(row.view_type);
      return h(
        NTag,
        { type: config.type, size: "small" },
        { default: () => config.label }
      );
    },
  },
  { title: "字段数", key: "field_count", width: 80 },
  {
    title: "缓存",
    key: "cache_enabled",
    width: 80,
    render: (row) =>
      h(
        NTag,
        {
          type: row.cache_enabled ? "success" : "default",
          size: "small",
        },
        { default: () => (row.cache_enabled ? "启用" : "关闭") }
      ),
  },
  {
    title: "状态",
    key: "is_active",
    width: 80,
    render: (row) =>
      h(NSwitch, {
        value: row.is_active,
        onUpdateValue: (value) => handleToggleActive(row.view_code, value),
      }),
  },
  {
    title: "操作",
    key: "actions",
    width: 200,
    fixed: "right",
    render: (row) =>
      h(NSpace, null, {
        default: () => [
          h(
            NButton,
            {
              size: "small",
              type: "primary",
              onClick: () => handlePreview(row.view_code),
            },
            { default: () => "预览" }
          ),
          h(
            NButton,
            {
              size: "small",
              type: "info",
              onClick: () => handleEdit(row.view_code),
            },
            { default: () => "编辑" }
          ),
          h(
            NButton,
            {
              size: "small",
              type: "error",
              onClick: () => handleDelete(row.view_code),
            },
            { default: () => "删除" }
          ),
        ],
      }),
  },
];

// 预览字段列
const previewFieldColumns = [
  { title: "字段名称", key: "field_name", width: 120 },
  { title: "字段别名", key: "field_alias", width: 100 },
  { title: "字段类型", key: "field_type", width: 80 },
  {
    title: "数据源",
    key: "data_source",
    width: 100,
    render: (row) => {
      const typeMap = {
        tdengine: { label: "TDengine", type: "info" },
        postgresql: { label: "PostgreSQL", type: "success" },
        computed: { label: "计算字段", type: "warning" },
      };
      const config = typeMap[row.data_source] || {
        label: row.data_source,
        type: "default",
      };
      return h(
        NTag,
        { type: config.type, size: "small" },
        { default: () => config.label }
      );
    },
  },
  { title: "源表", key: "source_table", width: 120 },
  { title: "源字段", key: "source_field", width: 100 },
  { title: "排序", key: "sort_order", width: 60 },
];

// 表单相关
const showModal = ref(false);
const formRef = ref(null);
const saving = ref(false);

// 基础表单数据使用 reactive
const formData = reactive({
  id: null,
  view_name: "",
  view_code: "",
  description: "",
  device_type_code: null,
  view_type: "simple",
  cache_enabled: false,
  cache_ttl: 60,
  is_active: true,
});

// 数组字段单独管理
const fieldMappings = ref([]);
const componentBindings = ref([]);

const modalTitle = computed(() =>
  formData.id ? "编辑数据视图" : "新建数据视图"
);

const formRules = {
  view_name: [{ required: true, message: "请输入视图名称", trigger: "blur" }],
  view_code: [
    { required: true, message: "请输入视图编码", trigger: "blur" },
    {
      pattern: /^[a-zA-Z0-9_-]+$/,
      message: "视图编码只能包含字母、数字、下划线和连字符",
      trigger: "blur",
    },
  ],
  view_type: [{ required: true, message: "请选择视图类型", trigger: "change" }],
};

// 预览相关
const showPreviewModal = ref(false);
const previewData = ref({});
const testDeviceCode = ref("");
const testLoading = ref(false);
const testResult = ref(null);

// 方法
const fetchViewList = async () => {
  loading.value = true;
  try {
    const response = await dataViewApi.getViews({
      ...queryParams,
      page: pagination.page,
      page_size: pagination.pageSize,
    });

    if (response.success) {
      viewList.value = response.data || [];
      pagination.itemCount = response.meta?.total || response.total || 0;
    } else {
      message.error(response.message || "查询失败");
    }
  } catch (error) {
    message.error("查询失败：" + (error.message || "未知错误"));
  } finally {
    loading.value = false;
  }
};

const handleQuery = () => {
  pagination.page = 1;
  fetchViewList();
};

const handleReset = () => {
  queryParams.keyword = "";
  queryParams.device_type_code = null;
  queryParams.view_type = null;
  queryParams.is_active = null;
  handleQuery();
};

const handleCreate = () => {
  Object.assign(formData, {
    id: null,
    view_name: "",
    view_code: "",
    description: "",
    device_type_code: null,
    view_type: "simple",
    cache_enabled: false,
    cache_ttl: 60,
    is_active: true,
  });
  fieldMappings.value = [];
  componentBindings.value = [];
  showModal.value = true;
};

const handleEdit = async (viewCode) => {
  try {
    const response = await dataViewApi.getView(viewCode);
    console.log("[DataView] getView response:", response);
    if (response.success) {
      const view = response.data;
      console.log("[DataView] view data:", view);
      console.log("[DataView] field_mappings raw:", view.field_mappings);
      console.log(
        "[DataView] field_mappings type:",
        typeof view.field_mappings
      );
      console.log(
        "[DataView] field_mappings isArray:",
        Array.isArray(view.field_mappings)
      );

      // 先设置所有数据（在打开模态框之前）
      Object.assign(formData, {
        id: view.id,
        view_name: view.view_name,
        view_code: view.view_code,
        description: view.description,
        device_type_code: view.device_type_code,
        view_type: view.view_type,
        cache_enabled: view.cache_enabled,
        cache_ttl: view.cache_ttl,
        is_active: view.is_active,
      });

      // 设置数组字段（在打开模态框之前）
      // 使用更安全的深拷贝方式
      const mappings = view.field_mappings || [];
      const bindings = view.component_bindings || [];

      console.log("[DataView] mappings before copy:", mappings);
      console.log("[DataView] mappings length:", mappings.length);

      // 直接赋值数组（不使用 JSON 序列化）
      fieldMappings.value = [...mappings].map((m) => ({ ...m }));
      componentBindings.value = [...bindings].map((b) => ({
        ...b,
        field_mappings: b.field_mappings ? [...b.field_mappings] : [],
      }));

      console.log(
        "[DataView] fieldMappings.value after assignment:",
        fieldMappings.value
      );
      console.log(
        "[DataView] fieldMappings.value length:",
        fieldMappings.value.length
      );

      // 最后打开模态框
      showModal.value = true;
    } else {
      message.error(response.message || "获取视图详情失败");
    }
  } catch (error) {
    console.error("[DataView] handleEdit error:", error);
    message.error("获取视图详情失败：" + (error.message || "未知错误"));
  }
};

const handleDelete = (viewCode) => {
  dialog.warning({
    title: "确认删除",
    content: `确定要删除视图 "${viewCode}" 吗？此操作不可恢复。`,
    positiveText: "确定",
    negativeText: "取消",
    onPositiveClick: async () => {
      try {
        const response = await dataViewApi.deleteView(viewCode);
        if (response.success) {
          message.success("删除成功");
          fetchViewList();
        } else {
          message.error(response.message || "删除失败");
        }
      } catch (error) {
        message.error("删除失败：" + (error.message || "未知错误"));
      }
    },
  });
};

const handlePreview = async (viewCode) => {
  try {
    const response = await dataViewApi.getView(viewCode);
    if (response.success) {
      previewData.value = response.data;
      testDeviceCode.value = "";
      testResult.value = null;
      showPreviewModal.value = true;
    } else {
      message.error(response.message || "获取视图详情失败");
    }
  } catch (error) {
    message.error("获取视图详情失败：" + (error.message || "未知错误"));
  }
};

const handleTestQuery = async () => {
  if (!testDeviceCode.value) {
    message.warning("请输入设备编码");
    return;
  }

  testLoading.value = true;
  try {
    const response = await dataViewApi.query(
      previewData.value.view_code,
      testDeviceCode.value
    );
    if (response.success) {
      testResult.value = response.data;
    } else {
      message.error(response.message || "查询失败");
    }
  } catch (error) {
    message.error("查询失败：" + (error.message || "未知错误"));
  } finally {
    testLoading.value = false;
  }
};

const handleToggleActive = async (viewCode, value) => {
  try {
    const response = await dataViewApi.updateView(viewCode, {
      is_active: value,
    });
    if (response.success) {
      message.success(value ? "已激活" : "已停用");
      fetchViewList();
    } else {
      message.error(response.message || "操作失败");
      fetchViewList();
    }
  } catch (error) {
    message.error("操作失败：" + (error.message || "未知错误"));
    fetchViewList();
  }
};

const handleSave = async () => {
  try {
    await formRef.value?.validate();

    saving.value = true;

    const requestData = {
      view_name: formData.view_name,
      view_code: formData.view_code,
      description: formData.description,
      device_type_code: formData.device_type_code,
      view_type: formData.view_type,
      cache_enabled: formData.cache_enabled,
      cache_ttl: formData.cache_ttl,
      is_active: formData.is_active,
      field_mappings: fieldMappings.value,
      component_bindings: componentBindings.value,
    };

    const response = formData.id
      ? await dataViewApi.updateView(formData.view_code, requestData)
      : await dataViewApi.createView(requestData);

    if (response.success) {
      message.success(formData.id ? "更新成功" : "创建成功");
      showModal.value = false;
      fetchViewList();
    } else {
      message.error(response.message || "保存失败");
    }
  } catch (error) {
    if (error.errors) {
      message.error("请检查表单填写");
    } else {
      message.error("保存失败：" + (error.message || "未知错误"));
    }
  } finally {
    saving.value = false;
  }
};

const getViewTypeTag = (type) => {
  const typeMap = {
    simple: { label: "简单视图", type: "info" },
    composite: { label: "组合视图", type: "success" },
    computed: { label: "计算视图", type: "warning" },
  };
  return typeMap[type] || { label: type, type: "default" };
};

// 生命周期
onMounted(() => {
  fetchViewList();
  fetchDeviceTypes();
});
</script>

<style scoped>
.data-view-config {
  padding: 16px;
}

.mb-4 {
  margin-bottom: 16px;
}
</style>
