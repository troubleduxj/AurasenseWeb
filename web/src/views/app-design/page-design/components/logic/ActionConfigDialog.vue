<template>
  <n-modal
    v-model:show="showModal"
    preset="card"
    :title="isEdit ? '编辑动作' : '添加动作'"
    :style="{ width: '600px' }"
    :mask-closable="false"
  >
    <div class="action-config-dialog">
      <!-- 动作类型选择 -->
      <div v-if="!isEdit && !selectedType" class="action-type-grid">
        <div
          v-for="actionType in ACTION_TYPES"
          :key="actionType.type"
          class="action-type-card"
          @click="selectActionType(actionType.type)"
        >
          <div class="action-type-icon" :style="{ color: getActionColor(actionType.type) }">
            <n-icon size="24">
              <component :is="getActionIcon(actionType.type)" />
            </n-icon>
          </div>
          <div class="action-type-info">
            <div class="action-type-label">{{ actionType.label }}</div>
            <div class="action-type-desc">{{ actionType.description }}</div>
          </div>
        </div>
      </div>

      <!-- 动作配置表单 -->
      <template v-else>
        <div class="action-type-header">
          <div class="action-type-badge" :style="{ backgroundColor: getActionColor(selectedType!) + '20', color: getActionColor(selectedType!) }">
            <n-icon size="16">
              <component :is="getActionIcon(selectedType!)" />
            </n-icon>
            <span>{{ getActionLabel(selectedType!) }}</span>
          </div>
          <n-button v-if="!isEdit" text size="small" @click="selectedType = null">
            更换类型
          </n-button>
        </div>

        <n-form
          ref="formRef"
          :model="formData"
          :rules="formRules"
          label-placement="left"
          label-width="80"
        >
          <!-- 动作名称 -->
          <n-form-item label="动作名称" path="name">
            <n-input v-model:value="formData.name" placeholder="可选，用于标识动作" />
          </n-form-item>

          <!-- API 调用配置 -->
          <template v-if="selectedType === 'api'">
            <n-form-item label="请求方法" path="config.method">
              <n-select
                v-model:value="formData.config.method"
                :options="httpMethods"
                style="width: 120px"
              />
            </n-form-item>
            <n-form-item label="请求地址" path="config.url">
              <n-input v-model:value="formData.config.url" placeholder="/api/v2/..." />
            </n-form-item>
            <n-form-item v-if="['POST', 'PUT', 'PATCH'].includes(formData.config.method)" label="请求体">
              <n-input
                v-model:value="formData.config.bodyJson"
                type="textarea"
                :rows="4"
                placeholder='{"key": "value"}'
              />
            </n-form-item>
            <n-form-item label="结果变量">
              <n-input v-model:value="formData.config.resultVariable" placeholder="存储响应结果的变量名" />
            </n-form-item>
          </template>

          <!-- 页面跳转配置 -->
          <template v-if="selectedType === 'navigate'">
            <n-form-item label="跳转类型" path="config.navigateType">
              <n-radio-group v-model:value="formData.config.navigateType">
                <n-space>
                  <n-radio value="push">路由跳转</n-radio>
                  <n-radio value="replace">路由替换</n-radio>
                  <n-radio value="back">返回上页</n-radio>
                  <n-radio value="external">外部链接</n-radio>
                </n-space>
              </n-radio-group>
            </n-form-item>
            <n-form-item v-if="formData.config.navigateType !== 'back' && formData.config.navigateType !== 'external'" label="目标路径">
              <n-input v-model:value="formData.config.path" placeholder="/path/to/page" />
            </n-form-item>
            <n-form-item v-if="formData.config.navigateType === 'external'" label="外部链接">
              <n-input v-model:value="formData.config.url" placeholder="https://..." />
            </n-form-item>
            <n-form-item v-if="formData.config.navigateType === 'external'" label="新窗口">
              <n-switch v-model:value="formData.config.newWindow" />
            </n-form-item>
          </template>

          <!-- 弹窗配置 -->
          <template v-if="selectedType === 'modal'">
            <n-form-item label="弹窗类型" path="config.modalType">
              <n-radio-group v-model:value="formData.config.modalType">
                <n-space>
                  <n-radio value="dialog">对话框</n-radio>
                  <n-radio value="drawer">抽屉</n-radio>
                  <n-radio value="confirm">确认框</n-radio>
                </n-space>
              </n-radio-group>
            </n-form-item>
            <n-form-item label="标题">
              <n-input v-model:value="formData.config.title" placeholder="弹窗标题" />
            </n-form-item>
            <n-form-item label="内容">
              <n-input
                v-model:value="formData.config.content"
                type="textarea"
                :rows="3"
                placeholder="弹窗内容"
              />
            </n-form-item>
            <n-form-item v-if="formData.config.modalType === 'confirm'" label="确认按钮">
              <n-input v-model:value="formData.config.confirmText" placeholder="确定" />
            </n-form-item>
            <n-form-item v-if="formData.config.modalType === 'confirm'" label="取消按钮">
              <n-input v-model:value="formData.config.cancelText" placeholder="取消" />
            </n-form-item>
          </template>

          <!-- 消息提示配置 -->
          <template v-if="selectedType === 'message'">
            <n-form-item label="消息类型" path="config.messageType">
              <n-radio-group v-model:value="formData.config.messageType">
                <n-space>
                  <n-radio value="success">成功</n-radio>
                  <n-radio value="error">错误</n-radio>
                  <n-radio value="warning">警告</n-radio>
                  <n-radio value="info">信息</n-radio>
                </n-space>
              </n-radio-group>
            </n-form-item>
            <n-form-item label="消息内容" path="config.content">
              <n-input v-model:value="formData.config.content" placeholder="消息内容，支持 ${变量}" />
            </n-form-item>
            <n-form-item label="持续时间">
              <n-input-number
                v-model:value="formData.config.duration"
                :min="1000"
                :max="10000"
                :step="500"
              >
                <template #suffix>毫秒</template>
              </n-input-number>
            </n-form-item>
          </template>

          <!-- 设置变量配置 -->
          <template v-if="selectedType === 'setVariable'">
            <n-form-item label="变量名" path="config.variableName">
              <n-input v-model:value="formData.config.variableName" placeholder="变量名称" />
            </n-form-item>
            <n-form-item label="作用域">
              <n-radio-group v-model:value="formData.config.scope">
                <n-space>
                  <n-radio value="page">页面变量</n-radio>
                  <n-radio value="global">全局变量</n-radio>
                </n-space>
              </n-radio-group>
            </n-form-item>
            <n-form-item label="值类型">
              <n-radio-group v-model:value="formData.config.valueType">
                <n-space>
                  <n-radio value="static">静态值</n-radio>
                  <n-radio value="expression">表达式</n-radio>
                  <n-radio value="fromEvent">事件数据</n-radio>
                </n-space>
              </n-radio-group>
            </n-form-item>
            <n-form-item v-if="formData.config.valueType !== 'fromEvent'" label="变量值">
              <n-input
                v-model:value="formData.config.value"
                :placeholder="formData.config.valueType === 'expression' ? '${event.data}' : '值'"
              />
            </n-form-item>
          </template>

          <!-- 自定义代码配置 -->
          <template v-if="selectedType === 'code'">
            <n-form-item label="异步执行">
              <n-switch v-model:value="formData.config.async" />
            </n-form-item>
            <n-form-item label="代码" path="config.code">
              <n-input
                v-model:value="formData.config.code"
                type="textarea"
                :rows="8"
                placeholder="// 可用变量: event, page, global, components
