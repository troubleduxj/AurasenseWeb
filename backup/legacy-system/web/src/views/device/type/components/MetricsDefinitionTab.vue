<script setup lang="ts">
import { computed, h } from 'vue'
import {
  NDataTable,
  NInput,
  NSelect,
  NInputNumber,
  NCheckbox,
  NButton,
  NSpace,
  useMessage,
  type DataTableColumns,
} from 'naive-ui'
import { type MetricRow, validateFieldCodeUnique } from '../useDeviceTypeEditor'
import SectionHeader from '@/components/common/SectionHeader.vue'
import TheIcon from '@/components/icon/TheIcon.vue'

interface Props {
  metricsRows: MetricRow[]
  hasStable: boolean
}

interface Emits {
  (e: 'update:metricsRows', value: MetricRow[]): void
  (e: 'addRow'): void
  (e: 'removeRow', index: number): void
  (e: 'importFromTDengine'): void
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()
const message = useMessage()

// Filter out deleted rows for display, and sort by field_category (TAG first, then COL)
const visibleRows = computed(() =>
  props.metricsRows
    .map((row, index) => ({ ...row, _originalIndex: index }))
    .filter((row) => !row._isDeleted)
    .sort((a, b) => {
      // TAG 字段排在前面，COL 字段排在后面
      if (a.field_category === 'TAG' && b.field_category === 'COL') return -1
      if (a.field_category === 'COL' && b.field_category === 'TAG') return 1
      // 同类型按字段代码排序
      return (a.field_code || '').localeCompare(b.field_code || '')
    })
)

// Compute duplicate field_codes for red styling
const duplicateCodes = computed(() => validateFieldCodeUnique(props.metricsRows))

// Update a specific field in a row
function updateRow(originalIndex: number, key: keyof MetricRow, value: any) {
  const updated = [...props.metricsRows]
  const row = { ...updated[originalIndex], [key]: value }
  if (!row._isNew) row._isDirty = true
  updated[originalIndex] = row
  emit('update:metricsRows', updated)
}

// Update nested data_range field
function updateDataRange(originalIndex: number, field: 'min' | 'max', value: number | null) {
  const updated = [...props.metricsRows]
  const row = { ...updated[originalIndex] }
  const range = { ...(row.data_range || {}) }
  if (value === null) {
    delete range[field]
  } else {
    range[field] = value
  }
  row.data_range = Object.keys(range).length > 0 ? range : null
  if (!row._isNew) row._isDirty = true
  updated[originalIndex] = row
  emit('update:metricsRows', updated)
}

function handleImport() {
  if (!props.hasStable) {
    message.warning('请先在基本属性中配置 TDengine 超级表')
    return
  }
  emit('importFromTDengine')
}

const categoryOptions = [
  { label: 'TAG', value: 'TAG' },
  { label: 'COL', value: 'COL' },
]

const fieldTypeOptions = [
  { label: 'float', value: 'float' },
  { label: 'int', value: 'int' },
  { label: 'string', value: 'string' },
  { label: 'boolean', value: 'boolean' },
]

const simModeOptions = [
  { label: '无', value: '' },
  { label: '随机', value: 'random' },
  { label: '递增', value: 'increment' },
  { label: '正弦', value: 'sine' },
  { label: '固定值', value: 'fixed' },
]

const columns = computed<DataTableColumns>(() => [
  {
    title: '类别',
    key: 'field_category',
    width: 90,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      return h(NSelect, {
        value: rowData.field_category,
        options: categoryOptions,
        size: 'small',
        style: { width: '80px' },
        onUpdateValue: (v: string) => updateRow(idx, 'field_category', v),
      })
    },
  },
  {
    title: '字段标识',
    key: 'field_code',
    width: 130,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      const isDuplicate = duplicateCodes.value.has(rowData.field_code?.trim())
      return h(NInput, {
        value: rowData.field_code,
        size: 'small',
        placeholder: '字段标识',
        status: isDuplicate ? 'error' : undefined,
        style: isDuplicate ? { '--n-border-color': '#d03050' } : undefined,
        onUpdateValue: (v: string) => updateRow(idx, 'field_code', v),
      })
    },
  },
  {
    title: '显示名称',
    key: 'field_name',
    width: 120,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      return h(NInput, {
        value: rowData.field_name,
        size: 'small',
        placeholder: '显示名称',
        onUpdateValue: (v: string) => updateRow(idx, 'field_name', v),
      })
    },
  },
  {
    title: '数据类型',
    key: 'field_type',
    width: 100,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      return h(NSelect, {
        value: rowData.field_type,
        options: fieldTypeOptions,
        size: 'small',
        style: { width: '90px' },
        onUpdateValue: (v: string) => updateRow(idx, 'field_type', v),
      })
    },
  },
  {
    title: '单位',
    key: 'unit',
    width: 80,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      return h(NInput, {
        value: rowData.unit ?? '',
        size: 'small',
        placeholder: '单位',
        onUpdateValue: (v: string) => updateRow(idx, 'unit', v || null),
      })
    },
  },
  {
    title: 'MON',
    key: 'is_monitoring_key',
    width: 60,
    align: 'center' as const,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      return h(NCheckbox, {
        checked: rowData.is_monitoring_key,
        onUpdateChecked: (v: boolean) => updateRow(idx, 'is_monitoring_key', v),
      })
    },
  },
  {
    title: '操作',
    key: 'actions',
    width: 80,
    align: 'center' as const,
    render(rowData: any) {
      const idx = rowData._originalIndex as number
      return h(
        NButton,
        {
          size: 'small',
          type: 'error',
          quaternary: true,
          onClick: () => emit('removeRow', idx),
        },
        { default: () => '删除' }
      )
    },
  },
])
</script>

<template>
  <div>
    <SectionHeader
      title="指标定义"
      icon="material-symbols:settings-outline"
    >
      <template #actions>
        <n-space>
          <n-button type="primary" size="small" @click="emit('addRow')">
            <template #icon>
              <TheIcon icon="material-symbols:add" />
            </template>
            添加参数
          </n-button>
          <n-button size="small" @click="handleImport">
            <template #icon>
              <TheIcon icon="material-symbols:download" />
            </template>
            从TDengine导入
          </n-button>
        </n-space>
      </template>
    </SectionHeader>
    <NDataTable
      :columns="(columns as any)"
      :data="visibleRows"
      :row-key="(row: any) => row._originalIndex"
      size="small"
      :bordered="true"
      :single-line="false"
      :max-height="400"
      :scroll-x="1020"
    />
  </div>
</template>
