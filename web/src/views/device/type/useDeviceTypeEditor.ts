/**
 * useDeviceTypeEditor - 设备类型编辑器组合式函数
 *
 * 管理基本属性、指标定义、显示设置的响应式数据和保存逻辑。
 * 纯逻辑函数在 deviceTypeEditorUtils.ts 中独立导出以便单元测试。
 */

import { ref, watch, type Ref } from 'vue'
import { useMessage } from 'naive-ui'
import { deviceTypeApi } from '@/api/device-shared'
import { deviceFieldApi } from '@/api/device-field'
import { datasourceApi } from '@/api/v2/datasource'

import {
  type BasicFormData,
  type MetricRow,
  type DisplaySettingsData,
  type SelectOption,
  createEmptyMetricRow,
  addMetricRow,
  removeMetricRow,
  validateFieldCodeUnique,
  validateBasicForm,
  detectChanges,
  mergeImportedFields,
  generateDisplayOptions,
} from './deviceTypeEditorUtils'

// Re-export types and pure functions for convenience
export type { BasicFormData, MetricRow, DisplaySettingsData, SelectOption }
export {
  addMetricRow,
  removeMetricRow,
  validateFieldCodeUnique,
  generateDisplayOptions,
  detectChanges,
  mergeImportedFields,
  validateBasicForm,
  createEmptyMetricRow,
} from './deviceTypeEditorUtils'

export interface DeviceTypeRecord {
  id: number
  type_code: string
  type_name: string
  device_model?: string | null
  datasource_code?: string | null
  tdengine_stable_name?: string | null
  is_active: boolean
  description?: string | null
  icon?: string | null
  default_display_field?: string | null
  extended_info?: Record<string, any> | null
}

interface UseDeviceTypeEditorOptions {
  mode: Ref<'add' | 'edit'>
  deviceType: Ref<DeviceTypeRecord | undefined>
}

// =====================================================
// 组合式函数
// =====================================================

