<template>
  <div class="field-linkage-editor">
    <div class="linkage-header">
      <span>联动规则</span>
      <n-button size="tiny" @click="showAddLinkage = true">
        <template #icon><n-icon :component="PlusOutlined" /></template>
        添加联动
      </n-button>
    </div>

    <div v-if="field.linkages && field.linkages.length > 0" class="linkage-list">
      <div v-for="linkage in field.linkages" :key="linkage.id" class="linkage-item">
        <div class="linkage-content">
          <div class="linkage-trigger">
            <n-tag size="small" type="info">{{ getTriggerFieldLabel(linkage.triggerField) }}</n-tag>
            <span class="linkage-condition">{{ getConditionLabel(linkage.condition) }}</span>
          </div>
          <div class="linkage-action">
            <n-icon :component="ArrowRightOutlined" />
            <n-tag size="small" :type="getActionTagType(linkage.action)">
              {{ getActionLabel(linkage.action) }}
            </n-tag>
          </div>
        </div>
        <div class="linkage-actions">
          <n-switch
            :value="linkage.enabled"
            size="small"
            @update:value="handleToggleLinkage(linkage.id, $event)"
          />
          <n-button text size="tiny" @click="editLinkage(linkage)">
            <n-icon :component="EditOutlined" />
          </n-button>
          <n-button text size="tiny" type="error" @click="removeLinkage(linkage.id)">
            <n-icon :component="DeleteOutlined" />
          </n-button>
        </div>
      </div>
    </div>

    <div v-else class="empty-linkages">
      <n-text depth="3">暂无联动规则</n-text>
    </div>

    <!-- 添加/编辑联动对话框 -->
    <n-modal
      v-model:show="showAddLinkage"
      preset="dialog"
      :title="editingLinkage ? '编辑联动' : '添加联动'"
      :positive-text="editingLinkage ? '保存' : '添加'"
      negative-text="取消"
      style="width: 550px"
      @positive-click="handleSaveLinkage"
      @negative-click="handleCancelLinkage"
    >
      <n-form ref="linkageFormRef" :model="linkageForm" label-placement="left" label-width="100">
        <n-form-item label="触发字段">
          <n-select
            v-model:value="linkageForm.triggerField"
            :options="triggerFieldOptions"
            placeholder="选择触发字段"
          />
        </n-form-item>

        <n-form-item label="触发条件">
          <n-select
            v-model:value="linkageForm.conditionType"
            :options="conditionTypeOptions"
            placeholder="选择条件类型"
          />
        </n-form-item>

        <n-form-item v-if="needConditionValue" label="条件值">
          <n-input
            v-if="linkageForm.conditionType !== 'expression'"
            v-model:value="linkageForm.conditionValue"
            placeholder="输入条件值"
          />
          <n-input
            v-else
            v-model:value="linkageForm.conditionExpression"
            type="textarea"
            :rows="3"
            placeholder="// 返回 true 或 false
// 可用变量: value, formData
return value > 10;"
          />
        </n-form-item>

        <n-form-item label="执行动作">
          <n-select
            v-model:value="linkageForm.action"
            :options="actionOptions"
            placeholder="选择执行动作"
          />
        </n-form-item>

        <n-form-item v-if="needActionValue" label="动作值">
          <n-input
            v-if="linkageForm.action === 'setValue'"
            v-model:value="linkageForm.actionValue"
            placeholder="输入设置的值"
          />
          <n-input
            v-else-if="linkageForm.action === 'setOptions'"
            v-model:value="linkageForm.actionValue"
            type="textarea"
            :rows="4"
            placeholder='[{"label": "选项1", "value": "1"}, {"label": "选项2", "value": "2"}]'
          />
          <n-switch
            v-else-if="linkageForm.action === 'setRequired'"
            v-model:value="linkageForm.actionValue"
          />
        </n-form-item>
      </n-form>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed } from 'vue';
import {
  NButton,
  NIcon,
  NTag,
  NText,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NSwitch,
} from 'naive-ui';
import { PlusOutlined, EditOutlined, DeleteOutlined, ArrowRightOutlined } from '@vicons/antd';
import type { FormField, FieldLinkage, LinkageCondition, LinkageAction } from '../../types/form-schema';

const props = defineProps<{
  field: FormField;
  fields: FormField[];
}>();

const emit = defineEmits<{
  (e: 'add', linkage: Omit<FieldLinkage, 'id'>): void;
  (e: 'update', data: { id: string; updates: Partial<FieldLinkage> }): void;
  (e: 'remove', id: string): void;
}>();

const showAddLinkage = ref(false);
const editingLinkage = ref<FieldLinkage | null>(null);
const linkageFormRef = ref();

// 联动表单
const linkageForm = reactive({
  triggerField: '',
  conditionType: 'equals' as LinkageCondition['type'],
  conditionValue: '' as any,
  conditionExpression: '',
  action: 'show' as LinkageAction,
  actionValue: '' as any,
});

// 触发字段选项（排除当前字段）
const triggerFieldOptions = computed(() => {
  return props.fields
    .filter(f => f.id !== props.field.id)
    .map(f => ({
      label: f.label,
      value: f.name,
    }));
});

