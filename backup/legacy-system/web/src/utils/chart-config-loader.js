/**
 * 图表配置加载器
 * 
 * 用于从图表配置管理系统加载配置，并应用到 ECharts 图表
 * 不修改原有的数据获取逻辑，只提供视觉配置的加载和应用
 */

import { chartConfigApi } from '@/api/v2/chart-config'

/**
 * 默认颜色配置
 */
const DEFAULT_COLORS = [
  '#ff4d4f', '#1890ff', '#52c41a', '#faad14', '#722ed1', '#eb2f96',
  '#13c2c2', '#2f54eb', '#fa541c', '#a0d911'
]

/**
 * 图表配置加载器类
 */
class ChartConfigLoader {
  constructor() {
    // 配置缓存
    this.configCache = new Map()
    // 缓存过期时间（5分钟）
    this.cacheExpiry = 5 * 60 * 1000
  }

  /**
   * 加载图表配置
   * @param {string} chartCode - 图表编码
   * @param {boolean} forceRefresh - 是否强制刷新缓存
   * @returns {Promise<Object|null>} 图表配置或 null
   */
  async loadConfig(chartCode, forceRefresh = false) {
    if (!chartCode) return null

    // 检查缓存
    const cached = this.configCache.get(chartCode)
    if (!forceRefresh && cached && Date.now() - cached.timestamp < this.cacheExpiry) {
      console.log(`[ChartConfigLoader] 使用缓存配置: ${chartCode}`)
      return cached.config
    }

    try {
      console.log(`[ChartConfigLoader] 加载图表配置: ${chartCode}`)
      const response = await chartConfigApi.getConfig(chartCode)
      
      if (response && response.data) {
        const config = response.data
        // 更新缓存
        this.configCache.set(chartCode, {
          config,
          timestamp: Date.now()
        })
        console.log(`[ChartConfigLoader] 配置加载成功: ${chartCode}`)
        return config
      }
      return null
    } catch (error) {
      console.warn(`[ChartConfigLoader] 加载配置失败: ${chartCode}`, error)
      return null
    }
  }

  /**
   * 清除配置缓存
   * @param {string} chartCode - 图表编码，不传则清除所有
   */
  clearCache(chartCode = null) {
    if (chartCode) {
      this.configCache.delete(chartCode)
    } else {
      this.configCache.clear()
    }
  }

  /**
   * 从图表配置中提取系列颜色映射
   * @param {Object} chartConfig - 图表配置
   * @returns {Object} 字段到颜色的映射 { fieldCode: color }
   */
  extractSeriesColors(chartConfig) {
    const colorMap = {}
    if (!chartConfig || !chartConfig.series_config) return colorMap

    chartConfig.series_config.forEach((series, index) => {
      if (series.field) {
        colorMap[series.field] = series.color || DEFAULT_COLORS[index % DEFAULT_COLORS.length]
      }
    })
    return colorMap
  }

  /**
   * 从图表配置中提取阈值线配置
   * @param {Object} chartConfig - 图表配置
   * @param {string} fieldCode - 字段编码（可选，用于过滤特定字段的阈值线）
   * @returns {Array} ECharts markLine 数据数组
   */
  extractThresholdLines(chartConfig, fieldCode = null) {
    if (!chartConfig || !chartConfig.threshold_lines) return []

    const lines = chartConfig.threshold_lines
      .filter(line => !fieldCode || !line.field || line.field === fieldCode)
      .map(line => ({
        yAxis: line.value,
        name: line.name,
        lineStyle: {
          color: line.color || '#ee6666',
          type: line.lineStyle?.type || 'dashed',
          width: line.lineStyle?.width || 1
        },
        label: {
          formatter: line.label || `${line.name}: {c}`
        }
      }))

    return lines
  }