export function useDeviceTypeEditor(options: UseDeviceTypeEditorOptions) {
  const { mode, deviceType } = options
  const message = useMessage()

  // ---------- 响应式数据 ----------

  const basicForm = ref<BasicFormData>(createDefaultBasicForm())
  const metricsRows = ref<MetricRow[]>([])
  const displaySettings = ref<DisplaySettingsData>({ 
    default_display_field: null, 
    icon: 'material-symbols:precision-manufacturing',
    monitoring_fields: []
  })
  const saving = ref(false)
  const datasourceOptions = ref<SelectOption[]>([])
  const stableOptions = ref<SelectOption[]>([])

  // 原始指标快照（用于编辑模式下的差异检测）
  let originalMetricsSnapshot: string = '[]'

  // ---------- 初始化 ----------

  function createDefaultBasicForm(): BasicFormData {
    return {
      type_code: '',
      type_name: '',
      device_model: null,
      datasource_code: null,
      tdengine_stable_name: null,
      is_active: true,
      description: null,
      extended_info: null,
    }
  }

  // 监听 deviceType 变化，填充表单数据
  watch(
    deviceType,
    async (dt) => {
      if (dt && mode.value === 'edit') {
        basicForm.value = {
          type_code: dt.type_code,
          type_name: dt.type_name,
          device_model: dt.device_model ?? null,
          datasource_code: dt.datasource_code ?? null,
          tdengine_stable_name: dt.tdengine_stable_name ?? null,
          is_active: dt.is_active,
          description: dt.description ?? null,
          extended_info: dt.extended_info ? JSON.stringify(dt.extended_info, null, 2) : null,
        }
        displaySettings.value = {
          default_display_field: dt.default_display_field ?? null,
          icon: dt.icon || 'material-symbols:precision-manufacturing',
          monitoring_fields: dt.extended_info?.monitoring_fields || [],
          card_color_theme: dt.extended_info?.card_color_theme || 'blue'
        }
        // 加载已有指标
        await loadExistingMetrics(dt.type_code)
      } else {
        basicForm.value = createDefaultBasicForm()
        metricsRows.value = []
        displaySettings.value = { 
          default_display_field: null, 
          icon: 'material-symbols:precision-manufacturing',
          monitoring_fields: [],
          card_color_theme: 'blue'
        }
        originalMetricsSnapshot = '[]'
      }
    },
    { immediate: true }
  )

  // ---------- 数据源/超级表级联加载 ----------

  async function loadDatasources(): Promise<void> {
    try {
      console.log('[DeviceTypeEditor] 开始加载数据源列表...')
      const res: any = await datasourceApi.getList({
        datasource_type: 'tdengine',
        is_active: true,
        page_size: 100,
      })
      console.log('[DeviceTypeEditor] 数据源 API 响应:', res)
      
      if (res.success) {
        const datasources = res.data || []
        console.log('[DeviceTypeEditor] 找到数据源数量:', datasources.length)
        
        datasourceOptions.value = datasources.map((ds: any) => {
          // 安全地构建标签，避免 null 错误
          const config = ds.connection_config || {}
          const host = config.host || 'localhost'
          const port = config.port || '6041'
          const database = config.database || ''
          const label = database 
            ? `${ds.name || '未命名'} (${host}:${port}/${database})`
            : `${ds.name || '未命名'} (${host}:${port})`
          
          return {
            label,
            value: ds.datasource_code,
          }
        })
        
        console.log('[DeviceTypeEditor] 数据源选项:', datasourceOptions.value)
        
        if (datasources.length === 0) {
          message.warning('未找到激活的 TDengine 数据源，请先配置数据源')
        }
      } else {
        console.error('[DeviceTypeEditor] 数据源 API 返回失败:', res)
        message.error(`加载数据源失败: ${res.message || '未知错误'}`)
        datasourceOptions.value = []
      }
    } catch (e: any) {
      console.error('[DeviceTypeEditor] 加载数据源异常:', e)
      message.error(`加载数据源列表失败: ${e.message || '网络错误'}`)
      datasourceOptions.value = []
    }
  }

  async function loadStables(datasourceCode: string): Promise<void> {
    if (!datasourceCode) {
      stableOptions.value = []
      return
    }
    try {
      console.log('[DeviceTypeEditor] 开始加载超级表列表, 数据源:', datasourceCode)
      const res: any = await datasourceApi.getTables(datasourceCode)
      console.log('[DeviceTypeEditor] 超级表 API 响应:', res)
      
      if (res.success) {
        const tables = res.data || []
        console.log('[DeviceTypeEditor] 原始表数据:', tables)
        
        const stables = tables.filter((t: any) => t.type === 'STABLE')
        console.log('[DeviceTypeEditor] 过滤后的超级表:', stables)
        console.log('[DeviceTypeEditor] 找到超级表数量:', stables.length)
        
        stableOptions.value = stables.map((t: any) => {
          const option = { 
            label: t.name, 
            value: t.name 
          }
          console.log('[DeviceTypeEditor] 生成选项:', option)
          return option
        })
        
        console.log('[DeviceTypeEditor] 超级表选项:', stableOptions.value)
        console.log('[DeviceTypeEditor] 超级表选项数组长度:', stableOptions.value.length)
        
        if (stables.length === 0) {
          message.warning('该数据源下未找到超级表')
        } else {
          message.success(`成功加载 ${stables.length} 个超级表`)
        }
      } else {
        console.error('[DeviceTypeEditor] 超级表 API 返回失败:', res)
        message.error(`加载超级表失败: ${res.message || '未知错误'}`)
        stableOptions.value = []
      }
    } catch (e: any) {
      console.error('[DeviceTypeEditor] 加载超级表异常:', e)
      message.error(`加载超级表列表失败: ${e.message || '网络错误'}，请检查数据源连接`)
      stableOptions.value = []
    }
  }

  // ---------- 指标管理 ----------

  async function loadExistingMetrics(typeCode: string): Promise<void> {
    try {
      const res = await deviceFieldApi.getByDeviceType(typeCode)
      if (res.success && res.data) {
        metricsRows.value = res.data.map((f: any) => ({
          id: f.id,
          field_category: f.field_category === 'TAG' ? 'TAG' : 'COL',
          field_code: f.field_code,
          field_name: f.field_name,
          field_type: f.field_type,
          unit: f.unit ?? null,
          data_range: f.data_range ?? null,
          sim_mode: f.sim_mode ?? null,
          is_monitoring_key: f.is_monitoring_key ?? false,
        })) as MetricRow[]
        originalMetricsSnapshot = JSON.stringify(metricsRows.value)
      }
    } catch (e) {
      console.error('加载指标定义失败', e)
    }
  }

  function handleAddMetricRow(): void {
    metricsRows.value = addMetricRow(metricsRows.value)
  }

  function handleRemoveMetricRow(index: number): void {
    const row = metricsRows.value[index]
    if (row && row.id) {
      // 已有记录标记为删除
      metricsRows.value[index] = { ...row, _isDeleted: true }
      metricsRows.value = [...metricsRows.value]
    } else {
      metricsRows.value = removeMetricRow(metricsRows.value, index)
    }
  }

  // ---------- TDengine 导入 ----------

  async function importFromTDengine(): Promise<void> {
    const typeCode = basicForm.value.type_code
    const stableName = basicForm.value.tdengine_stable_name
    
    console.log('[DeviceTypeEditor] 导入参数检查:', {
      typeCode,
      stableName,
      basicForm: basicForm.value
    })
    
    if (!stableName) {
      message.warning('请先在基本属性中配置 TDengine 超级表')
      return
    }
    if (!typeCode) {
      message.warning('请先填写类型编码')
      return
    }
    
    try {
      console.log('[DeviceTypeEditor] 开始从 TDengine 导入字段')
      console.log('[DeviceTypeEditor] 设备类型编码:', typeCode)
      console.log('[DeviceTypeEditor] 超级表名称:', stableName)
      
      const res = await deviceFieldApi.getTDengineFields(typeCode)
      console.log('[DeviceTypeEditor] TDengine 字段 API 原始响应:', res)
      
      const responseData = res?.data || res || {}
      console.log('[DeviceTypeEditor] 响应数据对象:', responseData)
      
      const fields = responseData.fields || responseData.data || responseData || []
      console.log('[DeviceTypeEditor] 提取的字段列表:', fields)
      
      const fieldList = Array.isArray(fields) ? fields : []
      console.log('[DeviceTypeEditor] 字段数组:', fieldList)
      
      // 打印每个字段的详细信息
      fieldList.forEach((field: any, index: number) => {
        console.log(`[DeviceTypeEditor] 字段 ${index + 1}:`, {
          field_code: field.field_code,
          field_name: field.field_name,
          field_category: field.field_category,
          field_type: field.field_type,
          is_tag: field.is_tag
        })
      })
      
      metricsRows.value = mergeImportedFields(metricsRows.value, fieldList)
      console.log('[DeviceTypeEditor] 合并后的指标行:', metricsRows.value)
      
      message.success(`导入完成，共 ${fieldList.length} 个字段`)
    } catch (e: any) {
      console.error('[DeviceTypeEditor] TDengine 导入失败:', e)
      console.error('[DeviceTypeEditor] 错误详情:', {
        message: e.message,
        response: e.response,
        data: e.response?.data
      })
      message.error(`从 TDengine 导入字段失败: ${e.response?.data?.message || e.message || '未知错误'}`)
    }
  }

  // ---------- 保存 ----------

  async function save(): Promise<boolean> {
    // 1. 验证基本属性
    const { valid, errors } = validateBasicForm(basicForm.value)
    if (!valid) {
      message.error(errors.join('；'))
      return false
    }

    // 2. 验证 field_code 唯一性
    const duplicates = validateFieldCodeUnique(metricsRows.value)
    if (duplicates.size > 0) {
      message.error(`字段标识重复：${[...duplicates].join(', ')}`)
      return false
    }

    saving.value = true
    try {
      // 3. 构建设备类型数据
      let parsedExtendedInfo: Record<string, any> | null = null
      if (basicForm.value.extended_info) {
        try {
          parsedExtendedInfo = JSON.parse(basicForm.value.extended_info)
        } catch {
          message.error('扩展信息 JSON 格式无效')
          saving.value = false
          return false
        }
      }

      const typePayload: Record<string, any> = {
        type_code: basicForm.value.type_code,
        type_name: basicForm.value.type_name,
        device_model: basicForm.value.device_model,
        datasource_code: basicForm.value.datasource_code,
        tdengine_stable_name: basicForm.value.tdengine_stable_name || '',
        is_active: basicForm.value.is_active,
        description: basicForm.value.description,
        icon: displaySettings.value.icon,
        default_display_field: displaySettings.value.default_display_field,
        extended_info: {
          ...parsedExtendedInfo,
          monitoring_fields: displaySettings.value.monitoring_fields || [],
          card_color_theme: displaySettings.value.card_color_theme || 'blue'
        },
      }

      // 4. 调用设备类型 API
      if (mode.value === 'add') {
        await deviceTypeApi.create(typePayload)
      } else {
        await deviceTypeApi.update(basicForm.value.type_code, typePayload)
      }

      // 5. 保存指标定义
      const changes = detectChanges(metricsRows.value)
      const typeCode = basicForm.value.type_code

      // 新增
      for (const idx of changes.added) {
        const row = metricsRows.value[idx]
        if (!row.field_code) continue
        await deviceFieldApi.create({
          device_type_code: typeCode,
          field_code: row.field_code,
          field_name: row.field_name,
          field_type: row.field_type as any,
          field_category: row.field_category,
          unit: row.unit || undefined,
          is_monitoring_key: row.is_monitoring_key,
          data_range: row.data_range || undefined,
        } as any)
      }

      // 修改
      for (const idx of changes.modified) {
        const row = metricsRows.value[idx]
        if (!row.id) continue
        await deviceFieldApi.update(row.id, {
          field_name: row.field_name,
          field_type: row.field_type as any,
          field_category: row.field_category,
          unit: row.unit || undefined,
          is_monitoring_key: row.is_monitoring_key,
          data_range: row.data_range || undefined,
        } as any)
      }

      // 删除
      for (const idx of changes.deleted) {
        const row = metricsRows.value[idx]
        if (!row.id) continue
        await deviceFieldApi.delete(row.id)
      }

      // 6. ⭐ 同步更新卡片显示配置到数据库字段
      // 这是关键：将 monitoring_fields 的配置同步到每个字段的 is_card_visible 和 card_display_order
      console.log('[DeviceTypeEditor] 开始同步卡片显示配置到数据库字段')
      const monitoringFields = displaySettings.value.monitoring_fields || []
      
      // 获取所有字段（包括新增和已有的）
      const allFieldsResponse = await deviceFieldApi.getByDeviceType(typeCode)
      if (allFieldsResponse.success && allFieldsResponse.data) {
        const allFields = Array.isArray(allFieldsResponse.data) ? allFieldsResponse.data : []
        
        console.log('[DeviceTypeEditor] 同步卡片显示配置:', {
          totalFields: allFields.length,
          monitoringFieldsCount: monitoringFields.length,
          monitoringFieldsType: typeof monitoringFields[0],
          monitoringFields: monitoringFields
        })
        
        // 更新每个字段的 is_card_visible 和 card_display_order
        for (const field of allFields) {
          // ⭐ 修复：monitoringFields 是字符串数组，不是对象数组
          // 需要直接比较 field_code 字符串
          const fieldIndex = monitoringFields.findIndex((fieldCode: any) => {
            // 兼容两种格式：字符串或对象
            const code = typeof fieldCode === 'string' ? fieldCode : fieldCode.field_code
            return code === field.field_code
          })
          const isCardVisible = fieldIndex !== -1
          const cardDisplayOrder = isCardVisible ? fieldIndex + 1 : 0
          
          // 只有当值发生变化时才更新
          if (field.is_card_visible !== isCardVisible || field.card_display_order !== cardDisplayOrder) {
            console.log(`[DeviceTypeEditor] 更新字段 ${field.field_code}: is_card_visible=${isCardVisible}, card_display_order=${cardDisplayOrder}`)
            try {
              const updateResponse = await deviceFieldApi.update(field.id, {
                is_card_visible: isCardVisible,
                card_display_order: cardDisplayOrder,
              } as any)
              console.log(`[DeviceTypeEditor] 字段 ${field.field_code} 更新响应:`, updateResponse)
            } catch (error) {
              console.error(`[DeviceTypeEditor] 字段 ${field.field_code} 更新失败:`, error)
              throw error
            }
          }
        }
        
        console.log('[DeviceTypeEditor] 卡片显示配置同步完成')
      }

      // 7. ⭐ 清除字段配置缓存，确保实时监测页面获取最新配置
      try {
        await deviceFieldApi.clearCache()
        console.log('[DeviceTypeEditor] 已清除后端字段配置缓存')
        
        // 同时清除前端 Store 缓存
        const { useDeviceFieldStore } = await import('@/store/modules/device-field')
        const deviceFieldStore = useDeviceFieldStore()
        deviceFieldStore.clearCache(typeCode)
        console.log('[DeviceTypeEditor] 已清除前端字段配置缓存')
      } catch (e) {
        console.warn('[DeviceTypeEditor] 清除缓存失败，但不影响保存', e)
      }

      message.success('保存成功')
      return true
    } catch (e: any) {
      console.error('保存失败', e)
      message.error(`保存失败：${e.message || '未知错误'}`)
      return false
    } finally {
      saving.value = false
    }
  }

  return {
    basicForm,
    metricsRows,
    addMetricRow: handleAddMetricRow,
    removeMetricRow: handleRemoveMetricRow,
    importFromTDengine,
    displaySettings,
    saving,
    save,
    datasourceOptions,
    stableOptions,
    loadDatasources,
    loadStables,
  }
}
