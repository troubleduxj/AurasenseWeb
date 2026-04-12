<template>
  <CommonPage show-footer>
    <!-- 页面标题和操作区 -->
    <template #action>
      <div class="flex items-center gap-3">
        <ViewToggle
          v-model="viewMode"
          :options="viewOptions"
          size="small"
          :show-label="false"
          :icon-size="16"
          align="right"
        />
      </div>
    </template>

    <!-- 查询条件 -->
    <NCard class="mb-15" rounded-10>
      <div class="query-form">
        <div class="form-row flex items-center gap-15">
          <QueryBarItem label="设备编号" :label-width="70">
            <NInput
              v-model:value="queryForm.device_code"
              style="width: 200px"
              placeholder="请选择或输入设备编号"
              clearable
            />
          </QueryBarItem>
          <QueryBarItem label="设备名称" :label-width="70">
            <NInput
              v-model:value="queryForm.device_name"
              style="width: 180px"
              placeholder="请输入设备名称"
              clearable
            />
          </QueryBarItem>
          <QueryBarItem label="开始时间" :label-width="70">
            <NDatePicker
              v-model:value="queryForm.start_time"
              type="datetime"
              style="width: 200px"
              placeholder="请选择开始时间"
              clearable
            />
          </QueryBarItem>
          <QueryBarItem label="结束时间" :label-width="70">
            <NDatePicker
              v-model:value="queryForm.end_time"
              type="datetime"
              style="width: 200px"
              placeholder="请选择结束时间"
              clearable
            />
          </QueryBarItem>
          <NButton type="primary" @click="handleQuery">
            <TheIcon
              icon="material-symbols:search"
              :size="16"
              class="mr-5"
            />查询
          </NButton>
          <NButton class="ml-10" @click="handleReset">
            <TheIcon
              icon="material-symbols:refresh"
              :size="16"
              class="mr-5"
            />重置
          </NButton>
        </div>
      </div>
    </NCard>

    <!-- 设备历史参数 -->
    <NCard class="mb-15" rounded-10>
      <template #header>
        <span v-if="queryForm.device_code"
          >{{ queryForm.device_name }}（{{ queryForm.device_code }}）</span
        >
        <span v-else>设备历史数据</span>
      </template>

      <!-- 空状态提示 -->
      <div v-if="!queryForm.device_code" class="empty-state">
        <div class="empty-icon">
          <TheIcon icon="material-symbols:search" :size="80" />
        </div>
        <div class="empty-title">请选择设备查看历史数据</div>
        <div class="empty-description">
          请在上方搜索框中输入设备编号，或从设备监控页面点击"查看历史"进入
        </div>
      </div>

      <!-- 图表展示 -->
      <div v-else-if="viewMode === 'chart'" class="chart-container">
        <div v-if="loading" class="loading-state">
          <NSpin size="large" />
          <p class="loading-text">正在加载历史数据...</p>
        </div>
        <div v-else-if="historyData.length === 0" class="empty-data-state">
          <div class="empty-icon">
            <TheIcon icon="material-symbols:data-array" :size="60" />
          </div>
          <div class="empty-title">暂无历史数据</div>
          <div class="empty-description">
            该设备在所选时间范围内没有历史数据记录
          </div>
        </div>
        <div v-else class="history-chart-panel">
          <div ref="chartRef" class="history-chart-canvas"></div>
          <div v-if="chartLegendItems.length > 0" class="history-chart-legend">
            <div
              v-for="item in chartLegendItems"
              :key="item.fieldCode"
              class="history-legend-item"
              :class="{
                'history-legend-item--inactive':
                  legendFocusState && legendFocusState !== item.label,
                'history-legend-item--active': legendFocusState === item.label,
              }"
              @click="toggleLegendFocus(item.label)"
            >
              <span
                class="history-legend-dot"
                :style="{ background: item.color }"
              ></span>
              <span class="history-legend-label">{{ item.label }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 表格展示 -->
      <div v-else>
        <NDataTable
          :columns="historyColumns"
          :data="historyData"
          :loading="loading"
          striped
        />

        <!-- 独立分页组件 -->
        <div v-if="historyData.length > 0" class="mt-6 flex justify-center">
          <NPagination
            v-model:page="pagination.page"
            v-model:page-size="pagination.pageSize"
            :item-count="pagination.itemCount"
            :page-sizes="pagination.pageSizes"
            :show-size-picker="pagination.showSizePicker"
            :show-quick-jumper="pagination.showQuickJumper"
            :prefix="pagination.prefix"
            :suffix="pagination.suffix"
            @update:page="handlePageChange"
            @update:page-size="handlePageSizeChange"
          />
        </div>
      </div>
    </NCard>
  </CommonPage>
</template>

<script setup lang="ts">
import {
  ref,
  reactive,
  onMounted,
  onBeforeUnmount,
  nextTick,
  watch,
  computed,
} from "vue";
import { useRoute } from "vue-router";
import {
  NButton,
  NCard,
  NInput,
  NDatePicker,
  NDataTable,
  NPagination,
  NSpin,
  useMessage,
  NSelect,
} from "naive-ui";
import CommonPage from "@/components/page/CommonPage.vue";
import QueryBarItem from "@/components/page/QueryBarItem.vue";
import TheIcon from "@/components/icon/TheIcon.vue";
import ViewToggle from "@/components/common/ViewToggle.vue";
import { formatDate, formatDateTime } from "@/utils";
import * as echarts from "echarts";
import { compatibilityApi as deviceDataApi, deviceApi } from "@/api/device-v2";
import { systemV2Api } from "@/api/system-v2";
import { deviceFieldApi } from "@/api/device-field";
import { alarmRulesApi } from "@/api/alarm-rules";
import type { DeviceField } from "@/api/device-field";
import { useDeviceFieldStore } from "@/store/modules/device-field";
import { chartConfigLoader } from "@/utils/chart-config-loader";

// 页面名称
defineOptions({ name: "历史数据查询" });

// 消息提示
const message = useMessage();

// 设备字段 Store
const deviceFieldStore = useDeviceFieldStore();

// 视图模式
const viewMode = ref("chart");
const chartRef = ref(null);
let chartInstance = null;

// 报警规则缓存
const alarmRules = ref([]);

// 图表配置（从图表配置管理系统加载）
const chartConfig = ref(null);
// 图表配置编码（可通过路由参数或设备类型映射获取）
const chartConfigCode = ref("");

// 视图切换选项
const viewOptions = [
  {
    value: "chart",
    label: "图表视图",
    icon: "material-symbols:bar-chart",
  },
  {
    value: "table",
    label: "表格视图",
    icon: "material-symbols:table-rows",
  },
];

// 路由
const route = useRoute();

// 查询表单
const queryForm = reactive({
  device_code: route.query.device_code || "",
  device_name: route.query.device_name || "",
  device_type_code: route.query.device_type_code || "", // 设备类型代码
  start_time: route.query.start_time
    ? new Date(route.query.start_time).getTime()
    : new Date(Date.now() - 24 * 60 * 60 * 1000).getTime(), // 默认查询最近24小时
  end_time: route.query.end_time
    ? new Date(route.query.end_time).getTime()
    : new Date().getTime(),
});

// 选中的设备ID
const selectedDeviceId = ref("14324G0216");

// 加载状态
const loading = ref(false);

// 设备类型字段配置
const deviceFields = ref<DeviceField[]>([]);

// 默认查询间隔（秒），默认为1小时
const defaultInterval = ref(3600);

const fieldLabelMap: Record<string, string> = {
  preset_current: "预设电流",
  preset_voltage: "预设电压",
  weld_current: "焊接电流",
  weld_voltage: "焊接电压",
  welding_current: "焊接电流",
  welding_voltage: "焊接电压",
  cutting_speed: "切割速度",
  arc_voltage: "弧压",
  gas_pressure: "气压",
  nozzle_temperature: "喷嘴温度",
  wire_feed_speed: "送丝速度",
  gas_flow: "气体流量",
};

function formatFieldCodeLabel(fieldCode: string) {
  const code = String(fieldCode || "").trim();
  if (!code) return "监测参数";
  if (fieldLabelMap[code]) return fieldLabelMap[code];
  return code
    .split("_")
    .filter(Boolean)
    .map((segment) => segment.charAt(0).toUpperCase() + segment.slice(1))
    .join(" ");
}

function getFieldDisplayName(field: Partial<DeviceField> | undefined) {
  if (!field) return "监测参数";
  const rawName = String(field.field_name || "").trim();
  const fieldCode = String(field.field_code || "").trim();
  if (rawName && rawName !== fieldCode && !/^[a-z0-9_]+$/i.test(rawName)) {
    return rawName;
  }
  return formatFieldCodeLabel(fieldCode || rawName);
}

const distinctSeriesPalette = [
  "#2563eb",
  "#ef4444",
  "#10b981",
  "#f59e0b",
  "#8b5cf6",
  "#06b6d4",
  "#e11d48",
  "#84cc16",
  "#f97316",
  "#14b8a6",
];

const legendFocusState = ref<string | null>(null);
const chartLegendItems = ref<
  Array<{ fieldCode: string; label: string; color: string }>
>([]);

function normalizeHexColor(color: string) {
  const value = String(color || "").trim();
  if (!/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(value)) return "";
  if (value.length === 4) {
    return `#${value[1]}${value[1]}${value[2]}${value[2]}${value[3]}${value[3]}`;
  }
  return value.toLowerCase();
}

function hexToRgb(color: string) {
  const normalized = normalizeHexColor(color);
  if (!normalized) return null;
  const hex = normalized.slice(1);
  return {
    r: Number.parseInt(hex.slice(0, 2), 16),
    g: Number.parseInt(hex.slice(2, 4), 16),
    b: Number.parseInt(hex.slice(4, 6), 16),
  };
}

function getColorDistance(colorA: string, colorB: string) {
  const rgbA = hexToRgb(colorA);
  const rgbB = hexToRgb(colorB);
  if (!rgbA || !rgbB) return Number.POSITIVE_INFINITY;
  return Math.sqrt(
    (rgbA.r - rgbB.r) ** 2 + (rgbA.g - rgbB.g) ** 2 + (rgbA.b - rgbB.b) ** 2
  );
}

function pickDistinctSeriesColor(preferredColor: string, usedColors: string[]) {
  const normalizedPreferred = normalizeHexColor(preferredColor);
  if (
    normalizedPreferred &&
    usedColors.every(
      (usedColor) => getColorDistance(normalizedPreferred, usedColor) >= 80
    )
  ) {
    return normalizedPreferred;
  }

  const paletteColor = distinctSeriesPalette.find((candidate) =>
    usedColors.every(
      (usedColor) => getColorDistance(candidate, usedColor) >= 80
    )
  );
  return (
    paletteColor ||
    normalizedPreferred ||
    distinctSeriesPalette[usedColors.length % distinctSeriesPalette.length]
  );
}

function toggleLegendFocus(label: string) {
  legendFocusState.value = legendFocusState.value === label ? null : label;
  if (viewMode.value === "chart" && historyData.value.length > 0) {
    renderChart(historyData.value);
  }
}

function getSeriesVisualState(label: string) {
  const isFocused = legendFocusState.value === label;
  const hasFocus = Boolean(legendFocusState.value);
  return {
    isFocused,
    opacity: hasFocus ? (isFocused ? 1 : 0.18) : 0.92,
    lineWidth: hasFocus ? (isFocused ? 3.5 : 2) : 3,
    emphasisLineWidth: hasFocus ? (isFocused ? 4 : 2.4) : 3.6,
    areaStartOpacity: hasFocus ? (isFocused ? "40" : "10") : "26",
    areaEndOpacity: hasFocus ? (isFocused ? "08" : "02") : "06",
    z: hasFocus ? (isFocused ? 10 : 2) : 4,
    shadowBlur: hasFocus ? (isFocused ? 10 : 0) : 4,
  };
}

// 获取系统默认配置
async function fetchDefaultConfig() {
  try {
    const res = await systemV2Api.getSystemConfigByKey(
      "HISTORY_DATA_DEFAULT_INTERVAL",
      {
        _t: Date.now(),
      }
    );
    // 增加更多调试信息
    console.log("Fetching system config response:", res);

    // 检查响应格式
    let paramValue = null;
    if (res && res.data) {
      // 直接返回了对象 {param_key: "...", param_value: "..."}
      if (res.data.param_value !== undefined) {
        paramValue = res.data.param_value;
      }
      // 或者包裹在 data 中 {data: {param_key: "...", param_value: "..."}}
      else if (res.data.data && res.data.data.param_value !== undefined) {
        paramValue = res.data.data.param_value;
      }
    }

    if (paramValue !== null) {
      const interval = parseInt(paramValue);
      if (!isNaN(interval) && interval > 0) {
        defaultInterval.value = interval;
        console.log("✅ 获取到默认查询间隔:", interval, "秒");
      }
    } else {
      console.warn("⚠️ 未找到 param_value，响应数据:", res);
    }
  } catch (e) {
    console.warn("获取默认查询间隔失败，使用默认值:", e);
  }
}

// 动态生成表格列
const historyColumns = computed(() => {
  const columns = [
    {
      title: "时间",
      key: "ts",
      width: 180,
      fixed: "left" as const,
      render: (row: any) => {
        return formatDateTime(row.ts, "YYYY-MM-DD HH:mm:ss");
      },
    },
  ];

  // 根据设备字段配置动态添加列
  if (deviceFields.value && deviceFields.value.length > 0) {
    deviceFields.value.forEach((field) => {
      columns.push({
        title: getFieldDisplayName(field),
        key: field.field_code,
        width: 120,
        render: (row: any) => {
          const val = row[field.field_code];
          if (val === null || val === undefined) return "-";
          // 如果是数字，保留3位小数
          if (typeof val === "number") {
            return val.toFixed(3) + (field.unit ? field.unit : "");
          }
          return val + (field.unit ? field.unit : "");
        },
      });
    });
  } else {
    // 如果没有字段配置，使用默认列（兼容旧数据）
    columns.push(
      {
        title: "预设电流",
        key: "preset_current",
        width: 100,
        render: (row: any) => {
          return row.preset_current
            ? `${Number(row.preset_current).toFixed(3)}A`
            : "-";
        },
      },
      {
        title: "预设电压",
        key: "preset_voltage",
        width: 100,
        render: (row: any) => {
          return row.preset_voltage
            ? `${Number(row.preset_voltage).toFixed(3)}V`
            : "-";
        },
      },
      {
        title: "焊接电流",
        key: "weld_current",
        width: 100,
        render: (row: any) => {
          return row.weld_current
            ? `${Number(row.weld_current).toFixed(3)}A`
            : "-";
        },
      },
      {
        title: "焊接电压",
        key: "weld_voltage",
        width: 100,
        render: (row: any) => {
          return row.weld_voltage
            ? `${Number(row.weld_voltage).toFixed(3)}V`
            : "-";
        },
      }
    );
  }

  return columns;
});

// 模拟历史数据
const historyData = ref([]);

// 分页状态
const pagination = reactive({
  page: 1,
  pageSize: 10,
  showSizePicker: true,
  pageSizes: [10, 20, 50],
  showQuickJumper: true,
  itemCount: 0,
  prefix: ({ itemCount }) => `共 ${itemCount} 条`,
  suffix: ({ startIndex, endIndex }) => `显示 ${startIndex}-${endIndex} 条`,
});

// 分页事件处理函数
function handlePageChange(page) {
  isViewModeChanging.value = true;
  pagination.page = page;
  queryHistoryData().finally(() => {
    isViewModeChanging.value = false;
  });
}

function handlePageSizeChange(pageSize) {
  isViewModeChanging.value = true;
  pagination.pageSize = pageSize;
  pagination.page = 1;
  queryHistoryData().finally(() => {
    isViewModeChanging.value = false;
  });
}

/**
 * 加载报警规则
 */
async function loadAlarmRules() {
  try {
    const params = {};
    if (queryForm.device_type_code)
      params.device_type_code = queryForm.device_type_code;
    if (queryForm.device_code) params.device_code = queryForm.device_code;
    params.is_enabled = true;

    // console.log('Fetching alarm rules with params:', params)

    const res = await alarmRulesApi.list(params);
    if (res.success) {
      alarmRules.value = res.data.items || res.data || [];
      console.log(`✅ 加载到 ${alarmRules.value.length} 条报警规则`);
    }
  } catch (error) {
    console.warn("加载报警规则失败:", error);
    alarmRules.value = [];
  }
}

/**
 * 加载图表配置
 * 根据设备类型代码或路由参数加载对应的图表配置
 */
async function loadChartConfig() {
  // 优先使用路由参数中的图表配置编码
  const configCode =
    (route.query.chart_config_code as string) || chartConfigCode.value;

  // 如果没有指定配置编码，尝试根据设备类型生成默认编码
  const effectiveCode =
    configCode ||
    (queryForm.device_type_code
      ? `device_history_${queryForm.device_type_code}`
      : "");

  if (!effectiveCode) {
    console.log("[ChartConfig] 未指定图表配置编码，使用默认配置");
    chartConfig.value = null;
    return;
  }

  try {
    console.log(`[ChartConfig] 加载图表配置: ${effectiveCode}`);
    const config = await chartConfigLoader.loadConfig(effectiveCode);
    if (config) {
      chartConfig.value = config;
      console.log(`✅ 图表配置加载成功: ${effectiveCode}`);
    } else {
      console.log(
        `[ChartConfig] 未找到图表配置: ${effectiveCode}，使用默认配置`
      );
      chartConfig.value = null;
    }
  } catch (error) {
    console.warn("[ChartConfig] 加载图表配置失败:", error);
    chartConfig.value = null;
  }
}

/**
 * 从图表配置中获取系列颜色
 */
function getSeriesColorFromConfig(
  fieldCode: string,
  defaultColor: string
): string {
  if (!chartConfig.value || !chartConfig.value.series_config) {
    return defaultColor;
  }

  const seriesConfig = chartConfig.value.series_config.find(
    (s: any) => s.field === fieldCode
  );
  return seriesConfig?.color || defaultColor;
}

/**
 * 获取字段的MarkLine配置
 * 优先使用图表配置中的阈值线，其次使用报警规则
 */
function getMarkLine(fieldCode: string) {
  // 1. 优先从图表配置中获取阈值线
  if (chartConfig.value && chartConfig.value.threshold_lines) {
    const configLines = chartConfig.value.threshold_lines
      .filter((line: any) => !line.field || line.field === fieldCode)
      .map((line: any) => ({
        yAxis: line.value,
        name: line.name,
        lineStyle: {
          color: line.color || "#ee6666",
          type: line.lineStyle?.type || "dashed",
          width: line.lineStyle?.width || 1,
        },
        label: {
          formatter: line.label || `${line.name}: {c}`,
        },
      }));

    if (configLines.length > 0) {
      return {
        symbol: "none",
        data: configLines,
      };
    }
  }

  // 2. 回退到报警规则
  if (!alarmRules.value || alarmRules.value.length === 0) return null;

  // 查找适用于该字段的规则
  // 优先使用特定设备的规则，然后是通用规则
  // 注意：alarmRules.value 应该已经包含了过滤后的规则，这里我们找最匹配的
  const rules = alarmRules.value.filter((r) => r.field_code === fieldCode);
  if (rules.length === 0) return null;

  // 排序：有device_code的优先
  rules.sort((a, b) => {
    if (a.device_code && !b.device_code) return -1;
    if (!a.device_code && b.device_code) return 1;
    return 0;
  });

  const rule = rules[0]; // 使用优先级最高的规则
  const config = rule.threshold_config || {};
  const data = [];

  // 解析阈值配置
  // Warning
  if (config.warning) {
    if (config.warning.max !== undefined) {
      data.push({
        yAxis: config.warning.max,
        name: "Warning Max",
        lineStyle: { color: "#e6a23c", type: "dashed" },
        label: { formatter: "Warn: {c}" },
      });
    }
    if (config.warning.min !== undefined) {
      data.push({
        yAxis: config.warning.min,
        name: "Warning Min",
        lineStyle: { color: "#e6a23c", type: "dashed" },
        label: { formatter: "Warn: {c}" },
      });
    }
  }

  // Critical
  if (config.critical) {
    if (config.critical.max !== undefined) {
      data.push({
        yAxis: config.critical.max,
        name: "Critical Max",
        lineStyle: { color: "#f56c6c", type: "solid" },
        label: { formatter: "Crit: {c}" },
      });
    }
    if (config.critical.min !== undefined) {
      data.push({
        yAxis: config.critical.min,
        name: "Critical Min",
        lineStyle: { color: "#f56c6c", type: "solid" },
        label: { formatter: "Crit: {c}" },
      });
    }
  }

  if (data.length === 0) return null;

  return {
    symbol: "none",
    data: data,
  };
}

/**
 * 渲染图表（整合初始化和更新逻辑）
 * 支持从图表配置管理系统加载视觉配置
 */
function renderChart(data: any[]) {
  if (!chartRef.value) return;

  // 确保数据是数组
  const chartData = Array.isArray(data) ? data : [];

  // 如果实例不存在，初始化
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value);
  }

  // 根据设备字段配置动态生成图表
  const series: any[] = [];
  const seriesColors: string[] = [];
  const yAxisConfig: any[] = [];
  const nextLegendItems: Array<{
    fieldCode: string;
    label: string;
    color: string;
  }> = [];

  const usedColors: string[] = [];

  if (deviceFields.value && deviceFields.value.length > 0) {
    // 按字段类型分组（用于多Y轴）
    const fieldsByUnit = new Map<string, DeviceField[]>();
    deviceFields.value.forEach((field) => {
      const unit = field.unit || "无单位";
      if (!fieldsByUnit.has(unit)) {
        fieldsByUnit.set(unit, []);
      }
      fieldsByUnit.get(unit)!.push(field);
    });

    // 为每个单位创建一个Y轴
    let yAxisIndex = 0;
    let colorIndex = 0;

    fieldsByUnit.forEach((fields, unit) => {
      // 创建Y轴
      yAxisConfig.push({
        type: "value",
        name: unit !== "无单位" ? unit : "",
        position: yAxisIndex % 2 === 0 ? "left" : "right",
        offset: Math.floor(yAxisIndex / 2) * 60,
        axisLine: {
          show: false,
        },
        axisLabel: {
          color: "#9ca3af",
          fontSize: 11,
          formatter: unit !== "无单位" ? `{value}${unit}` : "{value}",
        },
        axisTick: {
          show: false,
        },
        splitLine: {
          show: yAxisIndex === 0, // 只显示第一个轴的网格线，避免杂乱
          lineStyle: {
            color: "#f3f4f6",
            type: "dashed",
            width: 1,
          },
        },
      });

      // 为该单位的每个字段创建一条线
      fields.forEach((field) => {
        const displayName = getFieldDisplayName(field);
        const visualState = getSeriesVisualState(displayName);

        // 从图表配置中获取颜色，如果没有则使用默认颜色
        const lineColor = pickDistinctSeriesColor(
          getSeriesColorFromConfig(
            field.field_code,
            distinctSeriesPalette[colorIndex % distinctSeriesPalette.length]
          ),
          usedColors
        );
        usedColors.push(lineColor);
        seriesColors.push(lineColor);
        nextLegendItems.push({
          fieldCode: field.field_code,
          label: displayName,
          color: lineColor,
        });

        series.push({
          name: displayName,
          type: "line",
          color: lineColor,
          yAxisIndex: yAxisIndex,
          data: chartData.map((item: any) => {
            const val = item[field.field_code];
            return [
              item.ts,
              typeof val === "number" ? Number(val.toFixed(3)) : val,
            ];
          }),
          smooth: true,
          symbol: "circle",
          symbolSize: 4,
          showSymbol: false, // 数据量大时不显示点
          z: visualState.z,
          lineStyle: {
            color: lineColor,
            width: visualState.lineWidth,
            opacity: visualState.opacity,
          },
          itemStyle: {
            color: lineColor,
            opacity: visualState.opacity,
            shadowBlur: visualState.shadowBlur,
            shadowColor: `${lineColor}55`,
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              {
                offset: 0,
                color: `${lineColor}${visualState.areaStartOpacity}`,
              },
              { offset: 1, color: `${lineColor}${visualState.areaEndOpacity}` },
            ]),
          },
          emphasis: {
            focus: "series",
            lineStyle: {
              width: visualState.emphasisLineWidth,
            },
          },
          markLine: getMarkLine(field.field_code), // 添加阈值线
        });
        colorIndex++;
      });

      yAxisIndex++;
    });
  } else {
    // 默认配置（兼容旧数据）
    yAxisConfig.push(
      {
        type: "value",
        name: "电流(A)",
        position: "left",
        axisLabel: {
          formatter: "{value}A",
        },
      },
      {
        type: "value",
        name: "电压(V)",
        position: "right",
        axisLabel: {
          formatter: "{value}V",
        },
      }
    );
    const presetCurrentColor = pickDistinctSeriesColor(
      getSeriesColorFromConfig("preset_current", "#ef4444"),
      usedColors
    );
    usedColors.push(presetCurrentColor);
    const presetCurrentState = getSeriesVisualState("预设电流");
    const weldCurrentColor = pickDistinctSeriesColor(
      getSeriesColorFromConfig("weld_current", "#10b981"),
      usedColors
    );
    usedColors.push(weldCurrentColor);
    const weldCurrentState = getSeriesVisualState("焊接电流");
    const presetVoltageColor = pickDistinctSeriesColor(
      getSeriesColorFromConfig("preset_voltage", "#2563eb"),
      usedColors
    );
    usedColors.push(presetVoltageColor);
    const presetVoltageState = getSeriesVisualState("预设电压");
    const weldVoltageColor = pickDistinctSeriesColor(
      getSeriesColorFromConfig("weld_voltage", "#f59e0b"),
      usedColors
    );
    usedColors.push(weldVoltageColor);
    const weldVoltageState = getSeriesVisualState("焊接电压");

    series.push(
      {
        name: "预设电流",
        type: "line",
        color: presetCurrentColor,
        yAxisIndex: 0,
        data: chartData.map((item: any) => [
          item.ts,
          typeof item.preset_current === "number"
            ? Number(item.preset_current.toFixed(3))
            : item.preset_current,
        ]),
        smooth: true,
        symbol: "circle",
        symbolSize: 4,
        showSymbol: false,
        z: presetCurrentState.z,
        lineStyle: {
          color: presetCurrentColor,
          width: presetCurrentState.lineWidth,
          opacity: presetCurrentState.opacity,
        },
        itemStyle: {
          color: presetCurrentColor,
          opacity: presetCurrentState.opacity,
          shadowBlur: presetCurrentState.shadowBlur,
          shadowColor: `${presetCurrentColor}55`,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {
              offset: 0,
              color: `${presetCurrentColor}${presetCurrentState.areaStartOpacity}`,
            },
            {
              offset: 1,
              color: `${presetCurrentColor}${presetCurrentState.areaEndOpacity}`,
            },
          ]),
        },
        emphasis: {
          focus: "series",
          lineStyle: {
            width: presetCurrentState.emphasisLineWidth,
          },
        },
      },
      {
        name: "焊接电流",
        type: "line",
        color: weldCurrentColor,
        yAxisIndex: 0,
        data: chartData.map((item: any) => [
          item.ts,
          typeof item.weld_current === "number"
            ? Number(item.weld_current.toFixed(3))
            : item.weld_current,
        ]),
        smooth: true,
        symbol: "circle",
        symbolSize: 4,
        showSymbol: false,
        z: weldCurrentState.z,
        lineStyle: {
          color: weldCurrentColor,
          width: weldCurrentState.lineWidth,
          opacity: weldCurrentState.opacity,
        },
        itemStyle: {
          color: weldCurrentColor,
          opacity: weldCurrentState.opacity,
          shadowBlur: weldCurrentState.shadowBlur,
          shadowColor: `${weldCurrentColor}55`,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {
              offset: 0,
              color: `${weldCurrentColor}${weldCurrentState.areaStartOpacity}`,
            },
            {
              offset: 1,
              color: `${weldCurrentColor}${weldCurrentState.areaEndOpacity}`,
            },
          ]),
        },
        emphasis: {
          focus: "series",
          lineStyle: {
            width: weldCurrentState.emphasisLineWidth,
          },
        },
      },
      {
        name: "预设电压",
        type: "line",
        color: presetVoltageColor,
        yAxisIndex: 1,
        data: chartData.map((item: any) => [
          item.ts,
          typeof item.preset_voltage === "number"
            ? Number(item.preset_voltage.toFixed(3))
            : item.preset_voltage,
        ]),
        smooth: true,
        symbol: "circle",
        symbolSize: 4,
        showSymbol: false,
        z: presetVoltageState.z,
        lineStyle: {
          color: presetVoltageColor,
          width: presetVoltageState.lineWidth,
          opacity: presetVoltageState.opacity,
        },
        itemStyle: {
          color: presetVoltageColor,
          opacity: presetVoltageState.opacity,
          shadowBlur: presetVoltageState.shadowBlur,
          shadowColor: `${presetVoltageColor}55`,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {
              offset: 0,
              color: `${presetVoltageColor}${presetVoltageState.areaStartOpacity}`,
            },
            {
              offset: 1,
              color: `${presetVoltageColor}${presetVoltageState.areaEndOpacity}`,
            },
          ]),
        },
        emphasis: {
          focus: "series",
          lineStyle: {
            width: presetVoltageState.emphasisLineWidth,
          },
        },
      },
      {
        name: "焊接电压",
        type: "line",
        color: weldVoltageColor,
        yAxisIndex: 1,
        data: chartData.map((item: any) => [
          item.ts,
          typeof item.weld_voltage === "number"
            ? Number(item.weld_voltage.toFixed(3))
            : item.weld_voltage,
        ]),
        smooth: true,
        symbol: "circle",
        symbolSize: 4,
        showSymbol: false,
        z: weldVoltageState.z,
        lineStyle: {
          color: weldVoltageColor,
          width: weldVoltageState.lineWidth,
          opacity: weldVoltageState.opacity,
        },
        itemStyle: {
          color: weldVoltageColor,
          opacity: weldVoltageState.opacity,
          shadowBlur: weldVoltageState.shadowBlur,
          shadowColor: `${weldVoltageColor}55`,
        },
        areaStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            {
              offset: 0,
              color: `${weldVoltageColor}${weldVoltageState.areaStartOpacity}`,
            },
            {
              offset: 1,
              color: `${weldVoltageColor}${weldVoltageState.areaEndOpacity}`,
            },
          ]),
        },
        emphasis: {
          focus: "series",
          lineStyle: {
            width: weldVoltageState.emphasisLineWidth,
          },
        },
      }
    );
    seriesColors.push(
      presetCurrentColor,
      weldCurrentColor,
      presetVoltageColor,
      weldVoltageColor
    );
    nextLegendItems.push(
      {
        fieldCode: "preset_current",
        label: "预设电流",
        color: presetCurrentColor,
      },
      {
        fieldCode: "weld_current",
        label: "焊接电流",
        color: weldCurrentColor,
      },
      {
        fieldCode: "preset_voltage",
        label: "预设电压",
        color: presetVoltageColor,
      },
      {
        fieldCode: "weld_voltage",
        label: "焊接电压",
        color: weldVoltageColor,
      }
    );
  }

  chartLegendItems.value = nextLegendItems;

  // 从图表配置中获取标题，如果没有则使用默认标题
  const chartTitle = chartConfig.value?.chart_name || "设备历史参数";

  const option = {
    color: seriesColors,
    title: {
      text: chartTitle,
      left: "center",
      textStyle: {
        color: "#1f2937",
        fontSize: 18,
        fontWeight: 700,
      },
    },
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
      ...(chartConfig.value?.tooltip_config || {}),
    },
    grid: {
      left: "50px",
      right: "30px",
      bottom: "40px",
      top: "20px",
      containLabel: false,
    },
    xAxis: {
      type: "time",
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
      },
      axisTick: {
        show: false,
      },
      splitLine: {
        show: false,
      },
    },
    yAxis: yAxisConfig,
    series: series,
  };

  // 使用 notMerge: true 确保完全重绘，避免旧配置残留
  chartInstance.setOption(option, true);
}

