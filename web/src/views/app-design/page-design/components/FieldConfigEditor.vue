<template>
  <div class="field-config-editor">
    <!-- 字段列表 -->
    <div class="field-list">
      <div
        v-for="(field, index) in localFields"
        :key="field.key || index"
        class="field-item"
        :class="{ 'field-item-active': activeFieldIndex === index }"
      >
        <div class="field-item-header" @click="toggleField(index)">
          <div class="field-item-info">
            <n-icon size="14" class="drag-handle">
              <MenuIcon />
            </n-icon>
            <span class="field-type-badge" :class="getFieldTypeBadgeClass(field.type)">
              {{ getFieldTypeLabel(field.type) }}
            </span>
            <span class="field-label">{{ field.label || field.key || '未命名字段' }}</span>
          </div>
          <div class="field-item-actions">
            <n-button quaternary circle size="tiny" @click.stop="removeField(index)">
              <template #icon>
                <n-icon size="14"><CloseIcon /></n-icon>
              </template>
            </n-button>
            <n-icon size="14" class="expand-icon" :class="{ expanded: activeFieldIndex === index }">
              <ChevronDownIcon />
            </n-icon>
          </div>
        </div>

        <!-- 字段配置详情 -->
        <div v-show="activeFieldIndex === index" class="field-item-content">
          <div class="config-row">
            <label class="config-label">字段标识</label>
            <n-input
              v-model:value="field.key"
              placeholder="如: keyword"
              size="small"
              @update:value="emitUpdate"
            />
          </div>

          <div class="config-row">
            <label class="config-label">显示标签</label>
            <n-input
              v-model:value="field.label"
              placeholder="如: 关键词"
              size="small"
              @update:value="emitUpdate"
            />
          </div>

          <div class="config-row">
            <label class="config-label">字段类型</label>
            <n-select
              v-model:value="field.type"
              :options="fieldTypeOptions"
              size="small"
              @update:value="handleTypeChange(field)"
            />
          </div>

          <div class="config-row">
            <label class="config-label">占位文本</label>
            <n-input
              v-model:value="field.placeholder"
              placeholder="请输入..."
              size="small"
              @update:value="emitUpdate"
            />
          </div>

          <!-- 选择器选项配置 -->
          <template v-if="['select', 'cascader', 'tree-select', 'radio', 'checkbox'].includes(field.type)">
            <div class="config-row">
              <label class="config-label">选项配置</label>
              <div class="options-editor">
                <div
                  v-for="(option, optIndex) in (field.options || [])"
                  :key="optIndex"
                  class="option-item"
                >
                  <n-input
                    v-model:value="option.label"
                    placeholder="显示文本"
                    size="tiny"
                    class="option-input"
                    @update:value="emitUpdate"
                  />
                  <n-input
                    v-model:value="option.value"
                    placeholder="值"
                    size="tiny"
                    class="option-input"
                    @update:value="emitUpdate"
                  />
                  <n-button quaternary circle size="tiny" @click="removeOption(field, optIndex)">
                    <template #icon>
                      <n-icon size="12"><CloseIcon /></n-icon>
                    </template>
                  </n-button>
                </div>
                <n-button size="tiny" dashed block @click="addOption(field)">
                  <template #icon>
                    <n-icon><AddIcon /></n-icon>
                  </template>
                  添加选项
                </n-button>
              </div>
            </div>

            <div v-if="['select', 'tree-select'].includes(field.type)" class="config-row">
              <label class="config-label">多选</label>
              <n-switch v-model:value="field.multiple" size="small" @update:value="emitUpdate" />
            </div>
          </template>

          <!-- 多行文本配置 -->
          <template v-if="field.type === 'textarea'">
            <div class="config-row">
              <label class="config-label">行数</label>
              <n-input-number
                v-model:value="field.rows"
                :min="2"
                :max="20"
                size="small"
                class="w-full"
                @update:value="emitUpdate"
              />
            </div>
          </template>

          <!-- 时间选择器配置 -->
          <template v-if="field.type === 'time'">
            <div class="config-row">
              <label class="config-label">时间格式</label>
              <n-select
                v-model:value="field.format"
                :options="[
                  { label: 'HH:mm:ss', value: 'HH:mm:ss' },
                  { label: 'HH:mm', value: 'HH:mm' },
                  { label: 'HH', value: 'HH' }
                ]"
                size="small"
                @update:value="emitUpdate"
              />
            </div>
          </template>

          <!-- 数字输入框配置 -->
          <template v-if="field.type === 'number'">
            <div class="config-row-inline">
              <div class="config-row-half">
                <label class="config-label">最小值</label>
                <n-input-number
                  v-model:value="field.min"
                  size="small"
                  class="w-full"
                  @update:value="emitUpdate"
                />
              </div>
              <div class="config-row-half">
                <label class="config-label">最大值</label>
                <n-input-number
                  v-model:value="field.max"
                  size="small"
                  class="w-full"
                  @update:value="emitUpdate"
                />
              </div>
            </div>
            <div class="config-row">
              <label class="config-label">步长</label>
              <n-input-number
                v-model:value="field.step"
                :min="0.01"
                size="small"
                @update:value="emitUpdate"
              />
            </div>
          </template>

          <!-- 通用配置 -->
          <div class="config-row">
            <label class="config-label">字段宽度</label>
            <n-input
              v-model:value="field.width"
              placeholder="如: 180px"
              size="small"
              @update:value="emitUpdate"
            />
          </div>

          <div class="config-row-inline">
            <div class="config-row-half">
              <label class="config-label">可清空</label>
              <n-switch v-model:value="field.clearable" size="small" @update:value="emitUpdate" />
            </div>
            <div class="config-row-half">
              <label class="config-label">禁用</label>
              <n-switch v-model:value="field.disabled" size="small" @update:value="emitUpdate" />
            </div>
          </div>

          <div class="config-row">
            <label class="config-label">默认值</label>
            <n-input
              v-model:value="field.defaultValue"
              placeholder="字段默认值"
              size="small"
              @update:value="emitUpdate"
            />
          </div>
        </div>
      </div>
    </div>

    <!-- 添加字段按钮 -->
    <n-button class="add-field-btn" dashed block @click="addField">
      <template #icon>
        <n-icon><AddIcon /></n-icon>
      </template>
      添加筛选字段
    </n-button>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import {
  NInput,
  NInputNumber,
  NSelect,
  NSwitch,
  NButton,
  NIcon
} from 'naive-ui';
import {
  AddOutline as AddIcon,
  CloseOutline as CloseIcon,
  ChevronDownOutline as ChevronDownIcon,
  MenuOutline as MenuIcon
} from '@vicons/ionicons5';

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => []
  }
});

