<template>
  <div class="field-mapping-editor">
    <n-space justify="space-between" class="mb-3">
      <n-text depth="3"
        >配置视图中的字段映射，支持 TDengine、PostgreSQL 和计算字段</n-text
      >
      <n-button type="primary" size="small" @click="handleAddField">
        <template #icon>
          <n-icon :component="AddOutline" />
        </template>
        添加字段
      </n-button>
    </n-space>

    <n-data-table
      :columns="columns"
      :data="modelValue"
      :pagination="false"
      :bordered="true"
      size="small"
      max-height="400"
    />

    <!-- 字段编辑对话框 -->
    <n-modal
      v-model:show="showFieldModal"
      :title="fieldModalTitle"
      preset="card"
      style="width: 700px"
    >
      <n-form
        ref="fieldFormRef"
        :model="fieldForm"
        :rules="fieldRules"
        label-placement="left"
        label-width="100px"
      >
        <n-grid :cols="2" :x-gap="16">
          <n-gi>
            <n-form-item label="字段名称" path="field_name">
              <n-input
                v-model:value="fieldForm.field_name"
                placeholder="英文标识，如 temperature"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="字段别名" path="field_alias">
              <n-input
                v-model:value="fieldForm.field_alias"
                placeholder="中文显示名，如 温度"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="字段类型" path="field_type">
              <n-select
                v-model:value="fieldForm.field_type"
                placeholder="选择字段类型"
                :options="fieldTypeOptions"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="数据源" path="data_source">
              <n-select
                v-model:value="fieldForm.data_source"
                placeholder="选择数据源类型"
                :options="dataSourceOptions"
                @update:value="handleDataSourceChange"
              />
            </n-form-item>
          </n-gi>
        </n-grid>

        <!-- TDengine / PostgreSQL 配置 -->
        <template v-if="fieldForm.data_source !== 'computed'">
          <n-grid :cols="2" :x-gap="16">
            <n-gi>
              <n-form-item label="源表名" path="source_table">
                <n-input
                  v-model:value="fieldForm.source_table"
                  placeholder="表名或超级表名"
                />
              </n-form-item>
            </n-gi>
            <n-gi>
              <n-form-item label="源字段名" path="source_field">
                <n-input
                  v-model:value="fieldForm.source_field"
                  placeholder="源字段名"
                />
              </n-form-item>
            </n-gi>
          </n-grid>

          <n-form-item
            v-if="fieldForm.data_source === 'postgresql'"
            label="关联条件"
            path="join_condition"
          >
            <n-input
              v-model:value="fieldForm.join_condition"
              placeholder="如: device_code = :device_code"
            />
          </n-form-item>

          <n-grid :cols="2" :x-gap="16">
            <n-gi>
              <n-form-item label="聚合类型" path="aggregation_type">
                <n-select
                  v-model:value="fieldForm.aggregation_type"
                  placeholder="选择聚合类型（可选）"
                  clearable
                  :options="aggregationTypeOptions"
                />
              </n-form-item>
            </n-gi>
            <n-gi>
              <n-form-item label="聚合范围" path="aggregation_scope">
                <n-select
                  v-model:value="fieldForm.aggregation_scope"
                  placeholder="选择聚合范围（可选）"
                  clearable
                  :options="aggregationScopeOptions"
                  :disabled="!fieldForm.aggregation_type"
                />
              </n-form-item>
            </n-gi>
          </n-grid>
        </template>

        <!-- 计算字段配置 -->
        <template v-if="fieldForm.data_source === 'computed'">
          <n-form-item label="计算表达式" path="compute_expression">
            <n-input
              v-model:value="fieldForm.compute_expression"
              type="textarea"
              placeholder="如: field_a + field_b 或 max(0, 100 - error_count * 5)"
              :rows="2"
            />
          </n-form-item>
          <n-form-item label="依赖字段" path="compute_dependencies">
            <n-dynamic-tags v-model:value="fieldForm.compute_dependencies" />
            <n-text depth="3" class="ml-2">输入依赖的字段名后按回车</n-text>
          </n-form-item>
        </template>

        <n-grid :cols="2" :x-gap="16">
          <n-gi>
            <n-form-item label="排序顺序" path="sort_order">
              <n-input-number
                v-model:value="fieldForm.sort_order"
                :min="0"
                style="width: 100%"
              />
            </n-form-item>
          </n-gi>
          <n-gi>
            <n-form-item label="是否激活" path="is_active">
              <n-switch v-model:value="fieldForm.is_active" />
            </n-form-item>
          </n-gi>
        </n-grid>

        <n-form-item label="显示配置" path="display_config">
          <n-space vertical style="width: 100%">
            <n-grid :cols="4" :x-gap="8">
              <n-gi>
                <n-input
                  v-model:value="displayConfig.icon"
                  placeholder="图标"
                  size="small"
                />
              </n-gi>
              <n-gi>
                <n-color-picker
                  v-model:value="displayConfig.color"
                  size="small"
                />
              </n-gi>
              <n-gi>
                <n-input
                  v-model:value="displayConfig.format"
                  placeholder="格式，如 0.00"
                  size="small"
                />
              </n-gi>
              <n-gi>
                <n-input
                  v-model:value="displayConfig.unit"
                  placeholder="单位，如 °C"
                  size="small"
                />
              </n-gi>
            </n-grid>
          </n-space>
        </n-form-item>
      </n-form>

      <template #footer>
        <n-space justify="end">
          <n-button @click="showFieldModal = false">取消</n-button>
          <n-button type="primary" @click="handleSaveField">确定</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, h, watch } from "vue";
