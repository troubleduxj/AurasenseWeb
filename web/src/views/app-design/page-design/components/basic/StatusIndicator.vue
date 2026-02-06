<template>
  <div class="status-indicator" :class="wrapperClass">
    <!-- 状态点 -->
    <div class="status-dot" :class="statusClass">
      <span v-if="animated && isActiveStatus" class="status-pulse"></span>
    </div>
    
    <!-- 状态文本 -->
    <span v-if="showLabel" class="status-label" :class="labelClass">
      {{ displayLabel }}
    </span>
    
    <!-- 附加信息 -->
    <span v-if="showInfo && info" class="status-info">
      {{ info }}
    </span>
  </div>
</template>

<script setup>
import { computed } from 'vue';

/**
 * 状态指示器组件
 * 用于显示连接状态、在线状态等各种状态信息
 * 支持动画效果和多种状态类型
 */
const props = defineProps({
  // 状态值
  status: {
    type: String,
    default: 'offline',
    validator: (value) => ['online', 'offline', 'connecting', 'warning', 'error', 'idle', 'busy'].includes(value)
  },
  // 自定义标签（不设置则使用默认标签）
  label: {
    type: String,
    default: ''
  },
  // 是否显示标签
  showLabel: {
    type: Boolean,
    default: true
  },
  // 是否显示附加信息
  showInfo: {
    type: Boolean,
    default: false
  },
  // 附加信息文本
  info: {
    type: String,
    default: ''
  },
  // 是否启用动画效果
  animated: {
    type: Boolean,
    default: true
  },
  // 组件尺寸
  size: {
    type: String,
    default: 'medium',
    validator: (value) => ['small', 'medium', 'large'].includes(value)
  },
  // 布局方向
  direction: {
    type: String,
    default: 'horizontal',
    validator: (value) => ['horizontal', 'vertical'].includes(value)
  },
  // 对齐方式
  align: {
    type: String,
    default: 'left',
    validator: (value) => ['left', 'center', 'right'].includes(value)
  },
  // 是否使用紧凑模式
  compact: {
    type: Boolean,
    default: false
  }
});

// 状态默认标签映射
const statusLabels = {
  online: '在线',
  offline: '离线',
  connecting: '连接中',
  warning: '警告',
  error: '错误',
  idle: '空闲',
  busy: '忙碌'
};

// 显示的标签文本
const displayLabel = computed(() => {
  return props.label || statusLabels[props.status] || props.status;
});

// 是否为活跃状态（需要动画的状态）
const isActiveStatus = computed(() => {
  return ['online', 'connecting', 'busy'].includes(props.status);
});

// 包装器样式类
const wrapperClass = computed(() => ({
  [`status-indicator--${props.size}`]: true,
  [`status-indicator--${props.direction}`]: true,
  [`status-indicator--${props.align}`]: true,
  'status-indicator--compact': props.compact
}));

// 状态点样式类
const statusClass = computed(() => ({
  [`status-dot--${props.status}`]: true,
  'status-dot--animated': props.animated && isActiveStatus.value
}));

// 标签样式类
const labelClass = computed(() => ({
  [`status-label--${props.status}`]: true
}));
</script>

<style scoped>
.status-indicator {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}

/* 布局方向 */
.status-indicator--horizontal {
  flex-direction: row;
}

.status-indicator--vertical {
  flex-direction: column;
  gap: 4px;
}

/* 对齐方式 */
.status-indicator--left {
  justify-content: flex-start;
}

.status-indicator--center {
  justify-content: center;
}

.status-indicator--right {
  justify-content: flex-end;
}

/* 紧凑模式 */
.status-indicator--compact {
  gap: 4px;
}

/* 尺寸变体 */
.status-indicator--small {
  font-size: 12px;
}

.status-indicator--small .status-dot {
  width: 6px;
  height: 6px;
}

.status-indicator--medium {
  font-size: 14px;
}

.status-indicator--medium .status-dot {
  width: 8px;
  height: 8px;
}

.status-indicator--large {
  font-size: 16px;
}

.status-indicator--large .status-dot {
  width: 10px;
  height: 10px;
}

/* 状态点基础样式 */
.status-dot {
  position: relative;
  border-radius: 50%;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

/* 状态颜色 */
.status-dot--online {
  background-color: #52c41a;
  box-shadow: 0 0 0 2px rgba(82, 196, 26, 0.2);
}

.status-dot--offline {
  background-color: #d9d9d9;
  box-shadow: 0 0 0 2px rgba(217, 217, 217, 0.2);
}

.status-dot--connecting {
  background-color: #1890ff;
  box-shadow: 0 0 0 2px rgba(24, 144, 255, 0.2);
}

.status-dot--warning {
  background-color: #faad14;
  box-shadow: 0 0 0 2px rgba(250, 173, 20, 0.2);
}

.status-dot--error {
  background-color: #ff4d4f;
  box-shadow: 0 0 0 2px rgba(255, 77, 79, 0.2);
}

.status-dot--idle {
  background-color: #722ed1;
  box-shadow: 0 0 0 2px rgba(114, 46, 209, 0.2);
}

.status-dot--busy {
  background-color: #fa8c16;
  box-shadow: 0 0 0 2px rgba(250, 140, 22, 0.2);
}

/* 脉冲动画元素 */
.status-pulse {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 100%;
  height: 100%;
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
}

.status-dot--online .status-pulse {
  background-color: rgba(82, 196, 26, 0.4);
}

.status-dot--connecting .status-pulse {
  background-color: rgba(24, 144, 255, 0.4);
  animation: pulse 1.5s ease-in-out infinite;
}

.status-dot--busy .status-pulse {
  background-color: rgba(250, 140, 22, 0.4);
}

/* 脉冲动画 */
@keyframes pulse {
  0% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 1;
  }
  50% {
    transform: translate(-50%, -50%) scale(2);
    opacity: 0.5;
  }
  100% {
    transform: translate(-50%, -50%) scale(2.5);
    opacity: 0;
  }
}

/* 连接中状态的特殊动画 */
.status-dot--connecting.status-dot--animated {
  animation: blink 1s ease-in-out infinite;
}

@keyframes blink {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.4;
  }
}

/* 标签样式 */
.status-label {
  color: #666;
  white-space: nowrap;
  transition: color 0.3s ease;
}

.status-label--online {
  color: #52c41a;
}

.status-label--offline {
  color: #999;
}

.status-label--connecting {
  color: #1890ff;
}

.status-label--warning {
  color: #faad14;
}

.status-label--error {
  color: #ff4d4f;
}

.status-label--idle {
  color: #722ed1;
}

.status-label--busy {
  color: #fa8c16;
}

/* 附加信息样式 */
.status-info {
  color: #999;
  font-size: 0.85em;
  white-space: nowrap;
}

/* 暗色主题适配 */
.dark .status-label {
  color: #a0a0a0;
}

.dark .status-info {
  color: #666;
}

.dark .status-dot--offline {
  background-color: #4a4a4a;
  box-shadow: 0 0 0 2px rgba(74, 74, 74, 0.2);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .status-indicator--medium {
    font-size: 12px;
  }
  
  .status-indicator--medium .status-dot {
    width: 6px;
    height: 6px;
  }
  
  .status-indicator--large {
    font-size: 14px;
  }
  
  .status-indicator--large .status-dot {
    width: 8px;
    height: 8px;
  }
}
</style>