const emit = defineEmits(['update:modelValue']);

// 本地字段数据
const localFields = ref([]);

// 当前展开的字段索引
const activeFieldIndex = ref(-1);

// 字段类型选项
const fieldTypeOptions = [
  { label: '输入框', value: 'input' },
  { label: '多行文本', value: 'textarea' },
  { label: '选择器', value: 'select' },
  { label: '日期选择', value: 'date' },
  { label: '日期范围', value: 'daterange' },
  { label: '时间选择', value: 'time' },
  { label: '日期时间', value: 'datetime' },
  { label: '日期时间范围', value: 'datetimerange' },
  { label: '数字输入', value: 'number' },
  { label: '级联选择', value: 'cascader' },
  { label: '树形选择', value: 'tree-select' },
  { label: '单选组', value: 'radio' },
  { label: '多选组', value: 'checkbox' },
  { label: '开关', value: 'switch' }
];

// 字段类型标签映射
const fieldTypeLabels = {
  input: '输入',
  text: '文本',
  textarea: '多行',
  select: '选择',
  date: '日期',
  daterange: '日期范围',
  time: '时间',
  datetime: '日期时间',
  datetimerange: '日期时间范围',
  number: '数字',
  cascader: '级联',
  'tree-select': '树选',
  radio: '单选',
  checkbox: '多选',
  switch: '开关'
};

// 获取字段类型标签
const getFieldTypeLabel = (type) => {
  return fieldTypeLabels[type] || type || '输入';
};

// 获取字段类型徽章样式类
const getFieldTypeBadgeClass = (type) => {
  const classMap = {
    input: 'badge-input',
    text: 'badge-input',
    textarea: 'badge-input',
    select: 'badge-select',
    date: 'badge-date',
    daterange: 'badge-date',
    time: 'badge-time',
    datetime: 'badge-datetime',
    datetimerange: 'badge-datetime',
    number: 'badge-number',
    cascader: 'badge-cascader',
    'tree-select': 'badge-tree',
    radio: 'badge-radio',
    checkbox: 'badge-checkbox',
    switch: 'badge-switch'
  };
  return classMap[type] || 'badge-input';
};

