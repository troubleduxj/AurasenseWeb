/**
 * UI组件属性加载 Composable
 * 
 * 用于从UI组件注册表加载组件的可绑定属性
 * 实现图表配置与UI组件注册表的深度整合
 */

import { ref, computed, watch } from 'vue'
import { uiComponentApi } from '@/api/v2/ui-component'

/**
 * 图表类型到UI组件编码的映射
 */
const CHART_TYPE_TO_COMPONENT = {
  line: 'line_chart',
  bar: 'bar_chart',
  pie: 'pie_chart',
  gauge: 'gauge',
  scatter: 'scatter_chart',
  heatmap: 'heatmap',
  card: 'device_card',
  value_card: 'value_card',
  status_indicator: 'status_indicator',
  data_table: 'data_table',
  progress_bar: 'progress_bar',
}

/**
 * 默认的可绑定属性（当UI组件注册表中没有配置时使用）
 */
const DEFAULT_BINDABLE_PROPS = {
  line: [
    { prop_name: 'data', prop_type: 'array', required: true, description: '图表数据数组' },
    { prop_name: 'xField', prop_type: 'string', required: true, description: 'X轴字段名（通常为时间）' },
    { prop_name: 'yField', prop_type: 'string', required: true, description: 'Y轴字段名（数值）' },
    { prop_name: 'seriesField', prop_type: 'string', required: false, description: '系列分组字段' },
    { prop_name: 'smooth', prop_type: 'boolean', required: false, description: '是否平滑曲线' },
    { prop_name: 'color', prop_type: 'color', required: false, description: '线条颜色' },
  ],
  bar: [
    { prop_name: 'data', prop_type: 'array', required: true, description: '图表数据数组' },
    { prop_name: 'xField', prop_type: 'string', required: true, description: 'X轴字段名' },
    { prop_name: 'yField', prop_type: 'string', required: true, description: 'Y轴字段名' },
    { prop_name: 'groupField', prop_type: 'string', required: false, description: '分组字段' },
    { prop_name: 'stacked', prop_type: 'boolean', required: false, description: '是否堆叠' },
    { prop_name: 'color', prop_type: 'color', required: false, description: '柱状颜色' },
  ],
  pie: [
    { prop_name: 'data', prop_type: 'array', required: true, description: '图表数据数组' },
    { prop_name: 'angleField', prop_type: 'string', required: true, description: '角度字段（数值）' },
    { prop_name: 'colorField', prop_type: 'string', required: true, description: '颜色分类字段' },
    { prop_name: 'innerRadius', prop_type: 'number', required: false, description: '内半径（0-1，环形图）' },
    { prop_name: 'showLabel', prop_type: 'boolean', required: false, description: '是否显示标签' },
    { prop_name: 'showLegend', prop_type: 'boolean', required: false, description: '是否显示图例' },
  ],
  gauge: [
    { prop_name: 'value', prop_type: 'number', required: true, description: '当前数值' },
    { prop_name: 'min', prop_type: 'number', required: false, description: '最小值' },
    { prop_name: 'max', prop_type: 'number', required: false, description: '最大值' },
    { prop_name: 'unit', prop_type: 'string', required: false, description: '数值单位' },
    { prop_name: 'startAngle', prop_type: 'number', required: false, description: '起始角度' },
    { prop_name: 'endAngle', prop_type: 'number', required: false, description: '结束角度' },
  ],
  scatter: [
    { prop_name: 'data', prop_type: 'array', required: true, description: '图表数据数组' },
    { prop_name: 'xField', prop_type: 'string', required: true, description: 'X轴字段名' },
    { prop_name: 'yField', prop_type: 'string', required: true, description: 'Y轴字段名' },
    { prop_name: 'sizeField', prop_type: 'string', required: false, description: '点大小字段' },
    { prop_name: 'colorField', prop_type: 'string', required: false, description: '颜色分类字段' },
  ],
  heatmap: [
    { prop_name: 'data', prop_type: 'array', required: true, description: '图表数据数组' },
    { prop_name: 'xField', prop_type: 'string', required: true, description: 'X轴字段名' },
    { prop_name: 'yField', prop_type: 'string', required: true, description: 'Y轴字段名' },
    { prop_name: 'valueField', prop_type: 'string', required: true, description: '数值字段' },
  ],
  card: [
    { prop_name: 'title', prop_type: 'string', required: false, description: '卡片标题' },
    { prop_name: 'value', prop_type: 'number', required: true, description: '显示数值' },
    { prop_name: 'unit', prop_type: 'string', required: false, description: '数值单位' },
    { prop_name: 'icon', prop_type: 'string', required: false, description: '图标' },
    { prop_name: 'color', prop_type: 'color', required: false, description: '主题颜色' },
  ],
}

