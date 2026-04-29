<script setup lang="ts">
import { computed, ref } from 'vue'
import { 
  NForm, 
  NFormItem, 
  NSelect, 
  NCheckbox,
  NCheckboxGroup,
  NSpace,
  NText,
  NButton,
  NIcon,
  NCard,
} from 'naive-ui'
import { ReorderThreeOutline, TrashOutline } from '@vicons/ionicons5'
import IconPicker from '@/components/icon/IconPicker.vue'
import SectionHeader from '@/components/common/SectionHeader.vue'
import type { DisplaySettingsData, SelectOption } from '../useDeviceTypeEditor'

interface Props {
  displaySettings: DisplaySettingsData
  displayOptions: SelectOption[]
}

interface Emits {
  (e: 'update:displaySettings', value: DisplaySettingsData): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

const form = computed(() => props.displaySettings)

// 卡片颜色主题选项
const colorThemeOptions = [
  { label: '蓝色 (Blue)', value: 'blue', color: '#3b82f6' },
  { label: '橙色 (Orange)', value: 'orange', color: '#f97316' },
  { label: '紫色 (Purple)', value: 'purple', color: '#a855f7' },
  { label: '青色 (Teal)', value: 'teal', color: '#14b8a6' },
  { label: '靛蓝 (Indigo)', value: 'indigo', color: '#6366f1' },
  { label: '灰色 (Gray)', value: 'gray', color: '#6b7280' },
  { label: '红色 (Red)', value: 'red', color: '#ef4444' },
  { label: '石板 (Slate)', value: 'slate', color: '#64748b' },
  { label: '粉色 (Pink)', value: 'pink', color: '#ec4899' },
  { label: '青蓝 (Cyan)', value: 'cyan', color: '#06b6d4' },
  { label: '青柠 (Lime)', value: 'lime', color: '#84cc16' },
]

// 监测指标选择（最多4个）
const selectedMonitoringFields = computed({
  get: () => {
    const fields = form.value.monitoring_fields || []
    return Array.isArray(fields) ? fields : []
  },
  set: (val: string[]) => {
    // 限制最多选择4个
    const limited = val.slice(0, 4)
    updateField('monitoring_fields', limited)
  }
})

// 拖拽相关
const draggedIndex = ref<number | null>(null)

// 获取已选择指标的详细信息（用于排序显示）
const selectedFieldsWithLabels = computed(() => {
  return selectedMonitoringFields.value.map(fieldValue => {
    const option = props.displayOptions.find(opt => opt.value === fieldValue)
    return {
      value: fieldValue,
      label: option?.label || fieldValue
    }
  })
})

function updateField<K extends keyof DisplaySettingsData>(key: K, value: DisplaySettingsData[K]) {
  emit('update:displaySettings', { ...props.displaySettings, [key]: value })
}

// 拖拽开始
function handleDragStart(index: number) {
  draggedIndex.value = index
}

// 拖拽结束
function handleDragEnd() {
  draggedIndex.value = null
}

// 拖拽经过
function handleDragOver(e: DragEvent) {
  e.preventDefault()
}

// 放置
function handleDrop(targetIndex: number) {
  if (draggedIndex.value === null || draggedIndex.value === targetIndex) {
    return
  }

  const newFields = [...selectedMonitoringFields.value]
  const [removed] = newFields.splice(draggedIndex.value, 1)
  newFields.splice(targetIndex, 0, removed)
  
  selectedMonitoringFields.value = newFields
  draggedIndex.value = null
}

// 删除指标
function removeField(index: number) {
  const newFields = [...selectedMonitoringFields.value]
  newFields.splice(index, 1)
  selectedMonitoringFields.value = newFields
}

// 上移
function moveUp(index: number) {
  if (index === 0) return
  const newFields = [...selectedMonitoringFields.value]
  ;[newFields[index - 1], newFields[index]] = [newFields[index], newFields[index - 1]]
  selectedMonitoringFields.value = newFields
}

// 下移
function moveDown(index: number) {
  if (index === selectedMonitoringFields.value.length - 1) return
  const newFields = [...selectedMonitoringFields.value]
  ;[newFields[index], newFields[index + 1]] = [newFields[index + 1], newFields[index]]
  selectedMonitoringFields.value = newFields
}
</script>

<template>
  <div>
    <SectionHeader
      title="外观设置"
      icon="material-symbols:palette-outline"
    />
    
    <NForm
      label-placement="left"
      label-align="left"
      :label-width="120"
      :model="form"
      class="mb-6"
    >
      <NFormItem label="分类图标" path="icon">
        <IconPicker
          :value="form.icon"
          @update:value="(v: string) => updateField('icon', v)"
        />
      </NFormItem>

