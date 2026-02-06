<template>
  <div class="form-designer" :class="{ 'preview-mode': isPreview }">
    <!-- 左侧字段库 -->
    <div v-if="!isPreview" class="field-library">
      <div class="library-header">
        <span>字段库</span>
      </div>
      <n-collapse default-expanded-names="basic" accordion>
        <n-collapse-item
          v-for="category in fieldCategories"
          :key="category.name"
          :title="category.label"
          :name="category.name"
        >
          <div class="field-list">
            <div
              v-for="field in category.fields"
              :key="field.type"
              class="field-item"
              draggable="true"
              @dragstart="handleFieldDragStart($event, field.type)"
              @dragend="handleFieldDragEnd"
            >
              <n-icon :component="getFieldIcon(field.icon)" size="16" />
              <span>{{ field.label }}</span>
            </div>
          </div>
        </n-collapse-item>
      </n-collapse>
    </div>

    <!-- 中间表单画布 -->
    <div class="form-canvas">
      <div class="canvas-header">
        <div class="canvas-title">
          <n-input
            v-if="!isPreview"
            v-model:value="schema.name"
            size="small"
            placeholder="表单名称"
            style="width: 200px"
          />
          <span v-else>{{ schema.name }}</span>
        </div>
        <div class="canvas-actions">
          <n-button-group size="small">
            <n-button :disabled="!canUndo" @click="undo">
              <template #icon><n-icon :component="UndoOutlined" /></template>
            </n-button>
            <n-button :disabled="!canRedo" @click="redo">
              <template #icon><n-icon :component="RedoOutlined" /></template>
            </n-button>
          </n-button-group>
          <n-button size="small" :type="isPreview ? 'primary' : 'default'" @click="togglePreview">
            <template #icon><n-icon :component="isPreview ? EditOutlined : EyeOutlined" /></template>
            {{ isPreview ? '编辑' : '预览' }}
          </n-button>
        </div>
      </div>

      <div
        class="canvas-content"
        @dragover.prevent="handleCanvasDragOver"
        @drop="handleCanvasDrop"
      >
        <n-form
          ref="formRef"
          :model="formData"
          :rules="formRules"
          :label-width="schema.labelWidth"
          :label-placement="schema.labelPlacement"
          :show-require-mark="schema.showRequireMark"
        >
          <n-grid :cols="schema.cols" :x-gap="schema.xGap" :y-gap="schema.yGap">
            <n-form-item-gi
              v-for="field in visibleFields"
              :key="field.id"
              :span="field.span || 24"
              :label="field.label"
              :path="field.name"
              :class="{ 
                'field-selected': selectedFieldId === field.id && !isPreview,
                'field-dragging': draggingFieldType !== null
              }"
              @click.stop="!isPreview && selectField(field.id)"
            >
              <FormField
                :field="field"
                :value="formData[field.name]"
                :state="fieldStates[field.id]"
                :readonly="isPreview ? false : true"
                @update:value="setFieldValue(field.name, $event)"
              />
              
              <!-- 编辑模式下的操作按钮 -->
              <div v-if="!isPreview && selectedFieldId === field.id" class="field-actions">
                <n-button text size="tiny" @click.stop="duplicateField(field.id)">
                  <n-icon :component="CopyOutlined" />
                </n-button>
                <n-button text size="tiny" type="error" @click.stop="removeField(field.id)">
                  <n-icon :component="DeleteOutlined" />
                </n-button>
              </div>
            </n-form-item-gi>
          </n-grid>

          <!-- 空状态 -->
          <div v-if="sortedFields.length === 0" class="empty-canvas">
            <n-icon :component="InboxOutlined" size="48" />
            <p>拖拽左侧字段到此处</p>
          </div>

          <!-- 表单动作按钮 -->
          <div v-if="schema.actions.length > 0" class="form-actions">
            <n-space>
              <n-button
                v-for="action in sortedActions"
                :key="action.id"
                :type="action.buttonType"
                :disabled="action.disabled"
                :loading="action.loading"
                @click="handleFormAction(action)"
              >
                {{ action.text }}
              </n-button>
            </n-space>
          </div>
        </n-form>
      </div>
    </div>

    <!-- 右侧属性面板 -->
    <div v-if="!isPreview" class="property-panel">
      <n-tabs type="line" size="small">
        <n-tab-pane name="field" tab="字段属性">
          <div v-if="selectedField" class="property-content">
            <n-form label-placement="top" size="small">
              <n-form-item label="字段名称">
                <n-input v-model:value="selectedField.name" placeholder="字段名称" />
              </n-form-item>
              <n-form-item label="标签">
                <n-input v-model:value="selectedField.label" placeholder="标签" />
              </n-form-item>
              <n-form-item label="占位符">
                <n-input v-model:value="selectedField.placeholder" placeholder="占位符" />
              </n-form-item>
              <n-form-item label="默认值">
                <n-input v-model:value="selectedField.defaultValue" placeholder="默认值" />
              </n-form-item>
              <n-form-item label="栅格占比">
                <n-slider v-model:value="selectedField.span" :min="1" :max="24" :step="1" />
              </n-form-item>
              <n-form-item label="状态">
                <n-space vertical>
                  <n-checkbox v-model:checked="selectedField.required">必填</n-checkbox>
                  <n-checkbox v-model:checked="selectedField.disabled">禁用</n-checkbox>
                  <n-checkbox v-model:checked="selectedField.hidden">隐藏</n-checkbox>
                  <n-checkbox v-model:checked="selectedField.readonly">只读</n-checkbox>
                </n-space>
              </n-form-item>
              <n-form-item label="帮助文本">
                <n-input v-model:value="selectedField.helpText" type="textarea" :rows="2" />
              </n-form-item>
            </n-form>
          </div>
          <div v-else class="empty-property">
            <p>请选择一个字段</p>
          </div>
        </n-tab-pane>

        <n-tab-pane name="rules" tab="验证规则">
          <div v-if="selectedField" class="property-content">
            <FormValidator
              :field="selectedField"
              @add-rule="addFieldRule(selectedField.id, $event)"
              @update-rule="updateFieldRule(selectedField.id, $event.index, $event.rule)"
              @remove-rule="removeFieldRule(selectedField.id, $event)"
            />
          </div>
          <div v-else class="empty-property">
            <p>请选择一个字段</p>
          </div>
        </n-tab-pane>

        <n-tab-pane name="linkage" tab="联动规则">
          <div v-if="selectedField" class="property-content">
            <FieldLinkageEditor
              :field="selectedField"
              :fields="sortedFields"
              @add="addFieldLinkage(selectedField.id, $event)"
              @update="updateFieldLinkage(selectedField.id, $event.id, $event.updates)"
              @remove="removeFieldLinkage(selectedField.id, $event)"
            />
          </div>
          <div v-else class="empty-property">
            <p>请选择一个字段</p>
          </div>
        </n-tab-pane>

        <n-tab-pane name="form" tab="表单设置">
          <div class="property-content">
            <n-form label-placement="top" size="small">
              <n-form-item label="布局方式">
                <n-radio-group v-model:value="schema.layout">
                  <n-radio value="horizontal">水平</n-radio>
                  <n-radio value="vertical">垂直</n-radio>
                  <n-radio value="inline">行内</n-radio>
                </n-radio-group>
              </n-form-item>
              <n-form-item label="标签宽度">
                <n-input-number v-model:value="schema.labelWidth" :min="0" :max="300" />
              </n-form-item>
              <n-form-item label="标签位置">
                <n-radio-group v-model:value="schema.labelPlacement">
                  <n-radio value="left">左侧</n-radio>
                  <n-radio value="top">顶部</n-radio>
                </n-radio-group>
              </n-form-item>
              <n-form-item label="栅格列数">
                <n-input-number v-model:value="schema.cols" :min="1" :max="24" />
              </n-form-item>
              <n-form-item label="列间距">
                <n-input-number v-model:value="schema.xGap" :min="0" :max="48" />
              </n-form-item>
              <n-form-item label="行间距">
                <n-input-number v-model:value="schema.yGap" :min="0" :max="48" />
              </n-form-item>
              <n-form-item>
                <n-checkbox v-model:checked="schema.showRequireMark">显示必填标记</n-checkbox>
              </n-form-item>
            </n-form>
          </div>
        </n-tab-pane>
      </n-tabs>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue';