import {
  NButton,
  NTag,
  NSpace,
  NSwitch,
  NIcon,
  NText,
  NDataTable,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NInputNumber,
  NGrid,
  NGi,
  NDynamicTags,
  NColorPicker,
} from "naive-ui";
import { AddOutline, CreateOutline, TrashOutline } from "@vicons/ionicons5";

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => [],
  },
});

// 调试：监听 modelValue 变化（移除 immediate 避免初始化时的空值问题）
watch(
  () => props.modelValue,
  (newVal, oldVal) => {
    console.log(
      "[FieldMappingEditor] modelValue changed:",
      newVal,
      "from:",
      oldVal
    );
  },
  { deep: true }
);

const emit = defineEmits(["update:modelValue"]);

// 选项
const fieldTypeOptions = [
  { label: "整数 (int)", value: "int" },
  { label: "浮点数 (float)", value: "float" },
  { label: "字符串 (string)", value: "string" },
  { label: "布尔值 (boolean)", value: "boolean" },
  { label: "时间戳 (timestamp)", value: "timestamp" },
  { label: "JSON", value: "json" },
];

const dataSourceOptions = [
  { label: "TDengine", value: "tdengine" },
  { label: "PostgreSQL", value: "postgresql" },
  { label: "计算字段", value: "computed" },
];

const aggregationTypeOptions = [
  { label: "求和 (SUM)", value: "sum" },
  { label: "平均值 (AVG)", value: "avg" },
  { label: "最大值 (MAX)", value: "max" },
  { label: "最小值 (MIN)", value: "min" },
  { label: "计数 (COUNT)", value: "count" },
  { label: "最新值 (LAST)", value: "last" },
  { label: "最早值 (FIRST)", value: "first" },
];

const aggregationScopeOptions = [
  { label: "直接子设备", value: "children" },
  { label: "所有后代", value: "all" },
];

// 表格列
const columns = [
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
  {
    title: "源表",
    key: "source_table",
    width: 100,
    ellipsis: { tooltip: true },
  },
  { title: "源字段", key: "source_field", width: 100 },
  { title: "排序", key: "sort_order", width: 60 },
  {
    title: "状态",
    key: "is_active",
    width: 60,
    render: (row) =>
      h(
        NTag,
        {
          type: row.is_active !== false ? "success" : "default",
          size: "small",
        },
        { default: () => (row.is_active !== false ? "启用" : "禁用") }
      ),
  },
  {
    title: "操作",
    key: "actions",
    width: 100,
    render: (row, index) =>
      h(
        NSpace,
        { size: "small" },
        {
          default: () => [
            h(
              NButton,
              {
                size: "tiny",
                type: "info",
                onClick: () => handleEditField(index),
              },
              { default: () => "编辑" }
            ),
            h(
              NButton,
              {
                size: "tiny",
                type: "error",
                onClick: () => handleDeleteField(index),
              },
              { default: () => "删除" }
            ),
          ],
        }
      ),
  },
];

