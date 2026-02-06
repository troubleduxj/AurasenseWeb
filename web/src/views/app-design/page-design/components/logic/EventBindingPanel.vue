<template>
  <div class="event-binding-panel">
    <!-- 头部 -->
    <div class="panel-header">
      <span class="panel-title">事件绑定</span>
      <n-tooltip>
        <template #trigger>
          <n-icon size="16" class="help-icon">
            <HelpCircleOutline />
          </n-icon>
        </template>
        为组件绑定事件，当事件触发时执行相应的动作
      </n-tooltip>
    </div>

    <!-- 无选中组件提示 -->
    <div v-if="!componentId" class="empty-state">
      <n-icon size="32" color="#999">
        <CubeOutline />
      </n-icon>
      <p>请先选择一个组件</p>
    </div>

    <!-- 事件列表 -->
    <template v-else>
      <n-collapse
        :default-expanded-names="expandedEvents"
        @update:expanded-names="expandedEvents = $event"
      >
        <n-collapse-item
          v-for="event in availableEvents"
          :key="event.name"
          :name="event.name"
        >
          <template #header>
            <div class="event-header">
              <span class="event-name">{{ event.label }}</span>
              <n-badge
                v-if="getEventActionCount(event.name) > 0"
                :value="getEventActionCount(event.name)"
                type="info"
                :max="99"
              />
            </div>
          </template>
          <template #header-extra>
            <n-button
              text
              size="small"
              @click.stop="handleAddAction(event.name)"
            >
              <template #icon>
                <n-icon><AddOutline /></n-icon>
              </template>
            </n-button>
          </template>

          <!-- 动作列表 -->
          <div class="action-list">
            <div
              v-for="(action, index) in getEventActions(event.name)"
              :key="action.id"
              class="action-item"
              :class="{ disabled: !action.enabled }"
            >
              <div class="action-drag-handle">
                <n-icon><ReorderTwoOutline /></n-icon>
              </div>
              <div class="action-icon">
                <n-icon :color="getActionColor(action.type)">
                  <component :is="getActionIcon(action.type)" />
                </n-icon>
              </div>
              <div class="action-content">
                <div class="action-name">
                  {{ action.name || getActionLabel(action.type) }}
                </div>
                <div class="action-desc">
                  {{ getActionDescription(action) }}
                </div>
              </div>
              <div class="action-actions">
                <n-button
                  text
                  size="small"
                  @click="handleEditAction(event.name, action)"
                >
                  <n-icon><CreateOutline /></n-icon>
                </n-button>
                <n-dropdown
                  trigger="click"
                  :options="actionMenuOptions"
                  @select="(key) => handleActionMenu(key, event.name, action)"
                >
                  <n-button text size="small">
                    <n-icon><EllipsisVerticalOutline /></n-icon>
                  </n-button>
                </n-dropdown>
              </div>
            </div>

            <!-- 空状态 -->
            <div
              v-if="getEventActions(event.name).length === 0"
              class="action-empty"
            >
              <span>暂无动作，点击上方 + 添加</span>
            </div>
          </div>
        </n-collapse-item>
      </n-collapse>

      <!-- 逻辑编排入口 -->
      <div class="logic-entry">
        <n-button block @click="openLogicEditor">
          <template #icon>
            <n-icon><GitNetworkOutline /></n-icon>
          </template>
          打开逻辑编排器
        </n-button>
      </div>
    </template>

    <!-- 动作配置对话框 -->
    <ActionConfigDialog
      v-model:visible="actionDialogVisible"
      :action="currentAction"
      :event-name="currentEventName"
      @save="handleActionSave"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import {
  NCollapse,
  NCollapseItem,
  NButton,
  NIcon,
  NBadge,
  NDropdown,
  NTooltip,
} from 'naive-ui';
import {
  HelpCircleOutline,
  CubeOutline,
  AddOutline,
  CreateOutline,
  EllipsisVerticalOutline,
  ReorderTwoOutline,
  GitNetworkOutline,
  // Action icons
  CloudOutline,
  LinkOutline,
  ExpandOutline,
  NotificationsOutline,
  CodeOutline,
  GitBranchOutline,
  CodeSlashOutline,
  RefreshOutline,
  FlashOutline,
} from '@vicons/ionicons5';
import type { Component } from 'vue';
import type {
  EventBinding,
  EventAction,
  ActionType,
  ComponentEvent,
} from '../../types/event-binding';
import { COMPONENT_EVENTS, ACTION_TYPES } from '../../types/event-binding';
import ActionConfigDialog from './ActionConfigDialog.vue';

