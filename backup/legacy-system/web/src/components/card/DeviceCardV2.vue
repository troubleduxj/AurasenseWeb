<template>
  <n-card
    class="device-card-v2"
    :class="cardClass"
    hoverable
    @click="handleClick"
  >
    <!-- 头部 -->
    <div class="card-header">
      <div class="device-icon" :class="iconBgClass">
        <TheIcon :icon="deviceIcon" :size="22" />
      </div>
      <div class="device-info">
        <h3 class="device-name" :title="device.device_name">
          {{ device.device_name || "未命名设备" }}
        </h3>
        <span class="device-code">{{ device.device_code || "N/A" }}</span>
      </div>
      <div class="device-status">
        <n-tag :type="statusType" size="small" :bordered="false">
          <template #icon>
            <span class="status-dot" :class="statusDotClass"></span>
          </template>
          {{ statusText }}
        </n-tag>
      </div>
    </div>

    <!-- 数据视图内容 -->
    <div class="card-content">
      <n-spin :show="viewLoading" size="small">
        <!-- 使用数据视图渲染 -->
        <template v-if="useDataViewBinding && viewData">
          <div class="data-grid">
            <div
              v-for="field in displayFields"
              :key="field.field"
              class="data-item"
            >
              <span class="data-label">{{ field.label }}</span>
              <span
                class="data-value"
                :class="getValueClass(field, viewData[field.field])"
              >
                {{ formatValue(viewData[field.field], field) }}
              </span>
            </div>
          </div>
        </template>

        <!-- 降级：使用传入的 monitoringFields -->
        <template v-else-if="monitoringFields && monitoringFields.length > 0">
          <GroupedMonitoringData
            :monitoring-fields="monitoringFields"
            :realtime-data="device"
            :loading="false"
          />
        </template>

        <!-- 最终降级：显示基础信息 -->
        <template v-else>
          <div class="data-grid">
            <div class="data-item">
              <span class="data-label">设备类型</span>
              <span class="data-value">{{ deviceTypeName }}</span>
            </div>
            <div class="data-item">
              <span class="data-label">厂家</span>
              <span class="data-value">{{ device.manufacturer || "-" }}</span>
            </div>
            <div class="data-item">
              <span class="data-label">型号</span>
              <span class="data-value">{{ device.device_model || "-" }}</span>
            </div>
            <div class="data-item">
              <span class="data-label">地址</span>
              <span class="data-value mono">{{
                device.online_address || "-"
              }}</span>
            </div>
          </div>
        </template>

        <!-- 加载失败提示 -->
        <div v-if="viewError && !viewLoading" class="error-hint">
          <n-icon size="14"><WarningOutline /></n-icon>
          <span>数据加载失败</span>
        </div>
      </n-spin>
    </div>

    <!-- 操作栏 -->
    <div v-if="showActions" class="card-actions">
      <slot name="actions" :device="device" :view-data="viewData">
        <n-button
          size="small"
          secondary
          @click.stop="$emit('view-data', device)"
        >
          <template #icon>
            <n-icon><BarChartOutline /></n-icon>
          </template>
          数据
        </n-button>
        <n-button
          size="small"
          secondary
          @click.stop="$emit('view-details', device)"
        >
          <template #icon>
            <n-icon><InformationCircleOutline /></n-icon>
          </template>
          详情
        </n-button>
      </slot>
    </div>
  </n-card>
</template>

<script setup>
import { computed, onMounted, onUnmounted, watch, ref } from "vue";
import { NCard, NTag, NButton, NIcon, NSpin } from "naive-ui";
import {
  WarningOutline,
  BarChartOutline,
  InformationCircleOutline,
} from "@vicons/ionicons5";
import TheIcon from "@/components/icon/TheIcon.vue";
import GroupedMonitoringData from "@/components/device/GroupedMonitoringData.vue";
import { useDataView } from "@/composables/useDataView";
import { useAutoDataView } from "@/composables/useAutoDataView";

/**
 * 增强版设备卡片组件
 * 支持数据视图绑定，实现跨数据源数据展示
 */
