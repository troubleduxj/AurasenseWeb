<template>
  <div class="component-binding-editor">
    <!-- 已绑定的组件列表 -->
    <n-card
      v-for="(binding, bindingIndex) in localBindings"
      :key="bindingIndex"
      size="small"
      class="binding-card"
    >
      <template #header>
        <n-space align="center">
          <n-icon size="18">
            <WidgetsOutlined />
          </n-icon>
          <span class="binding-title">{{
            getComponentName(binding.component_code)
          }}</span>
          <n-tag v-if="binding.is_default" type="success" size="small"
            >默认组件</n-tag
          >
        </n-space>
      </template>
      <template #header-extra>
        <n-space size="small">
          <n-button
            size="small"
            secondary
            :disabled="binding.is_default"
            @click="setDefault(bindingIndex)"
          >
            设为默认
          </n-button>
          <n-button
            size="small"
            type="error"
            secondary
            @click="removeBinding(bindingIndex)"
          >
            移除
          </n-button>
        </n-space>
      </template>

      <!-- 组件信息 -->
      <div class="component-info">
        <n-descriptions :column="3" size="small" bordered>
          <n-descriptions-item label="组件编码">
            <n-tag :bordered="false" size="small">{{
              binding.component_code
            }}</n-tag>
          </n-descriptions-item>
          <n-descriptions-item label="组件类型">
            {{ getComponentType(binding.component_code) }}
          </n-descriptions-item>
          <n-descriptions-item label="映射字段数">
            {{ binding.field_mappings?.length || 0 }}
          </n-descriptions-item>
        </n-descriptions>
      </div>

      <!-- 字段映射配置 -->
      <n-divider style="margin: 12px 0">字段映射</n-divider>

      <div class="field-mappings">
        <div
          v-for="(mapping, mappingIndex) in binding.field_mappings"
          :key="mappingIndex"
          class="mapping-row"
        >
          <n-select
            v-model:value="mapping.component_prop"
            :options="getComponentPropOptions(binding.component_code)"
            placeholder="选择组件属性"
            size="small"
            style="width: 180px"
            filterable
          />
          <span class="mapping-arrow">
            <n-icon size="16"><ArrowBackOutlined /></n-icon>
          </span>
          <n-select
            v-model:value="mapping.view_field"
            :options="viewFieldOptions"
            placeholder="选择视图字段"
            size="small"
            style="width: 180px"
            filterable
          />
          <n-button
            size="small"
            type="error"
            text
            @click="removeFieldMapping(bindingIndex, mappingIndex)"
          >
            <n-icon><CloseOutlined /></n-icon>
          </n-button>
        </div>

        <n-button
          dashed
          size="small"
          class="add-mapping-btn"
          @click="addFieldMapping(bindingIndex)"
        >
          <template #icon>
            <n-icon><AddOutlined /></n-icon>
          </template>
          添加字段映射
        </n-button>
      </div>
    </n-card>

    <!-- 空状态 -->
    <n-empty
      v-if="localBindings.length === 0"
      description="暂无组件绑定，请添加"
      class="empty-state"
    />

    <!-- 添加组件绑定 -->
    <n-card size="small" class="add-binding-card">
      <n-space align="center">
        <span class="add-label">添加组件绑定:</span>
        <n-select
          v-model:value="newComponentCode"
          :options="availableComponentOptions"
          placeholder="选择要绑定的组件"
          style="width: 280px"
          filterable
          :loading="componentsLoading"
        />
        <n-button
          type="primary"
          :disabled="!newComponentCode"
          @click="addBinding"
        >
          <template #icon>
            <n-icon><AddOutlined /></n-icon>
          </template>
          添加绑定
        </n-button>
      </n-space>
    </n-card>

    <!-- 快速映射提示 -->
    <n-alert v-if="localBindings.length > 0" type="info" class="tip-alert">
      <template #icon>
        <n-icon><InformationCircleOutlined /></n-icon>
      </template>
      提示：字段映射将组件属性与视图字段关联，组件在渲染时会自动从视图数据中获取对应字段的值。
    </n-alert>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from "vue";
import {
  NCard,
  NSpace,
  NButton,
  NTag,
  NSelect,
  NIcon,
  NDivider,
  NDescriptions,
  NDescriptionsItem,
  NEmpty,
  NAlert,
  useMessage,
} from "naive-ui";
import {
  AppsOutline as WidgetsOutlined,
  ArrowBackOutline as ArrowBackOutlined,
  AddOutline as AddOutlined,
  CloseOutline as CloseOutlined,
  InformationCircleOutline as InformationCircleOutlined,
} from "@vicons/ionicons5";
import { uiComponentApi } from "@/api/v2/ui-component";