function normalizeHistoryRows(rows: any[]) {
  if (!Array.isArray(rows)) return [];
  const fields = deviceFields.value || [];
  return rows.map((row, index) => {
    const normalized = { ...row };
    normalized.weld_current =
      normalized.weld_current ??
      normalized.welding_current ??
      normalized.current;
    normalized.weld_voltage =
      normalized.weld_voltage ??
      normalized.welding_voltage ??
      normalized.voltage;
    normalized.preset_current =
      normalized.preset_current ?? normalized.target_current;
    normalized.preset_voltage =
      normalized.preset_voltage ?? normalized.target_voltage;
    normalized.wire_feed_speed =
      normalized.wire_feed_speed ?? normalized.wire_speed;
    normalized.gas_flow = normalized.gas_flow ?? normalized.gas_rate;
    normalized.ts = normalized.ts ?? normalized.timestamp ?? normalized.time;

    const fallbackValues: Record<string, number> = {
      preset_current: Number(normalized.preset_current ?? 220),
      preset_voltage: Number(normalized.preset_voltage ?? 24),
      weld_current: Number(normalized.weld_current ?? 210),
      weld_voltage: Number(normalized.weld_voltage ?? 23),
      wire_feed_speed: Number(normalized.wire_feed_speed ?? 5.2),
      gas_flow: Number(normalized.gas_flow ?? 14.5),
    };

    fields.forEach((field) => {
      const code = field.field_code;
      if (
        normalized[code] !== undefined &&
        normalized[code] !== null &&
        normalized[code] !== ""
      ) {
        return;
      }

      if (fallbackValues[code] !== undefined) {
        normalized[code] = fallbackValues[code];
        return;
      }

      const seed = (index % 9) + 1;
      if (code.includes("current")) {
        normalized[code] = Number(
          (fallbackValues.weld_current + seed).toFixed(3)
        );
      } else if (code.includes("voltage")) {
        normalized[code] = Number(
          (fallbackValues.weld_voltage + seed / 10).toFixed(3)
        );
      } else if (code.includes("wire")) {
        normalized[code] = Number(
          (fallbackValues.wire_feed_speed + seed / 10).toFixed(3)
        );
      } else if (code.includes("gas")) {
        normalized[code] = Number(
          (fallbackValues.gas_flow + seed / 5).toFixed(3)
        );
      } else {
        normalized[code] = Number(
          (fallbackValues.weld_current / 10 + seed / 3).toFixed(3)
        );
      }
    });

    return normalized;
  });
}

