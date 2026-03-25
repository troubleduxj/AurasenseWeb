<template>
  <div class="device-type-card" @click="handleClick">
    <!-- 卡片主体 -->
    <div class="card-inner">
      <!-- 顶部装饰条 -->
      <div class="card-accent" :class="accentColorClass"></div>

      <!-- 内容区域 -->
      <div class="card-content">
        <!-- 头部：图标和名称 -->
        <div class="card-header">
          <div class="type-icon-wrapper" :class="iconBgClass">
            <TheIcon :icon="resolvedTypeIcon" :size="32" />
          </div>
          <div class="type-info">
            <h3 class="type-name" :title="deviceType.type_name">
              {{ deviceType.type_name }}
            </h3>
            <span class="type-code">{{ deviceType.type_code }}</span>
          </div>
          <div class="status-badge" :class="statusClass">
            <span class="status-dot"></span>
            {{ statusText }}
          </div>
        </div>

        <!-- 详情区域 -->
        <div class="card-details">
          <div class="detail-item">
            <TheIcon icon="mdi:database" :size="14" class="detail-icon" />
            <span class="detail-label">超级表</span>
            <span class="detail-value">
              {{ deviceType.tdengine_stable_name || '-' }}
            </span>
          </div>
          
          <div v-if="deviceType.description" class="detail-item description">
            <TheIcon icon="mdi:text" :size="14" class="detail-icon" />
            <span class="detail-label">描述</span>
            <span class="detail-value" :title="deviceType.description">
              {{ deviceType.description }}
            </span>
          </div>

          <div class="detail-item">
            <TheIcon icon="mdi:clock-outline" :size="14" class="detail-icon" />
            <span class="detail-label">创建时间</span>
            <span class="detail-value">
              {{ formatDate(deviceType.created_at) }}
            </span>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div v-if="showActions" class="card-actions">
          <slot name="actions" :device-type="deviceType">
            <button
              class="action-btn action-edit"
              @click.stop="$emit('edit', deviceType)"
            >
              <TheIcon icon="material-symbols:edit-outline" :size="16" />
              <span>编辑</span>
            </button>
            <button
              class="action-btn action-delete"
              @click.stop="$emit('delete', deviceType)"
            >
              <TheIcon icon="material-symbols:delete-outline" :size="16" />
              <span>删除</span>
            </button>
          </slot>
        </div>
      </div>
    </div>

    <!-- 悬浮效果装饰 -->
    <div class="card-glow" :class="accentColorClass"></div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import TheIcon from '@/components/icon/TheIcon.vue';

const props = defineProps({
  /** 设备类型数据 */
  deviceType: {
    type: Object,
    required: true,
  },

  /** 是否显示操作按钮 */
  showActions: {
    type: Boolean,
    default: true,
  },
});

const emit = defineEmits(['click', 'edit', 'delete']);

// 默认图标
const defaultIcon = 'material-symbols:precision-manufacturing';
const typeCodeIconMap = {
  welding: "material-symbols:precision-manufacturing",
  cutting: "material-symbols:content-cut",
  assembly: "material-symbols:build",
  cnc_cut: "material-symbols:content-cut",
  argon_weld: "material-symbols:precision-manufacturing",
  submerged_arc: "material-symbols:electric-bolt",
};
const resolvedTypeIcon = computed(() => {
  const typeCode = props.deviceType?.type_code;
  if (typeCodeIconMap[typeCode]) return typeCodeIconMap[typeCode];
  return props.deviceType.icon || defaultIcon;
});

// 状态样式
const statusClass = computed(() => {
  return props.deviceType.is_active ? 'status-active' : 'status-inactive';
});

const statusText = computed(() => {
  return props.deviceType.is_active ? '激活' : '禁用';
});

