<template>
  <n-card class="stat-card" :bordered="bordered">
    <div class="stat-content">
      <div class="stat-icon" :class="iconTypeClass">
        <Icon :icon="iconName" />
      </div>
      <div class="stat-info">
        <div class="stat-value">{{ formattedValue }}</div>
        <div class="stat-label">{{ label }}</div>
        <div v-if="showTrend" class="stat-trend" :class="trendClass">
          {{ trendIcon }} {{ formattedTrend }} {{ trendLabel }}
        </div>
      </div>
    </div>
  </n-card>
</template>

<script setup>
import { computed } from 'vue';
import { NCard } from 'naive-ui';
import { Icon } from '@iconify/vue';

const props = defineProps({
  // 基础属性
  value: {
    type: [Number, String],
    default: 0
  },
  label: {
    type: String,
    default: '统计项'
  },
  // 图标配置
  icon: {
    type: String,
    default: 'ant-design:check-circle-outlined'
  },
  iconType: {
    type: String,
    default: 'success',
    validator: (value) => ['success', 'warning', 'error', 'info'].includes(value)
  },
  // 趋势配置
  trend: {
    type: Number,
    default: null
  },
  trendLabel: {
    type: String,
    default: '较昨日'
  },
  // 格式化配置
  format: {
    type: String,
    default: 'number',
    validator: (value) => ['number', 'percent', 'currency'].includes(value)
  },
  // 样式配置
  bordered: {
    type: Boolean,
    default: false
  },
  // 货币符号（当format为currency时使用）
  currencySymbol: {
    type: String,
    default: '¥'
  },
  // 小数位数
  decimals: {
    type: Number,
    default: 0
  }
});

// 图标名称映射
const iconName = computed(() => {
  // 如果已经是完整的iconify格式，直接使用
  if (props.icon.includes(':')) {
    return props.icon;
  }
  // 否则添加默认前缀
  return `ant-design:${props.icon}`;
});

// 图标类型样式类
const iconTypeClass = computed(() => {
  return props.iconType;
});

// 格式化数值
const formattedValue = computed(() => {
  const val = typeof props.value === 'string' ? parseFloat(props.value) || 0 : props.value;
  
  switch (props.format) {
    case 'percent':
      return `${val.toFixed(props.decimals)}%`;
    case 'currency':
      return `${props.currencySymbol}${formatNumber(val)}`;
    case 'number':
    default:
      return formatNumber(val);
  }
});

// 数字格式化（添加千分位）
const formatNumber = (num) => {
  if (typeof num !== 'number' || isNaN(num)) return '0';
  
  const fixed = num.toFixed(props.decimals);
  const parts = fixed.split('.');
  parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return parts.join('.');
};

// 是否显示趋势
const showTrend = computed(() => {
  return props.trend !== null && props.trend !== undefined;
});

// 趋势图标
const trendIcon = computed(() => {
  if (!showTrend.value) return '';
  if (props.trend > 0) return '↗';
  if (props.trend < 0) return '↘';
  return '→';
});

// 格式化趋势值
const formattedTrend = computed(() => {
  if (!showTrend.value) return '';
  const absValue = Math.abs(props.trend);
  return props.format === 'percent' ? `${absValue}%` : absValue;
});

// 趋势样式类
const trendClass = computed(() => {
  if (!showTrend.value) return '';
  if (props.trend > 0) return 'positive';
  if (props.trend < 0) return 'negative';
  return 'neutral';
});
</script>

<style scoped>
.stat-card {
  border-radius: 16px;
  overflow: hidden;
  background: white;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  border: 1px solid rgba(0, 0, 0, 0.05);
  min-height: 140px;
  height: auto;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.stat-content {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 8px;
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  flex-shrink: 0;
}

.stat-icon.success {
  background: linear-gradient(135deg, #52c41a20 0%, #52c41a10 100%);
  color: #52c41a;
}

.stat-icon.warning {
  background: linear-gradient(135deg, #faad1420 0%, #faad1410 100%);
  color: #faad14;
}

.stat-icon.error {
  background: linear-gradient(135deg, #ff4d4f20 0%, #ff4d4f10 100%);
  color: #ff4d4f;
}

.stat-icon.info {
  background: linear-gradient(135deg, #1890ff20 0%, #1890ff10 100%);
  color: #1890ff;
}

.stat-info {
  flex: 1;
  min-width: 0;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a1a;
  line-height: 1.2;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #666;
  margin-bottom: 8px;
}

.stat-trend {
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 4px;
}

.stat-trend.positive {
  color: #52c41a;
}

.stat-trend.negative {
  color: #ff4d4f;
}

.stat-trend.neutral {
  color: #999;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .stat-content {
    gap: 12px;
  }
  
  .stat-icon {
    width: 48px;
    height: 48px;
    font-size: 24px;
  }
  
  .stat-value {
    font-size: 24px;
  }
}
</style>