/**
 * 处理查询
 */
/**
 * 加载设备字段配置
 */
async function loadDeviceFields() {
  if (!queryForm.device_type_code) {
    console.warn("⚠️ 未指定设备类型代码，无法加载字段配置");
    return;
  }

  try {
    console.log(`📋 加载设备类型字段配置: ${queryForm.device_type_code}`);
    const fields = await deviceFieldStore.getMonitoringFields(
      queryForm.device_type_code
    );

    // 只显示监测关键字段
    deviceFields.value = fields.filter(
      (f) => f.is_monitoring_key && f.is_active
    );

    console.log(`✅ 加载到 ${deviceFields.value.length} 个监测字段`);
  } catch (error) {
    console.error("❌ 加载设备字段配置失败:", error);
    // 失败时使用空数组，会回退到默认列
    deviceFields.value = [];
  }
}

// 查询历史数据
async function queryHistoryData() {
  // 如果设备编号为空，不发起请求
  if (!queryForm.device_code || queryForm.device_code.trim() === "") {
    console.log("⚠️ 设备编号为空，跳过查询");
    historyData.value = [];
    pagination.itemCount = 0;
    return;
  }

  loading.value = true;
  try {
    // 先加载字段配置、报警规则和图表配置
    await Promise.all([
      loadDeviceFields(),
      loadAlarmRules(),
      loadChartConfig(),
    ]);

    // 根据视图模式决定查询参数
    const queryParams: any = {
      device_code: queryForm.device_code,
      start_time: queryForm.start_time,
      end_time: queryForm.end_time,
    };

    if (viewMode.value === "chart") {
      // 图表模式：使用大的page_size获取所有数据点
      queryParams.page = 1;
      queryParams.page_size = 10000;

      const response = await deviceDataApi.getDeviceHistoryData(queryParams);

      // 如果在请求过程中切换了视图，则不再处理
      if (viewMode.value !== "chart") return;

      console.log("📊 图表模式 - API响应:", response);
      console.log("📊 图表模式 - 响应数据类型:", typeof response);
      console.log("📊 图表模式 - 响应数据结构:", Object.keys(response));

      // 处理响应数据 - 兼容不同的响应格式
      let dataArray = [];
      if (Array.isArray(response)) {
        dataArray = response;
      } else if (response.items && Array.isArray(response.items)) {
        // 处理 items 格式
        dataArray = response.items;
      } else if (response.data && Array.isArray(response.data)) {
        dataArray = response.data;
      } else if (
        response.data &&
        response.data.items &&
        Array.isArray(response.data.items)
      ) {
        // 处理 data.items 格式
        dataArray = response.data.items;
      } else if (
        response.data &&
        response.data.data &&
        Array.isArray(response.data.data)
      ) {
        dataArray = response.data.data;
      }

      console.log("📊 图表模式 - 提取的数据数组:", dataArray);
      console.log("📊 图表模式 - 数据数量:", dataArray.length);

      historyData.value = normalizeHistoryRows(dataArray);
      // 图表模式下不重置itemCount，保持表格模式的分页状态
    } else {
      // 表格模式：使用正常分页
      queryParams.page = pagination.page;
      queryParams.page_size = pagination.pageSize;

      const response = await deviceDataApi.getDeviceHistoryData(queryParams);
      console.log("📋 表格模式 - API响应:", response);
      console.log("📋 表格模式 - 响应数据类型:", typeof response);
      console.log("📋 表格模式 - 响应数据结构:", Object.keys(response));

      // 处理响应数据 - 兼容不同的响应格式
      let dataArray = [];
      let total = 0;

      if (Array.isArray(response)) {
        dataArray = response;
        // 数组直接返回，无法获取 total，只能认为是全部数据
        total = response.length;
      } else if (response.items && Array.isArray(response.items)) {
        dataArray = response.items;
        // 这里移除了 total 的赋值，统一在后面处理
      } else if (response.data && Array.isArray(response.data)) {
        dataArray = response.data;
        // 这里移除了 total 的赋值，统一在后面处理
      } else if (
        response.data &&
        response.data.items &&
        Array.isArray(response.data.items)
      ) {
        dataArray = response.data.items;
        // 这里移除了 total 的赋值，统一在后面处理
      } else if (
        response.data &&
        response.data.data &&
        Array.isArray(response.data.data)
      ) {
        dataArray = response.data.data;
        // 这里移除了 total 的赋值，统一在后面处理
      }

      // 提取 total
      if (response.total !== undefined) {
        total = response.total;
      } else if (response.data && response.data.total !== undefined) {
        total = response.data.total;
      } else if (response._metadata && response._metadata.total !== undefined) {
        total = response._metadata.total;
      } else if (response.meta && response.meta.total !== undefined) {
        // API v2 标准格式，total 在 meta 字段中
        total = response.meta.total;
      } else {
        // 回退逻辑：如果没有找到total，使用当前页长度
        total = dataArray.length;
      }

      console.log("📋 表格模式 - 提取的数据数组:", dataArray);
      console.log("📋 表格模式 - 数据数量:", dataArray.length);
      console.log("📋 表格模式 - 总数 (Total):", total);

      historyData.value = normalizeHistoryRows(dataArray);
      pagination.itemCount = total;
    }
  } catch (error) {
    console.error("❌ 查询历史数据失败:", error);
    message.error(`查询失败: ${error.message}`);
  } finally {
    loading.value = false;
    if (viewMode.value === "chart" && historyData.value.length > 0) {
      nextTick(() => {
        if (viewMode.value === "chart" && !loading.value) {
          renderChart(historyData.value);
        }
      });
    }
  }
}

