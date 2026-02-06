<template>
  <div class="form-validator">
    <div class="validator-header">
      <span>验证规则</span>
      <n-button size="tiny" @click="showAddRule = true">
        <template #icon><n-icon :component="PlusOutlined" /></template>
        添加规则
      </n-button>
    </div>

    <div v-if="field.rules && field.rules.length > 0" class="rule-list">
      <div v-for="(rule, index) in field.rules" :key="index" class="rule-item">
        <div class="rule-content">
          <n-tag :type="getRuleTagType(rule)" size="small">
            {{ getRuleLabel(rule) }}
          </n-tag>
          <span class="rule-message">{{ rule.message }}</span>
        </div>
        <div class="rule-actions">
          <n-button text size="tiny" @click="editRule(index)">
            <n-icon :component="EditOutlined" />
          </n-button>
          <n-button text size="tiny" type="error" @click="removeRule(index)">
            <n-icon :component="DeleteOutlined" />
          </n-button>
        </div>
      </div>
    </div>

    <div v-else class="empty-rules">
      <n-text depth="3">暂无验证规则</n-text>
    </div>

    <!-- 添加/编辑规则对话框 -->
    <n-modal
      v-model:show="showAddRule"
      preset="dialog"
      :title="editingIndex >= 0 ? '编辑规则' : '添加规则'"
      :positive-text="editingIndex >= 0 ? '保存' : '添加'"
      negative-text="取消"
      style="width: 500px"
      @positive-click="handleSaveRule"
      @negative-click="handleCancelRule"
    >
      <n-form ref="ruleFormRef" :model="ruleForm" label-placement="left" label-width="100">
        <n-form-item label="规则类型">
          <n-select
            v-model:value="ruleForm.ruleType"
            :options="ruleTypeOptions"
            @update:value="handleRuleTypeChange"
          />
        </n-form-item>

        <!-- 必填规则 -->
        <template v-if="ruleForm.ruleType === 'required'">
          <n-form-item label="错误消息">
            <n-input v-model:value="ruleForm.message" placeholder="请输入错误提示消息" />
          </n-form-item>
        </template>

        <!-- 长度规则 -->
        <template v-else-if="ruleForm.ruleType === 'length'">
          <n-form-item label="最小长度">
            <n-input-number v-model:value="ruleForm.min" :min="0" style="width: 100%" />
          </n-form-item>
          <n-form-item label="最大长度">
            <n-input-number v-model:value="ruleForm.max" :min="0" style="width: 100%" />
          </n-form-item>
          <n-form-item label="错误消息">
            <n-input v-model:value="ruleForm.message" placeholder="请输入错误提示消息" />
          </n-form-item>
        </template>

        <!-- 类型规则 -->
        <template v-else-if="ruleForm.ruleType === 'type'">
          <n-form-item label="数据类型">
            <n-select v-model:value="ruleForm.type" :options="dataTypeOptions" />
          </n-form-item>
          <n-form-item label="错误消息">
            <n-input v-model:value="ruleForm.message" placeholder="请输入错误提示消息" />
          </n-form-item>
        </template>

        <!-- 正则规则 -->
        <template v-else-if="ruleForm.ruleType === 'pattern'">
          <n-form-item label="正则表达式">
            <n-input v-model:value="ruleForm.pattern" placeholder="请输入正则表达式" />
          </n-form-item>
          <n-form-item label="预设正则">
            <n-select
              :value="null"
              :options="presetPatterns"
              placeholder="选择预设正则"
              clearable
              @update:value="handlePresetPattern"
            />
          </n-form-item>
          <n-form-item label="错误消息">
            <n-input v-model:value="ruleForm.message" placeholder="请输入错误提示消息" />
          </n-form-item>
        </template>

        <!-- 自定义验证器 -->
        <template v-else-if="ruleForm.ruleType === 'custom'">
          <n-form-item label="验证函数">
            <n-input
              v-model:value="ruleForm.validator"
              type="textarea"
              :rows="4"
              placeholder="// 返回 true 表示验证通过，返回字符串表示错误消息
// 可用变量: value, formData, field
if (!value) return '值不能为空';
return true;"
            />
          </n-form-item>
          <n-form-item label="错误消息">
            <n-input v-model:value="ruleForm.message" placeholder="验证失败时的默认消息" />
          </n-form-item>
        </template>

        <!-- 异步验证器 -->
        <template v-else-if="ruleForm.ruleType === 'async'">
          <n-form-item label="异步验证函数">
            <n-input
              v-model:value="ruleForm.asyncValidator"
              type="textarea"
              :rows="4"
              placeholder="// 异步验证函数，返回 true 表示验证通过
