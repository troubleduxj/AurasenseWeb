<template>
  <NCard
    class="device-monitor-card"
    :class="cardClass"
    hoverable
    v-bind="$attrs"
    :theme-overrides="{ common: { transition: 'none' } }"
    @click="handleClick"
  >
    <!-- 设备头部信息 -->
    <div class="device-header">
      <div class="device-info">
        <h3 class="device-name">
          {{ displayData.name || displayData.device_name || "未命名设备" }}
        </h3>
        <p class="device-id">
          {{ displayData.id || displayData.device_code || "N/A" }}
        </p>
      </div>
      <div class="device-badges">
        <NTag
          :type="getDeviceTypeTagType(displayData.device_type)"
          size="small"
        >
          {{ getDeviceTypeText(displayData.device_type) }}
        </NTag>
        <!-- 数据视图状态指示器 -->
        <span
          v-if="useDataView"
          class="dataview-badge"
          :class="dataViewStatusClass"
          :title="dataViewStatusTitle"
        >
          <TheIcon :icon="dataViewStatusIcon" :size="12" />
        </span>
      </div>
    </div>

    <!-- 设备状态 -->
    <div class="device-status">
      <NTag
        :type="
          getStatusTagType(displayData.status || displayData.device_status)
        "
        size="medium"
        :bordered="false"
      >
        {{ getStatusText(displayData.status || displayData.device_status) }}
      </NTag>
      <span v-if="displayData.timestamp" class="update-time">
        <TheIcon icon="material-symbols:schedule" :size="12" />
        {{ formatTimestamp(displayData.timestamp) }}
      </span>
    </div>

    <!-- 设备监控数据 - 数据视图模式 -->
    <div v-if="showMonitoringData" class="monitoring-data">
      <!-- 数据视图模式：使用视图配置的字段 -->
      <template v-if="useDataView && viewFields.length > 0">
        <div class="dataview-fields">
          <div v-for="field in viewFields" :key="field.field" class="data-row">
            <span class="data-label">
              <span v-if="field.icon" class="field-icon">{{ field.icon }}</span>
              {{ field.label }}:
            </span>
            <span
              class="data-value"
              :class="{ 'data-mono': field.mono }"
              :style="{ color: field.color }"
            >
              {{ formatFieldValue(field) }}
            </span>
          </div>
        </div>
      </template>

      <!-- 传统模式：使用 GroupedMonitoringData 组件 -->
      <template v-else-if="monitoringFields && monitoringFields.length > 0">
        <GroupedMonitoringData
          :monitoring-fields="monitoringFields"
          :realtime-data="displayData"
          :loading="loading"
        />
      </template>

      <!-- 降级显示：硬编码数据 -->
      <div v-else class="data-row fallback-data">
        <span class="data-label">⚡ 预设电流:</span>
        <span class="data-value"
          >{{ displayData.preset_current || "--" }} A</span
        >
        <span class="data-label ml-20">🔌 预设电压:</span>
        <span class="data-value"
          >{{ displayData.preset_voltage || "--" }} V</span
        >
      </div>
    </div>

    <!-- 自定义内容插槽 -->
    <div v-if="$slots.content" class="device-content">
      <slot name="content" :device="displayData"></slot>
    </div>

    <!-- 设备位置 -->
    <div v-if="showLocation" class="device-location">
      <TheIcon icon="material-symbols:location-on" :size="14" class="mr-5" />
      {{ displayData.location || displayData.install_location || "未设置" }}
    </div>

    <!-- 操作按钮 -->
    <div v-if="showActions" class="device-actions">
      <slot name="actions" :device="displayData">
        <NButton
          type="primary"
          size="small"
          secondary
          @click.stop="$emit('view-details', displayData)"
        >
          <TheIcon icon="material-symbols:analytics" :size="14" class="mr-5" />
          查看详情
        </NButton>
      </slot>
    </div>

    <!-- 加载遮罩 -->
    <div v-if="loading" class="loading-overlay">
      <NSpin size="small" />
    </div>
  </NCard>
</template>