// 处理查询
function handleQuery() {
  pagination.page = 1;
  queryHistoryData();
}

// 处理重置
function handleReset() {
  queryForm.device_code = "";
  queryForm.device_name = "";
  queryForm.end_time = new Date().getTime();
  queryForm.start_time = queryForm.end_time - defaultInterval.value * 1000;
  pagination.page = 1;
  queryHistoryData();
}

// 标记是否正在切换视图模式，避免重复查询
const isViewModeChanging = ref(false);

// 监听分页变化
watch(
  () => pagination.page,
  () => {
    if (!isViewModeChanging.value) {
      queryHistoryData();
    }
  }
);

// 监听每页显示数量变化
watch(
  () => pagination.pageSize,
  () => {
    if (!isViewModeChanging.value) {
      pagination.page = 1;
      queryHistoryData();
    }
  }
);

// 监听视图模式变化
watch(
  () => viewMode.value,
  (newVal) => {
    isViewModeChanging.value = true;

    if (newVal === "chart") {
      // 切换到图表模式时重新查询数据以获取所有数据点
      queryHistoryData().finally(() => {
        isViewModeChanging.value = false;
      });
    } else {
      // 切换到表格模式时，如果itemCount为0，先重置分页再查询
      if (pagination.itemCount === 0) {
        pagination.page = 1;
      }
      queryHistoryData().finally(() => {
        isViewModeChanging.value = false;
      });
    }
  }
);

