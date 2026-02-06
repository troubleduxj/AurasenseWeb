<template>
  <div class="progress-bar-container" :style="containerStyle">
    <div v-if="title && showTitle" class="progress-title">
      <span class="title-text">{{ title }}</span>
      <span v-if="showValue" class="title-value">{{ formattedValue }}</span>
    </div>
    
    <!-- 线性进度条 -->
    <template v-if="type === 'line'">
      <div class="progress-line-wrapper">
        <div 
          class="progress-line-track"
          :style="trackStyle"
        >
          <div 
            class="progress-line-fill"
            :style="fillStyle"
          >
            <div v-if="showStripes" class="progress-stripes" :class="{ animated: animateStripes }"></div>
          </div>
        </div>
        <span v-if="showValueInside" class="progress-value-inside">{{ formattedValue }}</span>
      </div>
    </template>
    
    <!-- 环形进度条 -->
    <template v-else-if="type === 'circle'">
      <div class="progress-circle-wrapper" :style="circleWrapperStyle">
        <svg :width="circleSize" :height="circleSize" class="progress-circle-svg">
          <!-- 背景圆环 -->
          <circle
            :cx="circleCenter"
            :cy="circleCenter"
            :r="circleRadius"
            :stroke="trackColor"
            :stroke-width="strokeWidth"
            fill="none"
            class="progress-circle-track"
          />
          <!-- 进度圆环 -->
          <circle
            :cx="circleCenter"
            :cy="circleCenter"
            :r="circleRadius"
            :stroke="currentColor"
            :stroke-width="strokeWidth"
            fill="none"
            :stroke-dasharray="circumference"
            :stroke-dashoffset="dashOffset"
            :stroke-linecap="roundCap ? 'round' : 'butt'"
            class="progress-circle-fill"
            :style="{ transition: `stroke-dashoffset ${animationDuration}ms ease` }"
          />
        </svg>
        <div class="progress-circle-content">
          <span class="progress-circle-value">{{ formattedValue }}</span>
          <span v-if="subText" class="progress-circle-subtext">{{ subText }}</span>
        </div>
      </div>
    </template>
    
    <!-- 半圆进度条 -->
    <template v-else-if="type === 'dashboard'">
      <div class="progress-dashboard-wrapper" :style="dashboardWrapperStyle">
        <svg :width="circleSize" :height="circleSize / 2 + strokeWidth" class="progress-dashboard-svg">
          <!-- 背景弧 -->
          <path
            :d="dashboardTrackPath"
            :stroke="trackColor"
            :stroke-width="strokeWidth"
            fill="none"
            :stroke-linecap="roundCap ? 'round' : 'butt'"
          />
          <!-- 进度弧 -->
          <path
            :d="dashboardFillPath"
            :stroke="currentColor"
            :stroke-width="strokeWidth"
            fill="none"
            :stroke-linecap="roundCap ? 'round' : 'butt'"
            class="progress-dashboard-fill"
            :style="{ transition: `stroke-dashoffset ${animationDuration}ms ease` }"
          />
        </svg>
        <div class="progress-dashboard-content">
          <span class="progress-dashboard-value">{{ formattedValue }}</span>
          <span v-if="subText" class="progress-dashboard-subtext">{{ subText }}</span>
        </div>
      </div>
    </template>
    
    <div v-if="loading" class="progress-loading">
      <n-spin size="small" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import { NSpin } from 'naive-ui';

interface ColorStop {
  percent: number;
  color: string;
}

const props = withDefaults(defineProps<{
  // 数据配置
  value?: number;
  max?: number;
  
  // 类型配置
  type?: 'line' | 'circle' | 'dashboard';
  
  // 显示配置
  title?: string;
  showTitle?: boolean;
  showValue?: boolean;
  showValueInside?: boolean;
  valueFormat?: 'percent' | 'number' | 'custom';
  customFormatter?: (value: number) => string;
  subText?: string;
  
  // 样式配置
  width?: string | number;
  height?: string | number;
  
  // 线性进度条配置
  trackHeight?: number;
  borderRadius?: number;
  
  // 环形进度条配置
  circleSize?: number;
  strokeWidth?: number;
  roundCap?: boolean;
  
  // 颜色配置
  color?: string;
  trackColor?: string;
  gradient?: boolean;
  gradientColors?: ColorStop[];
  colorStops?: ColorStop[];
  
  // 条纹效果
  showStripes?: boolean;
  animateStripes?: boolean;
  
  // 动画
  animationDuration?: number;
  
  // 状态
  loading?: boolean;
}>(), {
  value: 0,
  max: 100,
  type: 'line',
  showTitle: true,
  showValue: true,
  showValueInside: false,
  valueFormat: 'percent',
  width: '100%',
  height: 'auto',
  trackHeight: 8,
  borderRadius: 4,
  circleSize: 120,
  strokeWidth: 8,
  roundCap: true,
  color: '#3b82f6',
  trackColor: '#e5e7eb',
  gradient: false,
  showStripes: false,
  animateStripes: false,
  animationDuration: 500,
  loading: false
});

// 计算百分比
const percentage = computed(() => {
  return Math.min(100, Math.max(0, (props.value / props.max) * 100));
});

