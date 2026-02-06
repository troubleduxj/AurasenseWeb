<template>
  <n-card 
    class="module-card" 
    :bordered="false"
    hoverable
    @click="handleClick"
  >
    <div class="module-header">
      <div class="module-icon" :style="iconStyle">
        <Icon :icon="iconName" />
      </div>
      <div v-if="badge" class="module-badge" :style="badgeStyle">
        {{ badge }}
      </div>
    </div>
    <div class="module-content">
      <h3 class="module-title">{{ title }}</h3>
      <p class="module-description">{{ description }}</p>
    </div>
    <div class="module-footer">
      <span class="module-action" :style="actionStyle">{{ actionText }}</span>
    </div>
  </n-card>
</template>

<script setup>
import { computed } from 'vue';
import { NCard } from 'naive-ui';
import { Icon } from '@iconify/vue';

const props = defineProps({
  // 基础信息
  title: {
    type: String,
    default: '功能模块'
  },
  description: {
    type: String,
    default: '模块描述信息'
  },
  // 图标配置
  icon: {
    type: String,
    default: 'ant-design:appstore-outlined'
  },
  // 徽章配置
  badge: {
    type: String,
    default: ''
  },
  // 操作按钮文本
  actionText: {
    type: String,
    default: '进入'
  },
  // 跳转链接
  link: {
    type: String,
    default: ''
  },
  // 主题色配置
  themeColor: {
    type: String,
    default: '#667eea'
  },
  // 主题色结束色（渐变）
  themeColorEnd: {
    type: String,
    default: '#764ba2'
  }
});

const emit = defineEmits(['click']);

// 图标名称
const iconName = computed(() => {
  if (props.icon.includes(':')) {
    return props.icon;
  }
  return `ant-design:${props.icon}`;
});

// 图标样式
const iconStyle = computed(() => {
  return {
    background: `linear-gradient(135deg, ${hexToRgba(props.themeColor, 0.1)}, ${hexToRgba(props.themeColorEnd, 0.1)})`,
    color: props.themeColor
  };
});

// 徽章样式
const badgeStyle = computed(() => {
  return {
    background: `linear-gradient(135deg, ${props.themeColor}, ${props.themeColorEnd})`
  };
});

// 操作按钮样式
const actionStyle = computed(() => {
  return {
    background: `linear-gradient(135deg, ${props.themeColor}, ${props.themeColorEnd})`
  };
});

// 十六进制颜色转 RGBA
const hexToRgba = (hex, alpha) => {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
  if (result) {
    const r = parseInt(result[1], 16);
    const g = parseInt(result[2], 16);
    const b = parseInt(result[3], 16);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }
  return hex;
};

// 点击处理
const handleClick = () => {
  emit('click', { link: props.link, title: props.title });
};
</script>

<style scoped>
.module-card {
  border-radius: 16px;
  overflow: hidden;
  background: white;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  cursor: pointer;
  border: 1px solid rgba(0, 0, 0, 0.05);
  min-height: 220px;
  height: auto;
  display: flex;
  flex-direction: column;
}

.module-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.module-card :deep(.n-card__content) {
  padding: 0;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.module-header {
  padding: 20px 20px 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.module-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.module-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.module-content {
  padding: 16px 20px;
  flex: 1;
}

.module-title {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 0 0 8px 0;
}

.module-description {
  font-size: 14px;
  color: #666;
  margin: 0;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.module-footer {
  padding: 0 20px 20px 20px;
}

.module-action {
  display: inline-block;
  padding: 8px 20px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
  color: white;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.module-card:hover .module-action {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

/* 响应式调整 */
@media (max-width: 768px) {
  .module-card {
    min-height: 180px;
  }

  .module-icon {
    width: 48px;
    height: 48px;
    font-size: 24px;
  }

  .module-title {
    font-size: 16px;
  }

  .module-description {
    font-size: 13px;
  }
}

/* 深色模式支持 */
.dark .module-card {
  background: #1f1f1f;
  border-color: rgba(255, 255, 255, 0.1);
}

.dark .module-title {
  color: #fff;
}

.dark .module-description {
  color: #999;
}
</style>
