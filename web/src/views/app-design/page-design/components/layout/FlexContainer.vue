<template>
  <div 
    class="flex-container"
    :class="containerClasses"
    :style="containerStyles"
  >
    <slot></slot>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  // 排列方向
  direction: {
    type: String,
    default: 'row',
    validator: (v) => ['row', 'row-reverse', 'column', 'column-reverse'].includes(v)
  },
  // 主轴对齐方式
  justify: {
    type: String,
    default: 'flex-start',
    validator: (v) => ['flex-start', 'flex-end', 'center', 'space-between', 'space-around', 'space-evenly'].includes(v)
  },
  // 交叉轴对齐方式
  align: {
    type: String,
    default: 'stretch',
    validator: (v) => ['flex-start', 'flex-end', 'center', 'stretch', 'baseline'].includes(v)
  },
  // 多行对齐方式
  alignContent: {
    type: String,
    default: 'stretch',
    validator: (v) => ['flex-start', 'flex-end', 'center', 'stretch', 'space-between', 'space-around'].includes(v)
  },
  // 是否换行
  wrap: {
    type: [Boolean, String],
    default: false,
    validator: (v) => typeof v === 'boolean' || ['nowrap', 'wrap', 'wrap-reverse'].includes(v)
  },
  // 间距
  gap: {
    type: [Number, String],
    default: 0
  },
  // 行间距（当换行时）
  rowGap: {
    type: [Number, String],
    default: null
  },
  // 列间距
  columnGap: {
    type: [Number, String],
    default: null
  },
  // 是否内联
  inline: {
    type: Boolean,
    default: false
  },
  // 是否填充父容器高度
  fillHeight: {
    type: Boolean,
    default: false
  },
  // 内边距
  padding: {
    type: [Number, String],
    default: 0
  }
});

// 格式化尺寸值
const formatSize = (value) => {
  if (value === null || value === undefined) return null;
  if (typeof value === 'number') {
    return `${value}px`;
  }
  return value;
};

// 获取换行值
const getWrapValue = () => {
  if (typeof props.wrap === 'boolean') {
    return props.wrap ? 'wrap' : 'nowrap';
  }
  return props.wrap;
};

// 容器样式
const containerStyles = computed(() => {
  const styles = {
    flexDirection: props.direction,
    justifyContent: props.justify,
    alignItems: props.align,
    alignContent: props.alignContent,
    flexWrap: getWrapValue(),
  };

  // 间距处理
  const gap = formatSize(props.gap);
  const rowGap = formatSize(props.rowGap);
  const columnGap = formatSize(props.columnGap);

  if (rowGap && columnGap) {
    styles.gap = `${rowGap} ${columnGap}`;
  } else if (rowGap) {
    styles.rowGap = rowGap;
    if (gap) styles.columnGap = gap;
  } else if (columnGap) {
    styles.columnGap = columnGap;
    if (gap) styles.rowGap = gap;
  } else if (gap) {
    styles.gap = gap;
  }

  // 内边距
  const padding = formatSize(props.padding);
  if (padding) {
    styles.padding = padding;
  }

  return styles;
});

// 容器类名
const containerClasses = computed(() => {
  return {
    'flex-container--inline': props.inline,
    'flex-container--fill-height': props.fillHeight,
  };
});
</script>

<style scoped>
.flex-container {
  display: flex;
  width: 100%;
  box-sizing: border-box;
}

.flex-container--inline {
  display: inline-flex;
  width: auto;
}

.flex-container--fill-height {
  height: 100%;
  min-height: 100%;
}

/* 子元素默认样式 */
.flex-container > :deep(*) {
  min-width: 0; /* 防止内容溢出 */
  min-height: 0;
}
</style>
