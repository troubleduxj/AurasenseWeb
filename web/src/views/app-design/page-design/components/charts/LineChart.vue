<template>
  <div class="line-chart-container" :style="containerStyle">
    <div v-if="title && showTitle" class="chart-title">{{ title }}</div>
    <div ref="chartRef" class="chart-content" :style="chartStyle"></div>
    <div v-if="loading" class="chart-loading">
      <n-spin size="small" />
      <span>加载中...</span>
    </div>
    <div v-if="error" class="chart-error">
      <n-icon size="24"><AlertCircleIcon /></n-icon>
      <span>{{ error }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue';
import { NSpin, NIcon } from 'naive-ui';
import { AlertCircleOutline as AlertCircleIcon } from '@vicons/ionicons5';
import { useChart, colorSchemes, createGradient } from '../../composables/useChart';
import type { EChartsOption } from 'echarts';

interface SeriesConfig {
  name: string;
  field: string;
  color?: string;
  smooth?: boolean;
  areaStyle?: boolean;
  lineWidth?: number;
}

const props = withDefaults(defineProps<{
  // 数据配置
  data?: any[];
  dataSource?: string;
  xField?: string;
  yField?: string | string[];
  seriesConfig?: SeriesConfig[];
  
  // 图表配置
  title?: string;
  showTitle?: boolean;
  showLegend?: boolean;
  showTooltip?: boolean;
  showGrid?: boolean;
  
  // 样式配置
  width?: string | number;
  height?: string | number;
  theme?: 'light' | 'dark';
  colorScheme?: keyof typeof colorSchemes;
  
  // 折线图特有配置
  smooth?: boolean;
  areaStyle?: boolean;
  areaOpacity?: number;
  lineWidth?: number;
  showSymbol?: boolean;
  symbolSize?: number;
  
  // 坐标轴配置
  xAxisName?: string;
  yAxisName?: string;
  yAxisMin?: number;
  yAxisMax?: number;
  
  // 状态
  loading?: boolean;
  error?: string;
}>(), {
  data: () => [],
  xField: 'name',
  yField: 'value',
  showTitle: true,
  showLegend: true,
  showTooltip: true,
  showGrid: true,
  width: '100%',
  height: 300,
  theme: 'light',
  colorScheme: 'default',
  smooth: false,
  areaStyle: false,
  areaOpacity: 0.3,
  lineWidth: 2,
  showSymbol: true,
  symbolSize: 4,
  loading: false
});

const emit = defineEmits<{
  (e: 'click', data: any): void;
  (e: 'legendChange', selected: Record<string, boolean>): void;
}>();

const chartRef = ref<HTMLElement | null>(null);

const { setOption, bindEvent, resize } = useChart(chartRef, {
  theme: props.theme,
  colorScheme: props.colorScheme
});

// 容器样式
const containerStyle = computed(() => ({
  width: typeof props.width === 'number' ? `${props.width}px` : props.width,
  height: typeof props.height === 'number' ? `${props.height}px` : props.height
}));

// 图表样式
const chartStyle = computed(() => ({
  width: '100%',
  height: props.title && props.showTitle ? 'calc(100% - 30px)' : '100%'
}));

// 构建系列数据
const buildSeries = () => {
  const colors = colorSchemes[props.colorScheme];
  
  // 如果有自定义系列配置
  if (props.seriesConfig && props.seriesConfig.length > 0) {
    return props.seriesConfig.map((config, index) => ({
      name: config.name,
      type: 'line',
      data: props.data.map(item => item[config.field]),
      smooth: config.smooth ?? props.smooth,
      lineStyle: {
        width: config.lineWidth ?? props.lineWidth
      },
      showSymbol: props.showSymbol,
      symbolSize: props.symbolSize,
      itemStyle: {
        color: config.color || colors[index % colors.length]
      },
      areaStyle: (config.areaStyle ?? props.areaStyle) ? {
        opacity: props.areaOpacity,
        color: createGradient([
          config.color || colors[index % colors.length],
          'rgba(255, 255, 255, 0)'
        ])
      } : undefined
    }));
  }
  
  // 使用 yField 配置
  const yFields = Array.isArray(props.yField) ? props.yField : [props.yField];
  
  return yFields.map((field, index) => ({
    name: field,
    type: 'line',
    data: props.data.map(item => item[field]),
    smooth: props.smooth,
    lineStyle: {
      width: props.lineWidth
    },
    showSymbol: props.showSymbol,
    symbolSize: props.symbolSize,
    itemStyle: {
      color: colors[index % colors.length]
    },
    areaStyle: props.areaStyle ? {
      opacity: props.areaOpacity,
      color: createGradient([
        colors[index % colors.length],
        'rgba(255, 255, 255, 0)'
      ])
    } : undefined
  }));
};

// 构建图表配置
const buildOption = (): EChartsOption => {
  const series = buildSeries();
  
  return {
    tooltip: props.showTooltip ? {
      trigger: 'axis',
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#6a7985'
        }
      }
    } : undefined,
    legend: props.showLegend && series.length > 1 ? {
      data: series.map(s => s.name),
      bottom: 0
    } : undefined,
    grid: props.showGrid ? {
      left: '3%',
      right: '4%',
      bottom: props.showLegend && series.length > 1 ? '15%' : '3%',
      top: '10%',
      containLabel: true
    } : undefined,
    xAxis: {
      type: 'category',
      name: props.xAxisName,
      boundaryGap: false,
      data: props.data.map(item => item[props.xField]),
      axisLine: {
        lineStyle: {
          color: props.theme === 'dark' ? '#4b5563' : '#e5e7eb'
        }
      },
      axisLabel: {
        color: props.theme === 'dark' ? '#9ca3af' : '#6b7280'
      }
    },
    yAxis: {
      type: 'value',
      name: props.yAxisName,
      min: props.yAxisMin,
      max: props.yAxisMax,
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      },
      splitLine: {
        lineStyle: {
          color: props.theme === 'dark' ? '#374151' : '#f3f4f6',
          type: 'dashed'
        }
      },
      axisLabel: {
        color: props.theme === 'dark' ? '#9ca3af' : '#6b7280'
      }
    },
    series
  };
};

// 更新图表
const updateChart = () => {
  if (props.data && props.data.length > 0) {
    setOption(buildOption());
  }
};

// 监听数据变化
watch(() => props.data, updateChart, { deep: true });
watch(() => [props.smooth, props.areaStyle, props.theme, props.colorScheme], updateChart);

// 绑定事件
onMounted(() => {
  updateChart();
  
  bindEvent('click', (params: any) => {
    emit('click', params);
  });
  
  bindEvent('legendselectchanged', (params: any) => {
    emit('legendChange', params.selected);
  });
});

// 暴露方法
defineExpose({
  resize,
  updateChart
});
</script>

<style scoped>
.line-chart-container {
  position: relative;
  display: flex;
  flex-direction: column;
}

.chart-title {
  font-size: 14px;
  font-weight: 500;
  color: #333;
  padding: 8px 0;
  text-align: center;
}

.chart-content {
  flex: 1;
  min-height: 0;
}

.chart-loading,
.chart-error {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.9);
  color: #666;
  font-size: 12px;
}

.chart-error {
  color: #f5222d;
}
</style>
