<template>
  <n-card class="filter-form-card" :bordered="bordered">
    <div class="filter-form-content" :class="{ 'filter-form-inline': layout === 'inline' }">
      <!-- 动态字段渲染 -->
      <div class="filter-fields" :class="fieldsLayoutClass">
        <div
          v-for="(field, index) in fields"
          :key="field.key || index"
          class="filter-field-item"
          :style="getFieldStyle(field)"
        >
          <label v-if="showLabels && field.label" class="filter-field-label" :style="labelStyle">
            {{ field.label }}
          </label>
          <div class="filter-field-control">
            <!-- 输入框 -->
            <n-input
              v-if="field.type === 'input' || field.type === 'text'"
              v-model:value="formData[field.key]"
              :placeholder="field.placeholder || `请输入${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :style="{ width: field.width || controlWidth }"
              @keypress.enter="handleQuery"
            />

            <!-- 选择器 -->
            <n-select
              v-else-if="field.type === 'select'"
              v-model:value="formData[field.key]"
              :options="field.options || []"
              :placeholder="field.placeholder || `请选择${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :multiple="field.multiple"
              :style="{ width: field.width || controlWidth }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 日期选择器 -->
            <n-date-picker
              v-else-if="field.type === 'date'"
              v-model:value="formData[field.key]"
              type="date"
              :placeholder="field.placeholder || `请选择${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :style="{ width: field.width || controlWidth }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 日期范围选择器 -->
            <n-date-picker
              v-else-if="field.type === 'daterange'"
              v-model:value="formData[field.key]"
              type="daterange"
              :placeholder="field.placeholder || ['开始日期', '结束日期']"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :style="{ width: field.width || '240px' }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 数字输入框 -->
            <n-input-number
              v-else-if="field.type === 'number'"
              v-model:value="formData[field.key]"
              :placeholder="field.placeholder || `请输入${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :min="field.min"
              :max="field.max"
              :step="field.step"
              :style="{ width: field.width || controlWidth }"
              @keypress.enter="handleQuery"
            />

            <!-- 级联选择器 -->
            <n-cascader
              v-else-if="field.type === 'cascader'"
              v-model:value="formData[field.key]"
              :options="field.options || []"
              :placeholder="field.placeholder || `请选择${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :check-strategy="field.checkStrategy || 'child'"
              :style="{ width: field.width || controlWidth }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 树形选择器 -->
            <n-tree-select
              v-else-if="field.type === 'tree-select'"
              v-model:value="formData[field.key]"
              :options="field.options || []"
              :placeholder="field.placeholder || `请选择${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :multiple="field.multiple"
              :style="{ width: field.width || controlWidth }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 开关 -->
            <n-switch
              v-else-if="field.type === 'switch'"
              v-model:value="formData[field.key]"
              :disabled="field.disabled"
              @update:value="handleFieldChange(field)"
            />

            <!-- 时间选择器 -->
            <n-time-picker
              v-else-if="field.type === 'time'"
              v-model:value="formData[field.key]"
              :placeholder="field.placeholder || `请选择${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :format="field.format || 'HH:mm:ss'"
              :style="{ width: field.width || controlWidth }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 日期时间选择器 -->
            <n-date-picker
              v-else-if="field.type === 'datetime'"
              v-model:value="formData[field.key]"
              type="datetime"
              :placeholder="field.placeholder || `请选择${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :style="{ width: field.width || '200px' }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 日期时间范围选择器 -->
            <n-date-picker
              v-else-if="field.type === 'datetimerange'"
              v-model:value="formData[field.key]"
              type="datetimerange"
              :placeholder="field.placeholder || ['开始时间', '结束时间']"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :style="{ width: field.width || '340px' }"
              @update:value="handleFieldChange(field)"
            />

            <!-- 单选组 -->
            <n-radio-group
              v-else-if="field.type === 'radio'"
              v-model:value="formData[field.key]"
              :disabled="field.disabled"
              @update:value="handleFieldChange(field)"
            >
              <n-space>
                <n-radio
                  v-for="option in (field.options || [])"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </n-radio>
              </n-space>
            </n-radio-group>

            <!-- 多选组 -->
            <n-checkbox-group
              v-else-if="field.type === 'checkbox'"
              v-model:value="formData[field.key]"
              :disabled="field.disabled"
              @update:value="handleFieldChange(field)"
            >
              <n-space>
                <n-checkbox
                  v-for="option in (field.options || [])"
                  :key="option.value"
                  :value="option.value"
                >
                  {{ option.label }}
                </n-checkbox>
              </n-space>
            </n-checkbox-group>

            <!-- 多行文本 -->
            <n-input
              v-else-if="field.type === 'textarea'"
              v-model:value="formData[field.key]"
              type="textarea"
              :placeholder="field.placeholder || `请输入${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :rows="field.rows || 3"
              :style="{ width: field.width || '100%' }"
            />

            <!-- 默认输入框 -->
            <n-input
              v-else
              v-model:value="formData[field.key]"
              :placeholder="field.placeholder || `请输入${field.label || ''}`"
              :clearable="field.clearable !== false"
              :disabled="field.disabled"
              :style="{ width: field.width || controlWidth }"
              @keypress.enter="handleQuery"
            />
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div v-if="showButtons" class="filter-actions" :class="actionsLayoutClass">
        <n-button
          :type="queryButtonType"
          :size="buttonSize"
          @click="handleQuery"
        >
          <template #icon>
            <Icon :icon="queryIcon" />
          </template>
          {{ queryText }}
        </n-button>
        <n-button
          v-if="showReset"
          :size="buttonSize"
          @click="handleReset"
        >
          <template #icon>
            <Icon :icon="resetIcon" />
          </template>
          {{ resetText }}
        </n-button>
        <!-- 自定义按钮插槽 -->
        <slot name="extra-buttons"></slot>
      </div>
    </div>
  </n-card>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue';