const props = defineProps({
  /** 组件绑定配置 */
  value: {
    type: Array,
    default: () => [],
  },
  /** 视图字段列表 */
  viewFields: {
    type: Array,
    default: () => [],
  },
});

const emit = defineEmits(["update:value"]);
const message = useMessage();

// 本地状态
const localBindings = ref([]);
const newComponentCode = ref(null);
const componentsLoading = ref(false);
const componentList = ref([]);

// 视图字段选项
const viewFieldOptions = computed(() =>
  props.viewFields.map((f) => ({
    label: `${f.field_alias || f.field_name} (${f.field_name})`,
    value: f.field_name,
  }))
);

// 可用组件选项（排除已绑定的）
const availableComponentOptions = computed(() => {
  const boundCodes = localBindings.value.map((b) => b.component_code);
  return componentList.value
    .filter((c) => !boundCodes.includes(c.component_code))
    .map((c) => ({
      label: `${c.component_name} (${c.component_code})`,
      value: c.component_code,
    }));
});

// 获取组件名称
function getComponentName(code) {
  return (
    componentList.value.find((c) => c.component_code === code)
      ?.component_name || code
  );
}

// 获取组件类型
function getComponentType(code) {
  const typeMap = {
    card: "卡片组件",
    chart: "图表组件",
    table: "表格组件",
    form: "表单组件",
  };
  const type = componentList.value.find(
    (c) => c.component_code === code
  )?.component_type;
  return typeMap[type] || type || "未知";
}

// 获取组件属性选项
function getComponentPropOptions(code) {
  const comp = componentList.value.find((c) => c.component_code === code);
  return (
    comp?.bindable_props?.map((p) => ({
      label: `${p.label} (${p.name})`,
      value: p.name,
    })) || []
  );
}

// 添加组件绑定
function addBinding() {
  if (!newComponentCode.value) return;

  localBindings.value.push({
    component_code: newComponentCode.value,
    is_default: localBindings.value.length === 0,
    field_mappings: [],
  });

  newComponentCode.value = null;
  emitChange();
}

// 移除组件绑定
function removeBinding(index) {
  localBindings.value.splice(index, 1);

  // 如果删除的是默认组件，将第一个设为默认
  if (
    localBindings.value.length > 0 &&
    !localBindings.value.some((b) => b.is_default)
  ) {
    localBindings.value[0].is_default = true;
  }

  emitChange();
}

// 设置默认组件
function setDefault(index) {
  localBindings.value.forEach((b, i) => {
    b.is_default = i === index;
  });
  emitChange();
}

// 添加字段映射
function addFieldMapping(bindingIndex) {
  localBindings.value[bindingIndex].field_mappings.push({
    component_prop: null,
    view_field: null,
  });
  emitChange();
}

// 移除字段映射
function removeFieldMapping(bindingIndex, mappingIndex) {
  localBindings.value[bindingIndex].field_mappings.splice(mappingIndex, 1);
  emitChange();
}

// 发送变更
function emitChange() {
  emit("update:value", [...localBindings.value]);
}

// 加载组件列表
async function loadComponents() {
  componentsLoading.value = true;
  try {
    const res = await uiComponentApi.getBindableComponents();
    if (res.success) {
      componentList.value = res.data || [];
    }
  } catch (error) {
    console.error("加载组件列表失败:", error);
    message.error("加载组件列表失败");
  } finally {
    componentsLoading.value = false;
  }
}

// 初始化本地状态
function initLocalBindings() {
  localBindings.value = props.value
    ? JSON.parse(JSON.stringify(props.value))
    : [];
}

// 标记是否正在同步，避免循环更新
let isSyncing = false;

// 监听外部值变化
watch(
  () => props.value,
  () => {
    if (isSyncing) return;
    initLocalBindings();
  },
  { deep: true }
);

// 监听本地变化（不使用 deep watch，手动调用 emitChange）
// watch(localBindings, emitChange, { deep: true })  // 移除这个 watch，改为手动调用

onMounted(() => {
  initLocalBindings();
  loadComponents();
});
</script>

<style scoped>
.component-binding-editor {
  padding: 8px 0;
}

.binding-card {
  margin-bottom: 16px;
}

.binding-title {
  font-weight: 500;
}

.component-info {
  margin-bottom: 8px;
}

.field-mappings {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.mapping-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mapping-arrow {
  color: var(--n-text-color-3);
  display: flex;
  align-items: center;
}

.add-mapping-btn {
  align-self: flex-start;
}

.empty-state {
  padding: 32px 0;
}

.add-binding-card {
  border-style: dashed;
  background: var(--n-color-embedded);
}

.add-label {
  color: var(--n-text-color-2);
  font-size: 14px;
}

.tip-alert {
  margin-top: 16px;
}
</style>
