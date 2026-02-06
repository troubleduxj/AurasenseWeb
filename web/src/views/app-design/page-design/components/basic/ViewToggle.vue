<template>
  <div class="view-toggle-wrapper" :class="wrapperClass">
    <span v-if="showTitle && title" class="view-toggle-title">{{ title }}</span>
    <div class="view-toggle" :class="toggleClass">
      <div class="view-toggle-group">
        <n-tooltip
          v-for="option in normalizedOptions"
          :key="option.value"
          :disabled="showLabel || disabled"
          placement="bottom"
          trigger="hover"
        >
          <template #trigger>
            <n-button
              :type="modelValue === option.value ? activeType : 'default'"
              :size="size"
              :disabled="disabled"
              class="view-toggle-button"
              :class="{ 'is-active': modelValue === option.value }"
              @click="handleToggle(option.value)"
            >
              <Icon
                v-if="option.icon"
                :icon="option.icon"
                :width="iconSize"
                :class="showLabel ? 'mr-1' : ''"
              />
              <span v-if="showLabel">{{ option.label }}</span>
            </n-button>
          </template>
          <span>{{ option.label }}</span>
        </n-tooltip>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { NButton, NTooltip } from 'naive-ui';
import { Icon } from '@iconify/vue';

/**
 * 视图切换器组件
 * 用于页面设计器，支持卡片/表格/列表等视图模式切换
 */
const props = defineProps({
  // 当前选中的视图模式
  modelValue: {
    type: String,
    default: 'card'
  },
  // 视图选项配置
  options: {
    type: Array,
    default: () => []
  },
  // 预设视图类型：card-table, card-list, card-table-list
  preset: {
    type: String,
    default: '',
    validator: (value) => ['', 'card-table', 'card-list', 'card-table-list'].includes(value)
  },
  // 组件尺寸
  size: {
    type: String,
    default: 'small',
    validator: (value) => ['tiny', 'small', 'medium', 'large'].includes(value)
  },
  // 是否显示标签文字
  showLabel: {
    type: Boolean,
    default: true
  },
  // 图标尺寸
  iconSize: {
    type: Number,
    default: 16
  },
  // 是否禁用
  disabled: {
    type: Boolean,
    default: false
  },
  // 对齐方式
  align: {
    type: String,
    default: 'left',
    validator: (value) => ['left', 'center', 'right'].includes(value)
  },
  // 是否紧凑模式（仅显示图标）
  compact: {
    type: Boolean,
    default: false
  },
  // 激活状态按钮类型
  activeType: {
    type: String,
    default: 'primary',
    validator: (value) => ['default', 'primary', 'info', 'success', 'warning', 'error'].includes(value)
  },
  // 标题
  title: {
    type: String,
    default: ''
  },
  // 是否显示标题
  showTitle: {
    type: Boolean,
    default: false
  },
  // 边框样式
  bordered: {
    type: Boolean,
    default: true
  },
  // 圆角大小
  borderRadius: {
    type: Number,
    default: 6
  }
});

const emit = defineEmits(['update:modelValue', 'change']);

// 预设选项配置
const presetOptions = {
  'card-table': [
    { value: 'card', label: '卡片视图', icon: 'material-symbols:grid-view' },
    { value: 'table', label: '表格视图', icon: 'material-symbols:table-rows' }
  ],
  'card-list': [
    { value: 'card', label: '卡片视图', icon: 'material-symbols:grid-view' },
    { value: 'list', label: '列表视图', icon: 'material-symbols:view-list' }
  ],
  'card-table-list': [
    { value: 'card', label: '卡片视图', icon: 'material-symbols:grid-view' },
    { value: 'table', label: '表格视图', icon: 'material-symbols:table-rows' },
    { value: 'list', label: '列表视图', icon: 'material-symbols:view-list' }
  ]
};

// 标准化选项配置
const normalizedOptions = computed(() => {
  // 如果有预设，使用预设选项
  if (props.preset && presetOptions[props.preset]) {
    return presetOptions[props.preset];
  }
  // 否则使用自定义选项
  if (props.options && props.options.length > 0) {
    return props.options.map(opt => ({
      value: opt.value || opt,
      label: opt.label || opt.value || opt,
      icon: opt.icon || 'material-symbols:circle'
    }));
  }
  // 默认选项
  return presetOptions['card-table'];
});

