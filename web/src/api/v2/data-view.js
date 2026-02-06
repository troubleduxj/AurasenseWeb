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
   * @param {string} viewCode - 视图编码
   * @param {string} deviceCode - 设备编码
   * @param {boolean} useCache - 是否使用缓存
   * @returns {Promise}
   */
  query: (viewCode, deviceCode, useCache = null) =>
    requestV2.get(`/data-views/${viewCode}/query`, {
      params: { device_code: deviceCode, use_cache: useCache },
    }),

  /**
   * 查询数据视图（POST方式，支持复杂参数）
   * @param {string} viewCode - 视图编码
   * @param {Object} data - 查询参数
   * @param {string} data.device_code - 设备编码
   * @param {Object} data.params - 额外查询参数
   * @param {boolean} data.use_cache - 是否使用缓存
   * @returns {Promise}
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
