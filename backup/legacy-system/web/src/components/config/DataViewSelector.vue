<template>
  <div class="data-view-selector">
    <!-- 数据来源类型 -->
    <n-form-item label="数据来源" label-placement="left">
      <n-radio-group
        v-model:value="localConfig.dataSourceType"
        @update:value="handleTypeChange"
      >
        <n-space>
          <n-radio value="auto">
            <span class="radio-label">自动匹配</span>
            <n-tooltip>
              <template #trigger>
                <n-icon size="14" class="help-icon"
                  ><QuestionCircleOutlined
                /></n-icon>
              </template>
              根据设备分类自动匹配对应的数据视图
            </n-tooltip>
          </n-radio>
          <n-radio value="manual">
            <span class="radio-label">手动选择</span>
          </n-radio>
          <n-radio value="none">
            <span class="radio-label">不使用</span>
          </n-radio>
        </n-space>
      </n-radio-group>
    </n-form-item>

    <!-- 手动选择模式 -->
    <template v-if="localConfig.dataSourceType === 'manual'">
      <n-form-item label="数据视图" label-placement="left">
        <n-select
          v-model:value="localConfig.viewCode"
          :options="viewOptions"
          :loading="loading"
          placeholder="选择数据视图"
          clearable
          filterable
          @update:value="handleViewChange"
        />
      </n-form-item>

      <!-- 视图预览 -->
      <n-collapse-transition :show="!!selectedView">
        <div class="view-preview">
          <div class="preview-header">
            <span class="preview-title">视图字段</span>
            <n-tag :type="getViewTypeTag(selectedView?.view_type)" size="small">
              {{ getViewTypeLabel(selectedView?.view_type) }}
            </n-tag>
          </div>
          <div class="preview-fields">
            <n-tag
              v-for="field in selectedView?.field_mappings"
              :key="field.field_name"
              size="small"
              :type="getFieldSourceTag(field.data_source)"
            >
              {{ field.field_alias || field.field_name }}
            </n-tag>
          </div>
        </div>
      </n-collapse-transition>

      <!-- 字段绑定配置 -->
      <n-form-item
        v-if="localConfig.viewCode && showFieldBindings"
        label="字段绑定"
        label-placement="top"
      >
        <div class="field-bindings">
          <div
            v-for="(binding, index) in localConfig.fieldBindings"
            :key="index"
            class="binding-row"
          >
            <n-select
              v-model:value="binding.componentProp"
              :options="componentPropOptions"
              placeholder="组件属性"
              size="small"
              style="width: 140px"
            />
            <span class="binding-arrow">←</span>
            <n-select
              v-model:value="binding.viewField"
              :options="viewFieldOptions"
              placeholder="视图字段"
              size="small"
              style="width: 140px"
            />
            <n-button text size="small" @click="removeBinding(index)">
              <n-icon><CloseOutlined /></n-icon>
            </n-button>
          </div>
          <n-button
            dashed
            size="small"
            class="add-binding-btn"
            @click="addBinding"
          >
            <n-icon><PlusOutlined /></n-icon>
            添加绑定
          </n-button>
        </div>
      </n-form-item>
    </template>

    <!-- 自动匹配模式 -->
    <template v-if="localConfig.dataSourceType === 'auto'">
      <n-form-item label="匹配规则" label-placement="left">
        <n-input value="基于 device_type_code 自动匹配" disabled size="small" />
      </n-form-item>
      <n-form-item label="降级视图" label-placement="left">
        <n-select
          v-model:value="localConfig.fallbackViewCode"
          :options="viewOptions"
          :loading="loading"
          placeholder="无匹配时使用（可选）"
          clearable
          size="small"
        />
      </n-form-item>
    </template>

    <!-- 刷新配置 -->
    <n-form-item
      v-if="localConfig.dataSourceType !== 'none'"
      label="刷新间隔"
      label-placement="left"
    >
      <n-input-number
        v-model:value="localConfig.refreshInterval"
        :min="0"
        :max="3600"
        :step="5"
        placeholder="0"
        size="small"
        style="width: 120px"
      >
        <template #suffix>秒</template>
      </n-input-number>
      <span class="refresh-hint">0 表示不自动刷新</span>
    </n-form-item>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, reactive } from "vue";
import {
  NFormItem,
  NRadioGroup,
  NRadio,
  NSpace,
  NSelect,
  NInputNumber,
  NButton,
  NIcon,
  NTag,
  NTooltip,
  NInput,
  NCollapseTransition,
} from "naive-ui";
import {
  HelpCircleOutline as QuestionCircleOutlined,
  CloseOutline as CloseOutlined,
  AddOutline as PlusOutlined,
} from "@vicons/ionicons5";
import { dataViewApi } from "@/api/v2/data-view";

