/**
 * 服务配置管理API
 */
import requestV2 from "@/api/requestV2";

export const serviceConfigApi = {
  /**
   * 获取服务配置
   */
  getConfig: () => requestV2.get("/service-config"),

  /**
   * 更新服务配置
   * @param {Object} data 配置数据
   */
  updateConfig: (data) => requestV2.put("/service-config", data),

  /**
   * 测试服务连接
   * @param {Object} params 连接参数
   */
  testConnection: (params) =>
    requestV2.post("/service-config/test-connection", null, { params }),
};

export default serviceConfigApi;
