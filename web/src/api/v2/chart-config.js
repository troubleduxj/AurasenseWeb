/**
 * 图表配置管理 API (v2)
 *
 * 功能：
 * - 图表配置管理（CRUD）
 * - 图表数据查询
 * - 支持时间范围和时间聚合参数
 *
 * Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5, 8.1
 */

import { requestV2 } from "@/utils/http/v2-interceptors";

/**
 * 图表配置 API
 */
export const chartConfigApi = {
  // ==================== 配置管理 ====================

  /**
   * 获取图表配置列表
   * @param {Object} params - 查询参数
   * @param {string} [params.chart_type] - 图表类型筛选 (line/bar/pie/gauge/scatter/heatmap)
   * @param {string} [params.data_view_code] - 数据视图编码筛选
   * @param {boolean} [params.is_active] - 激活状态筛选
   * @param {string} [params.keyword] - 关键词搜索（名称/编码）
   * @param {number} [params.page=1] - 页码
   * @param {number} [params.page_size=20] - 每页数量
   * @returns {Promise} 分页的图表配置列表
   * @example
   * // 获取所有折线图配置
   * chartConfigApi.getConfigs({ chart_type: 'line' })
   *
   * // 获取指定数据视图的图表配置
   * chartConfigApi.getConfigs({ data_view_code: 'welding_station_view' })
   *
   * // 关键词搜索
   * chartConfigApi.getConfigs({ keyword: '温度', page: 1, page_size: 10 })
   *
   * Validates: Requirement 7.1
   */
  getConfigs: (params = {}) => requestV2.get("/chart-configs", { params }),

  /**
   * 获取图表配置详情
   * @param {string} chartCode - 图表编码
   * @returns {Promise} 图表配置详情
   * @example
   * chartConfigApi.getConfig('welding_temp_trend')
   *
   * Validates: Requirement 7.2
   */
  getConfig: (chartCode) => requestV2.get(`/chart-configs/${chartCode}`),

  /**
   * 创建图表配置
   * @param {Object} data - 图表配置数据
   * @param {string} data.chart_code - 图表编码（唯一标识）
   * @param {string} data.chart_name - 图表名称
   * @param {string} data.chart_type - 图表类型 (line/bar/pie/gauge/scatter/heatmap)
   * @param {string} data.data_view_code - 关联数据视图编码
   * @param {string} [data.description] - 图表描述
   * @param {Object} [data.x_axis_config] - X轴配置 {type, field, name, formatter}
   * @param {Object} [data.y_axis_config] - Y轴配置 {type, name, min, max, unit}
   * @param {Array} [data.series_config] - 系列配置 [{name, field, type, color, smooth, lineStyle}]
   * @param {Object} [data.legend_config] - 图例配置
   * @param {Object} [data.tooltip_config] - 提示框配置
   * @param {Array} [data.threshold_lines] - 阈值线配置 [{name, value, color, lineStyle}]
   * @param {string} [data.default_time_range] - 默认时间范围 (1m/5m/15m/1h/6h/24h/7d/30d)
   * @param {string} [data.default_interval] - 默认聚合间隔 (1m/5m/15m/1h/6h/1d)
   * @param {number} [data.refresh_interval=0] - 刷新间隔(秒)，0表示不自动刷新
   * @param {boolean} [data.is_active=true] - 是否激活
   * @returns {Promise} 创建的图表配置
   * @example
   * chartConfigApi.createConfig({
   *   chart_code: 'welding_temp_trend',
   *   chart_name: '焊接温度趋势图',
   *   chart_type: 'line',
   *   data_view_code: 'welding_station_view',
   *   x_axis_config: { type: 'time', field: 'time' },
   *   y_axis_config: { type: 'value', name: '温度 (°C)', min: 0, max: 100 },
   *   series_config: [
   *     { name: '实际温度', field: 'temperature', type: 'line', smooth: true, color: '#5470c6' }
   *   ],
   *   threshold_lines: [
   *     { name: '高温告警', value: 80, color: '#ee6666', lineStyle: { type: 'dashed' } }
   *   ],
   *   default_time_range: '24h',
   *   default_interval: '1h',
   *   refresh_interval: 30
   * })
   *
   * Validates: Requirement 7.3
   */
  createConfig: (data) => requestV2.post("/chart-configs", data),

  /**
   * 更新图表配置
   * @param {string} chartCode - 图表编码
   * @param {Object} data - 更新数据（支持部分更新）
   * @param {string} [data.chart_name] - 图表名称
   * @param {string} [data.chart_type] - 图表类型
   * @param {string} [data.data_view_code] - 关联数据视图编码
   * @param {string} [data.description] - 图表描述
   * @param {Object} [data.x_axis_config] - X轴配置
   * @param {Object} [data.y_axis_config] - Y轴配置
   * @param {Array} [data.series_config] - 系列配置
   * @param {Object} [data.legend_config] - 图例配置
   * @param {Object} [data.tooltip_config] - 提示框配置
   * @param {Array} [data.threshold_lines] - 阈值线配置
   * @param {string} [data.default_time_range] - 默认时间范围
   * @param {string} [data.default_interval] - 默认聚合间隔
   * @param {number} [data.refresh_interval] - 刷新间隔(秒)
   * @param {boolean} [data.is_active] - 是否激活
   * @returns {Promise} 更新后的图表配置
   * @example
   * // 更新刷新间隔
   * chartConfigApi.updateConfig('welding_temp_trend', { refresh_interval: 60 })
   *
   * // 更新阈值线
   * chartConfigApi.updateConfig('welding_temp_trend', {
   *   threshold_lines: [
   *     { name: '高温告警', value: 85, color: '#ee6666', lineStyle: { type: 'dashed' } }
   *   ]
   * })
   *
   * Validates: Requirement 7.4
   */
  updateConfig: (chartCode, data) =>
    requestV2.put(`/chart-configs/${chartCode}`, data),

  /**
   * 删除图表配置
   * @param {string} chartCode - 图表编码
   * @returns {Promise} 删除结果
   * @example
   * chartConfigApi.deleteConfig('welding_temp_trend')
   *
   * Validates: Requirement 7.5
   */
  deleteConfig: (chartCode) => requestV2.delete(`/chart-configs/${chartCode}`),

  // ==================== 数据查询 ====================

  /**
   * 获取图表数据
   * 根据图表配置查询关联数据视图的数据，支持时间范围和时间聚合
   * @param {string} chartCode - 图表编码
   * @param {Object} options - 查询选项
   * @param {string} options.deviceCode - 设备编码（必填）
   * @param {string} [options.timeRange] - 时间范围快捷方式 (1m/5m/15m/1h/6h/24h/7d/30d)
   * @param {string} [options.startTime] - 开始时间 (ISO 8601 格式)
   * @param {string} [options.endTime] - 结束时间 (ISO 8601 格式)
   * @param {string} [options.interval] - 时间聚合间隔 (1m/5m/15m/1h/6h/1d)
   * @returns {Promise} 图表数据响应
   * @example
   * // 使用默认时间范围查询
   * chartConfigApi.getData('welding_temp_trend', { deviceCode: 'device_001' })
   *
   * // 查询最近24小时数据，按1小时聚合
   * chartConfigApi.getData('welding_temp_trend', {
   *   deviceCode: 'device_001',
   *   timeRange: '24h',
   *   interval: '1h'
   * })
   *
   * // 查询指定时间范围数据
   * chartConfigApi.getData('welding_temp_trend', {
   *   deviceCode: 'device_001',
   *   startTime: '2024-01-01T00:00:00Z',
   *   endTime: '2024-01-02T00:00:00Z',
   *   interval: '1h'
   * })
   *
   * // 响应格式:
   * // {
   * //   chart_config: {...},      // 完整的图表配置
   * //   data: [...],              // 数据点数组
   * //   threshold_lines: [...],   // 阈值线配置
   * //   from_cache: false,        // 是否来自缓存
   * //   execution_time_ms: 120    // 执行时间(毫秒)
   * // }
   *
   * Validates: Requirement 8.1
   */
  getData: (
    chartCode,
    {
      deviceCode,
      timeRange = null,
      startTime = null,
      endTime = null,
      interval = null,
    } = {}
  ) =>
    requestV2.get(`/chart-configs/${chartCode}/data`, {
      params: {
        device_code: deviceCode,
        time_range: timeRange,
        start_time: startTime,
        end_time: endTime,
        interval: interval,
      },
    }),
};

/**
 * 导出默认对象
 */
export default chartConfigApi;