// 根据类型编码生成颜色主题
const getColorTheme = (deviceType) => {
  // 优先使用用户在显示设置中选择的颜色
  if (deviceType.extended_info?.card_color_theme) {
    return deviceType.extended_info.card_color_theme;
  }
  
  const typeCode = deviceType.type_code;
  const themes = {
    welding: 'blue',
    cutting: 'orange',
    assembly: 'purple',
    server: 'gray',
    network: 'teal',
    storage: 'indigo',
    security: 'red',
    other: 'slate',
  };
  
  // 如果有匹配的主题，返回
  if (themes[typeCode]) {
    return themes[typeCode];
  }
  
  // 否则根据字符串哈希生成颜色
  const colors = ['blue', 'orange', 'purple', 'teal', 'indigo', 'pink', 'cyan', 'lime'];
  let hash = 0;
  for (let i = 0; i < typeCode.length; i++) {
    hash = typeCode.charCodeAt(i) + ((hash << 5) - hash);
  }
  return colors[Math.abs(hash) % colors.length];
};

const colorTheme = computed(() => getColorTheme(props.deviceType));

const accentColorClass = computed(() => `accent-${colorTheme.value}`);
const iconBgClass = computed(() => `icon-bg-${colorTheme.value}`);

// 日期格式化
function formatDate(dateStr) {
  if (!dateStr) return '-';
  try {
    const date = new Date(dateStr);
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    });
  } catch {
    return dateStr;
  }
}

function handleClick() {
  emit('click', props.deviceType);
}
</script>

<style scoped>
/* 卡片容器 */
.device-type-card {
  position: relative;
  height: 100%;
  width: 100%;
  display: flex;
  flex-direction: column;
  min-width: 0;
  cursor: pointer;
}

/* 卡片内部 */
.card-inner {
  position: relative;
  display: flex;
  flex-direction: column;
  background: #ffffff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06), 0 1px 4px rgba(0, 0, 0, 0.04);
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  border: 1px solid #f0f0f0;
  flex: 1;
  min-width: 0;
}

.device-type-card:hover .card-inner {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.12), 0 4px 16px rgba(0, 0, 0, 0.08);
  border-color: transparent;
}

/* 顶部装饰条 */
.card-accent {
  height: 5px;
  width: 100%;
  background: linear-gradient(90deg, var(--accent-start), var(--accent-end));
  transition: height 0.3s ease;
}

.device-type-card:hover .card-accent {
  height: 6px;
}