// 可用方法: setPageVariable(name, value), setGlobalVariable(name, value)
console.log(event);"
                style="font-family: monospace"
              />
            </n-form-item>
          </template>

          <!-- 刷新数据配置 -->
          <template v-if="selectedType === 'refresh'">
            <n-form-item label="刷新目标" path="config.target">
              <n-radio-group v-model:value="formData.config.target">
                <n-space>
                  <n-radio value="component">组件</n-radio>
                  <n-radio value="page">页面</n-radio>
                  <n-radio value="dataView">数据视图</n-radio>
                </n-space>
              </n-radio-group>
            </n-form-item>
            <n-form-item v-if="formData.config.target === 'component'" label="组件ID">
              <n-input v-model:value="formData.config.componentId" placeholder="目标组件ID" />
            </n-form-item>
            <n-form-item v-if="formData.config.target === 'dataView'" label="视图编码">
              <n-input v-model:value="formData.config.dataViewCode" placeholder="DataView 编码" />
            </n-form-item>
          </template>

          <!-- 触发事件配置 -->
          <template v-if="selectedType === 'emit'">
            <n-form-item label="事件名称" path="config.eventName">
              <n-input v-model:value="formData.config.eventName" placeholder="自定义事件名称" />
            </n-form-item>
            <n-form-item label="目标组件">
              <n-input v-model:value="formData.config.targetComponentId" placeholder="留空表示广播" />
            </n-form-item>
            <n-form-item label="事件数据">
              <n-input
                v-model:value="formData.config.payloadJson"
                type="textarea"
                :rows="3"
                placeholder='{"key": "value"}'
              />
            </n-form-item>
          </template>

          <!-- 逻辑流程配置 -->
          <template v-if="selectedType === 'logic'">
            <n-form-item label="流程ID" path="config.flowId">
              <n-input v-model:value="formData.config.flowId" placeholder="逻辑流程ID" />
            </n-form-item>
            <n-form-item label="流程名称">
              <n-input v-model:value="formData.config.flowName" placeholder="流程名称（可选）" />
            </n-form-item>
            <n-form-item label="等待完成">
              <n-switch v-model:value="formData.config.await" />
            </n-form-item>
          </template>

          <!-- 启用状态 -->
          <n-form-item label="启用">
            <n-switch v-model:value="formData.enabled" />
          </n-form-item>
        </n-form>
      </template>
    </div>

    <template #footer>
      <n-space justify="end">
        <n-button @click="handleCancel">取消</n-button>
        <n-button
          v-if="selectedType"
          type="primary"
          :loading="saving"
          @click="handleSave"
        >
          保存
        </n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { ref, computed, watch, reactive } from 'vue';