// 包装器样式类
const wrapperClass = computed(() => ({
  [`view-toggle-wrapper--${props.align}`]: true
}));

// 组件样式类
const toggleClass = computed(() => ({
  'view-toggle--compact': props.compact,
  'view-toggle--disabled': props.disabled,
  'view-toggle--bordered': props.bordered
}));

// 是否显示标签（受紧凑模式影响）
const showLabel = computed(() => {
  return props.showLabel && !props.compact;
});

/**
 * 处理视图切换
 * @param {string} value - 新的视图模式值
 */
function handleToggle(value) {
  if (props.disabled || value === props.modelValue) {
    return;
  }
  emit('update:modelValue', value);
  emit('change', value);
}
</script>

<style scoped>
.view-toggle-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.view-toggle-wrapper--left {
  justify-content: flex-start;
}

.view-toggle-wrapper--center {
  justify-content: center;
}

.view-toggle-wrapper--right {
  justify-content: flex-end;
}

.view-toggle-title {
  font-size: 14px;
  color: #666;
  white-space: nowrap;
}

.view-toggle {
  display: flex;
  align-items: center;
}

.view-toggle--disabled {
  opacity: 0.6;
  pointer-events: none;
}

/* 按钮组容器 */
.view-toggle-group {
  display: flex;
  border-radius: v-bind('borderRadius + "px"');
  overflow: hidden;
  background: var(--bg-color, #fff);
  transition: all 0.3s ease;
}

.view-toggle--bordered .view-toggle-group {
  border: 1px solid var(--border-color, #e0e0e6);
}

.view-toggle-group:hover {
  border-color: var(--primary-color, #18a058);
}

/* 按钮样式 */
.view-toggle-button {
  border-radius: 0 !important;
  border: none !important;
  margin: 0 !important;
  position: relative;
  transition: all 0.2s ease;
}

.view-toggle-button:not(:last-child)::after {
  content: '';
  position: absolute;
  right: 0;
  top: 20%;
  bottom: 20%;
  width: 1px;
  background: var(--border-color, #e0e0e6);
  transition: opacity 0.2s ease;
}

.view-toggle-button:hover::after,
.view-toggle-button:focus::after,
.view-toggle-button.is-active::after {
  opacity: 0;
}

/* 第一个和最后一个按钮的圆角 */
.view-toggle-button:first-child {
  border-top-left-radius: v-bind('borderRadius + "px"') !important;
  border-bottom-left-radius: v-bind('borderRadius + "px"') !important;
}

.view-toggle-button:last-child {
  border-top-right-radius: v-bind('borderRadius + "px"') !important;
  border-bottom-right-radius: v-bind('borderRadius + "px"') !important;
}

/* 紧凑模式样式 */
.view-toggle--compact .view-toggle-button {
  min-width: 32px;
  padding: 0 8px;
}

/* 暗色主题适配 */
.dark .view-toggle-group {
  --border-color: #48484e;
  --bg-color: #2d2d30;
}

.dark .view-toggle-button:not(:last-child)::after {
  background: #48484e;
}

.dark .view-toggle-title {
  color: #a0a0a0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .view-toggle-group {
    border-radius: 4px;
  }

  .view-toggle-button:first-child {
    border-top-left-radius: 4px !important;
    border-bottom-left-radius: 4px !important;
  }

  .view-toggle-button:last-child {
    border-top-right-radius: 4px !important;
    border-bottom-right-radius: 4px !important;
  }

  /* 移动端自动启用紧凑模式 */
  .view-toggle:not(.view-toggle--compact) .view-toggle-button {
    min-width: 28px;
    padding: 0 6px;
  }
}

/* 动画效果 */
@keyframes toggleActive {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(0.95);
  }
  100% {
    transform: scale(1);
  }
}

.view-toggle-button:active {
  animation: toggleActive 0.15s ease;
}
</style>