import { NForm, NFormItem, NFormItemGi, NGrid, NInput, NInputNumber, NButton, NButtonGroup, NIcon, NCollapse, NCollapseItem, NTabs, NTabPane, NRadioGroup, NRadio, NCheckbox, NSlider, NSpace } from 'naive-ui';
import {
  UndoOutlined,
  RedoOutlined,
  EditOutlined,
  EyeOutlined,
  CopyOutlined,
  DeleteOutlined,
  InboxOutlined,
  FormOutlined,
  EditFilled,
  FileTextOutlined,
  NumberOutlined,
  LockOutlined,
  DownOutlined,
  CheckCircleOutlined,
  CheckSquareOutlined,
  SwapOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
  ApartmentOutlined,
  ClusterOutlined,
  UploadOutlined,
  PictureOutlined,
  BgColorsOutlined,
  StarOutlined,
  ControlOutlined,
  SearchOutlined,
  LineOutlined,
  FontSizeOutlined,
  AppstoreOutlined,
  LayoutOutlined,
} from '@vicons/antd';
import FormField from './FormField.vue';
import FormValidator from './FormValidator.vue';
import FieldLinkageEditor from './FieldLinkageEditor.vue';
import { useFormDesigner } from '../../composables/useFormDesigner';
import { FIELD_CATEGORIES } from '../../types/form-schema';
import type { FormFieldType, FormAction, FormSchema } from '../../types/form-schema';