import {
  NCard,
  NInput,
  NSelect,
  NDatePicker,
  NInputNumber,
  NCascader,
  NTreeSelect,
  NSwitch,
  NButton,
  NTimePicker,
  NRadioGroup,
  NRadio,
  NCheckboxGroup,
  NCheckbox,
  NSpace
} from 'naive-ui';
import { Icon } from '@iconify/vue';

const props = defineProps({
  // 字段配置数组
  fields: {
    type: Array,
    default: () => []
  },
  // 初始值
  modelValue: {
    type: Object,
    default: () => ({})
  },
  // 布局方式: inline | vertical
  layout: {
    type: String,
    default: 'inline',
    validator: (value) => ['inline', 'vertical'].includes(value)
  },
  // 是否显示标签
  showLabels: {
    type: Boolean,
    default: true
  },
  // 标签宽度
  labelWidth: {
    type: [Number, String],
    default: 70
  },
  // 控件默认宽度
  controlWidth: {
    type: String,
    default: '180px'
  },
  // 字段间距
  fieldGap: {
    type: [Number, String],
    default: 16
  },
  // 是否显示边框
  bordered: {
    type: Boolean,
    default: false
  },
  // 是否显示按钮
  showButtons: {
    type: Boolean,
    default: true
  },
  // 是否显示重置按钮
  showReset: {
    type: Boolean,
    default: true
  },
  // 查询按钮文本
  queryText: {
    type: String,
    default: '查询'
  },
  // 重置按钮文本
  resetText: {
    type: String,
    default: '重置'
  },
  // 查询按钮类型
  queryButtonType: {
    type: String,
    default: 'primary'
  },
  // 按钮大小
  buttonSize: {
    type: String,
    default: 'medium'
  },
  // 查询图标
  queryIcon: {
    type: String,
    default: 'material-symbols:search'
  },
  // 重置图标
  resetIcon: {
    type: String,
    default: 'material-symbols:refresh'
  },
  // 按钮位置: right | bottom
  buttonPosition: {
    type: String,
    default: 'right',
    validator: (value) => ['right', 'bottom'].includes(value)
  }
});

const emit = defineEmits(['update:modelValue', 'query', 'reset', 'field-change']);

// 表单数据
const formData = ref({});