import type { Component } from 'vue';
import {
  NModal,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NSelect,
  NRadio,
  NRadioGroup,
  NSwitch,
  NButton,
  NSpace,
  NIcon,
} from 'naive-ui';
import {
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
import type { EventAction, ActionType } from '../../types/event-binding';
import { ACTION_TYPES } from '../../types/event-binding';

const props = defineProps<{
  visible: boolean;
  action: EventAction | null;
  eventName: string;
}>();

const emit = defineEmits<{
  (e: 'update:visible', value: boolean): void;
  (e: 'save', action: EventAction): void;
}>();

const showModal = computed({
  get: () => props.visible,
  set: (value) => emit('update:visible', value),
});

const isEdit = computed(() => !!props.action);
const selectedType = ref<ActionType | null>(null);
const formRef = ref();
const saving = ref(false);

// 表单数据
const formData = reactive<{
  name: string;
  enabled: boolean;
  config: Record<string, any>;
}>({
  name: '',
  enabled: true,
  config: {},
});

// HTTP 方法选项
const httpMethods = [
  { label: 'GET', value: 'GET' },
  { label: 'POST', value: 'POST' },
  { label: 'PUT', value: 'PUT' },
  { label: 'DELETE', value: 'DELETE' },
  { label: 'PATCH', value: 'PATCH' },
];

// 表单验证规则
const formRules = {
  'config.url': { required: true, message: '请输入请求地址' },
  'config.content': { required: true, message: '请输入内容' },
  'config.variableName': { required: true, message: '请输入变量名' },
  'config.code': { required: true, message: '请输入代码' },
  'config.eventName': { required: true, message: '请输入事件名称' },
  'config.flowId': { required: true, message: '请输入流程ID' },
};

// 监听 visible 变化，初始化表单
watch(
  () => props.visible,
  (visible) => {
    if (visible) {
      if (props.action) {
        selectedType.value = props.action.type;
        formData.name = props.action.name || '';
        formData.enabled = props.action.enabled;
        formData.config = { ...props.action.config };
      } else {
        selectedType.value = null;
        formData.name = '';
        formData.enabled = true;
        formData.config = {};
      }
    }
  }
);

// 选择动作类型
function selectActionType(type: ActionType) {
  selectedType.value = type;
  formData.config = createDefaultConfig(type);
}

// 创建默认配置
function createDefaultConfig(type: ActionType): Record<string, any> {
  switch (type) {
    case 'api':
      return { type: 'api', method: 'GET', url: '', resultVariable: '' };
    case 'navigate':
      return { type: 'navigate', navigateType: 'push', path: '', newWindow: false };
    case 'modal':
      return { type: 'modal', modalType: 'dialog', title: '', content: '' };
    case 'message':
      return { type: 'message', messageType: 'info', content: '', duration: 3000 };
    case 'setVariable':
      return { type: 'setVariable', variableName: '', scope: 'page', value: '', valueType: 'static' };
    case 'logic':
      return { type: 'logic', flowId: '', flowName: '', await: true };
    case 'code':
      return { type: 'code', code: '', async: false };
    case 'refresh':
      return { type: 'refresh', target: 'component', componentId: '' };
    case 'emit':
      return { type: 'emit', eventName: '', targetComponentId: '', payloadJson: '' };
    default:
      return { type };
  }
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

// 生成唯一ID
function generateId(): string {
  return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
}

// 取消
function handleCancel() {
  showModal.value = false;
}

// 保存
async function handleSave() {
  if (!selectedType.value) return;

  try {
    await formRef.value?.validate();
  } catch {
    return;
  }

  saving.value = true;

  try {
    // 处理 JSON 字段
    const config = { ...formData.config };
    if (config.bodyJson) {
      try {
        config.body = JSON.parse(config.bodyJson);
      } catch {
        config.body = {};
      }
      delete config.bodyJson;
    }
    if (config.payloadJson) {
      try {
        config.payload = JSON.parse(config.payloadJson);
      } catch {
        config.payload = {};
      }
      delete config.payloadJson;
    }

    const action: EventAction = {
      id: props.action?.id || generateId(),
      type: selectedType.value,
      config: config as any,
      order: props.action?.order || 0,
      enabled: formData.enabled,
      name: formData.name || undefined,
    };

    emit('save', action);
  } finally {
    saving.value = false;
  }
}
</script>

<style scoped>
.action-config-dialog {
  min-height: 200px;
}

.action-type-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.action-type-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 12px;
  border: 1px solid var(--n-border-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-type-card:hover {
  border-color: var(--n-primary-color);
  background: var(--n-color-embedded);
}

.action-type-icon {
  margin-bottom: 8px;
}

.action-type-info {
  text-align: center;
}

.action-type-label {
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 4px;
}

.action-type-desc {
  font-size: 11px;
  color: var(--n-text-color-3);
}

.action-type-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.action-type-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 13px;
}
</style>
