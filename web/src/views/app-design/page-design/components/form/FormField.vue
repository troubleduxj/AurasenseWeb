<template>
  <div class="form-field" :class="{ 'field-disabled': isDisabled, 'field-readonly': isReadonly }">
    <!-- 输入类字段 -->
    <n-input
      v-if="field.type === 'input'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :readonly="isReadonly"
      :maxlength="field.props?.maxlength"
      :show-count="field.props?.showCount"
      :clearable="field.props?.clearable"
      @update:value="handleChange"
    >
      <template v-if="field.prefix" #prefix>{{ field.prefix }}</template>
      <template v-if="field.suffix" #suffix>{{ field.suffix }}</template>
    </n-input>

    <n-input
      v-else-if="field.type === 'textarea'"
      type="textarea"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :readonly="isReadonly"
      :rows="field.props?.rows || 3"
      :maxlength="field.props?.maxlength"
      :show-count="field.props?.showCount"
      @update:value="handleChange"
    />

    <n-input
      v-else-if="field.type === 'password'"
      type="password"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :readonly="isReadonly"
      show-password-on="click"
      @update:value="handleChange"
    />

    <n-input-number
      v-else-if="field.type === 'number'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :readonly="isReadonly"
      :min="field.props?.min"
      :max="field.props?.max"
      :step="field.props?.step"
      :precision="field.props?.precision"
      :show-button="field.props?.showButton !== false"
      style="width: 100%"
      @update:value="handleChange"
    />

    <!-- 选择类字段 -->
    <n-select
      v-else-if="field.type === 'select'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :options="fieldOptions"
      :multiple="field.props?.multiple"
      :clearable="field.props?.clearable !== false"
      :filterable="field.props?.filterable"
      :remote="field.dataSource?.remote"
      @update:value="handleChange"
    />

    <n-radio-group
      v-else-if="field.type === 'radio'"
      :value="value"
      :disabled="isDisabled"
      @update:value="handleChange"
    >
      <n-space>
        <n-radio
          v-for="option in fieldOptions"
          :key="option.value"
          :value="option.value"
          :disabled="option.disabled"
        >
          {{ option.label }}
        </n-radio>
      </n-space>
    </n-radio-group>

    <n-checkbox-group
      v-else-if="field.type === 'checkbox'"
      :value="value"
      :disabled="isDisabled"
      @update:value="handleChange"
    >
      <n-space>
        <n-checkbox
          v-for="option in fieldOptions"
          :key="option.value"
          :value="option.value"
          :disabled="option.disabled"
        >
          {{ option.label }}
        </n-checkbox>
      </n-space>
    </n-checkbox-group>

    <n-switch
      v-else-if="field.type === 'switch'"
      :value="value"
      :disabled="isDisabled"
      :checked-value="field.props?.checkedValue ?? true"
      :unchecked-value="field.props?.uncheckedValue ?? false"
      @update:value="handleChange"
    />

    <!-- 日期时间类字段 -->
    <n-date-picker
      v-else-if="field.type === 'date'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      type="date"
      :format="field.props?.format || 'yyyy-MM-dd'"
      :clearable="field.props?.clearable !== false"
      style="width: 100%"
      @update:value="handleChange"
    />

    <n-date-picker
      v-else-if="field.type === 'datetime'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      type="datetime"
      :format="field.props?.format || 'yyyy-MM-dd HH:mm:ss'"
      :clearable="field.props?.clearable !== false"
      style="width: 100%"
      @update:value="handleChange"
    />

    <n-date-picker
      v-else-if="field.type === 'daterange'"
      :value="value"
      :disabled="isDisabled"
      type="daterange"
      :format="field.props?.format || 'yyyy-MM-dd'"
      :clearable="field.props?.clearable !== false"
      style="width: 100%"
      @update:value="handleChange"
    />

    <n-time-picker
      v-else-if="field.type === 'time'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :format="field.props?.format || 'HH:mm:ss'"
      :clearable="field.props?.clearable !== false"
      style="width: 100%"
      @update:value="handleChange"
    />

    <n-time-picker
      v-else-if="field.type === 'timerange'"
      :value="value"
      :disabled="isDisabled"
      type="timerange"
      :format="field.props?.format || 'HH:mm:ss'"
      :clearable="field.props?.clearable !== false"
      style="width: 100%"
      @update:value="handleChange"
    />

    <!-- 高级选择类字段 -->
    <n-cascader
      v-else-if="field.type === 'cascader'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :options="fieldOptions"
      :clearable="field.props?.clearable !== false"
      :filterable="field.props?.filterable"
      :multiple="field.props?.multiple"
      :check-strategy="field.props?.checkStrategy || 'all'"
      style="width: 100%"
      @update:value="handleChange"
    />

    <n-tree-select
      v-else-if="field.type === 'tree-select'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :options="fieldOptions"
      :clearable="field.props?.clearable !== false"
      :filterable="field.props?.filterable"
      :multiple="field.props?.multiple"
      :checkable="field.props?.checkable"
      style="width: 100%"
      @update:value="handleChange"
    />

    <n-transfer
      v-else-if="field.type === 'transfer'"
      :value="value"
      :disabled="isDisabled"
      :options="fieldOptions"
      :filterable="field.props?.filterable"
      style="width: 100%"
      @update:value="handleChange"
    />

    <!-- 上传类字段 -->
    <n-upload
      v-else-if="field.type === 'upload'"
      :disabled="isDisabled"
      :action="field.props?.action || '/api/upload'"
      :accept="field.props?.accept"
      :max="field.props?.max"
      :multiple="field.props?.multiple"
      :list-type="field.props?.listType || 'text'"
      @change="handleUploadChange"
    >
      <n-button>选择文件</n-button>
    </n-upload>

    <n-upload
      v-else-if="field.type === 'image-upload'"
      :disabled="isDisabled"
      :action="field.props?.action || '/api/upload'"
      accept="image/*"
      :max="field.props?.max"
      :multiple="field.props?.multiple"
      list-type="image-card"
      @change="handleUploadChange"
    >
      点击上传
    </n-upload>

    <!-- 特殊字段 -->
    <n-color-picker
      v-else-if="field.type === 'color-picker'"
      :value="value"
      :disabled="isDisabled"
      :modes="field.props?.modes || ['hex']"
      :show-alpha="field.props?.showAlpha"
      @update:value="handleChange"
    />

    <n-rate
      v-else-if="field.type === 'rate'"
      :value="value"
      :disabled="isDisabled"
      :count="field.props?.count || 5"
      :allow-half="field.props?.allowHalf"
      @update:value="handleChange"
    />

    <n-slider
      v-else-if="field.type === 'slider'"
      :value="value"
      :disabled="isDisabled"
      :min="field.props?.min || 0"
      :max="field.props?.max || 100"
      :step="field.props?.step || 1"
      :range="field.props?.range"
      :marks="field.props?.marks"
      @update:value="handleChange"
    />

    <n-auto-complete
      v-else-if="field.type === 'auto-complete'"
      :value="value"
      :placeholder="field.placeholder"
      :disabled="isDisabled"
      :options="fieldOptions"
      :clearable="field.props?.clearable !== false"
      @update:value="handleChange"
    />

    <!-- 布局字段 -->
    <n-divider v-else-if="field.type === 'divider'" :title-placement="field.props?.titlePlacement">
      {{ field.label }}
    </n-divider>

    <n-h3 v-else-if="field.type === 'title'" style="margin: 0">
      {{ field.label }}
    </n-h3>

    <!-- 富文本 -->
    <div v-else-if="field.type === 'rich-text'" class="rich-text-wrapper">
      <n-input
        type="textarea"
        :value="value"
        :placeholder="field.placeholder"
        :disabled="isDisabled"
        :rows="6"
        @update:value="handleChange"
      />
      <p class="rich-text-tip">富文本编辑器（简化版）</p>
    </div>

    <!-- 代码编辑器 -->
    <div v-else-if="field.type === 'code-editor'" class="code-editor-wrapper">
      <n-input
        type="textarea"
        :value="value"
        :placeholder="field.placeholder"
        :disabled="isDisabled"
        :rows="8"
        style="font-family: monospace"
        @update:value="handleChange"
      />
    </div>

    <!-- 自定义组件 -->
    <div v-else-if="field.type === 'custom'" class="custom-field">
      <slot :field="field" :value="value" :onChange="handleChange">
        <n-input :value="value" :placeholder="field.placeholder" @update:value="handleChange" />
      </slot>
    </div>

    <!-- 未知类型 -->
    <div v-else class="unknown-field">
      <n-text type="warning">未知字段类型: {{ field.type }}</n-text>
    </div>

    <!-- 帮助文本 -->
    <div v-if="field.helpText" class="field-help">
      {{ field.helpText }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import {
  NInput,
  NInputNumber,
  NSelect,
  NRadioGroup,
  NRadio,
  NCheckboxGroup,
  NCheckbox,
  NSwitch,
  NDatePicker,
  NTimePicker,
  NCascader,
  NTreeSelect,
  NTransfer,
  NUpload,
  NColorPicker,
  NRate,
  NSlider,
  NAutoComplete,
  NDivider,
  NH3,
  NText,
  NSpace,
  NButton,
} from 'naive-ui';
import type { FormField, FieldState, FieldOption } from '../../types/form-schema';

const props = defineProps<{
  field: FormField;
  value: any;
  state?: FieldState;
  readonly?: boolean;
}>();

const emit = defineEmits<{
  (e: 'update:value', value: any): void;
}>();

// 计算是否禁用
const isDisabled = computed(() => {
  return props.field.disabled || props.state?.disabled || false;
});

// 计算是否只读
const isReadonly = computed(() => {
  return props.field.readonly || props.state?.readonly || props.readonly || false;
});

// 计算字段选项
const fieldOptions = computed(() => {
  // 优先使用状态中的选项（联动设置的）
  if (props.state?.options) {
    return props.state.options;
  }
  // 使用数据源中的静态选项
  if (props.field.dataSource?.options) {
    return props.field.dataSource.options;
  }
  return [];
});

// 处理值变化
function handleChange(newValue: any) {
  emit('update:value', newValue);
}

// 处理上传变化
function handleUploadChange(data: { fileList: any[] }) {
  const files = data.fileList.map(f => ({
    name: f.name,
    url: f.url || f.response?.url,
    status: f.status,
  }));
  emit('update:value', files);
}
</script>

<style scoped>
.form-field {
  width: 100%;
}

.field-disabled {
  opacity: 0.6;
}

.field-help {
  margin-top: 4px;
  font-size: 12px;
  color: var(--n-text-color-3);
}

.rich-text-wrapper {
  width: 100%;
}

.rich-text-tip {
  margin-top: 4px;
  font-size: 12px;
  color: var(--n-text-color-3);
}

.code-editor-wrapper {
  width: 100%;
}

.custom-field {
  width: 100%;
}

.unknown-field {
  padding: 8px;
  background: var(--n-warning-color-hover);
  border-radius: 4px;
}
</style>