// 格式化值
const formattedValue = computed(() => {
  if (props.customFormatter) {
    return props.customFormatter(props.value);
  }
  switch (props.valueFormat) {
    case 'percent':
      return `${percentage.value.toFixed(0)}%`;
    case 'number':
      return `${props.value}/${props.max}`;
    default:
      return `${percentage.value.toFixed(0)}%`;
  }
});

// 根据进度获取颜色
const currentColor = computed(() => {
  if (props.colorStops && props.colorStops.length > 0) {
    const sorted = [...props.colorStops].sort((a, b) => a.percent - b.percent);
    for (const stop of sorted) {
      if (percentage.value <= stop.percent) {
        return stop.color;
      }
    }
    return sorted[sorted.length - 1].color;
  }
  return props.color;
});

// 渐变色
const gradientStyle = computed(() => {
  if (!props.gradient) return props.color;
  
  const colors = props.gradientColors || [
    { percent: 0, color: '#3b82f6' },
    { percent: 100, color: '#8b5cf6' }
  ];
  
  const stops = colors.map(c => `${c.color} ${c.percent}%`).join(', ');
  return `linear-gradient(90deg, ${stops})`;
});

// 容器样式
const containerStyle = computed(() => ({
  width: typeof props.width === 'number' ? `${props.width}px` : props.width,
  height: typeof props.height === 'number' ? `${props.height}px` : props.height
}));

// 轨道样式
const trackStyle = computed(() => ({
  height: `${props.trackHeight}px`,
  borderRadius: `${props.borderRadius}px`,
  backgroundColor: props.trackColor
}));

// 填充样式
const fillStyle = computed(() => ({
  width: `${percentage.value}%`,
  height: '100%',
  borderRadius: `${props.borderRadius}px`,
  background: props.gradient ? gradientStyle.value : currentColor.value,
  transition: `width ${props.animationDuration}ms ease`
}));

// 环形进度条计算
const circleCenter = computed(() => props.circleSize / 2);
const circleRadius = computed(() => (props.circleSize - props.strokeWidth) / 2);
const circumference = computed(() => 2 * Math.PI * circleRadius.value);
const dashOffset = computed(() => circumference.value * (1 - percentage.value / 100));

const circleWrapperStyle = computed(() => ({
  width: `${props.circleSize}px`,
  height: `${props.circleSize}px`
}));

// 仪表盘进度条计算
const dashboardWrapperStyle = computed(() => ({
  width: `${props.circleSize}px`,
  height: `${props.circleSize / 2 + props.strokeWidth}px`
}));

const dashboardTrackPath = computed(() => {
  const r = circleRadius.value;
  const cx = circleCenter.value;
  const cy = circleCenter.value;
  return `M ${cx - r} ${cy} A ${r} ${r} 0 0 1 ${cx + r} ${cy}`;
});

const dashboardFillPath = computed(() => {
  const r = circleRadius.value;
  const cx = circleCenter.value;
  const cy = circleCenter.value;
  const angle = (percentage.value / 100) * Math.PI;
  const x = cx - r * Math.cos(angle);
  const y = cy - r * Math.sin(angle);
  const largeArc = percentage.value > 50 ? 1 : 0;
  return `M ${cx - r} ${cy} A ${r} ${r} 0 ${largeArc} 1 ${x} ${y}`;
});

// 暴露方法
defineExpose({
  percentage
});
</script>

<style scoped>
.progress-bar-container {
  position: relative;
}

.progress-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.title-text {
  font-size: 14px;
  color: #333;
}

.title-value {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

/* 线性进度条 */
.progress-line-wrapper {
  position: relative;
}

.progress-line-track {
  width: 100%;
  overflow: hidden;
}

.progress-line-fill {
  position: relative;
  overflow: hidden;
}

.progress-value-inside {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 12px;
  color: #fff;
  font-weight: 500;
}

/* 条纹效果 */
.progress-stripes {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: linear-gradient(
    45deg,
    rgba(255, 255, 255, 0.15) 25%,
    transparent 25%,
    transparent 50%,
    rgba(255, 255, 255, 0.15) 50%,
    rgba(255, 255, 255, 0.15) 75%,
    transparent 75%,
    transparent
  );
  background-size: 20px 20px;
}

.progress-stripes.animated {
  animation: stripes 1s linear infinite;
}

@keyframes stripes {
  from {
    background-position: 0 0;
  }
  to {
    background-position: 20px 0;
  }
}

/* 环形进度条 */
.progress-circle-wrapper {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.progress-circle-svg {
  transform: rotate(-90deg);
}

.progress-circle-track {
  opacity: 0.3;
}

.progress-circle-content {
  position: absolute;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.progress-circle-value {
  font-size: 24px;
  font-weight: 600;
  color: #333;
}

.progress-circle-subtext {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}

/* 仪表盘进度条 */
.progress-dashboard-wrapper {
  position: relative;
  display: inline-flex;
  align-items: flex-end;
  justify-content: center;
}

.progress-dashboard-content {
  position: absolute;
  bottom: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.progress-dashboard-value {
  font-size: 24px;
  font-weight: 600;
  color: #333;
}

.progress-dashboard-subtext {
  font-size: 12px;
  color: #666;
  margin-top: 4px;
}

/* 加载状态 */
.progress-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.8);
}
</style>
