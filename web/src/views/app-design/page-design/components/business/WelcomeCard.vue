<template>
  <n-card class="welcome-card" :bordered="false" :style="cardStyle">
    <div class="welcome-content">
      <div class="user-info">
        <div class="avatar-container">
          <img
            class="user-avatar"
            :src="avatarSrc"
            :alt="userName"
          />
          <div v-if="showStatus" class="status-indicator" :class="statusClass"></div>
        </div>
        <div class="user-details">
          <h1 class="welcome-title">{{ greetingText }}</h1>
          <p class="welcome-subtitle">{{ subtitle }}</p>
        </div>
      </div>
      <div v-if="showActions && actions.length > 0" class="quick-actions">
        <n-button
          v-for="(action, index) in actions"
          :key="index"
          size="large"
          type="tertiary"
          class="action-button"
          @click="handleActionClick(action)"
        >
          <Icon v-if="action.icon" :icon="action.icon" class="mr-2" />
          {{ action.label }}
        </n-button>
      </div>
    </div>
  </n-card>
</template>

<script setup>
import { computed } from 'vue';
import { NCard, NButton } from 'naive-ui';
import { Icon } from '@iconify/vue';

const props = defineProps({
  // 用户信息
  userName: {
    type: String,
    default: '用户'
  },
  avatar: {
    type: String,
    default: ''
  },
  // 问候语配置
  greeting: {
    type: String,
    default: ''
  },
  subtitle: {
    type: String,
    default: '欢迎回来，祝您工作愉快！'
  },
  // 状态指示器
  showStatus: {
    type: Boolean,
    default: true
  },
  status: {
    type: String,
    default: 'online',
    validator: (value) => ['online', 'offline', 'busy', 'away'].includes(value)
  },
  // 渐变背景配置
  gradientStart: {
    type: String,
    default: '#667eea'
  },
  gradientEnd: {
    type: String,
    default: '#764ba2'
  },
  gradientAngle: {
    type: Number,
    default: 135
  },
  // 快捷操作按钮
  showActions: {
    type: Boolean,
    default: true
  },
  actions: {
    type: Array,
    default: () => []
  }
});

const emit = defineEmits(['action-click']);

// 默认头像
const defaultAvatar = '/default-avatar.png';

// 头像源
const avatarSrc = computed(() => {
  return props.avatar || defaultAvatar;
});

// 根据时间生成问候语
const getTimeGreeting = () => {
  const hour = new Date().getHours();
  if (hour < 6) return '夜深了';
  if (hour < 9) return '早上好';
  if (hour < 12) return '上午好';
  if (hour < 14) return '中午好';
  if (hour < 18) return '下午好';
  if (hour < 22) return '晚上好';
  return '夜深了';
};

// 问候文本
const greetingText = computed(() => {
  if (props.greeting) {
    return props.greeting.replace('{name}', props.userName);
  }
  return `${getTimeGreeting()}，${props.userName} 🎉`;
});

// 状态样式类
const statusClass = computed(() => {
  return props.status;
});

// 卡片样式（渐变背景）
const cardStyle = computed(() => {
  return {
    background: `linear-gradient(${props.gradientAngle}deg, ${props.gradientStart} 0%, ${props.gradientEnd} 100%)`
  };
});

// 处理操作按钮点击
const handleActionClick = (action) => {
  emit('action-click', action);
};
</script>

<style scoped>
.welcome-card {
  color: white;
  border-radius: 16px;
  overflow: visible;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  min-height: 180px;
  position: relative;
  z-index: 1;
}

.welcome-card :deep(.n-card__content) {
  padding: 0;
}

.welcome-content {
  padding: 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 24px;
  min-height: 116px;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 20px;
}

.avatar-container {
  position: relative;
}

.user-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 4px solid rgba(255, 255, 255, 0.3);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  object-fit: cover;
}

.status-indicator {
  position: absolute;
  bottom: 8px;
  right: 8px;
  width: 16px;
  height: 16px;
  border: 3px solid white;
  border-radius: 50%;
  animation: pulse 2s infinite;
}

.status-indicator.online {
  background: #52c41a;
}

.status-indicator.offline {
  background: #999;
  animation: none;
}

.status-indicator.busy {
  background: #ff4d4f;
}

.status-indicator.away {
  background: #faad14;
}

@keyframes pulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.1);
  }
  100% {
    transform: scale(1);
  }
}

.user-details {
  color: white;
}

.welcome-title {
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 8px 0;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  color: white;
}

.welcome-subtitle {
  font-size: 16px;
  opacity: 0.9;
  margin: 0;
  color: white;
}

.quick-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.action-button {
  border: 2px solid rgba(255, 255, 255, 0.3) !important;
  background: rgba(255, 255, 255, 0.1) !important;
  color: white !important;
  font-weight: 600;
  transition: all 0.3s ease;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.action-button:hover {
  background: rgba(255, 165, 0, 0.8) !important;
  border-color: rgba(255, 165, 0, 0.9) !important;
  color: white !important;
  transform: translateY(-2px);
}

.mr-2 {
  margin-right: 8px;
}

/* 响应式布局 */
@media (max-width: 768px) {
  .welcome-content {
    flex-direction: column;
    align-items: flex-start;
    gap: 20px;
    padding: 24px;
  }

  .user-info {
    width: 100%;
  }

  .quick-actions {
    width: 100%;
    justify-content: center;
  }

  .welcome-card {
    min-height: 220px;
  }

  .user-avatar {
    width: 64px;
    height: 64px;
  }

  .welcome-title {
    font-size: 22px;
  }

  .welcome-subtitle {
    font-size: 14px;
  }
}
</style>