const props = defineProps<{
  /** 组件ID */
  componentId?: string;
  /** 组件类型 */
  componentType?: string;
  /** 事件绑定列表 */
  bindings: EventBinding[];
}>();

const emit = defineEmits<{
  (e: 'update:bindings', bindings: EventBinding[]): void;
  (e: 'openLogicEditor'): void;
}>();

// 展开的事件
const expandedEvents = ref<string[]>([]);

// 动作配置对话框
const actionDialogVisible = ref(false);
const currentAction = ref<EventAction | null>(null);
const currentEventName = ref('');
const currentBindingId = ref('');

// 动作菜单选项
const actionMenuOptions = [
  { label: '编辑', key: 'edit' },
  { label: '复制', key: 'copy' },
  { label: '上移', key: 'moveUp' },
  { label: '下移', key: 'moveDown' },
  { type: 'divider', key: 'd1' },
  { label: '启用/禁用', key: 'toggle' },
  { label: '删除', key: 'delete', props: { style: { color: '#d03050' } } },
];

// 可用事件列表
const availableEvents = computed<ComponentEvent[]>(() => {
  const commonEvents = COMPONENT_EVENTS.common || [];
  const typeEvents = props.componentType
    ? COMPONENT_EVENTS[props.componentType] || []
    : [];

  // 合并通用事件和组件特定事件
  const eventMap = new Map<string, ComponentEvent>();
  [...commonEvents, ...typeEvents].forEach((event) => {
    eventMap.set(event.name, event);
  });

  return Array.from(eventMap.values());
});

// 获取事件的动作数量
function getEventActionCount(eventName: string): number {
  const binding = props.bindings.find(
    (b) => b.componentId === props.componentId && b.eventName === eventName
  );
  return binding?.actions.length || 0;
}

// 获取事件的动作列表
function getEventActions(eventName: string): EventAction[] {
  const binding = props.bindings.find(
    (b) => b.componentId === props.componentId && b.eventName === eventName
  );
  return binding?.actions || [];
}

// 获取动作图标
function getActionIcon(type: ActionType): Component {
  const iconMap: Record<ActionType, Component> = {
    api: CloudOutline,
    navigate: LinkOutline,
    modal: ExpandOutline,
    message: NotificationsOutline,
    setVariable: CodeOutline,
    logic: GitBranchOutline,
    code: CodeSlashOutline,
    refresh: RefreshOutline,
    emit: FlashOutline,
  };
  return iconMap[type] || CodeOutline;
}

// 获取动作颜色
function getActionColor(type: ActionType): string {
  const colorMap: Record<ActionType, string> = {
    api: '#18a058',
    navigate: '#2080f0',
    modal: '#f0a020',
    message: '#36ad6a',
    setVariable: '#8a2be2',
    logic: '#e88080',
    code: '#666',
    refresh: '#2080f0',
    emit: '#f0a020',
  };
  return colorMap[type] || '#666';
}

// 获取动作标签
function getActionLabel(type: ActionType): string {
  const action = ACTION_TYPES.find((a) => a.type === type);
  return action?.label || type;
}

// 获取动作描述
function getActionDescription(action: EventAction): string {
  const config = action.config;
  switch (action.type) {
    case 'api':
      return `${(config as any).method} ${(config as any).url || '未配置'}`;
    case 'navigate':
      return (config as any).path || (config as any).url || '未配置';
    case 'modal':
      return (config as any).title || '未配置';
    case 'message':
      return (config as any).content || '未配置';
    case 'setVariable':
      return `${(config as any).variableName || '未配置'} = ...`;
    case 'logic':
      return (config as any).flowName || (config as any).flowId || '未配置';
    case 'code':
      return '自定义代码';
    case 'refresh':
      return `刷新 ${(config as any).target}`;
    case 'emit':
      return (config as any).eventName || '未配置';
    default:
      return '';
  }
}

// 生成唯一ID
function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

// 添加动作
function handleAddAction(eventName: string) {
  // 查找或创建绑定
  let binding = props.bindings.find(
    (b) => b.componentId === props.componentId && b.eventName === eventName
  );

  if (!binding) {
    binding = {
      id: generateId(),
      componentId: props.componentId!,
      eventName,
      actions: [],
      enabled: true,
    };
    emit('update:bindings', [...props.bindings, binding]);
  }

  currentBindingId.value = binding.id;
  currentEventName.value = eventName;
  currentAction.value = null;
  actionDialogVisible.value = true;
}

