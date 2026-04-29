/**
 * 数据源管理 API (v2)
 */

import { requestV2 } from "@/utils/http/v2-interceptors";

export const datasourceApi = {
  /**
   * 获取数据源列表
   */
  getList: (params = {}) => requestV2.get("/datasources", { params }),

  /**
   * 获取数据源详情
   */
  getDetail: (datasourceCode) => requestV2.get(`/datasources/${datasourceCode}`),

  /**
   * 创建数据源
   */
  create: (data) => requestV2.post("/datasources", data),

  /**
   * 更新数据源
   */
  update: (datasourceCode, data) => requestV2.put(`/datasources/${datasourceCode}`, data),

  /**
   * 删除数据源
   */
  delete: (datasourceCode) => requestV2.delete(`/datasources/${datasourceCode}`),

  /**
   * 测试数据源连接
   */
  testConnection: (datasourceCode) => requestV2.post(`/datasources/${datasourceCode}/test`),

  /**
   * 获取数据源树结构（懒加载）
   */
  getTree: (datasourceCode, params = {}) => 
    requestV2.get(`/datasources/${datasourceCode}/tree`, { params }),

  /**
   * 获取数据源表列表
   */
  getTables: (datasourceCode, params = {}) => 
    requestV2.get(`/datasources/${datasourceCode}/tables`, { params }),

  /**
   * 获取表结构（列信息）
   */
  getTableColumns: (datasourceCode, tableName, params = {}) =>
    requestV2.get(`/datasources/${datasourceCode}/tables/${tableName}/columns`, { params }),

  /**
   * 获取超级表的子表列表（TDengine）
   */
  getSubtables: (datasourceCode, stableName, params = {}) =>
    requestV2.get(`/datasources/${datasourceCode}/stables/${stableName}/subtables`, { params }),

  /**
   * 获取超级表结构（TDengine）
   */
  getStableSchema: (datasourceCode, stableName) =>
    requestV2.get(`/datasources/${datasourceCode}/stables/${stableName}/schema`),

  /**
   * 同步数据源配置到环境变量
   */
  syncToEnv: (datasourceCode) =>
    requestV2.post(`/datasources/${datasourceCode}/sync-to-env`),
};

export default datasourceApi;
