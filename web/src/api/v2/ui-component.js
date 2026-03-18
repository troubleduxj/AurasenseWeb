/**
 * UI组件管理 API (v2)
 *
 * 功能：
 * - UI组件管理（CRUD）
 * - 可绑定组件查询
 * - 组件属性配置
 */

import { requestV2 } from "@/utils/http/v2-interceptors";

/**
 * UI组件 API
 */
export const uiComponentApi = {
  // ==================== 组件管理 ====================

  /**
   * 获取UI组件列表
   * @param {Object} params - 查询参数
   * @param {string} params.component_type - 组件类型(card/chart/table/form)
   * @param {boolean} params.is_active - 是否激活
   * @param {string} params.keyword - 关键词搜索
   * @param {number} params.page - 页码
   * @param {number} params.page_size - 每页数量
   * @returns {Promise}
   */
  getComponents: (params = {}) => requestV2.get("/ui-components", { params }),

  /**
   * 获取UI组件详情
   * @param {string} componentCode - 组件编码
   * @returns {Promise}
   */
  getComponent: (componentCode) =>
    requestV2.get(`/ui-components/${componentCode}`),

  /**
   * 创建UI组件
   * @param {Object} data - 组件数据
   * @param {string} data.component_name - 组件名称
   * @param {string} data.component_code - 组件编码
   * @param {string} data.component_type - 组件类型
   * @param {string} data.description - 组件描述
   * @param {Object} data.default_config - 默认配置
   * @param {Array} data.bindable_props - 可绑定属性列表
   * @returns {Promise}
   */
  createComponent: (data) => requestV2.post("/ui-components", data),

  /**
   * 更新UI组件
   * @param {string} componentCode - 组件编码
   * @param {Object} data - 更新数据
   * @returns {Promise}
   */
  updateComponent: (componentCode, data) =>
    requestV2.put(`/ui-components/${componentCode}`, data),

  /**
   * 删除UI组件
   * @param {string} componentCode - 组件编码
   * @returns {Promise}
   */
  deleteComponent: (componentCode) =>
    requestV2.delete(`/ui-components/${componentCode}`),

  // ==================== 可绑定组件 ====================

  /**
   * 获取可绑定的组件列表
   * @param {Object} params - 查询参数
   * @param {string} params.component_type - 组件类型筛选
   * @returns {Promise}
   */
  getBindableComponents: (params = {}) =>
    requestV2.get("/ui-components/bindable", { params }),

  // ==================== 组件属性 ====================

  /**
   * 获取组件可绑定属性
   * @param {string} componentCode - 组件编码
   * @returns {Promise}
   */
  getBindableProps: (componentCode) =>
    requestV2.get(`/ui-components/${componentCode}/bindable-props`),

  /**
   * 更新组件可绑定属性
   * @param {string} componentCode - 组件编码
   * @param {Array} props - 可绑定属性列表
   * @returns {Promise}
   */
  updateBindableProps: (componentCode, props) =>
    requestV2.put(`/ui-components/${componentCode}/bindable-props`, { props }),
};

/**
 * 导出默认对象
 */
export default uiComponentApi;