const props = defineProps({
  /** 设备数据 */
  device: {
    type: Object,
    required: true,
    default: () => ({}),
  },

  /** 数据视图绑定配置 */
  dataViewConfig: {
    type: Object,
    default: () => ({
      dataSourceType: "none", // 'auto' | 'manual' | 'none'
      viewCode: null,
      fallbackViewCode: null,
      refreshInterval: 0,
      fieldBindings: [],
    }),
  },

  /** 兼容旧版：监控字段配置 */
  monitoringFields: {
    type: Array,
    default: () => [],
  },

  /** 是否显示操作按钮 */
  showActions: {
    type: Boolean,
    default: true,
  },

  /** 卡片尺寸 */
  size: {
    type: String,
    default: "medium",
    validator: (v) => ["small", "medium", "large"].includes(v),
  },
});

const emit = defineEmits(["click", "view-details", "view-data"]);

// ==================== 数据视图绑定 ====================

const useDataViewBinding = computed(
  () => props.dataViewConfig.dataSourceType !== "none"
);

// 数据视图状态
const viewData = ref(null);
const viewLoading = ref(false);
const viewError = ref(null);
const viewInfo = ref(null);

// 数据视图 Hook 实例
let dataViewHook = null;

// 初始化数据视图
function initDataView() {
  const config = props.dataViewConfig;

  if (config.dataSourceType === "manual" && config.viewCode) {
    dataViewHook = useDataView(config.viewCode);
  } else if (config.dataSourceType === "auto") {
    dataViewHook = useAutoDataView(props.device.device_type, {
      fallbackViewCode: config.fallbackViewCode,
    });
  } else {
    dataViewHook = null;
  }
}

// 查询数据
async function fetchData() {
  if (!dataViewHook || !props.device.device_code) {
    return;
  }

  viewLoading.value = true;
  viewError.value = null;

  try {
    const result = await dataViewHook.query({
      device_code: props.device.device_code,
    });
    viewData.value = result;
    viewInfo.value = dataViewHook.viewInfo?.value;
  } catch (err) {
    viewError.value = err;
  } finally {
    viewLoading.value = false;
  }
}

// 显示字段配置
const displayFields = computed(() => {
  const bindings = props.dataViewConfig.fieldBindings;

  // 优先使用配置的字段绑定
  if (bindings?.length > 0) {
    return bindings
      .filter((b) => b.viewField && b.componentProp)
      .map((b) => ({
        field: b.viewField,
        label: b.componentProp,
      }));
  }

  // 从视图定义获取字段
  const mappings = viewInfo.value?.field_mappings || [];
  return mappings.map((f) => ({
    field: f.field_name,
    label: f.field_alias || f.field_name,
    type: f.field_type,
    dataSource: f.data_source,
  }));
});

// ==================== 自动刷新 ====================

let refreshTimer = null;

function setupAutoRefresh() {
  clearAutoRefresh();

  const interval = props.dataViewConfig.refreshInterval;
  if (interval > 0 && useDataViewBinding.value) {
    refreshTimer = setInterval(fetchData, interval * 1000);
  }
}

function clearAutoRefresh() {
  if (refreshTimer) {
    clearInterval(refreshTimer);
    refreshTimer = null;
  }
}

// ==================== 样式计算 ====================

const cardClass = computed(() => ({
  [`device-card-v2--${props.size}`]: props.size !== "medium",
  "device-card-v2--locked": props.device.is_locked,
  "device-card-v2--virtual": props.device.is_virtual,
}));

const statusType = computed(() => {
  if (props.device.is_locked) return "error";
  return "success";
});

const statusText = computed(() => {
  if (props.device.is_locked) return "锁定";
  return "在用";
});

const statusDotClass = computed(() => ({
  "status-dot--active": !props.device.is_locked,
  "status-dot--locked": props.device.is_locked,
}));

// 设备图标
const deviceIcon = computed(() => {
  const iconMap = {
    welding: "material-symbols:precision-manufacturing",
    cutting: "material-symbols:content-cut",
    assembly: "material-symbols:build",
    robot: "material-symbols:smart-toy",
    server: "material-symbols:dns",
    network: "material-symbols:router",
  };
  return iconMap[props.device.device_type] || "material-symbols:devices";
});

const iconBgClass = computed(() => {
  const bgMap = {
    welding: "icon-bg--blue",
    cutting: "icon-bg--orange",
    assembly: "icon-bg--purple",
    robot: "icon-bg--teal",
    server: "icon-bg--gray",
    network: "icon-bg--indigo",
  };
  return bgMap[props.device.device_type] || "icon-bg--blue";
});

