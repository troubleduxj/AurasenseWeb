<template>
  <n-drawer v-model:show="showDrawer" :width="360" placement="right">
    <n-drawer-content title="操作历史" closable>
      <template #header>
        <div class="flex items-center gap-2">
          <n-icon size="20"><TimeIcon /></n-icon>
          <span>操作历史</span>
          <n-tag size="tiny" :bordered="false">{{ historyList.length }} 条</n-tag>
        </div>
      </template>

      <div class="history-panel-content">
        <!-- 工具栏 -->
        <div class="history-toolbar flex items-center justify-between mb-4 pb-3 border-b">
          <div class="flex items-center gap-2">
            <n-button size="small" :disabled="!canUndo" @click="handleUndo">
              <template #icon><n-icon><UndoIcon /></n-icon></template>
              撤销
            </n-button>
            <n-button size="small" :disabled="!canRedo" @click="handleRedo">
              <template #icon><n-icon><RedoIcon /></n-icon></template>
              重做
            </n-button>
          </div>
          <n-popconfirm @positive-click="handleClearHistory">
            <template #trigger>
              <n-button size="small" quaternary type="error" :disabled="historyList.length === 0">
                <template #icon><n-icon><TrashIcon /></n-icon></template>
                清空
              </n-button>
            </template>
            确定要清空所有历史记录吗？
          </n-popconfirm>
        </div>

        <!-- 当前状态指示 -->
        <div class="current-state-indicator mb-3 px-3 py-2 bg-blue-50 rounded-lg text-sm">
          <div class="flex items-center gap-2 text-blue-600">
            <n-icon><LocationIcon /></n-icon>
            <span>当前位置：第 {{ currentIndex + 1 }} 步 / 共 {{ historyList.length }} 步</span>
          </div>
        </div>

        <!-- 历史记录列表 -->
        <div class="history-list">
          <n-empty v-if="historyList.length === 0" description="暂无操作历史" size="small" />
          
          <div
            v-for="(item, index) in historyList"
            :key="item.id"
            class="history-item"
            :class="{
              'is-current': index === currentIndex,
              'is-future': index > currentIndex,
              'is-past': index < currentIndex,
            }"
            @click="jumpToHistory(index)"
          >
            <div class="history-item-indicator">
              <div class="indicator-dot" :class="getIndicatorClass(item.type)"></div>
              <div v-if="index < historyList.length - 1" class="indicator-line"></div>
            </div>
            
            <div class="history-item-content">
              <div class="history-item-header">
                <n-icon class="mr-1.5" :class="getIconClass(item.type)">
                  <component :is="getActionIcon(item.type)" />
                </n-icon>
                <span class="history-item-title">{{ item.description }}</span>
              </div>
              
              <div class="history-item-meta">
                <span class="history-item-time">{{ formatTime(item.timestamp) }}</span>
                <n-tag v-if="index === currentIndex" size="tiny" type="primary" :bordered="false">
                  当前
                </n-tag>
              </div>
              
              <div v-if="item.details" class="history-item-details">
                {{ item.details }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-between w-full text-xs text-gray-400">
          <span>提示：点击历史记录可跳转到该状态</span>
          <span>Ctrl+Z 撤销 / Ctrl+Y 重做</span>
        </div>
      </template>
    </n-drawer-content>
  </n-drawer>
</template>

<script setup>
import { ref, computed } from 'vue';
import {
  NDrawer,
  NDrawerContent,
  NButton,
  NIcon,
  NTag,
  NEmpty,
  NPopconfirm,
} from 'naive-ui';
import {
  TimeOutline as TimeIcon,
  ArrowUndoOutline as UndoIcon,
  ArrowRedoOutline as RedoIcon,
  TrashOutline as TrashIcon,
  LocationOutline as LocationIcon,
  AddCircleOutline as AddIcon,
  RemoveCircleOutline as RemoveIcon,
  CreateOutline as EditIcon,
  MoveOutline as MoveIcon,
  CopyOutline as CopyIcon,
  SwapHorizontalOutline as SwapIcon,
  ColorPaletteOutline as StyleIcon,
  SettingsOutline as SettingsIcon,
  LayersOutline as LayersIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  history: {
    type: Array,
    default: () => [],
  },
  currentIndex: {
    type: Number,
    default: -1,
  },
  canUndo: {
    type: Boolean,
    default: false,
  },
  canRedo: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(['undo', 'redo', 'jump', 'clear']);

const showDrawer = ref(false);

// 历史记录列表（倒序显示，最新的在上面）
const historyList = computed(() => {
  return [...props.history].reverse();
});

// 当前索引（倒序后的索引）
const currentIndex = computed(() => {
  return props.history.length - 1 - props.currentIndex;
});

// 获取操作图标
const getActionIcon = (type) => {
  const iconMap = {
    add: AddIcon,
    remove: RemoveIcon,
    edit: EditIcon,
    move: MoveIcon,
    copy: CopyIcon,
    paste: CopyIcon,
    reorder: SwapIcon,
    style: StyleIcon,
    config: SettingsIcon,
    layout: LayersIcon,
  };
  return iconMap[type] || EditIcon;
};

// 获取指示器样式类
const getIndicatorClass = (type) => {
  const classMap = {
    add: 'bg-green-500',
    remove: 'bg-red-500',
    edit: 'bg-blue-500',
    move: 'bg-purple-500',
    copy: 'bg-cyan-500',
    paste: 'bg-cyan-500',
    reorder: 'bg-orange-500',
    style: 'bg-pink-500',
    config: 'bg-gray-500',
    layout: 'bg-indigo-500',
  };
  return classMap[type] || 'bg-gray-400';
};

// 获取图标样式类
const getIconClass = (type) => {
  const classMap = {
    add: 'text-green-500',
    remove: 'text-red-500',
    edit: 'text-blue-500',
    move: 'text-purple-500',
    copy: 'text-cyan-500',
    paste: 'text-cyan-500',
    reorder: 'text-orange-500',
    style: 'text-pink-500',
    config: 'text-gray-500',
    layout: 'text-indigo-500',
  };
  return classMap[type] || 'text-gray-400';
};

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return '';
  const date = new Date(timestamp);
  const now = new Date();
  const diff = now - date;
  
  // 小于1分钟
  if (diff < 60000) {
    return '刚刚';
  }
  // 小于1小时
  if (diff < 3600000) {
    return `${Math.floor(diff / 60000)} 分钟前`;
  }
  // 小于24小时
  if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)} 小时前`;
  }
  // 其他
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  });
};

// 撤销
const handleUndo = () => {
  emit('undo');
};

// 重做
const handleRedo = () => {
  emit('redo');
};

// 跳转到指定历史
const jumpToHistory = (reversedIndex) => {
  const actualIndex = props.history.length - 1 - reversedIndex;
  emit('jump', actualIndex);
};

// 清空历史
const handleClearHistory = () => {
  emit('clear');
};

// 打开面板
const open = () => {
  showDrawer.value = true;
};

// 关闭面板
const close = () => {
  showDrawer.value = false;
};

defineExpose({ open, close });
</script>

<style scoped>
.history-panel-content {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.history-list {
  flex: 1;
  overflow-y: auto;
}

.history-item {
  display: flex;
  padding: 8px 0;
  cursor: pointer;
  transition: all 0.2s;
  border-radius: 8px;
  margin-bottom: 4px;
}

.history-item:hover {
  background: #f5f5f5;
}

.history-item.is-current {
  background: #e6f4ff;
}

.history-item.is-future {
  opacity: 0.5;
}

.history-item-indicator {
  width: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 6px;
}

.indicator-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  flex-shrink: 0;
}

.history-item.is-current .indicator-dot {
  width: 12px;
  height: 12px;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.3);
}

.indicator-line {
  width: 2px;
  flex: 1;
  background: #e5e5e5;
  margin-top: 4px;
}

.history-item.is-future .indicator-line {
  background: #f0f0f0;
}

.history-item-content {
  flex: 1;
  padding-left: 8px;
  min-width: 0;
}

.history-item-header {
  display: flex;
  align-items: center;
  font-size: 13px;
  font-weight: 500;
  color: #333;
}

.history-item.is-future .history-item-header {
  color: #999;
}

.history-item-title {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-item-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}

.history-item-time {
  font-size: 11px;
  color: #999;
}

.history-item-details {
  font-size: 11px;
  color: #666;
  margin-top: 4px;
  padding: 4px 8px;
  background: #f9f9f9;
  border-radius: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-item.is-future .history-item-details {
  background: #fcfcfc;
  color: #bbb;
}
</style>
