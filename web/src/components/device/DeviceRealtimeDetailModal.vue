<template>
  <NModal
    v-model:show="visible"
    preset="card"
    :mask-closable="true"
    class="device-realtime-detail-modal"
    :style="{ width: '95vw', maxWidth: '95vw' }"
    :segmented="{ content: true, footer: 'soft' }"
    :closable="false"
  >
    <div v-if="device" class="realtime-detail-container">
      <button class="modal-close-btn" @click="visible = false">
        <TheIcon icon="mdi:close" :size="18" />
      </button>
      <!-- 设备头部信息 -->
      <div
        class="device-header-section"
        :style="{ background: headerGradient }"
      >
        <div class="header-left">
          <div class="title-row">
            <h2 class="device-title">
              {{ device.device_name || device.name || device.device_code }}
            </h2>
            <NTag size="medium" round :bordered="false" class="device-type-tag">
              {{ deviceTypeInfo.type_name || "未知类型" }}
            </NTag>
          </div>
          <p class="device-code">{{ device.device_code || device.id }}</p>
        </div>
        <div class="header-right">
          <NTag
            :type="getStatusTagType(device.status || device.device_status)"
            size="large"
            round
            :bordered="false"
            class="status-tag"
          >
            <template #icon>
              <div
                class="status-dot"
                :class="`status-${getStatusClass(
                  device.status || device.device_status
                )}`"
              ></div>
            </template>
            {{ getStatusText(device.status || device.device_status) }}
          </NTag>
        </div>
      </div>

      <!-- 监控指标卡片网格 -->
      <div class="metrics-grid">
        <div
          v-for="(field, index) in displayFields"
          :key="field.field_code"
          class="metric-card"
          :class="{
            'metric-card--inactive': !fieldVisibility[field.field_code],
          }"
          :style="getMetricCardStyle(index)"
          @click="toggleFieldVisibility(field.field_code)"
        >
          <div class="metric-header">
            <span class="metric-label">{{ field.field_name }}</span>
            <div
              class="metric-indicator"
              :style="{
                background: getCardColor(index),
                boxShadow: `0 0 8px ${getCardColor(index)}99`,
              }"
            ></div>
          </div>
          <div class="metric-value-container">
            <span class="metric-value">{{ formatMetricValue(field) }}</span>
            <span v-if="field.unit" class="metric-unit">{{ field.unit }}</span>
          </div>
          <!-- 隐藏状态提示 -->
          <div v-if="!fieldVisibility[field.field_code]" class="hidden-overlay">
            <TheIcon icon="material-symbols:visibility-off" :size="24" />
          </div>
        </div>
      </div>

      <!-- 趋势图表区域 -->
      <div class="chart-section">
        <div ref="chartContainer" class="chart-container"></div>
        <!-- 图例移到图表下方 -->
        <div class="chart-legend">
          <div
            v-for="(field, index) in displayFields"
            :key="`legend-${field.field_code}`"
            class="legend-item"
            :class="{
              'legend-item--inactive': !fieldVisibility[field.field_code],
            }"
            @click="toggleFieldVisibility(field.field_code)"
          >
            <span
              class="legend-dot"
              :style="{ background: getCardColor(index) }"
            ></span>
            <span class="legend-label">{{ field.field_name }}</span>
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="modal-footer">
        <NButton quaternary @click="handleClose">
          <template #icon>
            <TheIcon icon="material-symbols:close" />
          </template>
          关闭
        </NButton>
        <NButton type="primary" @click="handleRefresh">
          <template #icon>
            <TheIcon icon="material-symbols:refresh" />
          </template>
          刷新数据
        </NButton>
      </div>
    </template>
  </NModal>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted, nextTick } from "vue";
import { NModal, NTag, NButton } from "naive-ui";
import * as echarts from "echarts";
import TheIcon from "@/components/icon/TheIcon.vue";
import {
  getStatusText,
  getStatusTagType,
  getStatusClass,
} from "@/utils/device-helpers";

const props = defineProps({
  show: {
    type: Boolean,
    default: false,
  },
  device: {
    type: Object,
    default: null,
  },
  monitoringFields: {
    type: Array,
    default: () => [],
  },
  deviceTypeInfo: {
    type: Object,
    default: () => ({}),
  },
  colorTheme: {
    type: String,
    default: "blue",
  },
});

const emit = defineEmits(["update:show", "refresh"]);

const fallbackMonitoringFields = [
  {
    field_code: "preset_current",
    field_name: "预设电流",
    field_type: "float",
    unit: "A",
    is_monitoring_key: true,
    is_card_visible: true,
    sort_order: 1,
  },
  {
    field_code: "preset_voltage",
    field_name: "预设电压",
    field_type: "float",
    unit: "V",
    is_monitoring_key: true,
    is_card_visible: true,
    sort_order: 2,
  },
  {
    field_code: "weld_current",
    field_name: "焊接电流",
    field_type: "float",
    unit: "A",
    is_monitoring_key: true,
    is_card_visible: true,
    sort_order: 3,
  },
  {
    field_code: "weld_voltage",
    field_name: "焊接电压",
    field_type: "float",
    unit: "V",
    is_monitoring_key: true,
    is_card_visible: true,
    sort_order: 4,
  },
];

console.log("🔥🔥🔥 DeviceRealtimeDetailModal 组件已加载 - 新版本 🔥🔥🔥");

const visible = computed({
  get: () => props.show,
  set: (val) => emit("update:show", val),
});

// 监听 props 变化
watch(
  () => props.monitoringFields,
  (newVal) => {
    if (visible.value) {
      console.log("🔍 详情页 - monitoringFields 变化:", newVal);
    }
  },
  { immediate: true, deep: true }
);

// 获取头部渐变色（根据设备类型主题色）
const headerGradient = computed(() => {
  const gradients = {
    blue: "linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%)",
    orange: "linear-gradient(135deg, #f97316 0%, #ea580c 100%)",
    purple: "linear-gradient(135deg, #a855f7 0%, #7c3aed 100%)",
    teal: "linear-gradient(135deg, #14b8a6 0%, #0d9488 100%)",
    indigo: "linear-gradient(135deg, #6366f1 0%, #4f46e5 100%)",
    gray: "linear-gradient(135deg, #6b7280 0%, #4b5563 100%)",
    red: "linear-gradient(135deg, #ef4444 0%, #dc2626 100%)",
    slate: "linear-gradient(135deg, #64748b 0%, #475569 100%)",
    pink: "linear-gradient(135deg, #ec4899 0%, #db2777 100%)",
    cyan: "linear-gradient(135deg, #06b6d4 0%, #0891b2 100%)",
    lime: "linear-gradient(135deg, #84cc16 0%, #65a30d 100%)",
    green: "linear-gradient(135deg, #10b981 0%, #059669 100%)",
  };
  return gradients[props.colorTheme] || gradients.blue;
});

// 获取要显示的监测字段（使用 is_monitoring_key 过滤，排除 status 和 ts）
const displayFields = computed(() => {
  if (visible.value) {
    console.log("🔍 displayFields 计算属性被调用");
  }

  if (!props.monitoringFields || props.monitoringFields.length === 0) {
    if (visible.value) {
      console.log("ℹ️ 详情页 - 使用内置监测字段兜底");
    }
    return fallbackMonitoringFields;
  }

  console.log(
    "📋 详情页 - 原始监测字段:",
    JSON.parse(JSON.stringify(props.monitoringFields))
  );

  const filtered = props.monitoringFields
    .filter((field) => {
      // 使用 is_monitoring_key 而不是 is_card_visible
      // 排除 status 和 ts 字段
      const isMonitoring = field.is_monitoring_key === true;
      const isExcluded =
        field.field_code === "status" || field.field_code === "ts";
      const shouldShow = isMonitoring && !isExcluded;
      console.log(
        `🔍 详情页 - 字段 ${field.field_code}: is_monitoring_key=${field.is_monitoring_key}, is_card_visible=${field.is_card_visible}, shouldShow=${shouldShow}`
      );
      return shouldShow;
    })
    .sort((a, b) => (a.sort_order || 0) - (b.sort_order || 0));

  console.log(
    "✅ 详情页 - 过滤后的字段:",
    filtered.map((f) => f.field_code)
  );
  return filtered;
});

// 可见性状态管理（默认根据 is_card_visible 决定）
const fieldVisibility = ref<Record<string, boolean>>({});

// 初始化可见性状态
watch(
  displayFields,
  (fields) => {
    if (fields.length > 0) {
      const visibility: Record<string, boolean> = {};
      fields.forEach((field) => {
        // 默认只有 is_card_visible=true 的指标被选中
        visibility[field.field_code] = field.is_card_visible === true;
      });
      fieldVisibility.value = visibility;
      console.log("初始化字段可见性:", visibility);
    }
  },
  { immediate: true }
);

// 获取可见的字段（用于图表渲染）
const visibleFields = computed(() => {
  return displayFields.value.filter(
    (field) => fieldVisibility.value[field.field_code] === true
  );
});

// 切换字段可见性
function toggleFieldVisibility(fieldCode: string) {
  fieldVisibility.value[fieldCode] = !fieldVisibility.value[fieldCode];
  console.log(
    `切换字段 ${fieldCode} 可见性:`,
    fieldVisibility.value[fieldCode]
  );
  // 重新渲染图表
  if (chartInstance) {
    initChart();
  }
}

// 格式化监测指标值
function getFieldRawValue(fieldCode: string) {
  if (!props.device) return null;

  const topLevelValue = props.device[fieldCode];
  if (
    topLevelValue !== null &&
    topLevelValue !== undefined &&
    topLevelValue !== ""
  ) {
    return topLevelValue;
  }

  const realtimeDataValue = props.device?.realtime_data?.[fieldCode];
  if (
    realtimeDataValue !== null &&
    realtimeDataValue !== undefined &&
    realtimeDataValue !== ""
  ) {
    return realtimeDataValue;
  }

  if (fieldCode === "weld_current") {
    return (
      props.device.welding_current ??
      props.device.current ??
      props.device?.realtime_data?.welding_current ??
      props.device?.realtime_data?.current
    );
  }
  if (fieldCode === "weld_voltage") {
    return (
      props.device.welding_voltage ??
      props.device.voltage ??
      props.device?.realtime_data?.welding_voltage ??
      props.device?.realtime_data?.voltage
    );
  }

  return null;
}

function formatMetricValue(field: any) {
  if (!props.device) return "--";

  const value = getFieldRawValue(field.field_code);

  if (value === null || value === undefined || value === "") {
    return "--";
  }

  // 根据字段类型格式化
  if (field.field_type === "float") {
    const num = Number(value);
    return !isNaN(num) ? num.toFixed(3) : value;
  } else if (field.field_type === "int" || field.field_type === "integer") {
    const num = Number(value);
    return !isNaN(num) ? Math.round(num).toString() : value;
  } else if (field.field_type === "boolean") {
    return value ? "是" : "否";
  }

  return String(value);
}

// 获取卡片颜色类名（循环使用多种颜色）
function getCardColorClass(index: number) {
  const colors = [
    "blue",
    "green",
    "orange",
    "red",
    "purple",
    "cyan",
    "pink",
    "indigo",
    "teal",
    "lime",
  ];
  return colors[index % colors.length];
}

// 获取卡片颜色值
function getCardColor(index: number) {
  const colorMap = {
    blue: "#3b82f6",
    green: "#10b981",
    orange: "#f97316",
    red: "#ef4444",
    purple: "#a855f7",
    cyan: "#06b6d4",
    pink: "#ec4899",
    indigo: "#6366f1",
    teal: "#14b8a6",
    lime: "#84cc16",
  };
  const colorClass = getCardColorClass(index);
  return colorMap[colorClass] || "#3b82f6";
}

// 获取卡片样式（包含边框和顶部条纹颜色）
function getMetricCardStyle(index: number) {
  const color = getCardColor(index);
  return {
    borderColor: `${color}33`, // 20% 透明度
    "--card-color": color,
  };
}

// ECharts 实例
const chartContainer = ref<HTMLElement | null>(null);
let chartInstance: echarts.ECharts | null = null;
let realtimeChartTimer: number | null = null;

// 模拟历史数据（实际应该从API获取）
const generateMockHistoryData = () => {
  const now = Date.now();
  const data: any[] = [];

  for (let i = 60; i >= 0; i--) {
    const timestamp = now - i * 1000; // 每秒一个数据点
    const point: any = {
      timestamp: new Date(timestamp).toLocaleTimeString("zh-CN", {
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      }),
    };

    displayFields.value.forEach((field, fieldIndex) => {
      const currentValue = getFieldRawValue(field.field_code);
      if (currentValue !== null && currentValue !== undefined) {
        const baseValue = Number(currentValue);
        const phase = ((now / 1000 + i) % 120) / (7 + fieldIndex * 0.9);
        const waveA = Math.sin(phase) * 0.045;
        const waveB = Math.sin(phase * 0.37 + fieldIndex) * 0.028;
        const microWave = Math.cos(phase * 1.73 + fieldIndex * 0.6) * 0.012;
        const ratio = waveA + waveB + microWave;
        const variation = baseValue * ratio;
        point[field.field_code] = Number((baseValue + variation).toFixed(3));
      } else {
        point[field.field_code] = 0;
      }
    });

    data.push(point);
  }

  return data;
};

// 初始化图表
const initChart = () => {
  if (!chartContainer.value) {
    console.warn("图表容器未找到");
    return;
  }

  if (visibleFields.value.length === 0) {
    console.warn("没有可见的监测字段");
    // 清空图表
    if (chartInstance) {
      chartInstance.clear();
    }
    return;
  }

  if (chartInstance?.isDisposed()) {
    chartInstance = null;
  }

  if (!chartInstance) {
    chartInstance = echarts.init(chartContainer.value);
  }

  const historyData = generateMockHistoryData();
  const timestamps = historyData.map((d) => d.timestamp);

  console.log("图表数据:", {
    totalFields: displayFields.value.length,
    visibleFields: visibleFields.value.length,
    dataPoints: historyData.length,
  });

  const colorMap = {
    blue: "#3b82f6",
    green: "#10b981",
    orange: "#f97316",
    red: "#ef4444",
    purple: "#a855f7",
    cyan: "#06b6d4",
    pink: "#ec4899",
    indigo: "#6366f1",
    teal: "#14b8a6",
    lime: "#84cc16",
  };

  // 只为可见字段创建系列
  const series = displayFields.value
    .map((field, index) => {
      // 如果字段不可见，跳过
      if (!fieldVisibility.value[field.field_code]) {
        return null;
      }

      const colorClass = getCardColorClass(index);
      const color = colorMap[colorClass] || "#3b82f6";
      const seriesData = historyData.map((d) => d[field.field_code]);

      return {
        name: field.field_name,
        type: "line",
        smooth: true,
        symbol: "circle",
        symbolSize: 4,
        showSymbol: false,
        data: seriesData,
        lineStyle: {
          width: 3,
          color: color,
        },
        itemStyle: {
          color: color,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: `${color}40` },
            { offset: 1, color: `${color}05` },
          ]),
        },
        emphasis: {
          focus: "series",
        },
      };
    })
    .filter((s) => s !== null); // 过滤掉 null 值

  const option = {
    animation: true,
    animationDuration: 1000,
    grid: {
      left: "50px",
      right: "30px",
      bottom: "40px",
      top: "20px",
      containLabel: false,
    },
    xAxis: {
      type: "category",
      data: timestamps,
      boundaryGap: false,
      axisLine: {
        lineStyle: {
          color: "#e5e7eb",
          width: 1,
        },
      },
      axisLabel: {
        color: "#9ca3af",
        fontSize: 11,
        interval: 9,
        rotate: 0,
      },
      axisTick: {
        show: false,
      },
      splitLine: {
        show: false,
      },
    },
    yAxis: {
      type: "value",
      axisLine: {
        show: false,
      },
      axisLabel: {
        color: "#9ca3af",
        fontSize: 11,
      },
      axisTick: {
        show: false,
      },
      splitLine: {
        lineStyle: {
          color: "#f3f4f6",
          type: "dashed",
          width: 1,
        },
      },
    },
    series: series,
    tooltip: {
      trigger: "axis",
      backgroundColor: "rgba(255, 255, 255, 0.96)",
      borderColor: "#e5e7eb",
      borderWidth: 1,
      padding: [8, 12],
      textStyle: {
        color: "#374151",
        fontSize: 12,
      },
      axisPointer: {
        type: "cross",
        lineStyle: {
          color: "#9ca3af",
          type: "dashed",
          width: 1,
        },
        crossStyle: {
          color: "#9ca3af",
        },
      },
    },
  };

  console.log("设置图表配置，系列数量:", series.length);
  chartInstance.setOption(option);

  setTimeout(() => {
    chartInstance?.resize();
  }, 80);
};

const handleResize = () => {
  chartInstance?.resize();
};

const handleClose = () => {
  visible.value = false;
};

const handleRefresh = () => {
  emit("refresh", props.device);
  if (chartInstance) {
    initChart();
  }
};

function startRealtimeChartTimer() {
  if (realtimeChartTimer !== null) {
    window.clearInterval(realtimeChartTimer);
    realtimeChartTimer = null;
  }
  realtimeChartTimer = window.setInterval(() => {
    if (visible.value && chartInstance) {
      initChart();
    }
  }, 1500);
}

function stopRealtimeChartTimer() {
  if (realtimeChartTimer !== null) {
    window.clearInterval(realtimeChartTimer);
    realtimeChartTimer = null;
  }
}

// 监听显示状态变化
watch(visible, async (newVal) => {
  if (newVal) {
    await nextTick();
    initChart();
    startRealtimeChartTimer();
  } else {
    stopRealtimeChartTimer();
  }
});

// 监听设备数据变化，更新图表
watch(
  () => props.device,
  () => {
    if (visible.value && chartInstance) {
      initChart();
    }
  },
  { deep: true }
);

onUnmounted(() => {
  stopRealtimeChartTimer();
  window.removeEventListener("resize", handleResize);
  if (chartInstance) {
    chartInstance.dispose();
    chartInstance = null;
  }
});

onMounted(() => {
  window.addEventListener("resize", handleResize);
});
</script>

<style scoped>
/* 覆盖 NModal 的默认样式 */
:deep(.n-card) {
  height: 90vh;
  display: flex;
  flex-direction: column;
}

:deep(.n-card__content) {
  flex: 1;
  padding: 0 !important;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

:deep(.n-card-header) {
  flex-shrink: 0;
}

:deep(.n-card__footer) {
  flex-shrink: 0;
}

.device-realtime-detail-modal {
  --color-blue: #3b82f6;
  --color-green: #10b981;
  --color-orange: #f97316;
  --color-red: #ef4444;
  --color-purple: #a855f7;
  --color-cyan: #06b6d4;
  --color-pink: #ec4899;
  --color-indigo: #6366f1;
  --color-teal: #14b8a6;
  --color-lime: #84cc16;
}

.realtime-detail-container {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 20px;
  height: 100%;
  overflow: hidden;
}

.modal-close-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 999px;
  background: rgba(15, 23, 42, 0.08);
  color: #64748b;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 2;
}

.modal-close-btn:hover {
  background: rgba(15, 23, 42, 0.14);
  color: #334155;
}

/* 设备头部 */
.device-header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-radius: 16px;
  color: white;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  flex-shrink: 0;
}

.header-left {
  flex: 1;
}

.title-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.device-title {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  color: white;
  letter-spacing: -0.5px;
}

/* 设备类型标签 */
.device-type-tag {
  background: rgba(255, 255, 255, 0.25) !important;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3) !important;
  color: white !important;
  font-weight: 600;
  font-size: 13px;
  padding: 4px 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  flex-shrink: 0;
}

.device-type-tag :deep(.n-tag__content) {
  color: white !important;
}

.device-code {
  margin: 0;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
  font-family: "SF Mono", Monaco, "Consolas", monospace;
  font-weight: 500;
}

.header-right {
  flex-shrink: 0;
}

/* 状态标签样式优化 */
.status-tag {
  background: rgba(255, 255, 255, 0.25) !important;
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.3) !important;
  color: white !important;
  font-weight: 600;
  padding: 8px 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.status-tag :deep(.n-tag__content) {
  color: white !important;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
  margin-right: 4px;
}

.status-dot.status-running {
  background: #10b981;
  box-shadow: 0 0 8px rgba(16, 185, 129, 0.6);
  animation: pulse-status 2s infinite;
}

.status-dot.status-offline {
  background: #6b7280;
}

.status-dot.status-fault {
  background: #ef4444;
  animation: pulse-status 2s infinite;
}

.status-dot.status-standby {
  background: #f59e0b;
}

@keyframes pulse-status {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* 监控指标卡片网格 - 自适应列数 */
.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 16px;
  flex-shrink: 0;
  max-height: 200px;
  overflow-y: auto;
}

.metric-card {
  position: relative;
  padding: 16px;
  border-radius: 12px;
  background: white;
  border: 2px solid;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  overflow: hidden;
  min-height: 100px;
  cursor: pointer;
  user-select: none;
}

.metric-card::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: var(--card-color);
}

.metric-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
}

/* 隐藏状态 */
.metric-card--inactive {
  opacity: 0.5;
  filter: grayscale(0.5);
}

.metric-card--inactive:hover {
  opacity: 0.7;
}

.hidden-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9ca3af;
  backdrop-filter: blur(2px);
}

.metric-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.metric-label {
  font-size: 12px;
  font-weight: 600;
  color: #64748b;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.metric-indicator {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  animation: pulse-indicator 2s infinite;
}

@keyframes pulse-indicator {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

.metric-value-container {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.metric-value {
  font-size: 32px;
  font-weight: 700;
  color: #1e293b;
  font-family: "SF Mono", Monaco, "Consolas", monospace;
  line-height: 1;
}

.metric-unit {
  font-size: 14px;
  font-weight: 600;
  color: #64748b;
}

/* 图表区域 */
.chart-section {
  flex: 1;
  background: white;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  display: flex;
  flex-direction: column;
  min-height: 400px; /* 确保最小高度 */
  overflow: hidden;
}

.chart-container {
  flex: 1;
  width: 100%;
  min-height: 350px; /* 确保图表有足够的高度 */
  height: 100%;
}

/* 图例在图表下方 */
.chart-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  justify-content: center;
  padding-top: 16px;
  border-top: 1px solid #f0f0f0;
  margin-top: 16px;
  flex-shrink: 0;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 6px 12px;
  border-radius: 6px;
  transition: all 0.2s ease;
  user-select: none;
}

.legend-item:hover {
  background: #f3f4f6;
}

/* 隐藏状态 */
.legend-item--inactive {
  opacity: 0.4;
}

.legend-item--inactive:hover {
  opacity: 0.6;
}

.legend-item--inactive .legend-dot {
  background: #d1d5db !important;
}

.legend-item--inactive .legend-label {
  text-decoration: line-through;
  color: #9ca3af;
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  flex-shrink: 0;
}

.legend-label {
  font-size: 13px;
  font-weight: 500;
  color: #64748b;
}

/* 模态框底部 */
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

/* 响应式 */
@media (max-width: 768px) {
  .device-header-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }

  .device-title {
    font-size: 22px;
  }

  .metrics-grid {
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  }

  .metric-value {
    font-size: 24px;
  }

  .chart-legend {
    gap: 12px;
  }
}
</style>