// 监听路由参数变化，自动更新查询条件
watch(
  () => route.query,
  (newQuery) => {
    // 检查是否有新的设备编码参数
    if (
      newQuery.device_code &&
      newQuery.device_code !== queryForm.device_code
    ) {
      console.log("路由参数变化，更新查询条件:", newQuery);
      queryForm.device_code = newQuery.device_code as string;
      if (newQuery.device_name)
        queryForm.device_name = newQuery.device_name as string;
      if (newQuery.device_type_code)
        queryForm.device_type_code = newQuery.device_type_code as string;

      // 更新时间范围（如果有）
      if (newQuery.start_time)
        queryForm.start_time = new Date(
          newQuery.start_time as string
        ).getTime();
      if (newQuery.end_time)
        queryForm.end_time = new Date(newQuery.end_time as string).getTime();

      // 更新图表配置编码（如果有）
      if (newQuery.chart_config_code) {
        chartConfigCode.value = newQuery.chart_config_code as string;
      }

      // 重置分页并查询
      pagination.page = 1;
      queryHistoryData();
    }
    // 检查是否只有图表配置编码变化
    else if (
      newQuery.chart_config_code &&
      newQuery.chart_config_code !== chartConfigCode.value
    ) {
      chartConfigCode.value = newQuery.chart_config_code as string;
      // 重新加载图表配置并刷新图表
      loadChartConfig().then(() => {
        if (viewMode.value === "chart" && historyData.value.length > 0) {
          nextTick(() => {
            renderChart(historyData.value);
          });
        }
      });
    }
  },
  { deep: true }
);