const props = defineProps({
  /** 配置值 */
  modelValue: {
    type: Object,
    default: () => ({
      dataSourceType: "auto",
      viewCode: null,
      fallbackViewCode: null,
      refreshInterval: 0,
      fieldBindings: [],
    }),
  },
  /** 组件可绑定的属性列表 */
  componentProps: {
    type: Array,
    default: () => [],
  },
  /** 是否显示字段绑定配置 */
  showFieldBindings: {
    type: Boolean,
    default: true,
  },
  /** 设备分类过滤 */
  deviceTypeCode: {
    type: String,
    default: null,
  },
});

const emit = defineEmits(["update:modelValue", "change"]);

// 本地配置状态
const localConfig = reactive({
  dataSourceType: "auto",
  viewCode: null,
  fallbackViewCode: null,
  refreshInterval: 0,
  fieldBindings: [],
});

// 视图列表
const viewList = ref([]);
const loading = ref(false);

// 当前选中的视图详情
const selectedView = computed(() =>
  viewList.value.find((v) => v.view_code === localConfig.viewCode)
);

// 视图选项
const viewOptions = computed(() =>
  viewList.value.map((v) => ({
    label: `${v.view_name} (${v.view_code})`,
    value: v.view_code,
  }))
);

// 视图字段选项
const viewFieldOptions = computed(() => {
  return (
    selectedView.value?.field_mappings?.map((f) => ({
      label: f.field_alias || f.field_name,
      value: f.field_name,
    })) || []
  );
});

// 组件属性选项
const componentPropOptions = computed(() =>
  props.componentProps.map((p) => ({
    label: p.label || p.name,
    value: p.name,
  }))
);

// 加载视图列表
async function loadViews() {
  loading.value = true;
  try {
    const params = {};
    if (props.deviceTypeCode) {
      params.device_type_code = props.deviceTypeCode;
    }
    const res = await dataViewApi.getDataViewList(params);
    viewList.value = res.data || [];
  } catch (err) {
    console.error("加载数据视图列表失败:", err);
  } finally {
    loading.value = false;
  }
}

// 处理类型变化
function handleTypeChange(type) {
  if (type === "none") {
    localConfig.viewCode = null;
    localConfig.fieldBindings = [];
  }
  emitChange();
}

// 处理视图变化
function handleViewChange() {
  // 清空字段绑定
  localConfig.fieldBindings = [];
  emitChange();
}

// 添加字段绑定
function addBinding() {
  localConfig.fieldBindings.push({
    componentProp: null,
    viewField: null,
  });
}

// 删除字段绑定
function removeBinding(index) {
  localConfig.fieldBindings.splice(index, 1);
  emitChange();
}

// 发送变更事件
function emitChange() {
  const value = { ...localConfig };
  emit("update:modelValue", value);
  emit("change", value);
}

// 获取视图类型标签
function getViewTypeTag(type) {
  const map = {
    simple: "success",
    composite: "info",
    computed: "warning",
  };
  return map[type] || "default";
}

function getViewTypeLabel(type) {
  const map = {
    simple: "简单视图",
    composite: "组合视图",
    computed: "计算视图",
  };
  return map[type] || type;
}

// 获取字段来源标签
function getFieldSourceTag(source) {
  const map = {
    tdengine: "info",
    postgresql: "success",
    computed: "warning",
  };
  return map[source] || "default";
}

// 初始化本地状态
function initLocalConfig() {
  Object.assign(localConfig, {
    dataSourceType: props.modelValue.dataSourceType || "auto",
    viewCode: props.modelValue.viewCode || null,
    fallbackViewCode: props.modelValue.fallbackViewCode || null,
    refreshInterval: props.modelValue.refreshInterval || 0,
    fieldBindings: props.modelValue.fieldBindings || [],
  });
}

// 监听外部值变化
watch(() => props.modelValue, initLocalConfig, { deep: true });

// 监听本地配置变化
watch(localConfig, emitChange, { deep: true });

// 监听设备分类变化
watch(() => props.deviceTypeCode, loadViews);

onMounted(() => {
  initLocalConfig();
  loadViews();
});
</script>

<style scoped>
.data-view-selector {
  padding: 8px 0;
}

.radio-label {
  margin-right: 4px;
}

.help-icon {
  color: var(--n-text-color-3);
  cursor: help;
  vertical-align: middle;
}

.view-preview {
  background: var(--n-color-embedded);
  border-radius: 6px;
  padding: 12px;
  margin-bottom: 16px;
}

.preview-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.preview-title {
  font-size: 12px;
  color: var(--n-text-color-3);
}

.preview-fields {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.field-bindings {
  width: 100%;
}

.binding-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.binding-arrow {
  color: var(--n-text-color-3);
  font-size: 12px;
}

.add-binding-btn {
  width: 100%;
}

.refresh-hint {
  font-size: 12px;
  color: var(--n-text-color-3);
  margin-left: 8px;
}
</style>
