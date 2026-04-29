/**
 * 卡片配置加载器
 * 
 * 用于从图表配置管理系统加载设备卡片的显示配置
 * 支持配置字段颜色、图标、单位等视觉属性
 */

import { chartConfigApi } from '@/api/v2/chart-config'

/**
 * 默认字段配置
 */
const DEFAULT_FIELD_CONFIG = [
  {
    field: 'preset_current',
    label: '预设电流',
    unit: 'A',
    icon: '⚡',
    color: '#ff4d4f',
    type: 'float'
  },
  {
    field: 'preset_voltage',
    label: '预设电压',
    unit: 'V',
    icon: '🔌',
    color: '#1890ff',
    type: 'float'
  },
  {
    field: 'welding_current',
    label: '焊接电流',
    unit: 'A',
    icon: '⚡',
    color: '#ff7a45',
    type: 'float'
  },
  {
    field: 'welding_voltage',
    label: '焊接电压',
    unit: 'V',
    icon: '🔌',
    color: '#40a9ff',
    type: 'float'
  }
]

/**
 * 卡片配置加载器类
 */
class CardConfigLoader {
  constructor() {
    // 配置缓存
    this.configCache = new Map()
    // 缓存过期时间（5分钟）
    this.cacheExpiry = 5 * 60 * 1000
  }

  /**
   * 加载卡片配置
   * @param {string} configCode - 配置编码
   * @param {boolean} forceRefresh - 是否强制刷新缓存
   * @returns {Promise<Object|null>} 卡片配置或 null
   */
  async loadConfig(configCode, forceRefresh = false) {
    if (!configCode) return null

    // 检查缓存
    const cached = this.configCache.get(configCode)
    if (!forceRefresh && cached && Date.now() - cached.timestamp < this.cacheExpiry) {
      console.log(`[CardConfigLoader] 使用缓存配置: ${configCode}`)
      return cached.config
    }

    try {
      console.log(`[CardConfigLoader] 加载卡片配置: ${configCode}`)
      const response = await chartConfigApi.getConfig(configCode)
      
      if (response && response.data) {
        const config = response.data
        // 更新缓存
        this.configCache.set(configCode, {
          config,
          timestamp: Date.now()
        })
        console.log(`[CardConfigLoader] 配置加载成功: ${configCode}`)
        return config
      }
      return null
    } catch (error) {
      console.warn(`[CardConfigLoader] 加载配置失败: ${configCode}`, error)
      return null
    }
  }

  /**
   * 清除配置缓存
   * @param {string} configCode - 配置编码，不传则清除所有
   */
  clearCache(configCode = null) {
    if (configCode) {
      this.configCache.delete(configCode)
    } else {
      this.configCache.clear()
    }
  }

  /**
   * 从图表配置中提取字段显示配置
   * @param {Object} chartConfig - 图表配置
   * @returns {Array} 字段配置数组
   */
  extractFieldConfig(chartConfig) {
    if (!chartConfig || !chartConfig.series_config) {
      return DEFAULT_FIELD_CONFIG
    }

    return chartConfig.series_config.map((series, index) => ({
      field: series.field,
      label: series.name || series.field,
      unit: series.unit || '',
      icon: series.icon || DEFAULT_FIELD_CONFIG[index]?.icon || '',
      color: series.color || DEFAULT_FIELD_CONFIG[index]?.color || '#666',
      type: series.type === 'line' ? 'float' : (series.dataType || 'float'),
      smooth: series.smooth
    }))
  }

  /**
   * 获取字段的颜色
   * @param {Object} chartConfig - 图表配置
   * @param {string} fieldCode - 字段编码
   * @param {string} defaultColor - 默认颜色
   * @returns {string} 颜色值
   */
  getFieldColor(chartConfig, fieldCode, defaultColor = '#666') {
    if (!chartConfig || !chartConfig.series_config) {
      const defaultField = DEFAULT_FIELD_CONFIG.find(f => f.field === fieldCode)
      return defaultField?.color || defaultColor
    }

    const series = chartConfig.series_config.find(s => s.field === fieldCode)
    return series?.color || defaultColor
  }

  /**
   * 获取字段的图标
   * @param {Object} chartConfig - 图表配置
   * @param {string} fieldCode - 字段编码
   * @param {string} defaultIcon - 默认图标
   * @returns {string} 图标
   */
  getFieldIcon(chartConfig, fieldCode, defaultIcon = '') {
    if (!chartConfig || !chartConfig.series_config) {
      const defaultField = DEFAULT_FIELD_CONFIG.find(f => f.field === fieldCode)
      return defaultField?.icon || defaultIcon
    }

    const series = chartConfig.series_config.find(s => s.field === fieldCode)
    return series?.icon || defaultIcon
  }

  /**
   * 获取字段的单位
   * @param {Object} chartConfig - 图表配置
   * @param {string} fieldCode - 字段编码
   * @param {string} defaultUnit - 默认单位
   * @returns {string} 单位
   */
  getFieldUnit(chartConfig, fieldCode, defaultUnit = '') {
    if (!chartConfig || !chartConfig.series_config) {
      const defaultField = DEFAULT_FIELD_CONFIG.find(f => f.field === fieldCode)
      return defaultField?.unit || defaultUnit
    }

    const series = chartConfig.series_config.find(s => s.field === fieldCode)
    return series?.unit || defaultUnit
  }

  /**
   * 获取默认字段配置
   * @returns {Array} 默认字段配置数组
   */
  getDefaultFieldConfig() {
    return [...DEFAULT_FIELD_CONFIG]
  }

  /**
   * 合并字段配置
   * 将图表配置中的设置合并到现有字段配置中
   * @param {Array} existingFields - 现有字段配置
   * @param {Object} chartConfig - 图表配置
   * @returns {Array} 合并后的字段配置
   */
  mergeFieldConfig(existingFields, chartConfig) {
    if (!chartConfig || !chartConfig.series_config || !existingFields) {
      return existingFields
    }

    return existingFields.map(field => {
      const seriesConfig = chartConfig.series_config.find(
        s => s.field === field.field_code || s.field === field.field
      )
      
      if (seriesConfig) {
        return {
          ...field,
          display_config: {
            ...field.display_config,
            color: seriesConfig.color || field.display_config?.color,
            icon: seriesConfig.icon || field.display_config?.icon,
            unit: seriesConfig.unit || field.display_config?.unit || field.unit
          }
        }
      }
      return field
    })
  }
}

// 导出单例
export const cardConfigLoader = new CardConfigLoader()

export default cardConfigLoader