// 初始化表单数据
const initFormData = () => {
  const data = { ...props.modelValue };
  props.fields.forEach(field => {
    if (field.key && data[field.key] === undefined) {
      data[field.key] = field.defaultValue ?? null;
    }
  });
  formData.value = data;
};

// 监听 modelValue 变化
watch(
  () => props.modelValue,
  (newVal) => {
    formData.value = { ...newVal };
  },
  { deep: true }
);

// 监听 formData 变化，同步到父组件
watch(
  formData,
  (newVal) => {
    emit('update:modelValue', { ...newVal });
  },
  { deep: true }
);

// 监听 fields 变化，重新初始化
watch(
  () => props.fields,
  () => {
    initFormData();
  },
  { deep: true }
);

// 标签样式
const labelStyle = computed(() => {
  const width = typeof props.labelWidth === 'number' 
    ? `${props.labelWidth}px` 
    : props.labelWidth;
  return { width, minWidth: width };
});

// 字段布局类
const fieldsLayoutClass = computed(() => {
  return {
    'fields-inline': props.layout === 'inline',
    'fields-vertical': props.layout === 'vertical'
  };
});

// 按钮布局类
const actionsLayoutClass = computed(() => {
  return {
    'actions-right': props.buttonPosition === 'right' && props.layout === 'inline',
    'actions-bottom': props.buttonPosition === 'bottom' || props.layout === 'vertical'
  };
});

// 获取字段样式
const getFieldStyle = (field) => {
  const gap = typeof props.fieldGap === 'number' 
    ? `${props.fieldGap}px` 
    : props.fieldGap;
  return {
    marginRight: props.layout === 'inline' ? gap : '0',
    marginBottom: props.layout === 'vertical' ? gap : '0'
  };
};

// 查询处理
const handleQuery = () => {
  emit('query', { ...formData.value });
};

// 重置处理
const handleReset = () => {
  const resetData = {};
  props.fields.forEach(field => {
    if (field.key) {
      resetData[field.key] = field.defaultValue ?? null;
    }
  });
  formData.value = resetData;
  emit('reset', { ...resetData });
};

// 字段变化处理
const handleFieldChange = (field) => {
  emit('field-change', {
    field: field.key,
    value: formData.value[field.key],
    formData: { ...formData.value }
  });
};

// 组件挂载时初始化
onMounted(() => {
  initFormData();
});

// 暴露方法给父组件
defineExpose({
  getFormData: () => ({ ...formData.value }),
  setFormData: (data) => { formData.value = { ...data }; },
  resetForm: handleReset,
  query: handleQuery
});
</script>

<style scoped>
.filter-form-card {
  border-radius: 12px;
  overflow: hidden;
  background: white;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.filter-form-card :deep(.n-card__content) {
  padding: 16px 20px;
}

.filter-form-content {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
}

.filter-form-inline {
  flex-direction: row;
  align-items: center;
}

.filter-fields {
  display: flex;
  flex: 1;
  min-width: 0;
}

.fields-inline {
  flex-direction: row;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.fields-vertical {
  flex-direction: column;
  gap: 16px;
}

.filter-field-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.fields-vertical .filter-field-item {
  width: 100%;
}

.filter-field-label {
  font-size: 14px;
  color: #333;
  text-align: right;
  flex-shrink: 0;
  white-space: nowrap;
}

.filter-field-control {
  flex: 1;
  min-width: 0;
}

.filter-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.actions-right {
  margin-left: 20px;
}

.actions-bottom {
  width: 100%;
  margin-top: 16px;
  justify-content: flex-start;
}

/* 响应式调整 */
@media (max-width: 768px) {
  .filter-form-content {
    flex-direction: column;
  }

  .filter-fields {
    width: 100%;
  }

  .fields-inline {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-field-item {
    width: 100%;
  }

  .filter-actions {
    width: 100%;
    margin-left: 0;
    margin-top: 16px;
    justify-content: center;
  }
}

/* 深色模式支持 */
.dark .filter-form-card {
  background: #1f1f1f;
}

.dark .filter-field-label {
  color: #ccc;
}
</style>