<script setup>
import { ref, computed, onMounted, watch, shallowRef } from "vue";
import { NCard, NTag, NButton, NSpin } from "naive-ui";
import TheIcon from "@/components/icon/TheIcon.vue";
import GroupedMonitoringData from "@/components/device/GroupedMonitoringData.vue";
import { useAutoDataView } from "@/composables/useAutoDataView";

/**
 * 设备实时监测卡片组件
 *
 * 支持两种数据模式：
 * 1. 传统模式：使用 monitoringFields 配置 + GroupedMonitoringData 组件
 * 2. 数据视图模式：通过数据视图获取扩展数据和字段配置
 */
const props = defineProps({
  /** 设备数据 */
  device: {
    type: Object,
    required: true,
    default: () => ({}),
  },

  /** 是否启用数据视图 */
  useDataView: {
    type: Boolean,
    default: false,
  },

  /** 视图编码 (快捷方式，优先级高于 dataViewConfig.viewCode) */
  viewCode: {
    type: String,
    default: null,
  },

  /** 数据视图配置 */
  dataViewConfig: {
    type: Object,
    default: () => ({
      viewCode: null, // 手动指定视图编码
      autoMatch: true, // 是否自动匹配
      fallbackViewCode: null, // 降级视图
    }),
  },

  /** 字段显示配置（覆盖数据视图配置） */
  fieldConfig: {
    type: Array,
    default: null,
    // 格式: [{ field: 'preset_current', label: '预设电流', unit: 'A', icon: '⚡' }]
  },

  /** 监控字段配置（传统模式） */
  monitoringFields: {
    type: Array,
    default: () => [],
  },

  /** 是否显示监控数据 */
  showMonitoringData: {
    type: Boolean,
    default: true,
  },

  /** 是否显示位置信息 */
  showLocation: {
    type: Boolean,
    default: true,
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
    validator: (value) => ["small", "medium", "large"].includes(value),
  },

  /** 组件编码（用于匹配数据视图绑定） */
  componentCode: {
    type: String,
    default: "device_monitor_card",
  },
});

const emit = defineEmits(["click", "view-details", "view-history"]);

// ==================== 数据视图集成 ====================

const viewData = ref(null);
const loading = ref(false);

// 自动数据视图 Hook
const dataViewHook = shallowRef(null);

// 初始化数据视图
async function initDataView() {
  // 如果提供了 viewCode，自动启用数据视图
  const shouldEnable = props.useDataView || !!props.viewCode;
  if (!shouldEnable) return;

  const config = props.dataViewConfig;
  const targetViewCode = props.viewCode || config.viewCode;

  if (targetViewCode) {
    // 手动指定视图 - 使用动态导入
    const { useDataView: useDataViewHook } = await import(
      "@/composables/useDataView"
    );
    dataViewHook.value = useDataViewHook(targetViewCode);
  } else if (config.autoMatch) {
    // 自动匹配视图
    // 注意：useAutoDataView 内部的 onMounted 不会在这里触发
    // 因为组件已经挂载完成，所以需要手动调用 rematch
    dataViewHook.value = useAutoDataView(props.device.device_type, {
      fallbackViewCode: config.fallbackViewCode,
    });

    // 手动触发视图匹配和初始化（因为 onMounted 不会再次执行）
    // rematch() 会同时调用 findMatchingView() 和内部的 initDataView()
    if (dataViewHook.value.rematch) {
      await dataViewHook.value.rematch();
      console.debug("[DeviceMonitorCard] 视图匹配完成:", {
        viewCode: dataViewHook.value.viewCode?.value,
        isMatched: dataViewHook.value.isMatched?.value,
      });
    }
  }
}