// 可用变量: value, formData, field
const response = await fetch('/api/check?value=' + value);
const data = await response.json();
return data.valid ? true : data.message;"
            />
          </n-form-item>
          <n-form-item label="错误消息">
            <n-input v-model:value="ruleForm.message" placeholder="验证失败时的默认消息" />
          </n-form-item>
        </template>

        <!-- 触发方式 -->
        <n-form-item label="触发方式">
          <n-checkbox-group v-model:value="ruleForm.trigger">
            <n-space>
              <n-checkbox value="blur">失焦时</n-checkbox>
              <n-checkbox value="change">变化时</n-checkbox>
              <n-checkbox value="input">输入时</n-checkbox>
            </n-space>
          </n-checkbox-group>
        </n-form-item>
      </n-form>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue';
import {
  NButton,
  NIcon,
  NTag,
  NText,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NSelect,
  NCheckboxGroup,
  NCheckbox,
  NSpace,
} from 'naive-ui';
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@vicons/antd';
import type { FormField, FieldRule } from '../../types/form-schema';

const props = defineProps<{
  field: FormField;
}>();

const emit = defineEmits<{
  (e: 'add-rule', rule: FieldRule): void;
  (e: 'update-rule', data: { index: number; rule: Partial<FieldRule> }): void;
  (e: 'remove-rule', index: number): void;
}>();

const showAddRule = ref(false);
const editingIndex = ref(-1);
const ruleFormRef = ref();

// 规则表单
const ruleForm = reactive({
  ruleType: 'required' as string,
  required: true,
  type: 'string' as string,
  min: undefined as number | undefined,
  max: undefined as number | undefined,
  pattern: '',
  validator: '',
  asyncValidator: '',
  message: '',
  trigger: ['blur', 'change'] as string[],
});

// 规则类型选项
const ruleTypeOptions = [
  { label: '必填', value: 'required' },
  { label: '长度限制', value: 'length' },
  { label: '数据类型', value: 'type' },
  { label: '正则表达式', value: 'pattern' },
  { label: '自定义验证', value: 'custom' },
  { label: '异步验证', value: 'async' },
];

// 数据类型选项
const dataTypeOptions = [
  { label: '字符串', value: 'string' },
  { label: '数字', value: 'number' },
  { label: '布尔值', value: 'boolean' },
  { label: '数组', value: 'array' },
  { label: '对象', value: 'object' },
  { label: '邮箱', value: 'email' },
  { label: 'URL', value: 'url' },
];

// 预设正则
const presetPatterns = [
  { label: '手机号', value: '^1[3-9]\\d{9}$' },
  { label: '邮箱', value: '^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$' },
  { label: '身份证号', value: '^\\d{17}[\\dXx]$' },
  { label: '邮政编码', value: '^\\d{6}$' },
  { label: '中文', value: '^[\\u4e00-\\u9fa5]+$' },
  { label: '英文', value: '^[a-zA-Z]+$' },
  { label: '数字', value: '^\\d+$' },
  { label: '字母数字', value: '^[a-zA-Z0-9]+$' },
  { label: 'URL', value: '^https?://[^\\s]+$' },
  { label: 'IP地址', value: '^\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}$' },
];

// 获取规则标签类型
function getRuleTagType(rule: FieldRule): 'default' | 'primary' | 'info' | 'success' | 'warning' | 'error' {
  if (rule.required) return 'error';
  if (rule.type) return 'info';
  if (rule.pattern) return 'warning';
  if (rule.validator || rule.asyncValidator) return 'success';
  return 'default';
}

// 获取规则标签
function getRuleLabel(rule: FieldRule): string {
  if (rule.required) return '必填';
  if (rule.min !== undefined && rule.max !== undefined) return `长度 ${rule.min}-${rule.max}`;
  if (rule.min !== undefined) return `最小 ${rule.min}`;
  if (rule.max !== undefined) return `最大 ${rule.max}`;
  if (rule.type) {
    const typeLabel = dataTypeOptions.find(t => t.value === rule.type)?.label;
    return typeLabel || rule.type;
  }
  if (rule.pattern) return '正则';
  if (rule.validator) return '自定义';
  if (rule.asyncValidator) return '异步';
  return '规则';
}