  /**
   * 将图表配置应用到 ECharts 系列配置
   * @param {Array} series - 原始 ECharts 系列配置
   * @param {Object} chartConfig - 图表配置
   * @returns {Array} 应用配置后的系列
   */
  applyConfigToSeries(series, chartConfig) {
    if (!chartConfig || !series) return series

    const colorMap = this.extractSeriesColors(chartConfig)
    const thresholdLines = this.extractThresholdLines(chartConfig)

    return series.map((s, index) => {
      const newSeries = { ...s }
      
      // 应用颜色
      if (s.name && colorMap[s.name]) {
        newSeries.lineStyle = {
          ...newSeries.lineStyle,
          color: colorMap[s.name]
        }
      } else if (s.fieldCode && colorMap[s.fieldCode]) {
        newSeries.lineStyle = {
          ...newSeries.lineStyle,
          color: colorMap[s.fieldCode]
        }
      }

      // 应用阈值线（只给第一个系列添加，避免重复）
      if (index === 0 && thresholdLines.length > 0) {
        newSeries.markLine = {
          symbol: 'none',
          data: thresholdLines
        }
      }

      return newSeries
    })
  }

  /**
   * 生成完整的 ECharts 配置
   * 基于图表配置和数据生成 ECharts option
   * @param {Object} chartConfig - 图表配置
   * @param {Array} data - 数据数组
   * @param {Array} fields - 字段配置数组 [{field_code, field_name, unit}]
   * @returns {Object} ECharts option
   */
  generateEChartsOption(chartConfig, data, fields) {
    if (!chartConfig || !data || !fields) return null

    const colorMap = this.extractSeriesColors(chartConfig)
    const thresholdLines = this.extractThresholdLines(chartConfig)

    // 按单位分组字段（用于多Y轴）
    const fieldsByUnit = new Map()
    fields.forEach(field => {
      const unit = field.unit || '无单位'
      if (!fieldsByUnit.has(unit)) {
        fieldsByUnit.set(unit, [])
      }
      fieldsByUnit.get(unit).push(field)
    })

    // 生成图例数据
    const legendData = fields.map(f => f.field_name)

    // 生成Y轴配置
    const yAxisConfig = []
    let yAxisIndex = 0
    fieldsByUnit.forEach((unitFields, unit) => {
      yAxisConfig.push({
        type: 'value',
        name: unit !== '无单位' ? unit : '',
        position: yAxisIndex % 2 === 0 ? 'left' : 'right',
        offset: Math.floor(yAxisIndex / 2) * 60,
        axisLabel: {
          formatter: unit !== '无单位' ? `{value}${unit}` : '{value}'
        },
        splitLine: {
          show: yAxisIndex === 0
        }
      })
      yAxisIndex++
    })

    // 生成系列配置
    const series = []
    let colorIndex = 0
    yAxisIndex = 0
    fieldsByUnit.forEach((unitFields) => {
      unitFields.forEach((field, fieldIndex) => {
        const fieldColor = colorMap[field.field_code] || DEFAULT_COLORS[colorIndex % DEFAULT_COLORS.length]
        
        const seriesItem = {
          name: field.field_name,
          type: chartConfig.chart_type || 'line',
          yAxisIndex: yAxisIndex,
          data: data.map(item => {
            const val = item[field.field_code]
            return [
              item.ts,
              typeof val === 'number' ? Number(val.toFixed(3)) : val
            ]
          }),
          smooth: chartConfig.series_config?.[0]?.smooth ?? true,
          showSymbol: false,
          lineStyle: {
            color: fieldColor,
            width: 2
          }
        }

        // 为第一个系列添加阈值线
        if (series.length === 0 && thresholdLines.length > 0) {
          seriesItem.markLine = {
            symbol: 'none',
            data: thresholdLines
          }
        }

        series.push(seriesItem)
        colorIndex++
      })
      yAxisIndex++
    })

    // 构建完整的 ECharts option
    return {
      title: {
        text: chartConfig.chart_name || '设备历史参数',
        left: 'center'
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross'
        },
        ...chartConfig.tooltip_config
      },
      legend: {
        data: legendData,
        top: 30,
        type: 'scroll',
        ...chartConfig.legend_config
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        top: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'time',
        boundaryGap: false,
        ...chartConfig.x_axis_config
      },
      yAxis: yAxisConfig.length > 0 ? yAxisConfig : chartConfig.y_axis_config,
      series: series
    }
  }
}

// 导出单例
export const chartConfigLoader = new ChartConfigLoader()

export default chartConfigLoader