// 字段编辑
const showFieldModal = ref(false);
const editingIndex = ref(-1);
const fieldFormRef = ref(null);

const fieldModalTitle = computed(() =>
  editingIndex.value >= 0 ? "编辑字段映射" : "添加字段映射"
);

const fieldForm = reactive({
  field_name: "",
  field_alias: "",
  field_type: "float",
  data_source: "tdengine",
  source_table: "",
  source_field: "",
  join_condition: "",
  compute_expression: "",
  compute_dependencies: [],
  aggregation_type: null,
  aggregation_scope: null,
  display_config: null,
  sort_order: 0,
  is_active: true,
});

const displayConfig = reactive({
  icon: "",
  color: "",
  format: "",
  unit: "",
});

const fieldRules = {
  field_name: [
    { required: true, message: "请输入字段名称", trigger: "blur" },
    {
      pattern: /^[a-zA-Z_][a-zA-Z0-9_]*$/,
      message: "字段名称只能包含字母、数字和下划线，且不能以数字开头",
      trigger: "blur",
    },
  ],
  data_source: [
    { required: true, message: "请选择数据源类型", trigger: "change" },
  ],
};

// 方法
const handleAddField = () => {
  editingIndex.value = -1;
  Object.assign(fieldForm, {
    field_name: "",
    field_alias: "",
    field_type: "float",
    data_source: "tdengine",
    source_table: "",
    source_field: "",
    join_condition: "",
    compute_expression: "",
    compute_dependencies: [],
    aggregation_type: null,
    aggregation_scope: null,
    display_config: null,
    sort_order: props.modelValue.length,
    is_active: true,
  });
  Object.assign(displayConfig, { icon: "", color: "", format: "", unit: "" });
  showFieldModal.value = true;
};

const handleEditField = (index) => {
  editingIndex.value = index;
  const field = props.modelValue[index];
  Object.assign(fieldForm, {
    ...field,
    compute_dependencies: field.compute_dependencies || [],
  });

  const dc = field.display_config || {};
  Object.assign(displayConfig, {
    icon: dc.icon || "",
    color: dc.color || "",
    format: dc.format || "",
    unit: dc.unit || "",
  });

  showFieldModal.value = true;
};

const handleDeleteField = (index) => {
  const newList = [...props.modelValue];
  newList.splice(index, 1);
  emit("update:modelValue", newList);
};

const handleDataSourceChange = (value) => {
  if (value === "computed") {
    fieldForm.source_table = "";
    fieldForm.source_field = "";
    fieldForm.join_condition = "";
    fieldForm.aggregation_type = null;
    fieldForm.aggregation_scope = null;
  } else {
    fieldForm.compute_expression = "";
    fieldForm.compute_dependencies = [];
  }
};

const handleSaveField = async () => {
  try {
    await fieldFormRef.value?.validate();

    // 构建显示配置
    const hasDisplayConfig =
      displayConfig.icon ||
      displayConfig.color ||
      displayConfig.format ||
      displayConfig.unit;
    const fieldData = {
      ...fieldForm,
      display_config: hasDisplayConfig ? { ...displayConfig } : null,
      compute_dependencies:
        fieldForm.data_source === "computed"
          ? fieldForm.compute_dependencies
          : null,
    };

    const newList = [...props.modelValue];
    if (editingIndex.value >= 0) {
      newList[editingIndex.value] = fieldData;
    } else {
      newList.push(fieldData);
    }

    emit("update:modelValue", newList);
    showFieldModal.value = false;
  } catch (error) {
    // 表单验证失败
  }
};
</script>

<style scoped>
.field-mapping-editor {
  width: 100%;
}

.mb-3 {
  margin-bottom: 12px;
}

.ml-2 {
  margin-left: 8px;
}
</style>
