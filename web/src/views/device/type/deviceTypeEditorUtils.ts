/**
 * deviceTypeEditorUtils - 设备类型编辑器纯逻辑函数
 *
 * 不依赖 Vue 或 Naive UI，可独立测试。
 * 包含：addMetricRow, removeMetricRow, validateFieldCodeUnique,
 * generateDisplayOptions, detectChanges, mergeImportedFields, validateBasicForm
 */

// =====================================================
// 类型定义
// =====================================================

export interface BasicFormData {
  type_code: string
  type_name: string
  device_model: string | null
  datasource_code: string | null
  tdengine_stable_name: string | null
  is_active: boolean
  description: string | null
  extended_info: string | null // JSON 字符串，提交时解析
}

export interface MetricRow {
  id?: number
  field_category: 'TAG' | 'COL'
  field_code: string
  field_name: string
  field_type: string
  unit: string | null
  data_range: { min?: number; max?: number } | null
  sim_mode: string | null
  is_monitoring_key: boolean
  _isNew?: boolean
  _isDeleted?: boolean
  _isDirty?: boolean
}

export interface DisplaySettingsData {
  default_display_field: string | null
  icon: string
  monitoring_fields?: string[]  // 监测指标组（最多4个）
  card_color_theme?: string  // 卡片颜色主题
}

export interface SelectOption {
  label: string
  value: string
}

// =====================================================
// 纯逻辑函数
// =====================================================

/** 创建一个空白指标行 */
export function createEmptyMetricRow(): MetricRow {
  return {
    field_category: 'COL',
    field_code: '',
    field_name: '',
    field_type: 'float',
    unit: null,
    data_range: null,
    sim_mode: null,
    is_monitoring_key: false,
    _isNew: true,
  }
}

/** 向指标列表末尾添加一行，返回新数组 */
export function addMetricRow(rows: MetricRow[]): MetricRow[] {
  return [...rows, createEmptyMetricRow()]
}

/** 移除指定索引的指标行，返回新数组 */
export function removeMetricRow(rows: MetricRow[], index: number): MetricRow[] {
  if (index < 0 || index >= rows.length) return rows
  return rows.filter((_, i) => i !== index)
}

/**
 * 验证 field_code 在列表中的唯一性。
 * 返回重复的 field_code 集合（空集合表示全部唯一）。
 */
export function validateFieldCodeUnique(rows: MetricRow[]): Set<string> {
  const seen = new Map<string, number>()
  const duplicates = new Set<string>()

  for (const row of rows) {
    if (row._isDeleted || !row.field_code) continue
    const code = row.field_code.trim()
    if (!code) continue
    const count = (seen.get(code) || 0) + 1
    seen.set(code, count)
    if (count > 1) duplicates.add(code)
  }

  return duplicates
}

/**
 * 根据指标行列表生成显示指标下拉选项。
 * 仅包含未删除、有 field_code 且标记为监控字段（is_monitoring_key）的行。
 */
export function generateDisplayOptions(rows: MetricRow[]): SelectOption[] {
  return rows
    .filter((r) => !r._isDeleted && r.field_code && r.is_monitoring_key)
    .map((r) => ({
      label: r.field_name || r.field_code,
      value: r.field_code,
    }))
}

/**
 * 指标变更差异检测。
 * 返回三个互不重叠的集合：新增、修改、删除的行索引。
 */
export function detectChanges(rows: MetricRow[]): {
  added: number[]
  modified: number[]
  deleted: number[]
} {
  const added: number[] = []
  const modified: number[] = []
  const deleted: number[] = []

  rows.forEach((row, index) => {
    if (row._isDeleted) {
      deleted.push(index)
    } else if (row._isNew) {
      added.push(index)
    } else if (row._isDirty) {
      modified.push(index)
    }
  })

  return { added, modified, deleted }
}

/**
 * 将 TDengine 字段合并到已有指标行中（按 field_code 去重）。
 * 返回合并后的新数组。
 */
export function mergeImportedFields(
  existingRows: MetricRow[],
  importedFields: Array<{ field_code: string; field_name?: string; field_type?: string; field_category?: string }>
): MetricRow[] {
  const existingCodes = new Set(
    existingRows.filter((r) => !r._isDeleted).map((r) => r.field_code)
  )

  const newRows: MetricRow[] = importedFields
    .filter((f) => !existingCodes.has(f.field_code))
    .map((f) => ({
      field_category: (f.field_category === 'TAG' ? 'TAG' : 'COL') as 'TAG' | 'COL',
      field_code: f.field_code,
      field_name: f.field_name || f.field_code,
      field_type: f.field_type || 'float',
      unit: null,
      data_range: null,
      sim_mode: null,
      is_monitoring_key: false,
      _isNew: true,
    }))

  return [...existingRows, ...newRows]
}

/**
 * 验证基本属性表单必填字段。
 * type_code 和 type_name 不能为空或纯空白。
 */
export function validateBasicForm(form: BasicFormData): { valid: boolean; errors: string[] } {
  const errors: string[] = []
  if (!form.type_code || !form.type_code.trim()) {
    errors.push('类型编码不能为空')
  }
  if (!form.type_name || !form.type_name.trim()) {
    errors.push('类型名称不能为空')
  }
  return { valid: errors.length === 0, errors }
}
