import { requestV2 } from "@/utils/http/v2-interceptors";

const Api = {
  Base: "/page-config",
};

/**
 * 获取页面配置列表
 * @param {Object} params 查询参数
 */
export const getPageConfigList = (params) => {
  return requestV2.get(Api.Base, { params });
};

/**
 * 获取页面配置详情
 * @param {Number} id 页面ID
 */
export const getPageConfig = (id) => {
  return requestV2.get(`${Api.Base}/${id}`);
};

/**
 * 根据编码获取页面配置详情
 * @param {String} code 页面编码
 */
export const getPageConfigByCode = (code) => {
  return requestV2.get(`${Api.Base}/code/${code}`);
};

/**
 * 创建页面配置
 * @param {Object} data 页面配置数据
 */
export const createPageConfig = (data) => {
  return requestV2.post(Api.Base, data);
};

/**
 * 更新页面配置
 * @param {Number} id 页面ID
 * @param {Object} data 页面配置数据
 */
export const updatePageConfig = (id, data) => {
  return requestV2.put(`${Api.Base}/${id}`, data);
};

/**
 * 删除页面配置
 * @param {Number} id 页面ID
 */
export const deletePageConfig = (id) => {
  return requestV2.delete(`${Api.Base}/${id}`);
};

/**
 * 发布页面
 * @param {Number} id 页面ID
 * @param {Object} config 发布配置
 */
export const publishPage = (id, config) => {
  return requestV2.post(`${Api.Base}/${id}/publish`, config);
};

/**
 * 取消发布页面
 * @param {Number} id 页面ID
 */
export const unpublishPage = (id) => {
  return requestV2.post(`${Api.Base}/${id}/unpublish`);
};

/**
 * 获取页面发布状态
 * @param {Number} id 页面ID
 */
export const getPublishStatus = (id) => {
  return requestV2.get(`${Api.Base}/${id}/publish-status`);
};

/**
 * 获取菜单树（用于发布时选择父菜单）
 */
export const getMenuTreeForPublish = () => {
  return requestV2.get(`${Api.Base}/menu-tree`);
};

/**
 * 获取可用角色列表（用于发布时配置权限）
 */
export const getRolesForPublish = () => {
  return requestV2.get(`${Api.Base}/roles`);
};