const props = defineProps<{
  modelValue?: FormSchema;
}>();

const emit = defineEmits<{
  (e: 'update:modelValue', value: FormSchema): void;
  (e: 'submit', data: Record<string, any>): void;
  (e: 'reset'): void;
}>();

const {
  schema,
  selectedFieldId,
  selectedField,
  draggingFieldType,
  formData,
  fieldStates,
  formRules,
  isPreview,
  sortedFields,
  visibleFields,
  canUndo,
  canRedo,
  addField,
  updateField,
  removeField,
  duplicateField,
  selectField,
  addFieldRule,
  updateFieldRule,
  removeFieldRule,
  addFieldLinkage,
  updateFieldLinkage,
  removeFieldLinkage,
  setFieldValue,
  resetForm,
  validateForm,
  loadSchema,
  exportSchema,
  undo,
  redo,
  togglePreview,
  startDragField,
  endDragField,
} = useFormDesigner();

const formRef = ref();
const fieldCategories = FIELD_CATEGORIES;

// 排序后的动作按钮
const sortedActions = computed(() => {
  return [...schema.value.actions].sort((a, b) => a.order - b.order);
});

// 图标映射
const iconMap: Record<string, any> = {
  FormOutlined,
  EditOutlined: EditFilled,
  FileTextOutlined,
  NumberOutlined,
  LockOutlined,
  DownOutlined,
  CheckCircleOutlined,
  CheckSquareOutlined,
  SwapOutlined,
  CalendarOutlined,
  ClockCircleOutlined,
  ApartmentOutlined,
  ClusterOutlined,
  UploadOutlined,
  PictureOutlined,
  BgColorsOutlined,
  StarOutlined,
  ControlOutlined,
  SearchOutlined,
  LineOutlined,
  FontSizeOutlined,
  AppstoreOutlined,
  LayoutOutlined,
};

function getFieldIcon(iconName: string) {
  return iconMap[iconName] || FormOutlined;
}