/**
 * 组件属性加载 Hook
 * @param {Ref<string>} chartType - 图表类型
 * @returns {Object} 组件属性相关的响应式数据和方法
 */
export function useComponentProps(chartType) {
  // 组件信息
  const componentInfo = ref(null)
  // 可绑定属性列表
  const bindableProps = ref([])
  // 加载状态
  const loading = ref(false)
  // 错误信息
  const error = ref(null)
  // 是否来自注册表
  const fromRegistry = ref(false)

  /**
   * 获取组件编码
   */
  const componentCode = computed(() => {
    return CHART_TYPE_TO_COMPONENT[chartType.value] || null
  })

  /**
   * 加载组件属性
   */
  async function loadComponentProps() {
    const code = componentCode.value
    if (!code) {
      // 使用默认属性
      bindableProps.value = DEFAULT_BINDABLE_PROPS[chartType.value] || []
      fromRegistry.value = false
      return
    }

    loading.value = true
    error.value = null

    try {
      const response = await uiComponentApi.getComponent(code)
      if (response.success && response.data) {
        componentInfo.value = response.data
        bindableProps.value = response.data.bindable_props || []
        fromRegistry.value = true
        console.log(`[useComponentProps] 从注册表加载组件属性: ${code}`, bindableProps.value)
      } else {
        // API返回失败，使用默认属性
        console.warn(`[useComponentProps] 组件 ${code} 未在注册表中找到，使用默认属性`)
        bindableProps.value = DEFAULT_BINDABLE_PROPS[chartType.value] || []
        fromRegistry.value = false
      }
    } catch (err) {
      console.warn(`[useComponentProps] 加载组件属性失败: ${err.message}`)
      // 加载失败，使用默认属性
      bindableProps.value = DEFAULT_BINDABLE_PROPS[chartType.value] || []
      fromRegistry.value = false
      error.value = err.message
    } finally {
      loading.value = false
    }
  }

  /**
   * 获取属性的输入组件类型
   */
  function getPropInputType(propType) {
    const typeMap = {
      string: 'input',
      number: 'number',
      boolean: 'switch',
      color: 'color-picker',
      array: 'json',
      object: 'json',
      select: 'select',
      datetime: 'datetime',
    }
    return typeMap[propType] || 'input'
  }

  /**
   * 获取属性的默认值
   */
  function getPropDefaultValue(propType) {
    const defaultMap = {
      string: '',
      number: 0,
      boolean: false,
      color: '#1890ff',
      array: [],
      object: {},
    }
    return defaultMap[propType] ?? null
  }

  // 监听图表类型变化，自动加载属性
  watch(chartType, () => {
    loadComponentProps()
  }, { immediate: true })

  return {
    componentInfo,
    componentCode,
    bindableProps,
    loading,
    error,
    fromRegistry,
    loadComponentProps,
    getPropInputType,
    getPropDefaultValue,
  }
}

/**
 * 获取所有可用的组件类型
 */
export function getAvailableComponentTypes() {
  return Object.keys(CHART_TYPE_TO_COMPONENT)
}

/**
 * 获取图表类型对应的组件编码
 */
export function getComponentCodeByChartType(chartType) {
  return CHART_TYPE_TO_COMPONENT[chartType] || null
}

export default useComponentProps
