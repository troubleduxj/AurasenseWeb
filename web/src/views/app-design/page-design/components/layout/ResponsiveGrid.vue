<template>
  <div 
    class="responsive-grid"
    :class="gridClasses"
    :style="gridStyles"
  >
    <slot></slot>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue';

const props = defineProps({
  // 默认列数
  cols: {
    type: Number,
    default: 4
  },
  // 响应式断点配置
  // 格式: { xs: 1, sm: 2, md: 3, lg: 4, xl: 4 }
  responsive: {
    type: Object,
    default: () => ({})
  },
  // 列间距
  xGap: {
    type: [Number, String],
    default: 16
  },
  // 行间距
  yGap: {
    type: [Number, String],
    default: 16
  },
  // 是否折叠（当内容为空时）
  collapsed: {
    type: Boolean,
    default: false
  },
  // 对齐方式
  align: {
    type: String,
    default: 'stretch',
    validator: (v) => ['start', 'center', 'end', 'stretch'].includes(v)
  },
  // 内容对齐
  justify: {
    type: String,
    default: 'start',
    validator: (v) => ['start', 'center', 'end', 'space-between', 'space-around', 'space-evenly'].includes(v)
  }
});

// 当前屏幕宽度
const screenWidth = ref(typeof window !== 'undefined' ? window.innerWidth : 1200);

// 断点定义
const breakpoints = {
  xs: 0,      // < 576px
  sm: 576,    // >= 576px
  md: 768,    // >= 768px
  lg: 992,    // >= 992px
  xl: 1200,   // >= 1200px
  xxl: 1600,  // >= 1600px
};

// 获取当前断点
const currentBreakpoint = computed(() => {
  const width = screenWidth.value;
  if (width >= breakpoints.xxl) return 'xxl';
  if (width >= breakpoints.xl) return 'xl';
  if (width >= breakpoints.lg) return 'lg';
  if (width >= breakpoints.md) return 'md';
  if (width >= breakpoints.sm) return 'sm';
  return 'xs';
});

// 计算当前列数
const currentCols = computed(() => {
  const bp = currentBreakpoint.value;
  const responsive = props.responsive;
  
  // 按优先级查找配置的列数
  const breakpointOrder = ['xxl', 'xl', 'lg', 'md', 'sm', 'xs'];
  const currentIndex = breakpointOrder.indexOf(bp);
  
  // 从当前断点向下查找配置
  for (let i = currentIndex; i < breakpointOrder.length; i++) {
    const key = breakpointOrder[i];
    if (responsive[key] !== undefined) {
      return responsive[key];
    }
  }
  
  // 如果没有配置，使用默认列数
  return props.cols;
});

// 格式化间距值
const formatGap = (gap) => {
  if (typeof gap === 'number') {
    return `${gap}px`;
  }
  return gap;
};

// 网格样式
const gridStyles = computed(() => {
  return {
    '--grid-cols': currentCols.value,
    '--grid-x-gap': formatGap(props.xGap),
    '--grid-y-gap': formatGap(props.yGap),
  };
});

// 网格类名
const gridClasses = computed(() => {
  return {
    'responsive-grid--collapsed': props.collapsed,
    [`responsive-grid--align-${props.align}`]: true,
    [`responsive-grid--justify-${props.justify}`]: true,
  };
});

// 监听窗口大小变化
const handleResize = () => {
  screenWidth.value = window.innerWidth;
};

onMounted(() => {
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
});

// 暴露当前状态
defineExpose({
  currentBreakpoint,
  currentCols,
  screenWidth,
});
</script>

<style scoped>
.responsive-grid {
  display: grid;
  grid-template-columns: repeat(var(--grid-cols, 4), 1fr);
  gap: var(--grid-y-gap, 16px) var(--grid-x-gap, 16px);
  width: 100%;
}

.responsive-grid--collapsed:empty {
  display: none;
}

/* 对齐方式 */
.responsive-grid--align-start {
  align-items: start;
}

.responsive-grid--align-center {
  align-items: center;
}

.responsive-grid--align-end {
  align-items: end;
}

.responsive-grid--align-stretch {
  align-items: stretch;
}

/* 内容对齐 */
.responsive-grid--justify-start {
  justify-content: start;
}

.responsive-grid--justify-center {
  justify-content: center;
}

.responsive-grid--justify-end {
  justify-content: end;
}

.responsive-grid--justify-space-between {
  justify-content: space-between;
}

.responsive-grid--justify-space-around {
  justify-content: space-around;
}

.responsive-grid--justify-space-evenly {
  justify-content: space-evenly;
}

/* 子元素默认样式 */
.responsive-grid > :deep(*) {
  min-width: 0; /* 防止内容溢出 */
}
</style>
