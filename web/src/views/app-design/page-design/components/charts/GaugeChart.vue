<template>
  <div class="gauge-chart-container" :style="containerStyle">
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

interface ColorSegment {
  value: number;
  color: string;
}

const props = withDefaults(defineProps<{
  // 数据配置
  value?: number;
  dataSource?: string;
  
  // 图表配置
  title?: string;
  showTitle?: boolean;
  
  // 样式配置
  width?: string | number;
  height?: string | number;
  theme?: 'light' | 'dark';
  colorScheme?: keyof typeof colorSchemes;
  
  // 仪表盘特有配置
  min?: number;
  max?: number;
  startAngle?: number;
  endAngle?: number;
  
  // 刻度配置
  splitNumber?: number;
  showSplitLine?: boolean;
  showAxisTick?: boolean;
  showAxisLabel?: boolean;
  
  // 指针配置
  pointerLength?: string;
  pointerWidth?: number;
  pointerColor?: string;
  
  // 进度条配置
  showProgress?: boolean;
  progressWidth?: number;
  progressRoundCap?: boolean;
  
  // 颜色分段
  colorSegments?: ColorSegment[];
  
  // 详情配置
  showDetail?: boolean;
  detailFormatter?: string;
  detailFontSize?: number;
  detailOffsetY?: number;
  
  // 单位
  unit?: string;
  
  // 动画
  animationDuration?: number;
  
  // 状态
  loading?: boolean;
  error?: string;
}>(), {
  value: 0,
  showTitle: true,
  width: '100%',
  height: 250,
  theme: 'light',
  colorScheme: 'default',
  min: 0,
  max: 100,
  startAngle: 225,
  endAngle: -45,
  splitNumber: 10,
  showSplitLine: true,
  showAxisTick: true,
  showAxisLabel: true,
  pointerLength: '60%',
  pointerWidth: 6,
  showProgress: true,
  progressWidth: 18,
  progressRoundCap: true,
  showDetail: true,
  detailFontSize: 24,
  detailOffsetY: 40,
  unit: '',
  animationDuration: 1000,
  loading: false
});

const emit = defineEmits<{
  (e: 'click', data: any): void;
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

// 默认颜色分段
const defaultColorSegments: ColorSegment[] = [
  { value: 0.3, color: '#67e0e3' },
  { value: 0.7, color: '#37a2da' },
  { value: 1, color: '#fd666d' }
];

// 构建颜色配置
const buildAxisLineColor = () => {
  const segments = props.colorSegments || defaultColorSegments;
  return segments.map(seg => [seg.value, seg.color]);
};

// 构建图表配置
const buildOption = (): EChartsOption => {
  const colors = colorSchemes[props.colorScheme];
  const primaryColor = props.pointerColor || colors[0];
  
  const option: EChartsOption = {
    series: [
      {
        type: 'gauge',
        min: props.min,
        max: props.max,
        startAngle: props.startAngle,
        endAngle: props.endAngle,
        splitNumber: props.splitNumber,
        radius: '85%',
        center: ['50%', '55%'],
        
        // 进度条
        progress: {
          show: props.showProgress,
          width: props.progressWidth,
          roundCap: props.progressRoundCap,
          itemStyle: {
            color: primaryColor
          }
        },
        
        // 轴线
        axisLine: {
          lineStyle: {
            width: props.progressWidth,
            color: buildAxisLineColor()
          }
        },
        
        // 刻度线
        axisTick: {
          show: props.showAxisTick,
          distance: -props.progressWidth - 5,
          length: 6,
          lineStyle: {
            color: props.theme === 'dark' ? '#4b5563' : '#999',
            width: 1
          }
        },
        
        // 分隔线
        splitLine: {
          show: props.showSplitLine,
          distance: -props.progressWidth - 5,
          length: 10,
          lineStyle: {
            color: props.theme === 'dark' ? '#4b5563' : '#999',
            width: 2
          }
        },
        
        // 刻度标签
        axisLabel: {
          show: props.showAxisLabel,
          distance: props.progressWidth + 10,
          color: props.theme === 'dark' ? '#9ca3af' : '#666',
          fontSize: 12
        },
        
        // 指针
        pointer: {
          length: props.pointerLength,
          width: props.pointerWidth,
          itemStyle: {
            color: primaryColor
          }
        },
        
        // 锚点
        anchor: {
          show: true,
          showAbove: true,
          size: 20,
          itemStyle: {
            borderWidth: 8,
            borderColor: primaryColor,
            color: props.theme === 'dark' ? '#1f2937' : '#fff'
          }
        },
        
        // 标题
        title: {
          show: false
        },
        
        // 详情
        detail: {
          show: props.showDetail,
          valueAnimation: true,
          fontSize: props.detailFontSize,
          fontWeight: 'bold',
          offsetCenter: [0, `${props.detailOffsetY}%`],
          formatter: props.detailFormatter || `{value}${props.unit}`,
          color: props.theme === 'dark' ? '#e5e7eb' : '#333'
        },
        
        // 数据
        data: [
          {
            value: props.value,
            name: props.title || ''
          }
        ],
        
        // 动画
        animationDuration: props.animationDuration
      }
    ]
  };

  return option;
};

// 更新图表
const updateChart = () => {
  setOption(buildOption());
};

// 监听数据变化
watch(() => props.value, updateChart);
watch(() => [
  props.min,
  props.max,
  props.theme,
  props.colorScheme,
  props.colorSegments,
  props.showProgress,
  props.showDetail
], updateChart);

// 绑定事件
onMounted(() => {
  updateChart();
  
  bindEvent('click', (params: any) => {
    emit('click', params);
  });
});

// 暴露方法
defineExpose({
  resize,
  updateChart
});
</script>

<style scoped>
.gauge-chart-container {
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