// 编辑动作
function handleEditAction(eventName: string, action: EventAction) {
  const binding = props.bindings.find(
    (b) => b.componentId === props.componentId && b.eventName === eventName
  );
  if (!binding) return;

  currentBindingId.value = binding.id;
  currentEventName.value = eventName;
  currentAction.value = { ...action };
  actionDialogVisible.value = true;
}

// 动作菜单处理
function handleActionMenu(
  key: string,
  eventName: string,
  action: EventAction
) {
  const binding = props.bindings.find(
    (b) => b.componentId === props.componentId && b.eventName === eventName
  );
  if (!binding) return;

  const actionIndex = binding.actions.findIndex((a) => a.id === action.id);
  if (actionIndex === -1) return;

  const newBindings = [...props.bindings];
  const bindingIndex = newBindings.findIndex((b) => b.id === binding.id);
  const newActions = [...binding.actions];

  switch (key) {
    case 'edit':
      handleEditAction(eventName, action);
      break;
    case 'copy':
      const copiedAction = {
        ...action,
        id: generateId(),
        name: `${action.name || getActionLabel(action.type)} (复制)`,
      };
      newActions.splice(actionIndex + 1, 0, copiedAction);
      newBindings[bindingIndex] = { ...binding, actions: newActions };
      emit('update:bindings', newBindings);
      break;
    case 'moveUp':
      if (actionIndex > 0) {
        [newActions[actionIndex - 1], newActions[actionIndex]] = [
          newActions[actionIndex],
          newActions[actionIndex - 1],
        ];
        newBindings[bindingIndex] = { ...binding, actions: newActions };
        emit('update:bindings', newBindings);
      }
      break;
    case 'moveDown':
      if (actionIndex < newActions.length - 1) {
        [newActions[actionIndex], newActions[actionIndex + 1]] = [
          newActions[actionIndex + 1],
          newActions[actionIndex],
        ];
        newBindings[bindingIndex] = { ...binding, actions: newActions };
        emit('update:bindings', newBindings);
      }
      break;
    case 'toggle':
      newActions[actionIndex] = {
        ...action,
        enabled: !action.enabled,
      };
      newBindings[bindingIndex] = { ...binding, actions: newActions };
      emit('update:bindings', newBindings);
      break;
    case 'delete':
      newActions.splice(actionIndex, 1);
      newBindings[bindingIndex] = { ...binding, actions: newActions };
      emit('update:bindings', newBindings);
      break;
  }
}

// 保存动作
function handleActionSave(action: EventAction) {
  const newBindings = [...props.bindings];
  const bindingIndex = newBindings.findIndex(
    (b) => b.id === currentBindingId.value
  );

  if (bindingIndex === -1) {
    // 创建新绑定
    newBindings.push({
      id: currentBindingId.value,
      componentId: props.componentId!,
      eventName: currentEventName.value,
      actions: [action],
      enabled: true,
    });
  } else {
    const binding = newBindings[bindingIndex];
    const actionIndex = binding.actions.findIndex((a) => a.id === action.id);

    if (actionIndex === -1) {
      // 添加新动作
      binding.actions.push(action);
    } else {
      // 更新现有动作
      binding.actions[actionIndex] = action;
    }
  }

  emit('update:bindings', newBindings);
  actionDialogVisible.value = false;
}

// 打开逻辑编排器
function openLogicEditor() {
  emit('openLogicEditor');
}
</script>

<style scoped>
.event-binding-panel {
  padding: 12px;
}

.panel-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.panel-title {
  font-size: 14px;
  font-weight: 500;
}

.help-icon {
  color: var(--n-text-color-3);
  cursor: help;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: var(--n-text-color-3);
}

.empty-state p {
  margin-top: 12px;
  font-size: 13px;
}

.event-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.event-name {
  font-size: 13px;
}

.action-list {
  padding: 8px 0;
}

.action-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  margin-bottom: 8px;
  background: var(--n-color-embedded);
  border-radius: 6px;
  transition: all 0.2s;
}

.action-item:hover {
  background: var(--n-color-embedded-popover);
}

.action-item.disabled {
  opacity: 0.5;
}

.action-drag-handle {
  cursor: grab;
  color: var(--n-text-color-3);
}

.action-icon {
  flex-shrink: 0;
}

.action-content {
  flex: 1;
  min-width: 0;
}

.action-name {
  font-size: 13px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.action-desc {
  font-size: 12px;
  color: var(--n-text-color-3);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.action-actions {
  display: flex;
  gap: 4px;
  flex-shrink: 0;
}

.action-empty {
  padding: 20px;
  text-align: center;
  color: var(--n-text-color-3);
  font-size: 12px;
}

.logic-entry {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--n-divider-color);
}
</style>