// 查询数据视图数据
async function fetchViewData() {
  if (!dataViewHook.value) {
    // 没有数据视图 hook，直接使用设备数据
    console.debug("[DeviceMonitorCard] 没有数据视图 hook，使用设备原始数据");
    dataViewStatus.value = "fallback";
    return;
  }

  const deviceCode = props.device.device_code || props.device.id;
  if (!deviceCode) {
    console.debug("[DeviceMonitorCard] 没有设备编码，使用设备原始数据");
    dataViewStatus.value = "fallback";
    return;
  }

  loading.value = true;
  try {
    // 检查视图匹配状态
    const viewCode = dataViewHook.value.viewCode?.value;
    const isMatched = dataViewHook.value.isMatched?.value;

    console.debug("[DeviceMonitorCard] 数据视图状态:", {
      deviceCode,
      deviceType: props.device.device_type,
      viewCode,
      isMatched,
      matchLoading: dataViewHook.value.matchLoading?.value,
    });

    // 如果视图未匹配，直接使用设备原始数据
    if (dataViewHook.value.isMatched !== undefined && !isMatched) {
      console.debug("[DeviceMonitorCard] 视图未匹配，使用设备原始数据");
      dataViewStatus.value = "fallback";
      loading.value = false;
      return;
    }

    // 执行查询
    console.debug("[DeviceMonitorCard] 开始查询数据视图:", viewCode);
    await dataViewHook.value.query({ device_code: deviceCode });
    viewData.value = dataViewHook.value.data.value;

    console.debug("[DeviceMonitorCard] 查询结果:", viewData.value);

    if (viewData.value && Object.keys(viewData.value).length > 0) {
      dataViewStatus.value = "success";
    } else {
      dataViewStatus.value = "fallback";
    }
  } catch (err) {
    // 静默处理错误，使用设备原始数据
    // 常见错误：视图不存在、数据库连接失败等
    const errorMsg = err?.message || String(err);
    if (errorMsg.includes("视图不存在") || errorMsg.includes("400")) {
      // 视图不存在是预期情况，不需要警告
      console.debug("[DeviceMonitorCard] 数据视图不存在，使用设备原始数据");
    } else {
      console.warn(
        "[DeviceMonitorCard] 获取数据视图数据失败，使用设备原始数据:",
        errorMsg
      );
    }
    dataViewStatus.value = "fallback";
    // 不设置 error，让组件继续使用设备原始数据
  } finally {
    loading.value = false;
  }
}

// 获取组件绑定配置
const componentBinding = computed(() => {
  if (
    !props.useDataView ||
    !dataViewHook.value?.viewInfo?.value?.component_bindings
  )
    return null;

  const bindings = dataViewHook.value.viewInfo.value.component_bindings;
  // 优先匹配指定 componentCode
  let binding = bindings.find((b) => b.component_code === props.componentCode);

  // 如果没找到，尝试找默认绑定
  if (!binding) {
    binding = bindings.find((b) => b.is_default);
  }

  return binding;
});

// ==================== 显示数据计算 ====================

// 合并设备数据和视图数据
const displayData = computed(() => {
  const rawViewData = viewData.value || {};
  const binding = componentBinding.value;

  // 如果有组件绑定，根据映射关系转换数据
  if (binding && binding.field_mappings && binding.field_mappings.length > 0) {
    const mappedData = {};
    binding.field_mappings.forEach((m) => {
      // 将视图字段的值映射到组件属性上
      if (
        m.view_field &&
        m.component_prop &&
        rawViewData[m.view_field] !== undefined
      ) {
        mappedData[m.component_prop] = rawViewData[m.view_field];
      }
    });
    return {
      ...props.device,
      ...mappedData,
    };
  }

  return {
    ...props.device,
    ...rawViewData,
  };
});

// 默认字段配置（用于数据视图模式）
const defaultViewFieldConfig = [
  {
    field: "preset_current",
    label: "预设电流",
    unit: "A",
    icon: "⚡",
    type: "float",
  },
  {
    field: "preset_voltage",
    label: "预设电压",
    unit: "V",
    icon: "🔌",
    type: "float",
  },
  {
    field: "welding_current",
    label: "焊接电流",
    unit: "A",
    icon: "⚡",
    type: "float",
  },
  {
    field: "welding_voltage",
    label: "焊接电压",
    unit: "V",
    icon: "🔌",
    type: "float",
  },
];

