<template>
  <div class="bar-chart-container" :style="containerStyle">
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
import { ref, computed, watch, onMounted } from 'vue';
import { NSpin, NIcon } from 'naive-ui';
import { AlertCircleOutline as AlertCircleIcon } from '@vicons/ionicons5';
import { useChart, colorSchemes, createGradient } from '../../composables/useChart';
import type { EChartsOption } from 'echarts';

interface SeriesConfig {
  name: string;
  field: string;
  color?: string;
  stack?: string;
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
  
  // 柱状图特有配置
  direction?: 'vertical' | 'horizontal';
  stacked?: boolean;
  stackName?: string;
  barWidth?: number | string;
  barGap?: string;
  barCategoryGap?: string;
  borderRadius?: number;
  showBackground?: boolean;
  backgroundOpacity?: number;
  gradient?: boolean;
  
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
  direction: 'vertical',
  stacked: false,
  stackName: 'total',
  barWidth: 'auto',
  barGap: '30%',
  barCategoryGap: '20%',
  borderRadius: 4,
  showBackground: false,
  backgroundOpacity: 0.1,
  gradient: false,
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

// 是否水平方向
const isHorizontal = computed(() => props.direction === 'horizontal');

// 构建系列数据
const buildSeries = () => {
  const colors = colorSchemes[props.colorScheme];
  
  // 如果有自定义系列配置
  if (props.seriesConfig && props.seriesConfig.length > 0) {
    return props.seriesConfig.map((config, index) => {
      const color = config.color || colors[index % colors.length];
      return {
        name: config.name,
        type: 'bar' as const,
        data: props.data.map(item => item[config.field]),
        stack: props.stacked ? (config.stack || props.stackName) : undefined,
        barWidth: props.barWidth,
        barGap: props.barGap,
        barCategoryGap: props.barCategoryGap,
        itemStyle: {
          color: props.gradient ? createGradient([color, adjustColor(color, -30)], isHorizontal.value ? 'horizontal' : 'vertical') : color,
          borderRadius: props.borderRadius
        },
        showBackground: props.showBackground,
        backgroundStyle: props.showBackground ? {
          color: 'rgba(180, 180, 180, ' + props.backgroundOpacity + ')'
        } : undefined
      };
    });
  }
  
  // 使用 yField 配置
  const yFields = Array.isArray(props.yField) ? props.yField : [props.yField];
  
  return yFields.map((field, index) => {
    const color = colors[index % colors.length];
    return {
      name: field,
      type: 'bar' as const,
      data: props.data.map(item => item[field]),
      stack: props.stacked ? props.stackName : undefined,
      barWidth: props.barWidth,
      barGap: props.barGap,
      barCategoryGap: props.barCategoryGap,
      itemStyle: {
        color: props.gradient ? createGradient([color, adjustColor(color, -30)], isHorizontal.value ? 'horizontal' : 'vertical') : color,
        borderRadius: props.borderRadius
      },
      showBackground: props.showBackground,
      backgroundStyle: props.showBackground ? {
        color: 'rgba(180, 180, 180, ' + props.backgroundOpacity + ')'
      } : undefined
    };
  });
};

// 调整颜色亮度
function adjustColor(color: string, amount: number): string {
  const hex = color.replace('#', '');
  const num = parseInt(hex, 16);
  const r = Math.min(255, Math.max(0, (num >> 16) + amount));
  const g = Math.min(255, Math.max(0, ((num >> 8) & 0x00FF) + amount));
  const b = Math.min(255, Math.max(0, (num & 0x0000FF) + amount));
  return '#' + (0x1000000 + r * 0x10000 + g * 0x100 + b).toString(16).slice(1);
}

// 构建图表配置
const buildOption = (): EChartsOption => {
  const series = buildSeries();
  const categoryData = props.data.map(item => item[props.xField]);
  
  const categoryAxis = {
    type: 'category' as const,
    name: isHorizontal.value ? props.yAxisName : props.xAxisName,
    data: categoryData,
    axisLine: {
      lineStyle: {
        color: props.theme === 'dark' ? '#4b5563' : '#e5e7eb'
      }
    },
    axisLabel: {
      color: props.theme === 'dark' ? '#9ca3af' : '#6b7280'
    }
  };
  
  const valueAxis = {
    type: 'value' as const,
    name: isHorizontal.value ? props.xAxisName : props.yAxisName,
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
        type: 'dashed' as const
      }
    },
    axisLabel: {
      color: props.theme === 'dark' ? '#9ca3af' : '#6b7280'
    }
  };
  
  return {
    tooltip: props.showTooltip ? {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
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
    xAxis: isHorizontal.value ? valueAxis : categoryAxis,
    yAxis: isHorizontal.value ? categoryAxis : valueAxis,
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
watch(() => [props.direction, props.stacked, props.theme, props.colorScheme, props.gradient], updateChart);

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
.bar-chart-container {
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
