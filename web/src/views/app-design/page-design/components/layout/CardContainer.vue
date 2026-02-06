<template>
  <n-card
    class="card-container"
    :class="containerClasses"
    :style="containerStyles"
    :title="showHeader ? title : undefined"
    :bordered="bordered"
    :hoverable="hoverable"
    :size="size"
    :segmented="segmented"
  >
    <!-- 自定义头部 -->
    <template v-if="showHeader" #header>
      <div class="card-header">
        <div class="card-header-left">
          <n-icon v-if="headerIcon" class="card-header-icon" :size="18">
            <component :is="headerIconComponent" />
          </n-icon>
          <span class="card-header-title">{{ title }}</span>
          <span v-if="subtitle" class="card-header-subtitle">{{ subtitle }}</span>
        </div>
      </div>
    </template>

    <!-- 头部操作区 -->
    <template v-if="showHeader && $slots.headerExtra" #header-extra>
      <slot name="headerExtra"></slot>
    </template>

    <!-- 默认头部操作区（当没有插槽时显示配置的操作） -->
    <template v-if="showHeader && !$slots.headerExtra && headerActions.length > 0" #header-extra>
      <n-space :size="8">
        <n-button
          v-for="action in headerActions"
          :key="action.key"
          :type="action.type || 'default'"
          :size="action.size || 'small'"
          :quaternary="action.quaternary"
          :text="action.text"
          @click="handleAction(action)"
        >
          <template v-if="action.icon" #icon>
            <n-icon><component :is="getIconComponent(action.icon)" /></n-icon>
          </template>
          {{ action.label }}
        </n-button>
      </n-space>
    </template>

    <!-- 内容区 -->
    <div class="card-content" :style="contentStyles">
      <slot></slot>
    </div>

    <!-- 底部区域 -->
    <template v-if="$slots.footer" #footer>
      <slot name="footer"></slot>
    </template>

    <!-- 封面图 -->
    <template v-if="$slots.cover" #cover>
      <slot name="cover"></slot>
    </template>
  </n-card>
</template>

<script setup>
import { computed, h } from 'vue';
import { NCard, NIcon, NButton, NSpace } from 'naive-ui';
import * as icons from '@vicons/ionicons5';

const props = defineProps({
  // 标题
  title: {
    type: String,
    default: ''
  },
  // 副标题
  subtitle: {
    type: String,
    default: ''
  },
  // 是否显示头部
  showHeader: {
    type: Boolean,
    default: true
  },
  // 头部图标
  headerIcon: {
    type: String,
    default: ''
  },
  // 头部操作按钮配置
  headerActions: {
    type: Array,
    default: () => []
  },
  // 是否显示边框
  bordered: {
    type: Boolean,
    default: true
  },
  // 是否可悬浮
  hoverable: {
    type: Boolean,
    default: false
  },
  // 卡片尺寸
  size: {
    type: String,
    default: 'medium',
    validator: (v) => ['small', 'medium', 'large'].includes(v)
  },
  // 阴影类型
  shadow: {
    type: String,
    default: 'none',
    validator: (v) => ['none', 'small', 'medium', 'large', 'hover'].includes(v)
  },
  // 圆角大小
  borderRadius: {
    type: [Number, String],
    default: 8
  },
  // 内容内边距
  contentPadding: {
    type: [Number, String],
    default: null
  },
  // 背景色
  backgroundColor: {
    type: String,
    default: ''
  },
  // 是否分割区域
  segmented: {
    type: [Boolean, Object],
    default: false
  },
  // 是否填充高度
  fillHeight: {
    type: Boolean,
    default: false
  }
});

const emit = defineEmits(['action']);

// 获取图标组件
const getIconComponent = (iconName) => {
  if (!iconName) return null;
  return icons[iconName] || icons['DocumentOutline'];
};

// 头部图标组件
const headerIconComponent = computed(() => getIconComponent(props.headerIcon));

// 格式化尺寸值
const formatSize = (value) => {
  if (value === null || value === undefined) return null;
  if (typeof value === 'number') return `${value}px`;
  return value;
};

// 阴影样式映射
const shadowStyles = {
  none: 'none',
  small: '0 1px 2px rgba(0, 0, 0, 0.05)',
  medium: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
  large: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
  hover: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
};

// 容器样式
const containerStyles = computed(() => {
  const styles = {};
  
  // 圆角
  const radius = formatSize(props.borderRadius);
  if (radius) {
    styles['--n-border-radius'] = radius;
  }
  
  // 阴影
  if (props.shadow !== 'none') {
    styles.boxShadow = shadowStyles[props.shadow];
  }
  
  // 背景色
  if (props.backgroundColor) {
    styles.backgroundColor = props.backgroundColor;
  }
  
  return styles;
});

// 容器类名
const containerClasses = computed(() => ({
  'card-container--fill-height': props.fillHeight,
  'card-container--hover-shadow': props.shadow === 'hover',
  'card-container--no-header': !props.showHeader
}));

// 内容区样式
const contentStyles = computed(() => {
  const styles = {};
  const padding = formatSize(props.contentPadding);
  if (padding) {
    styles.padding = padding;
    styles.margin = `-${padding}`;
  }
  return styles;
});

// 处理操作按钮点击
const handleAction = (action) => {
  emit('action', action);
};
</script>

<style scoped>
.card-container {
  width: 100%;
  transition: box-shadow 0.3s ease;
}

.card-container--fill-height {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.card-container--fill-height :deep(.n-card__content) {
  flex: 1;
  overflow: auto;
}

.card-container--hover-shadow:hover {
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
}

.card-container--no-header :deep(.n-card-header) {
  display: none;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
}

.card-header-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.card-header-icon {
  color: var(--n-title-text-color);
}

.card-header-title {
  font-weight: 500;
  font-size: 16px;
  color: var(--n-title-text-color);
}

.card-header-subtitle {
  font-size: 12px;
  color: var(--n-text-color);
  opacity: 0.6;
}

.card-content {
  width: 100%;
}
</style>