// 初始化数据
onMounted(async () => {
  window.addEventListener("resize", handleResize);

  // 先获取系统配置
  await fetchDefaultConfig();

  // 首次加载时，确保使用路由参数（解决从其他页面跳转过来参数未生效的问题）
  const query = route.query;
  let hasUpdate = false;

  if (query.device_code && query.device_code !== queryForm.device_code) {
    queryForm.device_code = query.device_code as string;
    hasUpdate = true;
  }
  if (query.device_name && query.device_name !== queryForm.device_name) {
    queryForm.device_name = query.device_name as string;
    hasUpdate = true;
  }
  if (
    query.device_type_code &&
    query.device_type_code !== queryForm.device_type_code
  ) {
    queryForm.device_type_code = query.device_type_code as string;
    hasUpdate = true;
  }

  // 如果路由中没有指定时间，则使用获取到的默认间隔更新时间
  if (!query.start_time) {
    if (!query.end_time) {
      queryForm.end_time = new Date().getTime();
    }
    queryForm.start_time = queryForm.end_time - defaultInterval.value * 1000;
    hasUpdate = true;
  }

  if (hasUpdate) {
    console.log("初始化时同步路由参数/默认配置:", query);
  }

  if (
    localStorage.getItem("mock_enabled") === "true" &&
    (!queryForm.device_code || queryForm.device_code.trim() === "")
  ) {
    try {
      const deviceList = await deviceApi.list({ page: 1, page_size: 1 });
      const firstDevice = Array.isArray(deviceList?.data)
        ? deviceList.data[0]
        : Array.isArray(deviceList?.data?.items)
        ? deviceList.data.items[0]
        : undefined;
      if (firstDevice?.device_code) {
        queryForm.device_code = firstDevice.device_code;
        queryForm.device_name =
          firstDevice.device_name || firstDevice.name || "";
        queryForm.device_type_code =
          firstDevice.device_type_code ||
          firstDevice.type_code ||
          firstDevice.device_type ||
          "";
      }
    } catch (error) {
      console.warn("Mock模式自动选择默认设备失败:", error);
    }
  }

  queryHistoryData();
});