// 处理规则类型变化
function handleRuleTypeChange(type: string) {
  // 重置表单
  ruleForm.required = type === 'required';
  ruleForm.type = 'string';
  ruleForm.min = undefined;
  ruleForm.max = undefined;
  ruleForm.pattern = '';
  ruleForm.validator = '';
  ruleForm.asyncValidator = '';
  
  // 设置默认消息
  switch (type) {
    case 'required':
      ruleForm.message = `${props.field.label}不能为空`;
      break;
    case 'length':
      ruleForm.message = '长度不符合要求';
      break;
    case 'type':
      ruleForm.message = '数据类型不正确';
      break;
    case 'pattern':
      ruleForm.message = '格式不正确';
      break;
    default:
      ruleForm.message = '验证失败';
  }
}

// 处理预设正则选择
function handlePresetPattern(value: string) {
  if (value) {
    ruleForm.pattern = value;
  }
}

// 编辑规则
function editRule(index: number) {
  const rule = props.field.rules?.[index];
  if (!rule) return;
  
  editingIndex.value = index;
  
  // 判断规则类型
  if (rule.required) {
    ruleForm.ruleType = 'required';
    ruleForm.required = true;
  } else if (rule.min !== undefined || rule.max !== undefined) {
    ruleForm.ruleType = 'length';
    ruleForm.min = rule.min;
    ruleForm.max = rule.max;
  } else if (rule.type) {
    ruleForm.ruleType = 'type';
    ruleForm.type = rule.type;
  } else if (rule.pattern) {
    ruleForm.ruleType = 'pattern';
    ruleForm.pattern = rule.pattern;
  } else if (rule.asyncValidator) {
    ruleForm.ruleType = 'async';
    ruleForm.asyncValidator = rule.asyncValidator;
  } else if (rule.validator) {
    ruleForm.ruleType = 'custom';
    ruleForm.validator = rule.validator;
  }
  
  ruleForm.message = rule.message || '';
  ruleForm.trigger = Array.isArray(rule.trigger) ? rule.trigger : (rule.trigger ? [rule.trigger] : ['blur', 'change']);
  
  showAddRule.value = true;
}

// 删除规则
function removeRule(index: number) {
  emit('remove-rule', index);
}

// 保存规则
function handleSaveRule() {
  const rule: FieldRule = {
    message: ruleForm.message,
    trigger: ruleForm.trigger as any,
  };
  
  switch (ruleForm.ruleType) {
    case 'required':
      rule.required = true;
      break;
    case 'length':
      if (ruleForm.min !== undefined) rule.min = ruleForm.min;
      if (ruleForm.max !== undefined) rule.max = ruleForm.max;
      break;
    case 'type':
      rule.type = ruleForm.type as any;
      break;
    case 'pattern':
      rule.pattern = ruleForm.pattern;
      break;
    case 'custom':
      rule.validator = ruleForm.validator;
      break;
    case 'async':
      rule.asyncValidator = ruleForm.asyncValidator;
      break;
  }
  
  if (editingIndex.value >= 0) {
    emit('update-rule', { index: editingIndex.value, rule });
  } else {
    emit('add-rule', rule);
  }
  
  handleCancelRule();
  return true;
}

// 取消
function handleCancelRule() {
  showAddRule.value = false;
  editingIndex.value = -1;
  
  // 重置表单
  ruleForm.ruleType = 'required';
  ruleForm.required = true;
  ruleForm.type = 'string';
  ruleForm.min = undefined;
  ruleForm.max = undefined;
  ruleForm.pattern = '';
  ruleForm.validator = '';
  ruleForm.asyncValidator = '';
  ruleForm.message = '';
  ruleForm.trigger = ['blur', 'change'];
}
</script>

<style scoped>
.form-validator {
  width: 100%;
}

.validator-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-weight: 500;
}

.rule-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.rule-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: var(--n-color-modal);
  border: 1px solid var(--n-border-color);
  border-radius: 4px;
}

.rule-content {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.rule-message {
  font-size: 12px;
  color: var(--n-text-color-3);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.rule-actions {
  display: flex;
  gap: 4px;
}

.empty-rules {
  padding: 24px;
  text-align: center;
}
</style>
