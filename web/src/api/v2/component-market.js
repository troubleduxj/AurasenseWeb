/**
 * 组件市场 API
 * 用于浏览、安装、管理市场组件
 */
import { createApiV2 } from "./index";

const api = createApiV2("/component-market");

export const componentMarketApi = {
  /**
   * 获取组件市场列表
   * @param {Object} params - 查询参数
   * @param {string} [params.category] - 组件分类
   * @param {string} [params.keyword] - 搜索关键词
   * @param {string} [params.tags] - 标签筛选，逗号分隔
   * @param {boolean} [params.is_official] - 是否官方组件
   * @param {string} [params.sort_by] - 排序字段: downloads/rating/created_at
   * @param {number} [params.page] - 页码
   * @param {number} [params.page_size] - 每页数量
   */
  getList(params = {}) {
    return api.get("/components", { params });
  },

  /**
   * 获取组件详情
   * @param {string} componentCode - 组件编码
   */
  getDetail(componentCode) {
    return api.get(`/components/${componentCode}`);
  },

  /**
   * 获取组件分类列表
   */
  getCategories() {
    return api.get("/categories");
  },

  /**
   * 安装组件
   * @param {string} componentCode - 组件编码
   */
  install(componentCode) {
    return api.post(`/components/${componentCode}/install`);
  },

  /**
   * 卸载组件
   * @param {string} componentCode - 组件编码
   */
  uninstall(componentCode) {
    return api.post(`/components/${componentCode}/uninstall`);
  },

  /**
   * 升级组件
   * @param {string} componentCode - 组件编码
   */
  upgrade(componentCode) {
    return api.post(`/components/${componentCode}/upgrade`);
  },

  /**
   * 获取已安装组件列表
   * @param {Object} params - 查询参数
   */
  getInstalled(params = {}) {
    return api.get("/installed", { params });
  },

  /**
   * 评分组件
   * @param {string} componentCode - 组件编码
   * @param {number} rating - 评分 0-5
   */
  rate(componentCode, rating) {
    return api.post(`/components/${componentCode}/rate`, { rating });
  },

  // ==================== 管理员接口 ====================

  /**
   * 发布组件
   * @param {Object} data - 组件数据
   */
  publish(data) {
    return api.post("/components", data);
  },

  /**
   * 更新组件
   * @param {string} componentCode - 组件编码
   * @param {Object} data - 更新数据
   */
  update(componentCode, data) {
    return api.put(`/components/${componentCode}`, data);
  },

  /**
   * 删除组件
   * @param {string} componentCode - 组件编码
   */
  delete(componentCode) {
    return api.delete(`/components/${componentCode}`);
  },
};

export default componentMarketApi;