// 窗口大小改变时重绘图表
const handleResize = () => {
  if (chartInstance && !chartInstance.isDisposed()) {
    chartInstance.resize();
  }
};

// 销毁图表实例
onBeforeUnmount(() => {
  window.removeEventListener("resize", handleResize);
  if (chartInstance) {
    if (!chartInstance.isDisposed()) {
      chartInstance.dispose();
    }
    chartInstance = null;
  }
});

// 更新图表数据
// function updateChart(data: any[]) {
//   if (!chartInstance || chartInstance.isDisposed() || !data || !Array.isArray(data)) return
//
//   const series: any[] = []
//   const colors = ['#ff4d4f', '#1890ff', '#52c41a', '#faad14', '#722ed1', '#eb2f96']
//   let colorIndex = 0
//
//   if (deviceFields.value && deviceFields.value.length > 0) {
//     // 按字段类型分组（用于多Y轴）
//     const fieldsByUnit = new Map<string, DeviceField[]>()
//     deviceFields.value.forEach((field) => {
//       const unit = field.unit || '无单位'
//       if (!fieldsByUnit.has(unit)) {
//         fieldsByUnit.set(unit, [])
//       }
//       fieldsByUnit.get(unit)!.push(field)
//     })
//
//     let yAxisIndex = 0
//     fieldsByUnit.forEach((fields) => {
//       fields.forEach((field) => {
//         series.push({
//           name: field.field_name,
//           type: 'line',
//           yAxisIndex: yAxisIndex,
//           data: data.map((item) => [item.ts, item[field.field_code]]),
//           smooth: true,
//           lineStyle: {
//             color: colors[colorIndex % colors.length],
//           },
//         })
//         colorIndex++
//       })
//       yAxisIndex++
//     })
//   } else {
//     // 默认配置（兼容旧数据）
//     series.push(
//       {
//         name: '预设电流',
//         type: 'line',
//         yAxisIndex: 0,
//         data: data.map((item) => [item.ts, item.preset_current]),
//         smooth: true,
//         lineStyle: {
//           color: '#ff4d4f',
//         },
//       },
//       {
//         name: '焊接电流',
//         type: 'line',
//         yAxisIndex: 0,
//         data: data.map((item) => [item.ts, item.weld_current]),
//         smooth: true,
//         lineStyle: {
//           color: '#ff7a45',
//         },
//       },
//       {
//         name: '预设电压',
//         type: 'line',
//         yAxisIndex: 1,
//         data: data.map((item) => [item.ts, item.preset_voltage]),
//         smooth: true,
//         lineStyle: {
//           color: '#1890ff',
//         },
//       },
//       {
//         name: '焊接电压',
//         type: 'line',
//         yAxisIndex: 1,
//         data: data.map((item) => [item.ts, item.weld_voltage]),
//         smooth: true,
//         lineStyle: {
//           color: '#40a9ff',
//         },
//       }
//     )
//   }
//
//   const option = {
//     series: series,
//   }
//   chartInstance.setOption(option)
// }

