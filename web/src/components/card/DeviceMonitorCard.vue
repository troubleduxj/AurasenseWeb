<template>
  <NCard
    class="device-monitor-card"
    :class="cardClass"
    hoverable
    v-bind="$attrs"
    :theme-overrides="cardThemeOverrides"
    @click="handleClick"
  >
    <!-- 设备头部信息 -->
    <div class="device-header">
      <div class="device-title-row">
        <h3 class="device-name">
          {{ displayData.name || displayData.device_name || "未命名设备" }}
        </h3>
        <div class="device-type-badge" :data-theme="colorTheme">
          {{
            deviceTypeInfo.type_name ||
            displayData.device_type_name ||
            getDeviceTypeText(
              displayData.device_type || displayData.type_code || "welding"
            )
          }}
        </div>
      </div>
      <div class="device-subtitle-row">
        <p class="device-code">
          {{ displayData.device_code || displayData.id || "N/A" }}
        </p>
        <div
          class="status-indicator"
          :class="`status-${getStatusClass(
            displayData.status || displayData.device_status
          )}`"
        >
          <span class="status-dot"></span>
          <span class="status-text">{{
            getStatusText(displayData.status || displayData.device_status)
          }}</span>
        </div>
      </div>
    </div>

    <!-- 批次信息 -->
    <div v-if="displayData.batch_info" class="batch-info">
      {{ displayData.batch_info }}
    </div>

    <!-- 关键参数 -->
    <div class="key-params">
      <div class="param-item">
        <span class="param-label">采样率 (ms):</span>
        <span class="param-value">{{
          displayData.sampling_rate || "1000ms"
        }}</span>
      </div>
      <div class="param-item">
        <span class="param-label">参数数量:</span>
        <span class="param-value">{{ displayFields.length || 0 }}</span>
      </div>
    </div>

    <!-- 实时预览区域 -->
    <div v-if="showMonitoringData" class="live-preview">
      <div class="preview-header">
        <span class="preview-title">实时预览</span>
        <span v-if="displayData.timestamp" class="preview-time">
          {{ formatTimestamp(displayData.timestamp) }}
        </span>
      </div>

      <!-- 显示设备分类中勾选的监测指标（最多4个） -->
      <div v-if="displayFields.length > 0" class="preview-data">
        <div
          v-for="field in displayFields"
          :key="field.field_code"
          class="data-item"
        >
          <span class="data-label">{{ field.field_name }}</span>
          <span
            class="data-value"
            :style="{ color: field.display_config?.color || '#10b981' }"
          >
            {{ formatMetricValue(field) }}
          </span>
          <span class="data-extra">{{ getFieldExtra(field) }}</span>
        </div>
      </div>

      <!-- 降级显示：如果没有配置监测指标 -->
      <div v-else class="preview-data">
        <div class="data-item">
          <span class="data-label">预设电流</span>
          <span class="data-value" style="color: #f59e0b">{{
            displayData.preset_current || "--"
          }}</span>
          <span class="data-extra">A</span>
        </div>
        <div class="data-item">
          <span class="data-label">预设电压</span>
          <span class="data-value" style="color: #3b82f6">{{
            displayData.preset_voltage || "--"
          }}</span>
          <span class="data-extra">V</span>
        </div>
        <div class="data-item">
          <span class="data-label">焊接电流</span>
          <span class="data-value" style="color: #f97316">{{
            displayData.welding_current || displayData.weld_current || "--"
          }}</span>
          <span class="data-extra">A</span>
        </div>
        <div class="data-item">
          <span class="data-label">焊接电压</span>
          <span class="data-value" style="color: #0ea5e9">{{
            displayData.welding_voltage || displayData.weld_voltage || "--"
          }}</span>
          <span class="data-extra">V</span>
        </div>
      </div>
    </div>

    <!-- 自定义内容插槽 -->
    <div v-if="$slots.content" class="device-content">
      <slot name="content" :device="displayData"></slot>
    </div>

    <!-- 操作按钮栏 -->
    <div class="action-bar">
      <button
        class="action-btn action-realtime"
        title="实时数据"
        @click.stop="handleAction('realtime')"
      >
        <TheIcon icon="mdi:chart-box-outline" :size="16" />
        <span>实时数据</span>
      </button>
      <button
        class="action-btn action-history"
        title="历史查询"
        @click.stop="handleAction('history')"
      >
        <TheIcon icon="mdi:history" :size="16" />
        <span>历史查询</span>
      </button>
      <button
        class="action-btn action-maintenance"
        title="维护记录"
        @click.stop="handleAction('maintenance')"
      >
        <TheIcon icon="mdi:wrench" :size="16" />
        <span>维护</span>
      </button>
    </div>

    <!-- 加载遮罩 -->
    <div v-if="loading" class="loading-overlay">
      <NSpin size="small" />
    </div>
  </NCard>
</template>

<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { NCard, NTag, NButton, NSpin } from "naive-ui";
import TheIcon from "@/components/icon/TheIcon.vue";

/**
 * 设备实时监测卡片组件
 * 显示设备基本信息和监测指标（从设备分类配置中获取）
 */
const props = defineProps({
  /** 设备数据 */
  device: {
    type: Object,
    required: true,
    default: () => ({}),
  },

  /** 监控字段配置 */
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

  /** 设备分类信息 */
  deviceTypeInfo: {
    type: Object,
    default: () => ({}),
  },

  /** 颜色主题 */
  colorTheme: {
    type: String,
    default: "blue",
  },
});

const emit = defineEmits([
  "click",
  "view-details",
  "view-history",
  "view-maintenance",
  "view-data",
  "action",
]);

// ==================== 数据处理 ====================

const loading = ref(false);

// 显示数据（直接使用设备数据）
const displayData = computed(() => props.device);

// 卡片主题覆盖
const cardThemeOverrides = {
  common: {
    transition: "none",
  },
  Card: {
    color: "#ffffff",
    colorModal: "#ffffff",
    colorTarget: "#ffffff",
    borderColor: "rgba(0, 0, 0, 0.08)",
    borderRadius: "12px",
    paddingMedium: "20px",
  },
};

// 获取要显示的监测字段（从设备分类的 extended_info.monitoring_fields 中获取）
const displayFields = computed(() => {
  if (!props.monitoringFields || props.monitoringFields.length === 0) {
    console.log("displayFields: monitoringFields为空");
    return [];
  }

  console.log("displayFields: 收到的monitoringFields:", props.monitoringFields);

  // ⭐ 修复：使用 is_card_visible 过滤，而不是 is_monitoring_key
  // 并且按照 card_display_order 排序
  const filtered = props.monitoringFields
    .filter((field) => {
      const isVisible = field.is_card_visible === true;
      console.log(
        `字段 ${field.field_name} (${field.field_code}): is_card_visible=${field.is_card_visible}, card_display_order=${field.card_display_order}, 是否显示=${isVisible}`
      );
      return isVisible;
    })
    .sort((a, b) => (a.card_display_order || 0) - (b.card_display_order || 0));

  console.log("displayFields: 过滤后的字段数量:", filtered.length);
  console.log(
    "displayFields: 字段顺序:",
    filtered.map((f) => `${f.field_code}(${f.card_display_order})`).join(", ")
  );
  return filtered;
});

// 格式化监测指标值
function formatMetricValue(field) {
  const isEmptyValue = (val) =>
    val === null ||
    val === undefined ||
    val === "" ||
    val === "null" ||
    val === "undefined" ||
    val === "None" ||
    (typeof val === "number" && Number.isNaN(val));

  const toSnakeCase = (text) =>
    String(text || "")
      .replace(/([A-Z])/g, "_$1")
      .replace(/[-\s]+/g, "_")
      .toLowerCase();

  const pickFromSources = (sources, keys) => {
    for (const source of sources) {
      if (!source || typeof source !== "object") continue;
      for (const key of keys) {
        if (!key) continue;
        const val = source[key];
        if (!isEmptyValue(val)) return val;
      }
    }
    return undefined;
  };

  const fieldCode = String(field.field_code || "");
  const snakeFieldCode = toSnakeCase(fieldCode);
  const camelFieldCode = snakeFieldCode.replace(/_([a-z])/g, (_, c) =>
    c.toUpperCase()
  );

  const possibleKeys = Array.from(
    new Set([
      fieldCode,
      snakeFieldCode,
      camelFieldCode,
      fieldCode.replace("weld_", "welding_"),
      fieldCode.replace("welding_", "weld_"),
      fieldCode.replace("gas_pressure", "gasPressure"),
      fieldCode.replace("cutting_speed", "cuttingSpeed"),
      fieldCode.replace("arc_voltage", "arcVoltage"),
    ])
  );

  const dataSources = [
    displayData.value,
    displayData.value?.realtime_data,
    displayData.value?.latest_data,
    displayData.value?.latest_realtime_data,
    displayData.value?.data,
  ];

  let value = pickFromSources(dataSources, possibleKeys);

  console.log(
    `formatMetricValue: 字段=${field.field_name}(${field.field_code}), 初始值=${value}`
  );

  // 如果找不到，尝试从原始数据中查找（可能字段名不完全匹配）
  if (isEmptyValue(value)) {
    console.log(`formatMetricValue: 尝试其他字段名:`, possibleKeys);
    value = pickFromSources(dataSources, possibleKeys);
    if (!isEmptyValue(value)) {
      console.log(`formatMetricValue: 找到值=${value}`);
    }
  }

  if (isEmptyValue(value)) {
    console.log(`formatMetricValue: 最终未找到值，返回"--"`);
    return "--";
  }

  // 根据字段类型格式化
  if (field.field_type === "float") {
    const num = Number(value);
    return !isNaN(num) ? num.toFixed(2) : value;
  } else if (field.field_type === "int" || field.field_type === "integer") {
    const num = Number(value);
    return !isNaN(num) ? Math.round(num) : value;
  } else if (field.field_type === "boolean") {
    return value ? "是" : "否";
  }

  return String(value);
}

// 获取字段额外信息（单位等）
function getFieldExtra(field) {
  return field.unit || "";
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
    [`device-monitor-card--${getStatusClass(status)}`]: true,
    [`device-monitor-card--${props.size}`]: props.size !== "medium",
  };
});

// ==================== 辅助函数 ====================

/**
 * 获取设备状态类名
 */
function getStatusClass(status) {
  const classMap = {
    active: "running",
    online: "running",
    inactive: "offline",
    offline: "offline",
    maintenance: "maintenance",
    fault: "fault",
    error: "fault",
    焊接: "running",
    待机: "standby",
    报警: "fault",
    关机: "offline",
  };
  return classMap[status] || "offline";
}

/**
 * 获取设备状态文本
 */
function getStatusText(status) {
  const statusMap = {
    active: "Running",
    online: "Running",
    inactive: "Offline",
    offline: "Offline",
    maintenance: "Maintenance",
    fault: "Fault",
    error: "Fault",
    焊接: "Running",
    待机: "Standby",
    报警: "Alert",
    关机: "Offline",
  };
  return statusMap[status] || status || "Unknown";
}

/**
 * 获取设备类型文本
 */
function getDeviceTypeText(deviceType) {
  const typeMap = {
    welding: "Welder",
    cutting: "Cutter",
    assembly: "Assembly",
    inspection: "Inspection",
    cnc_cut: "CNC Cutter",
    argon_weld: "Argon Welder",
    submerged_arc: "Submerged Arc Welder",
    robot_weld: "Robot Welder",
    laser_cut: "Laser Cutter",
    pipe_weld: "Pipe Welder",
    spot_weld: "Spot Welder",
    line_monitor: "Line Monitor",
  };
  return typeMap[deviceType] || deviceType || "Device";
}

// ==================== 事件处理 ====================

function handleClick(event) {
  emit("click", displayData.value, event);
}

function handleAction(action) {
  emit("action", action, displayData.value);

  // 实时数据按钮 - 跳转到数据监控页，并兼容旧的详情事件
  if (action === "realtime") {
    emit("view-data", displayData.value);
    emit("view-details", displayData.value);
  }
  // 历史查询按钮 - 触发历史查询
  else if (action === "history") {
    emit("view-history", displayData.value);
  }
  // 维护按钮 - 触发维护记录
  else if (action === "maintenance") {
    emit("view-maintenance", displayData.value);
  }
}
</script>

<style scoped>
/* 卡片容器 - 浅色主题设计 */
.device-monitor-card {
  position: relative;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border-radius: 12px;
  overflow: hidden;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08), 0 1px 4px rgba(0, 0, 0, 0.04);
  border: 1px solid rgba(0, 0, 0, 0.08);
  border-left: 4px solid var(--card-status-color);
}

.device-monitor-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12), 0 4px 12px rgba(0, 0, 0, 0.08);
  border-color: var(--card-status-color);
}

/* 根据设备状态设置左侧边框颜色 */
.device-monitor-card--running {
  --card-status-color: #10b981;
}

.device-monitor-card--offline {
  --card-status-color: #9ca3af;
}

.device-monitor-card--maintenance {
  --card-status-color: #f59e0b;
}

.device-monitor-card--fault {
  --card-status-color: #ef4444;
}

.device-monitor-card--standby {
  --card-status-color: #3b82f6;
}

/* 设备头部 */
.device-header {
  margin-bottom: 16px;
}

.device-title-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.device-name {
  font-size: 20px;
  font-weight: 700;
  color: #1e293b;
  margin: 0;
  line-height: 1.3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  min-width: 0;
  padding-right: 12px;
}

.device-type-badge {
  font-size: 12px;
  font-weight: 600;
  color: white;
  background: linear-gradient(135deg, var(--badge-start), var(--badge-end));
  padding: 4px 10px;
  border-radius: 6px;
  flex-shrink: 0;
  white-space: nowrap;
  box-shadow: 0 2px 8px var(--badge-shadow);
}

/* 主题色定义 */
.device-type-badge[data-theme="blue"] {
  --badge-start: #3b82f6;
  --badge-end: #1d4ed8;
  --badge-shadow: rgba(59, 130, 246, 0.3);
}

.device-type-badge[data-theme="orange"] {
  --badge-start: #f97316;
  --badge-end: #ea580c;
  --badge-shadow: rgba(249, 115, 22, 0.3);
}

.device-type-badge[data-theme="purple"] {
  --badge-start: #a855f7;
  --badge-end: #7c3aed;
  --badge-shadow: rgba(168, 85, 247, 0.3);
}

.device-type-badge[data-theme="teal"] {
  --badge-start: #14b8a6;
  --badge-end: #0d9488;
  --badge-shadow: rgba(20, 184, 166, 0.3);
}

.device-type-badge[data-theme="indigo"] {
  --badge-start: #6366f1;
  --badge-end: #4f46e5;
  --badge-shadow: rgba(99, 102, 241, 0.3);
}

.device-type-badge[data-theme="gray"] {
  --badge-start: #6b7280;
  --badge-end: #4b5563;
  --badge-shadow: rgba(107, 114, 128, 0.3);
}

.device-type-badge[data-theme="red"] {
  --badge-start: #ef4444;
  --badge-end: #dc2626;
  --badge-shadow: rgba(239, 68, 68, 0.3);
}

.device-type-badge[data-theme="slate"] {
  --badge-start: #64748b;
  --badge-end: #475569;
  --badge-shadow: rgba(100, 116, 139, 0.3);
}

.device-type-badge[data-theme="pink"] {
  --badge-start: #ec4899;
  --badge-end: #db2777;
  --badge-shadow: rgba(236, 72, 153, 0.3);
}

.device-type-badge[data-theme="cyan"] {
  --badge-start: #06b6d4;
  --badge-end: #0891b2;
  --badge-shadow: rgba(6, 182, 212, 0.3);
}

.device-type-badge[data-theme="lime"] {
  --badge-start: #84cc16;
  --badge-end: #65a30d;
  --badge-shadow: rgba(132, 204, 22, 0.3);
}

.device-type-badge[data-theme="emerald"] {
  --badge-start: #10b981;
  --badge-end: #059669;
  --badge-shadow: rgba(16, 185, 129, 0.3);
}

.device-type-badge[data-theme="violet"] {
  --badge-start: #8b5cf6;
  --badge-end: #7c3aed;
  --badge-shadow: rgba(139, 92, 246, 0.3);
}

.device-type-badge[data-theme="amber"] {
  --badge-start: #f59e0b;
  --badge-end: #d97706;
  --badge-shadow: rgba(245, 158, 11, 0.3);
}

.device-subtitle-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.device-code {
  font-size: 12px;
  color: #94a3b8;
  margin: 0;
  font-weight: 500;
  font-family: "SF Mono", Monaco, "Consolas", monospace;
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--status-color);
  box-shadow: 0 0 8px var(--status-color);
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

.status-text {
  font-size: 11px;
  font-weight: 600;
  color: var(--status-color);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

/* 状态颜色 */
.status-running {
  --status-color: #10b981;
}

.status-offline {
  --status-color: #6b7280;
}

.status-maintenance {
  --status-color: #f59e0b;
}

.status-fault {
  --status-color: #ef4444;
}

.status-standby {
  --status-color: #3b82f6;
}

/* 批次信息 */
.batch-info {
  font-size: 13px;
  color: #475569;
  margin-bottom: 16px;
  padding: 8px 12px;
  background: rgba(59, 130, 246, 0.08);
  border-radius: 6px;
  border-left: 3px solid #3b82f6;
}

/* 关键参数 */
.key-params {
  display: flex;
  gap: 24px;
  margin-bottom: 16px;
}

.param-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.param-label {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
}

.param-value {
  font-size: 14px;
  color: #1e293b;
  font-weight: 700;
  font-family: "SF Mono", Monaco, "Consolas", monospace;
}

/* 实时预览区域 */
.live-preview {
  margin-bottom: 16px;
  background: rgba(241, 245, 249, 0.6);
  border-radius: 8px;
  padding: 12px;
  border: 1px solid rgba(0, 0, 0, 0.06);
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
}

.preview-title {
  font-size: 11px;
  color: #64748b;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.1em;
}

.preview-time {
  font-size: 11px;
  color: #94a3b8;
  font-family: "SF Mono", Monaco, "Consolas", monospace;
  font-weight: 500;
}

/* 预览数据 */
.preview-data {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.data-item {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 6px 0;
}

.data-label {
  font-size: 11px;
  color: #64748b;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex-shrink: 0;
  max-width: 60%;
}

.data-value {
  font-size: 14px;
  font-weight: 700;
  font-family: "SF Mono", Monaco, "Consolas", monospace;
  margin: 0 4px;
}

.data-extra {
  font-size: 11px;
  color: #64748b;
  font-weight: 500;
}

/* 自定义内容 */
.device-content {
  margin-bottom: 16px;
}

/* 操作按钮栏 */
.action-bar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding-top: 10px;
  border-top: 1px solid #f1f5f9;
}

.action-btn {
  flex: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn:hover {
  transform: translateY(-1px);
}

.action-btn:active {
  transform: translateY(0);
}

.action-btn span {
  display: inline;
}

/* 实时数据按钮 */
.action-realtime {
  background: #e0f2fe;
  color: #0284c7;
}

.action-realtime:hover {
  background: #bae6fd;
  color: #0369a1;
}

/* 历史查询按钮 */
.action-history {
  background: #fef3c7;
  color: #d97706;
}

.action-history:hover {
  background: #fde68a;
  color: #b45309;
}

/* 维护按钮 */
.action-maintenance {
  background: #ddd6fe;
  color: #7c3aed;
}

.action-maintenance:hover {
  background: #c4b5fd;
  color: #6d28d9;
}

/* 加载遮罩 */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: inherit;
  z-index: 10;
}

/* 尺寸变体 */
.device-monitor-card--small .device-name {
  font-size: 16px;
}

.device-monitor-card--small .data-value {
  font-size: 12px;
}

.device-monitor-card--large .device-name {
  font-size: 22px;
}

.device-monitor-card--large .data-value {
  font-size: 16px;
}

/* 响应式 */
@media (max-width: 768px) {
  .preview-data {
    grid-template-columns: 1fr;
  }

  .key-params {
    flex-direction: column;
    gap: 8px;
  }

  .action-bar {
    flex-wrap: wrap;
  }

  .action-btn {
    min-width: calc(25% - 6px);
  }
}
</style>
