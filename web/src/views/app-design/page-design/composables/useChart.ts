/**
 * 图表基础 Composable
 * 提供 ECharts 图表的通用功能
 */
import { ref, onMounted, onUnmounted, watch, type Ref, shallowRef } from 'vue';
import * as echarts from 'echarts';
import type { EChartsOption, ECharts } from 'echarts';

// 图表主题配置
export const chartThemes = {
  light: {
    backgroundColor: 'transparent',
    textStyle: {
      color: '#333'
    },
    title: {
      textStyle: {
        color: '#333'
      }
    },
    legend: {
      textStyle: {
        color: '#666'
      }
    },
    tooltip: {
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e5e7eb',
      textStyle: {
        color: '#333'
      }
    },
    color: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc']
  },
  dark: {
    backgroundColor: 'transparent',
    textStyle: {
      color: '#e5e7eb'
    },
    title: {
      textStyle: {
        color: '#e5e7eb'
      }
    },
    legend: {
      textStyle: {
        color: '#9ca3af'
      }
    },
    tooltip: {
      backgroundColor: 'rgba(30, 30, 30, 0.95)',
      borderColor: '#374151',
      textStyle: {
        color: '#e5e7eb'
      }
    },
    color: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc']
  }
};

// 预设颜色方案
export const colorSchemes = {
  default: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc'],
  blue: ['#1890ff', '#36cfc9', '#40a9ff', '#69c0ff', '#91d5ff', '#bae7ff', '#e6f7ff'],
  green: ['#52c41a', '#73d13d', '#95de64', '#b7eb8f', '#d9f7be', '#f6ffed'],
  warm: ['#ff7a45', '#ffa940', '#ffc53d', '#ffec3d', '#bae637', '#73d13d'],
  cool: ['#722ed1', '#9254de', '#b37feb', '#d3adf7', '#efdbff', '#f9f0ff'],
  business: ['#1890ff', '#52c41a', '#faad14', '#f5222d', '#722ed1', '#13c2c2']
};

export interface UseChartOptions {
  theme?: 'light' | 'dark';
  autoResize?: boolean;
  loading?: boolean;
  colorScheme?: keyof typeof colorSchemes;
}

export function useChart(
  chartRef: Ref<HTMLElement | null>,
  options: UseChartOptions = {}
) {
  const {
    theme = 'light',
    autoResize = true,
    loading = false,
    colorScheme = 'default'
  } = options;

  const chartInstance = shallowRef<ECharts | null>(null);
  const isLoading = ref(loading);
  const currentTheme = ref(theme);

  // 初始化图表
  const initChart = () => {
    if (!chartRef.value) return;
    
    // 销毁已存在的实例
    if (chartInstance.value) {
      chartInstance.value.dispose();
    }

    // 创建新实例
    chartInstance.value = echarts.init(chartRef.value);
    
    // 应用主题
    applyTheme();
  };

  // 应用主题
  const applyTheme = () => {
    if (!chartInstance.value) return;
    
    const themeConfig = chartThemes[currentTheme.value];
    const colors = colorSchemes[colorScheme];
    
    chartInstance.value.setOption({
      ...themeConfig,
      color: colors
    });
  };

  // 设置图表配置
  const setOption = (option: EChartsOption, notMerge = false) => {
    if (!chartInstance.value) {
      initChart();
    }
    
    if (chartInstance.value) {
      chartInstance.value.setOption(option, notMerge);
    }
  };

  // 更新图表数据
  const updateData = (data: any[], seriesIndex = 0) => {
    if (!chartInstance.value) return;
    
    chartInstance.value.setOption({
      series: [{
        data
      }]
    });
  };

  // 显示加载状态
  const showLoading = (text = '加载中...') => {
    if (!chartInstance.value) return;
    
    isLoading.value = true;
    chartInstance.value.showLoading({
      text,
      color: '#5470c6',
      textColor: '#666',
      maskColor: 'rgba(255, 255, 255, 0.8)',
      zlevel: 0
    });
  };

  // 隐藏加载状态
  const hideLoading = () => {
    if (!chartInstance.value) return;
    
    isLoading.value = false;
    chartInstance.value.hideLoading();
  };

  // 调整大小
  const resize = () => {
    if (chartInstance.value) {
      chartInstance.value.resize();
    }
  };

  // 切换主题
  const setTheme = (newTheme: 'light' | 'dark') => {
    currentTheme.value = newTheme;
    applyTheme();
  };

  // 获取图表实例
  const getInstance = () => chartInstance.value;

  // 销毁图表
  const dispose = () => {
    if (chartInstance.value) {
      chartInstance.value.dispose();
      chartInstance.value = null;
    }
  };

  // 绑定事件
  const bindEvent = (eventName: string, handler: (...args: any[]) => void) => {
    if (chartInstance.value) {
      chartInstance.value.on(eventName, handler);
    }
  };

  // 解绑事件
  const unbindEvent = (eventName: string, handler?: (...args: any[]) => void) => {
    if (chartInstance.value) {
      chartInstance.value.off(eventName, handler);
    }
  };

  // 自动调整大小
  let resizeObserver: ResizeObserver | null = null;

  onMounted(() => {
    initChart();
    
    if (autoResize && chartRef.value) {
      resizeObserver = new ResizeObserver(() => {
        resize();
      });
      resizeObserver.observe(chartRef.value);
    }
  });

  onUnmounted(() => {
    if (resizeObserver) {
      resizeObserver.disconnect();
      resizeObserver = null;
    }
    dispose();
  });

  // 监听主题变化
  watch(currentTheme, () => {
    applyTheme();
  });

  return {
    chartInstance,
    isLoading,
    currentTheme,
    initChart,
    setOption,
    updateData,
    showLoading,
    hideLoading,
    resize,
    setTheme,
    getInstance,
    dispose,
    bindEvent,
    unbindEvent
  };
}

// 格式化数字
export function formatNumber(value: number, options: {
  decimals?: number;
  prefix?: string;
  suffix?: string;
  thousandsSeparator?: boolean;
} = {}): string {
  const {
    decimals = 0,
    prefix = '',
    suffix = '',
    thousandsSeparator = true
  } = options;

  let formatted = value.toFixed(decimals);
  
  if (thousandsSeparator) {
    const parts = formatted.split('.');
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
    formatted = parts.join('.');
  }

  return `${prefix}${formatted}${suffix}`;
}

// 生成渐变色
export function createGradient(
  colors: [string, string],
  direction: 'vertical' | 'horizontal' = 'vertical'
): echarts.graphic.LinearGradient {
  const [startColor, endColor] = colors;
  
  return new echarts.graphic.LinearGradient(
    direction === 'horizontal' ? 0 : 0,
    direction === 'horizontal' ? 0 : 0,
    direction === 'horizontal' ? 1 : 0,
    direction === 'horizontal' ? 0 : 1,
    [
      { offset: 0, color: startColor },
      { offset: 1, color: endColor }
    ]
  );
}

export default useChart;