// 视图字段列表
const viewFields = computed(() => {
  // 优先使用 props 配置
  if (props.fieldConfig && props.fieldConfig.length > 0) {
    return props.fieldConfig;
  }

  const binding = componentBinding.value;
  const viewInfo = dataViewHook.value?.viewInfo?.value;

  // 1. 如果有组件绑定配置，严格按照配置显示
  if (binding && binding.field_mappings && binding.field_mappings.length > 0) {
    const viewFieldDefs = viewInfo?.field_mappings || [];

    // 过滤出需要显示的字段（这里我们假设所有映射的字段都应该显示，除非明确排除）
    const excludedFields = [
      "device_name",
      "device_code",
      "status",
      "device_type",
    ];

    return binding.field_mappings
      .filter((m) => !excludedFields.includes(m.component_prop))
      .map((m) => {
        const viewFieldDef = viewFieldDefs.find(
          (f) => f.field_name === m.view_field
        );
        const displayConfig = viewFieldDef?.display_config || {};

        // 尝试获取合理的 Label
        // 优先顺序: 视图别名 > 组件属性名 > 视图字段名
        const label =
          viewFieldDef?.field_alias ||
          viewFieldDef?.field_name ||
          m.component_prop;

        return {
          field: m.component_prop,
          label: label,
          type: viewFieldDef?.field_type,
          unit: displayConfig.unit || "",
          icon: displayConfig.icon || "",
          color: displayConfig.color || "",
          mono: viewFieldDef?.field_type === "string",
        };
      });
  }

  // 2. 如果没有绑定，尝试匹配默认字段
  const shouldEnable = props.useDataView || !!props.viewCode;
  if (shouldEnable && viewInfo?.field_mappings) {
    const viewFields = viewInfo.field_mappings;

    // 尝试在视图字段中查找与默认配置匹配的字段 (name match)
    const matchedFields = defaultViewFieldConfig
      .map((defaultField) => {
        const match = viewFields.find(
          (vf) => vf.field_name === defaultField.field
        );
        if (match) {
          const displayConfig = match.display_config || {};
          return {
            ...defaultField,
            label: match.field_alias || defaultField.label,
            unit: displayConfig.unit || defaultField.unit,
            icon: displayConfig.icon || defaultField.icon,
          };
        }
        return null;
      })
      .filter(Boolean);

    if (matchedFields.length > 0) {
      return matchedFields;
    }

    // 如果一个都没匹配上，降级显示所有字段（或者前6个）
    return viewFields.slice(0, 6).map((f) => ({
      field: f.field_name,
      label: f.field_alias || f.field_name,
      type: f.field_type,
      unit: f.display_config?.unit || "",
      icon: f.display_config?.icon || "",
      color: f.display_config?.color || "",
      mono: f.field_type === "string",
    }));
  }

  // 使用默认配置
  return defaultViewFieldConfig;
});

// 格式化字段值
function formatFieldValue(field) {
  const value = displayData.value[field.field];

  if (value === null || value === undefined || value === "") {
    return "--";
  }

  let formattedValue = value;

  // 数值格式化
  if (field.type === "float") {
    const num = Number(value);
    if (!isNaN(num)) {
      formattedValue = num.toFixed(2);
    }
  } else if (field.type === "int" || field.type === "integer") {
    const num = Number(value);
    if (!isNaN(num)) {
      formattedValue = Math.round(num);
    }
  } else if (field.type === "boolean") {
    formattedValue = value ? "是" : "否";
  } else if (field.type === "datetime" || field.format === "datetime") {
    formattedValue = formatDateTime(value);
  }

  // 添加单位
  if (field.unit) {
    return `${formattedValue} ${field.unit}`;
  }

  return String(formattedValue);
}