// 监听外部值变化
watch(
  () => props.modelValue,
  (newVal) => {
    if (Array.isArray(newVal)) {
      localFields.value = JSON.parse(JSON.stringify(newVal));
    } else {
      localFields.value = [];
    }
  },
  { immediate: true, deep: true }
);

// 发送更新
const emitUpdate = () => {
  emit('update:modelValue', JSON.parse(JSON.stringify(localFields.value)));
};

// 切换字段展开状态
const toggleField = (index) => {
  activeFieldIndex.value = activeFieldIndex.value === index ? -1 : index;
};

// 添加字段
const addField = () => {
  const newField = {
    key: `field_${Date.now()}`,
    label: '新字段',
    type: 'input',
    placeholder: '请输入',
    clearable: true,
    disabled: false
  };
  localFields.value.push(newField);
  activeFieldIndex.value = localFields.value.length - 1;
  emitUpdate();
};

// 移除字段
const removeField = (index) => {
  localFields.value.splice(index, 1);
  if (activeFieldIndex.value >= localFields.value.length) {
    activeFieldIndex.value = localFields.value.length - 1;
  }
  emitUpdate();
};

// 处理类型变化
const handleTypeChange = (field) => {
  // 如果切换到选择类型，初始化 options
  if (['select', 'cascader', 'tree-select', 'radio', 'checkbox'].includes(field.type)) {
    if (!field.options) {
      field.options = [
        { label: '选项1', value: 'option1' },
        { label: '选项2', value: 'option2' }
      ];
    }
  }
  // 如果切换到多选组，初始化为数组
  if (field.type === 'checkbox') {
    field.multiple = true;
  }
  emitUpdate();
};

// 添加选项
const addOption = (field) => {
  if (!field.options) {
    field.options = [];
  }
  field.options.push({
    label: `选项${field.options.length + 1}`,
    value: `option${field.options.length + 1}`
  });
  emitUpdate();
};

// 移除选项
const removeOption = (field, optIndex) => {
  if (field.options) {
    field.options.splice(optIndex, 1);
    emitUpdate();
  }
};
</script>

<style scoped>
.field-config-editor {
  width: 100%;
}

.field-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.field-item {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  overflow: hidden;
  background: #fafafa;
  transition: all 0.2s ease;
}

.field-item:hover {
  border-color: #d1d5db;
}

.field-item-active {
  border-color: #3b82f6;
  background: white;
}

.field-item-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 10px;
  cursor: pointer;
  user-select: none;
}

.field-item-header:hover {
  background: rgba(0, 0, 0, 0.02);
}

.field-item-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.drag-handle {
  color: #9ca3af;
  cursor: grab;
}

.field-type-badge {
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 500;
  flex-shrink: 0;
}

.badge-input {
  background: #dbeafe;
  color: #1d4ed8;
}

.badge-select {
  background: #dcfce7;
  color: #15803d;
}

.badge-date {
  background: #fef3c7;
  color: #b45309;
}

.badge-number {
  background: #f3e8ff;
  color: #7c3aed;
}

.badge-cascader {
  background: #fce7f3;
  color: #be185d;
}

.badge-tree {
  background: #ccfbf1;
  color: #0d9488;
}

.badge-switch {
  background: #fee2e2;
  color: #dc2626;
}

.badge-time {
  background: #e0f2fe;
  color: #0369a1;
}

.badge-datetime {
  background: #fef9c3;
  color: #a16207;
}

.badge-radio {
  background: #ede9fe;
  color: #6d28d9;
}

.badge-checkbox {
  background: #d1fae5;
  color: #047857;
}

.field-label {
  font-size: 12px;
  color: #374151;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.field-item-actions {
  display: flex;
  align-items: center;
  gap: 4px;
}

.expand-icon {
  color: #9ca3af;
  transition: transform 0.2s ease;
}

.expand-icon.expanded {
  transform: rotate(180deg);
}

.field-item-content {
  padding: 12px;
  border-top: 1px solid #e5e7eb;
  background: white;
}

.config-row {
  margin-bottom: 12px;
}

.config-row:last-child {
  margin-bottom: 0;
}

.config-label {
  display: block;
  font-size: 11px;
  font-weight: 500;
  color: #6b7280;
  margin-bottom: 4px;
}

.config-row-inline {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.config-row-half {
  flex: 1;
}

.options-editor {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.option-input {
  flex: 1;
}

.add-field-btn {
  margin-top: 8px;
}

.w-full {
  width: 100%;
}
</style>