/* 颜色主题定义 */
.accent-blue { --accent-start: #3b82f6; --accent-end: #1d4ed8; }
.accent-orange { --accent-start: #f97316; --accent-end: #ea580c; }
.accent-purple { --accent-start: #a855f7; --accent-end: #7c3aed; }
.accent-teal { --accent-start: #14b8a6; --accent-end: #0d9488; }
.accent-indigo { --accent-start: #6366f1; --accent-end: #4f46e5; }
.accent-gray { --accent-start: #6b7280; --accent-end: #4b5563; }
.accent-red { --accent-start: #ef4444; --accent-end: #dc2626; }
.accent-slate { --accent-start: #64748b; --accent-end: #475569; }
.accent-pink { --accent-start: #ec4899; --accent-end: #db2777; }
.accent-cyan { --accent-start: #06b6d4; --accent-end: #0891b2; }
.accent-lime { --accent-start: #84cc16; --accent-end: #65a30d; }
.accent-emerald { --accent-start: #10b981; --accent-end: #059669; }
.accent-violet { --accent-start: #8b5cf6; --accent-end: #7c3aed; }
.accent-amber { --accent-start: #f59e0b; --accent-end: #d97706; }

/* 发光效果 */
.card-glow {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  border-radius: 16px;
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
  z-index: -1;
}

.device-type-card:hover .card-glow {
  opacity: 0.15;
  box-shadow: 0 0 40px var(--accent-start);
}

/* 内容区域 */
.card-content {
  flex: 1;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

/* 头部区域 */
.card-header {
  display: flex;
  align-items: flex-start;
  gap: 12px;
}

/* 类型图标 */
.type-icon-wrapper {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
  background: linear-gradient(135deg, var(--icon-start), var(--icon-end));
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
  transition: all 0.3s ease;
}

.device-type-card:hover .type-icon-wrapper {
  transform: scale(1.05) rotate(5deg);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
}

/* 图标背景色 */
.icon-bg-blue { --icon-start: #3b82f6; --icon-end: #1d4ed8; }
.icon-bg-orange { --icon-start: #f97316; --icon-end: #ea580c; }
.icon-bg-purple { --icon-start: #a855f7; --icon-end: #7c3aed; }
.icon-bg-teal { --icon-start: #14b8a6; --icon-end: #0d9488; }
.icon-bg-indigo { --icon-start: #6366f1; --icon-end: #4f46e5; }
.icon-bg-gray { --icon-start: #6b7280; --icon-end: #4b5563; }
.icon-bg-red { --icon-start: #ef4444; --icon-end: #dc2626; }
.icon-bg-slate { --icon-start: #64748b; --icon-end: #475569; }
.icon-bg-pink { --icon-start: #ec4899; --icon-end: #db2777; }
.icon-bg-cyan { --icon-start: #06b6d4; --icon-end: #0891b2; }
.icon-bg-lime { --icon-start: #84cc16; --icon-end: #65a30d; }
.icon-bg-emerald { --icon-start: #10b981; --icon-end: #059669; }
.icon-bg-violet { --icon-start: #8b5cf6; --icon-end: #7c3aed; }
.icon-bg-amber { --icon-start: #f59e0b; --icon-end: #d97706; }

/* 类型信息 */
.type-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.type-name {
  font-size: 16px;
  font-weight: 700;
  color: #1e293b;
  line-height: 1.3;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  letter-spacing: -0.01em;
}

.type-code {
  font-size: 12px;
  color: #94a3b8;
  font-family: 'SF Mono', 'Consolas', monospace;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 状态标签 */
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
  transition: all 0.2s ease;
}

.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  animation: pulse-status 2s ease-in-out infinite;
}

.status-active {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  color: #065f46;
  border: 1px solid #6ee7b7;
}

.status-active .status-dot {
  background: #10b981;
  box-shadow: 0 0 8px #10b981;
}

.status-inactive {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #991b1b;
  border: 1px solid #fca5a5;
}

.status-inactive .status-dot {
  background: #ef4444;
  box-shadow: 0 0 8px #ef4444;
}

@keyframes pulse-status {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* 详情区域 */
.card-details {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 16px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 12px;
  flex: 1;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.detail-item.description {
  align-items: flex-start;
}

.detail-icon {
  color: #64748b;
  flex-shrink: 0;
  margin-top: 1px;
}

.detail-label {
  font-size: 12px;
  color: #64748b;
  font-weight: 500;
  flex-shrink: 0;
  min-width: 60px;
}

.detail-value {
  font-size: 13px;
  color: #334155;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
}

.detail-item.description .detail-value {
  white-space: normal;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  line-height: 1.4;
}

/* 操作按钮区域 */
.card-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  padding-top: 12px;
  border-top: 1px solid #f1f5f9;
}

.action-btn {
  flex: 1;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.action-btn:active {
  transform: translateY(0);
}

.action-edit {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  color: #1e40af;
}

.action-edit:hover {
  background: linear-gradient(135deg, #bfdbfe 0%, #93c5fd 100%);
  color: #1e3a8a;
}

.action-delete {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #991b1b;
}

.action-delete:hover {
  background: linear-gradient(135deg, #fecaca 0%, #fca5a5 100%);
  color: #7f1d1d;
}

/* 响应式 */
@media (max-width: 768px) {
  .card-content {
    padding: 16px;
    gap: 12px;
  }

  .type-icon-wrapper {
    width: 48px;
    height: 48px;
  }

  .type-name {
    font-size: 15px;
  }

  .action-btn span {
    display: none;
  }

  .action-btn {
    padding: 10px;
  }
}
</style>

