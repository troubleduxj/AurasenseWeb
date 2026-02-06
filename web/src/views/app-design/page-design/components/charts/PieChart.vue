<template>
  <div class="pie-chart-container" :style="containerStyle">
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
import { useChart, colorSchemes } from '../../composables/useChart';
import type { EChartsOption } from 'echarts';

interface DataItem {
  name: string;
  value: number;
  [key: string]: any;
}

const props = withDefaults(defineProps<{
  // 数据配置
  data?: DataItem[];
  dataSource?: string;
  nameField?: string;
  valueField?: string;
  
  // 图表配置
  title?: string;
  showTitle?: boolean;
  showLegend?: boolean;
  showTooltip?: boolean;
  
  // 样式配置
  width?: string | number;
  height?: string | number;
  theme?: 'light' | 'dark';
  colorScheme?: keyof typeof colorSchemes;
  
  // 饼图特有配置
  chartType?: 'pie' | 'doughnut' | 'rose';
  innerRadius?: number | string;
  outerRadius?: number | string;
  roseType?: 'radius' | 'area' | false;
  
  // 标签配置
  showLabel?: boolean;
  labelPosition?: 'outside' | 'inside' | 'center';
  labelFormatter?: string;
  showLabelLine?: boolean;
  
  // 中心文字（环形图）
  centerText?: string;
  centerSubText?: string;
  
  // 选中效果
  selectedMode?: 'single' | 'multiple' | false;
  selectedOffset?: number;
  
  // 动画
  animationType?: 'expansion' | 'scale';
  animationDuration?: number;
  
  // 状态
  loading?: boolean;
  error?: string;
}>(), {
  data: () => [],
  nameField: 'name',
  valueField: 'value',
  showTitle: true,
  showLegend: true,
  showTooltip: true,
  width: '100%',
  height: 300,
  theme: 'light',
  colorScheme: 'default',
  chartType: 'pie',
  innerRadius: '0%',
  outerRadius: '70%',
  roseType: false,
  showLabel: true,
  labelPosition: 'outside',
  showLabelLine: true,
  selectedMode: false,
  selectedOffset: 10,
  animationType: 'expansion',
  animationDuration: 1000,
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

// 计算内外半径
const computedInnerRadius = computed(() => {
  if (props.chartType === 'doughnut') {
    return props.innerRadius || '40%';
  }
  return props.innerRadius;
});

// 构建系列数据
const buildSeriesData = () => {
  return props.data.map(item => ({
    name: item[props.nameField],
    value: item[props.valueField]
  }));
};

// 构建标签配置
const buildLabelConfig = () => {
  if (!props.showLabel) {
    return { show: false };
  }

  const labelConfig: any = {
    show: true,
    position: props.labelPosition
  };

  if (props.labelFormatter) {
    labelConfig.formatter = props.labelFormatter;
  } else {
    labelConfig.formatter = '{b}: {d}%';
  }

  // 中心标签（环形图）
  if (props.labelPosition === 'center' && props.chartType === 'doughnut') {
    labelConfig.position = 'center';
    labelConfig.formatter = props.centerText || '{b}';
  }

  return labelConfig;
};

// 构建图表配置
const buildOption = (): EChartsOption => {
  const colors = colorSchemes[props.colorScheme];
  const seriesData = buildSeriesData();
  
  const option: EChartsOption = {
    color: colors,
    tooltip: props.showTooltip ? {
      trigger: 'item',
      formatter: '{a} <br/>{b}: {c} ({d}%)'
    } : undefined,
    legend: props.showLegend ? {
      orient: 'horizontal',
      bottom: 0,
      data: seriesData.map(d => d.name),
      textStyle: {
        color: props.theme === 'dark' ? '#9ca3af' : '#6b7280'
      }
    } : undefined,
    series: [
      {
        name: props.title || '数据',
        type: 'pie',
        radius: [computedInnerRadius.value, props.outerRadius],
        center: ['50%', props.showLegend ? '45%' : '50%'],
        roseType: props.chartType === 'rose' ? (props.roseType || 'radius') : undefined,
        avoidLabelOverlap: true,
        itemStyle: {
          borderRadius: props.chartType === 'doughnut' ? 4 : 0,
          borderColor: props.theme === 'dark' ? '#1f2937' : '#fff',
          borderWidth: 2
        },
        label: buildLabelConfig(),
        labelLine: {
          show: props.showLabelLine && props.labelPosition === 'outside',
          smooth: 0.2,
          length: 10,
          length2: 20
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 14,
            fontWeight: 'bold'
          },
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        },
        selectedMode: props.selectedMode,
        selectedOffset: props.selectedOffset,
        animationType: props.animationType,
        animationDuration: props.animationDuration,
        data: seriesData
      }
    ]
  };

  // 环形图中心文字
  if (props.chartType === 'doughnut' && (props.centerText || props.centerSubText)) {
    option.graphic = [
      {
        type: 'group',
        left: 'center',
        top: props.showLegend ? '40%' : '45%',
        children: [
          ...(props.centerText ? [{
            type: 'text' as const,
            z: 100,
            left: 'center',
            top: 'middle',
            style: {
              fill: props.theme === 'dark' ? '#e5e7eb' : '#333',
              text: props.centerText,
              font: 'bold 24px sans-serif'
            }
          }] : []),
          ...(props.centerSubText ? [{
            type: 'text' as const,
            z: 100,
            left: 'center',
            top: 30,
            style: {
              fill: props.theme === 'dark' ? '#9ca3af' : '#666',
              text: props.centerSubText,
              font: '14px sans-serif'
            }
          }] : [])
        ]
      }
    ];
  }

  return option;
};

// 更新图表
const updateChart = () => {
  if (props.data && props.data.length > 0) {
    setOption(buildOption());
  }
};

// 监听数据变化
watch(() => props.data, updateChart, { deep: true });
watch(() => [
  props.chartType, 
  props.theme, 
  props.colorScheme, 
  props.innerRadius, 
  props.outerRadius,
  props.showLabel,
  props.labelPosition,
  props.centerText,
  props.centerSubText
], updateChart);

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
.pie-chart-container {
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
