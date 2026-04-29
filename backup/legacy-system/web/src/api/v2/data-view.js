/**
 * 数据视图管理 API (v2)
 *
 * 功能：
 * - 数据视图管理（CRUD）
 * - 字段映射管理
 * - 跨数据源查询
 * - 批量查询
 * - 缓存管理
 */

import { requestV2 } from "@/utils/http/v2-interceptors";

/**
 * 数据视图 API
 */
export const dataViewApi = {
  // ==================== 视图管理 ====================

  /**
   * 获取数据视图列表
   * @param {Object} params - 查询参数
   * @param {string} params.device_type_code - 设备分类编码
   * @param {string} params.view_type - 视图类型(simple/composite/computed)
   * @param {boolean} params.is_active - 是否激活
   * @param {string} params.keyword - 关键词搜索
   * @param {number} params.page - 页码
   * @param {number} params.page_size - 每页数量
   * @returns {Promise}
   */
  getViews: (params = {}) => requestV2.get("/data-views", { params }),

  /**
   * 获取数据视图详情
   * @param {string} viewCode - 视图编码
   * @returns {Promise}
   */
  getView: (viewCode) => requestV2.get(`/data-views/${viewCode}`),

  /**
   * 创建数据视图
   * @param {Object} data - 视图数据
   * @param {string} data.view_name - 视图名称
   * @param {string} data.view_code - 视图编码
   * @param {string} data.description - 视图描述
   * @param {string} data.device_type_code - 关联设备分类编码
   * @param {string} data.view_type - 视图类型
   * @param {boolean} data.cache_enabled - 是否启用缓存
   * @param {number} data.cache_ttl - 缓存时间(秒)
   * @param {Array} data.field_mappings - 字段映射列表
   * @returns {Promise}
   */
  createView: (data) => requestV2.post("/data-views", data),

  /**
   * 更新数据视图
   * @param {string} viewCode - 视图编码
   * @param {Object} data - 更新数据
   * @returns {Promise}
   */
  updateView: (viewCode, data) =>
    requestV2.put(`/data-views/${viewCode}`, data),

  /**
   * 删除数据视图
   * @param {string} viewCode - 视图编码
   * @returns {Promise}
   */
  deleteView: (viewCode) => requestV2.delete(`/data-views/${viewCode}`),

  // ==================== 字段映射管理 ====================

  /**
   * 添加字段映射
   * @param {string} viewCode - 视图编码
   * @param {Object} data - 字段映射数据
   * @returns {Promise}
   */
  addFieldMapping: (viewCode, data) =>
    requestV2.post(`/data-views/${viewCode}/fields`, data),

  /**
   * 更新字段映射
   * @param {string} viewCode - 视图编码
   * @param {number} fieldId - 字段映射ID
   * @param {Object} data - 更新数据
   * @returns {Promise}
   */
  updateFieldMapping: (viewCode, fieldId, data) =>
    requestV2.put(`/data-views/${viewCode}/fields/${fieldId}`, data),

  /**
   * 删除字段映射
   * @param {string} viewCode - 视图编码
   * @param {number} fieldId - 字段映射ID
   * @returns {Promise}
   */
  deleteFieldMapping: (viewCode, fieldId) =>
    requestV2.delete(`/data-views/${viewCode}/fields/${fieldId}`),

  // ==================== 数据查询 ====================

  /**
   * 查询数据视图（GET方式）
   * 支持时间范围查询和时间聚合
   * @param {string} viewCode - 视图编码
   * @param {Object} options - 查询选项
   * @param {string} options.deviceCode - 设备编码
   * @param {boolean} [options.useCache] - 是否使用缓存
   * @param {string} [options.timeRange] - 时间范围快捷方式 (1m/5m/15m/1h/6h/24h/7d/30d)
   * @param {string} [options.startTime] - 开始时间 (ISO 8601 格式)
   * @param {string} [options.endTime] - 结束时间 (ISO 8601 格式)
   * @param {string} [options.interval] - 时间聚合间隔 (1m/5m/15m/1h/6h/1d)
   * @returns {Promise} 当指定时间参数时返回 time_series 数组，否则返回单对象
   * @example
   * // 查询最新数据
   * dataViewApi.query('view_code', { deviceCode: 'device_001' })
   * 
   * // 查询最近24小时数据，按1小时聚合
   * dataViewApi.query('view_code', {
   *   deviceCode: 'device_001',
   *   timeRange: '24h',
   *   interval: '1h'
   * })
   * 
   * // 查询指定时间范围数据
   * dataViewApi.query('view_code', {
   *   deviceCode: 'device_001',
   *   startTime: '2024-01-01T00:00:00Z',
   *   endTime: '2024-01-02T00:00:00Z',
   *   interval: '1h'
   * })
   */
  query: (viewCode, { deviceCode, useCache = null, timeRange = null, startTime = null, endTime = null, interval = null } = {}) =>
    requestV2.get(`/data-views/${viewCode}/query`, {
      params: {
        device_code: deviceCode,
        use_cache: useCache,
        time_range: timeRange,
        start_time: startTime,
        end_time: endTime,
        interval: interval,
      },
    }),

  /**
   * 查询数据视图（POST方式，支持复杂参数）
   * 支持时间范围查询和时间聚合
   * @param {string} viewCode - 视图编码
   * @param {Object} data - 查询参数
   * @param {string} data.device_code - 设备编码
   * @param {Object} [data.params] - 额外查询参数
   * @param {boolean} [data.use_cache] - 是否使用缓存
   * @param {string} [data.time_range] - 时间范围快捷方式 (1m/5m/15m/1h/6h/24h/7d/30d)
   * @param {string} [data.start_time] - 开始时间 (ISO 8601 格式)
   * @param {string} [data.end_time] - 结束时间 (ISO 8601 格式)
   * @param {string} [data.interval] - 时间聚合间隔 (1m/5m/15m/1h/6h/1d)
   * @returns {Promise} 当指定时间参数时返回 time_series 数组，否则返回单对象
   * @example
   * // 查询最新数据
   * dataViewApi.queryPost('view_code', { device_code: 'device_001' })
   * 
   * // 查询最近24小时数据，按1小时聚合
   * dataViewApi.queryPost('view_code', {
   *   device_code: 'device_001',
   *   time_range: '24h',
   *   interval: '1h'
   * })
   * 
   * // 查询指定时间范围数据
   * dataViewApi.queryPost('view_code', {
   *   device_code: 'device_001',
   *   start_time: '2024-01-01T00:00:00Z',
   *   end_time: '2024-01-02T00:00:00Z',
   *   interval: '1h'
   * })
   */
  queryPost: (viewCode, data) =>
    requestV2.post(`/data-views/${viewCode}/query`, data),

  /**
   * 批量查询数据视图
   * @param {string} viewCode - 视图编码
   * @param {Object} data - 批量查询参数
   * @param {Array} data.device_codes - 设备编码列表
   * @param {Object} data.params - 额外查询参数
   * @param {boolean} data.use_cache - 是否使用缓存
   * @returns {Promise}
   */
  batchQuery: (viewCode, data) =>
    requestV2.post(`/data-views/${viewCode}/batch-query`, data),

  // ==================== 缓存管理 ====================

  /**
   * 清除视图缓存
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码（可选）
   * @returns {Promise}
   */
  clearCache: (viewCode, deviceCode = null) =>
    requestV2.delete(`/data-views/${viewCode}/cache`, {
      params: deviceCode ? { device_code: deviceCode } : {},
    }),

  /**
   * 获取缓存统计
   * @param {string} viewCode - 视图编码
   * @returns {Promise}
   */
  getCacheStats: (viewCode) =>
    requestV2.get(`/data-views/${viewCode}/cache/stats`),
};

/**
 * 导出默认对象
 */
export default dataViewApi;