const deviceTypeName = computed(() => {
  const typeMap = {
    welding: "焊机",
    cutting: "切割设备",
    assembly: "装配设备",
    robot: "机器人",
    server: "服务器",
    network: "网络设备",
  };
  return (
    typeMap[props.device.device_type] || props.device.device_type || "未知"
  );
});

// ==================== 值格式化 ====================

function formatValue(value, field) {
  if (value === null || value === undefined) return "-";

  const type = field.type || "";

  switch (type) {
    case "float":
    case "number":
      return Number(value).toFixed(2);
    case "percentage":
      return `${value}%`;
    case "temperature":
      return `${value}°C`;
    case "current":
      return `${value} A`;
    case "voltage":
      return `${value} V`;
    case "boolean":
      return value ? "是" : "否";
    default:
      return String(value);
  }
}

function getValueClass(field, value) {
  // 可根据值范围返回不同样式类
  if (field.type === "percentage" && typeof value === "number") {
    if (value >= 80) return "value--success";
    if (value >= 50) return "value--warning";
    return "value--error";
  }
  return "";
}

// ==================== 事件处理 ====================

function handleClick() {
  emit("click", props.device);
}

// ==================== 生命周期 ====================

onMounted(() => {
  if (useDataViewBinding.value) {
    initDataView();
    fetchData();
    setupAutoRefresh();
  }
});

onUnmounted(() => {
  clearAutoRefresh();
});

// 监听设备变化
watch(
  () => props.device.device_code,
  () => {
    if (useDataViewBinding.value) {
      fetchData();
    }
  }
);

// 监听配置变化
watch(
  () => props.dataViewConfig,
  () => {
    clearAutoRefresh();
    if (useDataViewBinding.value) {
      initDataView();
      fetchData();
      setupAutoRefresh();
    }
  },
  { deep: true }
);
</script>

<style scoped>
.device-card-v2 {
  position: relative;
  border-left: 4px solid var(--n-border-color);
  transition: box-shadow 0.2s ease, border-color 0.2s ease;
}

.device-card-v2:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.device-card-v2--locked {
  border-left-color: var(--n-error-color);
}

.device-card-v2:not(.device-card-v2--locked) {
  border-left-color: var(--n-success-color);
}

/* 头部 */
.card-header {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 16px;
}

.device-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
}

.icon-bg--blue {
  background: linear-gradient(135deg, #3b82f6, #1d4ed8);
}
.icon-bg--orange {
  background: linear-gradient(135deg, #f97316, #ea580c);
}
.icon-bg--purple {
  background: linear-gradient(135deg, #8b5cf6, #7c3aed);
}
.icon-bg--teal {
  background: linear-gradient(135deg, #14b8a6, #0d9488);
}
.icon-bg--gray {
  background: linear-gradient(135deg, #6b7280, #4b5563);
}
.icon-bg--indigo {
  background: linear-gradient(135deg, #6366f1, #4f46e5);
}

.device-info {
  flex: 1;
  min-width: 0;
}

.device-name {
  font-size: 15px;
  font-weight: 600;
  color: var(--n-title-text-color);
  margin: 0 0 4px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.device-code {
  font-size: 12px;
  color: var(--n-text-color-3);
  font-family: monospace;
}

.device-status {
  flex-shrink: 0;
}

.status-dot {
  display: inline-block;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  margin-right: 4px;
}

.status-dot--active {
  background: var(--n-success-color);
  animation: pulse 2s infinite;
}

.status-dot--locked {
  background: var(--n-error-color);
}

@keyframes pulse {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* 内容区 */
.card-content {
  min-height: 80px;
}

.data-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.data-item {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.data-label {
  font-size: 12px;
  color: var(--n-text-color-3);
}

.data-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--n-text-color);
}

.data-value.mono {
  font-family: monospace;
  font-size: 12px;
}

.value--success {
  color: var(--n-success-color);
}
.value--warning {
  color: var(--n-warning-color);
}
.value--error {
  color: var(--n-error-color);
}

.error-hint {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--n-text-color-3);
  margin-top: 8px;
}

/* 操作栏 */
.card-actions {
  display: flex;
  gap: 8px;
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid var(--n-border-color);
}

/* 尺寸变体 */
.device-card-v2--small .device-name {
  font-size: 14px;
}

.device-card-v2--small .data-grid {
  gap: 8px;
}

.device-card-v2--large .device-name {
  font-size: 16px;
}

.device-card-v2--large .device-icon {
  width: 48px;
  height: 48px;
}
</style>