// 条件类型选项
const conditionTypeOptions = [
  { label: '等于', value: 'equals' },
  { label: '不等于', value: 'notEquals' },
  { label: '包含', value: 'contains' },
  { label: '不包含', value: 'notContains' },
  { label: '大于', value: 'gt' },
  { label: '大于等于', value: 'gte' },
  { label: '小于', value: 'lt' },
  { label: '小于等于', value: 'lte' },
  { label: '为空', value: 'empty' },
  { label: '不为空', value: 'notEmpty' },
  { label: '表达式', value: 'expression' },
];

// 动作选项
const actionOptions = [
  { label: '显示', value: 'show' },
  { label: '隐藏', value: 'hide' },
  { label: '启用', value: 'enable' },
  { label: '禁用', value: 'disable' },
  { label: '设置值', value: 'setValue' },
  { label: '设置选项', value: 'setOptions' },
  { label: '设置必填', value: 'setRequired' },
  { label: '清空值', value: 'clearValue' },
];

// 是否需要条件值
const needConditionValue = computed(() => {
  return !['empty', 'notEmpty'].includes(linkageForm.conditionType);
});

// 是否需要动作值
const needActionValue = computed(() => {
  return ['setValue', 'setOptions', 'setRequired'].includes(linkageForm.action);
});

// 获取触发字段标签
function getTriggerFieldLabel(fieldName: string): string {
  const field = props.fields.find(f => f.name === fieldName);
  return field?.label || fieldName;
}

// 获取条件标签
function getConditionLabel(condition: LinkageCondition): string {
  const typeLabel = conditionTypeOptions.find(t => t.value === condition.type)?.label || condition.type;
  if (['empty', 'notEmpty'].includes(condition.type)) {
    return typeLabel;
  }
  if (condition.type === 'expression') {
    return '表达式';
  }
  return `${typeLabel} "${condition.value}"`;
}

// 获取动作标签
function getActionLabel(action: LinkageAction): string {
  return actionOptions.find(a => a.value === action)?.label || action;
}

// 获取动作标签类型
function getActionTagType(action: LinkageAction): 'default' | 'primary' | 'info' | 'success' | 'warning' | 'error' {
  switch (action) {
    case 'show':
    case 'enable':
      return 'success';
    case 'hide':
    case 'disable':
      return 'warning';
    case 'setValue':
    case 'setOptions':
      return 'info';
    case 'setRequired':
      return 'error';
    case 'clearValue':
      return 'default';
    default:
      return 'default';
  }
}

// 切换联动启用状态
function handleToggleLinkage(id: string, enabled: boolean) {
  emit('update', { id, updates: { enabled } });
}

// 编辑联动
function editLinkage(linkage: FieldLinkage) {
  editingLinkage.value = linkage;
  
  linkageForm.triggerField = linkage.triggerField;
  linkageForm.conditionType = linkage.condition.type;
  linkageForm.conditionValue = linkage.condition.value || '';
  linkageForm.conditionExpression = linkage.condition.expression || '';
  linkageForm.action = linkage.action;
  linkageForm.actionValue = linkage.value || '';
  
  showAddLinkage.value = true;
}

// 删除联动
function removeLinkage(id: string) {
  emit('remove', id);
}

// 保存联动
function handleSaveLinkage() {
  const condition: LinkageCondition = {
    type: linkageForm.conditionType,
  };
  
  if (linkageForm.conditionType === 'expression') {
    condition.expression = linkageForm.conditionExpression;
  } else if (needConditionValue.value) {
    condition.value = linkageForm.conditionValue;
  }
  
  const linkageData: Omit<FieldLinkage, 'id'> = {
    triggerField: linkageForm.triggerField,
    condition,
    action: linkageForm.action,
    enabled: true,
  };
  
  if (needActionValue.value) {
    if (linkageForm.action === 'setOptions') {
      try {
        linkageData.value = JSON.parse(linkageForm.actionValue);
      } catch {
        linkageData.value = [];
      }
    } else {
      linkageData.value = linkageForm.actionValue;
    }
  }
  
  if (editingLinkage.value) {
    emit('update', { id: editingLinkage.value.id, updates: linkageData });
  } else {
    emit('add', linkageData);
  }
  
  handleCancelLinkage();
  return true;
}

// 取消
function handleCancelLinkage() {
  showAddLinkage.value = false;
  editingLinkage.value = null;
  
  // 重置表单
  linkageForm.triggerField = '';
  linkageForm.conditionType = 'equals';
  linkageForm.conditionValue = '';
  linkageForm.conditionExpression = '';
  linkageForm.action = 'show';
  linkageForm.actionValue = '';
}
</script>

<style scoped>
.field-linkage-editor {
  width: 100%;
}

.linkage-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 500;
}

.linkage-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.linkage-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: var(--n-color-modal);
  border: 1px solid var(--n-border-color);
  border-radius: 4px;
}

.linkage-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
  min-width: 0;
}

.linkage-trigger {
  display: flex;
  align-items: center;
  gap: 8px;
}

.linkage-condition {
  font-size: 12px;
  color: var(--n-text-color-2);
}

.linkage-action {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--n-text-color-3);
}

.linkage-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.empty-linkages {
  padding: 24px;
  text-align: center;
}
</style>
