/**
 * 连接配置管理API
 * 用于"连接配置"页面管理TDengine、Redis等服务配置
 */
import { requestV2 } from "@/utils/http/v2-interceptors";

export const connectionConfigApi = {
  /**
   * 获取连接配置
   */
  getConfig: () => requestV2.get("/connection-config"),

  /**
   * 更新TDengine配置
   * @param {Object} data TDengine配置数据
   */
  updateTDengine: (data) => requestV2.put("/connection-config/tdengine", data),

  /**
   * 更新Redis配置
   * @param {Object} data Redis配置数据
   */
  updateRedis: (data) => requestV2.put("/connection-config/redis", data),

  /**
   * 测试服务连接
   * @param {Object} params 连接参数
   */
  testConnection: (params) =>
    requestV2.post("/connection-config/test-connection", null, { params }),
};

export default connectionConfigApi;