// 日期时间格式化
function formatDateTime(value) {
  if (!value) return "--";
  try {
    const date = new Date(value);
    return date.toLocaleString("zh-CN", {
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return value;
  }
}

// 时间戳格式化
function formatTimestamp(timestamp) {
  if (!timestamp) return "";
  try {
    const date = new Date(timestamp);
    return date.toLocaleTimeString("zh-CN", {
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
  } catch {
    return "";
  }
}

// ==================== 样式计算 ====================

// 卡片样式类
const cardClass = computed(() => {
  const status =
    props.device.status || props.device.device_status || "inactive";
  return {
    [`device-monitor-card--${status}`]: true,
    [`device-monitor-card--${props.size}`]: props.size !== "medium",
  };
});

// 数据视图状态
const dataViewStatus = ref("idle"); // idle | loading | success | error | fallback

const dataViewStatusClass = computed(() => {
  const classMap = {
    idle: "dv-idle",
    loading: "dv-loading",
    success: "dv-success",
    error: "dv-error",
    fallback: "dv-fallback",
  };
  return classMap[dataViewStatus.value] || "dv-idle";
});

const dataViewStatusIcon = computed(() => {
  const iconMap = {
    idle: "mdi:database-outline",
    loading: "mdi:loading",
    success: "mdi:database-check",
    error: "mdi:database-alert",
    fallback: "mdi:database-off",
  };
  return iconMap[dataViewStatus.value] || "mdi:database-outline";
});

const dataViewStatusTitle = computed(() => {
  const titleMap = {
    idle: "数据视图：未启用",
    loading: "数据视图：加载中...",
    success: "数据视图：已加载",
    error: "数据视图：加载失败",
    fallback: "数据视图：未匹配，使用默认数据",
  };
  return titleMap[dataViewStatus.value] || "";
});

// ==================== 辅助函数 ====================

/**
 * 获取设备状态文本
 */
function getStatusText(status) {
  const statusMap = {
    active: "运行中",
    online: "运行中",
    inactive: "离线",
    offline: "离线",
    maintenance: "维护中",
    fault: "故障",
    error: "故障",
    焊接: "焊接中",
    待机: "待机",
    报警: "报警",
    关机: "关机",
  };
  return statusMap[status] || status || "未知";
}

/**
 * 获取设备状态标签类型
 */
function getStatusTagType(status) {
  const typeMap = {
    active: "success",
    online: "success",
    inactive: "default",
    offline: "default",
    maintenance: "warning",
    fault: "error",
    error: "error",
    焊接: "success",
    待机: "info",
    报警: "error",
    关机: "default",
  };
  return typeMap[status] || "default";
}

/**
 * 获取设备类型文本
 */
function getDeviceTypeText(deviceType) {
  const typeMap = {
    welding: "焊接设备",
    cutting: "切割设备",
    assembly: "装配设备",
    inspection: "检测设备",
  };
  return typeMap[deviceType] || deviceType || "未知类型";
}

/**
 * 获取设备类型标签类型
 */
function getDeviceTypeTagType(deviceType) {
  const typeMap = {
    welding: "info",
    cutting: "warning",
    assembly: "success",
    inspection: "primary",
  };
  return typeMap[deviceType] || "default";
}

// ==================== 事件处理 ====================

function handleClick(event) {
  emit("click", displayData.value, event);
}

// ==================== 生命周期 ====================

onMounted(async () => {
  if (props.useDataView) {
    dataViewStatus.value = "loading";
    try {
      await initDataView();
      await fetchViewData();
    } catch (err) {
      console.warn("数据视图初始化失败，使用设备原始数据:", err.message || err);
      dataViewStatus.value = "fallback";
    }
  }
});

// 监听设备变化
watch(
  () => props.device.device_code || props.device.id,
  async () => {
    if (props.useDataView) {
      dataViewStatus.value = "loading";
      try {
        await fetchViewData();
      } catch (err) {
        console.warn("数据视图刷新失败:", err.message || err);
        dataViewStatus.value = "fallback";
      }
    }
  }
);
</script>

<style scoped>
/* 卡片容器 */
.device-monitor-card {
  position: relative;
  cursor: pointer;
  transition: none !important;
  border-left: 4px solid var(--n-border-color);
  background: var(--n-color);
  animation: none !important;
  will-change: auto;
  transform: translateZ(0);
  backface-visibility: hidden;
}

.device-monitor-card:hover {
  box-shadow: 0 2px 8px var(--n-box-shadow-color);
}

/* 状态边框颜色 */
.device-monitor-card--active {
  border-left-color: var(--n-success-color);
}

.device-monitor-card--inactive {
  border-left-color: var(--n-border-color);
}

.device-monitor-card--maintenance {
  border-left-color: var(--n-warning-color);
}

.device-monitor-card--fault {
  border-left-color: var(--n-error-color);
}

.device-monitor-card--online {
  border-left-color: var(--n-success-color);
}

.device-monitor-card--offline {
  border-left-color: var(--n-border-color);
}

.device-monitor-card--error {
  border-left-color: var(--n-error-color);
}

/* 设备头部 */
.device-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
  padding-right: 24px;
}

.device-info {
  flex: 1;
  min-width: 0;
}

.device-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--n-title-text-color);
  margin: 0 0 4px 0;
  line-height: 1.2;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.device-id {
  font-size: 12px;
  color: var(--n-secondary-text-color);
  margin: 0;
  line-height: 1.2;
  font-family: "SF Mono", Monaco, monospace;
}

.device-badges {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
  margin-left: 12px;
}

/* 数据视图状态标识 */
.dataview-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  border-radius: 4px;
  flex-shrink: 0;
  font-size: 10px;
}

.dataview-badge.dv-idle {
  background: #f1f5f9;
  color: #94a3b8;
}

.dataview-badge.dv-loading {
  background: #e0f2fe;
  color: #0284c7;
  animation: spin 1s linear infinite;
}

.dataview-badge.dv-success {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: white;
  box-shadow: 0 2px 4px rgba(16, 185, 129, 0.3);
}

.dataview-badge.dv-error {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: white;
  box-shadow: 0 2px 4px rgba(239, 68, 68, 0.3);
}

.dataview-badge.dv-fallback {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  color: white;
  box-shadow: 0 2px 4px rgba(245, 158, 11, 0.3);
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* 设备状态 */
.device-status {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.update-time {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
  color: var(--n-secondary-text-color);
}

/* 监控数据 */
.monitoring-data {
  margin-bottom: 16px;
}

/* 数据视图字段展示 */
.dataview-fields {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px 16px;
  padding: 10px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 8px;
}

.data-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 12px;
  line-height: 1.4;
  padding: 4px 0;
}

.data-row.fallback-data {
  padding: 10px;
  background: #f8fafc;
  border-radius: 8px;
  justify-content: flex-start;
}

.data-label {
  color: var(--n-secondary-text-color);
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 11px;
}

.field-icon {
  font-size: 12px;
  line-height: 1;
}

.data-value {
  font-weight: 600;
  font-size: 12px;
  font-family: "Monaco", "Consolas", monospace;
  color: var(--n-text-color);
}

.data-value.data-mono {
  font-family: "SF Mono", Monaco, monospace;
  font-size: 11px;
}

.ml-20 {
  margin-left: 20px;
}

/* 自定义内容 */
.device-content {
  margin-bottom: 16px;
}

/* 设备位置 */
.device-location {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: var(--n-secondary-text-color);
  margin-bottom: 16px;
}

.mr-5 {
  margin-right: 5px;
}

/* 操作按钮 */
.device-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

/* 加载遮罩 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: inherit;
  z-index: 10;
}

/* 尺寸变体 */
.device-monitor-card--small {
  font-size: 12px;
}

.device-monitor-card--small .device-name {
  font-size: 14px;
}

.device-monitor-card--small .device-id {
  font-size: 11px;
}

.device-monitor-card--large {
  font-size: 14px;
}

.device-monitor-card--large .device-name {
  font-size: 18px;
}

.device-monitor-card--large .device-id {
  font-size: 13px;
}

/* 深色模式适配 */
:deep(.dark) .dataview-fields {
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.02) 0%,
    rgba(255, 255, 255, 0.05) 100%
  );
}

:deep(.dark) .data-row.fallback-data {
  background: rgba(255, 255, 255, 0.02);
}

:deep(.dark) .dataview-badge.dv-idle {
  background: rgba(255, 255, 255, 0.1);
  color: #94a3b8;
}

:deep(.dark) .dataview-badge.dv-loading {
  background: rgba(2, 132, 199, 0.2);
  color: #38bdf8;
}
</style>
