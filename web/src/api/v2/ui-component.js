/**
 * UI组件管理 API
 * 用于管理可与数据视图绑定的UI组件
 */
import { createApiV2 } from "./index";

const api = createApiV2("/ui-components");

export const uiComponentApi = {
  /**
   * 获取UI组件列表
   * @param {Object} params - 查询参数
   * @param {string} [params.component_type] - 组件类型筛选
   * @param {boolean} [params.is_active] - 激活状态筛选
   * @param {string} [params.keyword] - 关键词搜索
   * @param {number} [params.page] - 页码
   * @param {number} [params.page_size] - 每页数量
   */
  getList(params = {}) {
    return api.get("/", { params });
  },

  /**
   * 获取组件类型列表
   */
  getTypes() {
    return api.get("/types");
  },

  /**
   * 获取UI组件详情
   * @param {string} componentCode - 组件编码
   */
  getDetail(componentCode) {
    return api.get(`/${componentCode}`);
  },

  /**
   * 创建UI组件
   * @param {Object} data - 组件数据
   */
  create(data) {
    return api.post("/", data);
  },

  /**
   * 更新UI组件
   * @param {string} componentCode - 组件编码
   * @param {Object} data - 更新数据
   */
  update(componentCode, data) {
    return api.put(`/${componentCode}`, data);
  },

  /**
   * 删除UI组件
   * @param {string} componentCode - 组件编码
   */
  delete(componentCode) {
    return api.delete(`/${componentCode}`);
  },

  /**
   * 获取可绑定组件列表（用于数据视图绑定）
   * 只返回激活状态的组件
   */
  getBindableComponents() {
    return api.get("/", {
      params: {
        is_active: true,
        page_size: 100,
      },
    });
  },
};

export default uiComponentApi;