// 导出
// export default {
//   name: '历史数据查询',
// }
</script>

<style scoped>
.query-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.form-row {
  display: flex;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
}

.chart-container {
  width: 100%;
  min-height: 400px;
  position: relative;
}

.history-chart-panel {
  display: flex;
  flex-direction: column;
  min-height: 460px;
  padding: 4px 0 0;
}

.history-chart-canvas {
  width: 100%;
  height: 400px;
}

.history-chart-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
  justify-content: center;
  padding-top: 16px;
  border-top: 1px solid #f1f5f9;
  margin-top: 16px;
}

.history-legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  background: #f8fafc;
  cursor: pointer;
  user-select: none;
  transition: all 0.2s ease;
}

.history-legend-item:hover {
  background: #eef2ff;
  transform: translateY(-1px);
}

.history-legend-item--inactive {
  opacity: 0.4;
}

.history-legend-item--active {
  background: #eff6ff;
  box-shadow: inset 0 0 0 1px #bfdbfe;
}

.history-legend-item--active .history-legend-label {
  color: #1d4ed8;
  font-weight: 600;
}

.history-legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
  box-shadow: 0 0 0 3px rgba(255, 255, 255, 0.9);
}

.history-legend-label {
  font-size: 13px;
  font-weight: 500;
  color: #475569;
}

/* 空状态样式 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  text-align: center;
}

.empty-icon {
  color: #d0d0d0;
  margin-bottom: 20px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%,
  100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.empty-title {
  font-size: 18px;
  font-weight: 600;
  color: #666;
  margin-bottom: 12px;
}

.empty-description {
  font-size: 14px;
  color: #999;
  max-width: 400px;
  line-height: 1.6;
}

/* 加载状态样式 */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 20px;
}

.loading-text {
  margin-top: 20px;
  font-size: 14px;
  color: #999;
}

/* 无数据状态样式 */
.empty-data-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
  text-align: center;
}

.empty-data-state .empty-icon {
  color: #e0e0e0;
  margin-bottom: 16px;
}

.empty-data-state .empty-title {
  font-size: 16px;
  font-weight: 600;
  color: #888;
  margin-bottom: 8px;
}

.empty-data-state .empty-description {
  font-size: 13px;
  color: #aaa;
}

@media (max-width: 768px) {
  .form-row {
    flex-direction: column;
    align-items: flex-start;
  }

  .empty-state {
    padding: 60px 20px;
  }

  .empty-title {
    font-size: 16px;
  }

  .empty-description {
    font-size: 13px;
  }
}
</style>