      <NFormItem label="卡片颜色主题" path="card_color_theme">
        <NSelect
          :value="form.card_color_theme || 'blue'"
          placeholder="选择卡片显示的颜色主题"
          :options="colorThemeOptions"
          @update:value="(v: string) => updateField('card_color_theme', v)"
        >
          <template #default="{ option }">
            <div class="color-option">
              <div 
                class="color-preview" 
                :style="{ background: option.color }"
              ></div>
              <span>{{ option.label }}</span>
            </div>
          </template>
        </NSelect>
        <template #feedback>
          <NText depth="3" style="font-size: 12px;">
            此颜色将应用于设备类型卡片的装饰条和图标背景
          </NText>
        </template>
      </NFormItem>
    </NForm>

    <SectionHeader
      title="监测设置"
      icon="material-symbols:monitoring-outline"
    />
    
    <NForm
      label-placement="left"
      label-align="left"
      :label-width="120"
      :model="form"
    >
      <NFormItem 
        label="默认显示指标" 
        path="default_display_field"
      >
        <NSelect
          :value="form.default_display_field"
          placeholder="选择默认显示的主要指标"
          :options="(displayOptions as any)"
          clearable
          filterable
          @update:value="(v: string | null) => updateField('default_display_field', v)"
        />
        <template #feedback>
          <NText depth="3" style="font-size: 12px;">
            此指标将在设备卡片上作为主要数据显示（仅显示标记为 MON 的字段）
          </NText>
        </template>
      </NFormItem>

      <NFormItem 
        label="卡片显示指标" 
        path="monitoring_fields"
      >
        <div style="width: 100%;">
          <!-- 已选择的指标（可排序） -->
          <div v-if="selectedFieldsWithLabels.length > 0" class="selected-fields-container">
            <div class="section-title">
              <NText strong>已选择的指标（拖拽调整顺序）</NText>
              <NText depth="3" style="font-size: 12px; margin-left: 8px;">
                {{ selectedMonitoringFields.length }} / 4
              </NText>
            </div>
            
            <div class="sortable-list">
              <div
                v-for="(field, index) in selectedFieldsWithLabels"
                :key="field.value"
                class="sortable-item"
                :class="{ 'dragging': draggedIndex === index }"
                draggable="true"
                @dragstart="handleDragStart(index)"
                @dragend="handleDragEnd"
                @dragover="handleDragOver"
                @drop="handleDrop(index)"
              >
                <div class="item-content">
                  <div class="drag-handle">
                    <NIcon size="18" :component="ReorderThreeOutline" />
                  </div>
                  <div class="order-badge">{{ index + 1 }}</div>
                  <div class="field-label">{{ field.label }}</div>
                  <div class="item-actions">
                    <NButton
                      text
                      size="small"
                      :disabled="index === 0"
                      @click="moveUp(index)"
                    >
                      ↑
                    </NButton>
                    <NButton
                      text
                      size="small"
                      :disabled="index === selectedFieldsWithLabels.length - 1"
                      @click="moveDown(index)"
                    >
                      ↓
                    </NButton>
                    <NButton
                      text
                      type="error"
                      size="small"
                      @click="removeField(index)"
                    >
                      <template #icon>
                        <NIcon :component="TrashOutline" />
                      </template>
                    </NButton>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 可选择的指标 -->
          <div class="available-fields-container" style="margin-top: 16px;">
            <div class="section-title">
              <NText strong>可选择的指标</NText>
            </div>
            <NCheckboxGroup v-model:value="selectedMonitoringFields">
              <NSpace vertical>
                <NCheckbox
                  v-for="option in displayOptions"
                  :key="option.value"
                  :value="option.value"
                  :label="option.label"
                  :disabled="selectedMonitoringFields.length >= 4 && !selectedMonitoringFields.includes(option.value)"
                />
              </NSpace>
            </NCheckboxGroup>
          </div>
        </div>
        <template #feedback>
          <NText depth="3" style="font-size: 12px;">
            最多选择4个指标，拖拽调整显示顺序。顺序决定了指标在设备卡片上的显示位置。
          </NText>
        </template>
      </NFormItem>
    </NForm>
  </div>
</template>

<style scoped>
.color-option {
  display: flex;
  align-items: center;
  gap: 10px;
}

.color-preview {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  border: 2px solid #fff;
  outline: 1px solid #e5e7eb;
}

.selected-fields-container {
  margin-bottom: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e5e7eb;
}

.sortable-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.sortable-item {
  background: #f9fafb;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 12px;
  cursor: move;
  transition: all 0.2s;
}

.sortable-item:hover {
  background: #f3f4f6;
  border-color: #d1d5db;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.sortable-item.dragging {
  opacity: 0.5;
  transform: scale(0.98);
}

.item-content {
  display: flex;
  align-items: center;
  gap: 12px;
}

.drag-handle {
  color: #9ca3af;
  cursor: grab;
  display: flex;
  align-items: center;
}

.drag-handle:active {
  cursor: grabbing;
}

.order-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  background: #3b82f6;
  color: white;
  border-radius: 50%;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}

.field-label {
  flex: 1;
  font-size: 14px;
  color: #374151;
}

.item-actions {
  display: flex;
  align-items: center;
  gap: 4px;
}

.available-fields-container {
  padding: 12px;
  background: #fafafa;
  border-radius: 8px;
  border: 1px dashed #d1d5db;
}
</style>