// 拖拽处理
function handleFieldDragStart(event: DragEvent, type: FormFieldType) {
  if (event.dataTransfer) {
    event.dataTransfer.setData('fieldType', type);
    event.dataTransfer.effectAllowed = 'copy';
  }
  startDragField(type);
}

function handleFieldDragEnd() {
  endDragField();
}

function handleCanvasDragOver(event: DragEvent) {
  if (event.dataTransfer) {
    event.dataTransfer.dropEffect = 'copy';
  }
}

function handleCanvasDrop(event: DragEvent) {
  const fieldType = event.dataTransfer?.getData('fieldType') as FormFieldType;
  if (fieldType) {
    addField(fieldType);
  }
  endDragField();
}

// 表单动作处理
async function handleFormAction(action: FormAction) {
  switch (action.type) {
    case 'submit':
      const valid = await validateForm();
      if (valid) {
        emit('submit', { ...formData });
      }
      break;
    case 'reset':
      resetForm();
      emit('reset');
      break;
    case 'cancel':
      // 可以触发取消事件
      break;
    case 'custom':
      if (action.handler) {
        try {
          const fn = new Function('formData', 'schema', action.handler);
          fn(formData, schema.value);
        } catch (e) {
          console.error('Custom action error:', e);
        }
      }
      break;
  }
}

// 监听外部传入的schema
watch(() => props.modelValue, (newSchema) => {
  if (newSchema) {
    loadSchema(newSchema);
  }
}, { immediate: true });

// 监听schema变化，向外发送
watch(schema, (newSchema) => {
  emit('update:modelValue', exportSchema());
}, { deep: true });

// 暴露方法
defineExpose({
  getFormData: () => ({ ...formData }),
  setFormData: (data: Record<string, any>) => {
    Object.assign(formData, data);
  },
  validateForm,
  resetForm,
  exportSchema,
  loadSchema,
});
</script>

<style scoped>
.form-designer {
  display: flex;
  height: 100%;
  min-height: 500px;
  background: var(--n-color);
  border: 1px solid var(--n-border-color);
  border-radius: 4px;
  overflow: hidden;
}

.field-library {
  width: 220px;
  border-right: 1px solid var(--n-border-color);
  background: var(--n-color-modal);
  overflow-y: auto;
}

.library-header {
  padding: 12px 16px;
  font-weight: 500;
  border-bottom: 1px solid var(--n-border-color);
}

.field-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
  padding: 8px;
}

.field-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 8px;
  border: 1px solid var(--n-border-color);
  border-radius: 4px;
  cursor: grab;
  transition: all 0.2s;
  font-size: 12px;
}

.field-item:hover {
  border-color: var(--n-primary-color);
  background: var(--n-primary-color-hover);
}

.field-item:active {
  cursor: grabbing;
}

.form-canvas {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.canvas-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid var(--n-border-color);
  background: var(--n-color-modal);
}

.canvas-title {
  font-weight: 500;
}

.canvas-actions {
  display: flex;
  gap: 8px;
}

.canvas-content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
}

.empty-canvas {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 48px;
  color: var(--n-text-color-3);
}

.form-actions {
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--n-border-color);
}

.property-panel {
  width: 300px;
  border-left: 1px solid var(--n-border-color);
  background: var(--n-color-modal);
  overflow-y: auto;
}

.property-content {
  padding: 16px;
}

.empty-property {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px;
  color: var(--n-text-color-3);
}

/* 字段选中状态 */
:deep(.field-selected) {
  position: relative;
  outline: 2px solid var(--n-primary-color);
  outline-offset: 4px;
  border-radius: 4px;
}

.field-actions {
  position: absolute;
  top: -24px;
  right: 0;
  display: flex;
  gap: 4px;
  background: var(--n-color);
  padding: 2px 4px;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 拖拽状态 */
.field-dragging {
  pointer-events: none;
}

/* 预览模式 */
.preview-mode .form-canvas {
  max-width: 800px;
  margin: 0 auto;
}
</style>
