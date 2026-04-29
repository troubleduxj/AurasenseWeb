/**
 * 设备管理 API - Shared 层适配器
 * 使用 shared API 层，保持与现有 API 接口兼容
 */

import { requestV2 } from "@/utils/http/v2-interceptors";

function toListResult(result) {
  const payload = result?.data ?? result;
  const data =
    payload?.items ?? (Array.isArray(payload) ? payload : payload?.data ?? []);
  const total =
    result?.total ??
    payload?.total ??
    payload?.meta?.total ??
    result?.meta?.total ??
    (Array.isArray(data) ? data.length : 0);
  const meta = result?.meta ?? payload?.meta;
  return { data, meta, total };
}

function toDataResult(result) {
  return { data: result?.data ?? result };
}

// ========== 设备类型 API ==========

export const deviceTypeApi = {
  // 获取设备类型列表
  list: async (params = {}) => {
    const result = await requestV2.get("/devices/types", { params });
    return toListResult(result);
  },

  // 获取设备类型详情
  get: async (typeCode) => {
    const result = await requestV2.get(`/devices/types/${typeCode}`);
    return toDataResult(result);
  },

  // 创建设备类型
  create: async (data = {}) => {
    const result = await requestV2.post("/devices/types", data);
    return toDataResult(result);
  },

  // 更新设备类型
  update: async (typeCodeOrData, data = {}) => {
    let typeCode, updateData;

    if (typeof typeCodeOrData === "object" && typeCodeOrData.type_code) {
      typeCode = typeCodeOrData.type_code;
      updateData = { ...typeCodeOrData };
      delete updateData.type_code;
    } else {
      typeCode = typeCodeOrData;
      updateData = data;
    }

    const result = await requestV2.put(
      `/devices/types/${typeCode}`,
      updateData
    );
    return toDataResult(result);
  },

  // 删除设备类型
  delete: async (typeCodeOrData, params = {}) => {
    const typeCode =
      typeof typeCodeOrData === "object" && typeCodeOrData.type_code
        ? typeCodeOrData.type_code
        : typeCodeOrData;

    const result = await requestV2.delete(`/devices/types/${typeCode}`, {
      params,
    });
    return toDataResult(result);
  },

  // 批量操作
  batchCreate: async (items) => {
    const results = await Promise.all(
      items.map((item) => deviceTypeApi.create(item))
    );
    return { data: results.map((r) => r.data ?? r) };
  },

  batchUpdate: async (items) => {
    const results = await Promise.all(
      items.map((item) => deviceTypeApi.update(item.type_code, item))
    );
    return { data: results.map((r) => r.data ?? r) };
  },

  batchDelete: async (items, params = {}) => {
    // 优先使用新版批量删除接口 (基于ID)
    const ids = items.map((item) =>
      typeof item === "object" ? item.id : item
    );
    const result = await requestV2.post("/devices/types/batch-delete", {
      ids,
      ...params,
    });
    return toDataResult(result);
  },

  // 搜索
  search: async (params) => {
    const result = await requestV2.get("/devices/types/search", { params });
    return toDataResult(result);
  },
};

// ========== 设备管理 API ==========

export const deviceApi = {
  // 获取设备列表
  list: async (params = {}) => {
    const result = await requestV2.get("/devices", { params });
    return toListResult(result);
  },

  // 获取设备详情
  get: async (id) => {
    const result = await requestV2.get(`/devices/${id}`);
    return toDataResult(result);
  },

  // 根据设备编码获取
  getByCode: async (deviceCode) => {
    const result = await requestV2.get(`/devices/code/${deviceCode}`);
    return toDataResult(result);
  },

  // 创建设备
  create: async (data) => {
    const result = await requestV2.post("/devices", data);
    return toDataResult(result);
  },

  // 更新设备
  update: async (id, data) => {
    const result = await requestV2.put(`/devices/${id}`, data);
    return toDataResult(result);
  },

  // 删除设备
  delete: async (id) => {
    const result = await requestV2.delete(`/devices/${id}`);
    return toDataResult(result);
  },

  // 获取关联统计
  getRelatedCounts: async (id) => {
    const result = await requestV2.get(`/devices/${id}/related-counts`);
    return toDataResult(result);
  },

  // 批量删除
  batchDelete: async (ids) => {
    const result = await requestV2.post("/devices/batch-delete", { ids });
    return toDataResult(result);
  },

  // 获取设备统计
  getStats: async () => {
    const result = await requestV2.get("/devices/statistics");
    return toDataResult(result);
  },

  // 搜索设备
  search: async (params) => {
    const result = await requestV2.get("/devices/search", { params });
    return toDataResult(result);
  },

  // 获取设备报警记录
  getAlarms: async (params) => {
    const result = await requestV2.get("/devices/alarms", { params });
    return toListResult(result);
  },

  // 获取设备字段配置
  getFieldConfig: async (typeCode) => {
    try {
      const result = await requestV2.get(
        `/device/config/device-fields/${typeCode}`
      );
      return toDataResult(result);
    } catch (error) {
      if (error?.response?.status === 404) {
        const fallbackResult = await requestV2.get(
          `/devices/types/${typeCode}/field-config`
        );
        return toDataResult(fallbackResult);
      }
      throw error;
    }
  },
};

// ========== 默认导出（兼容现有代码） ==========

export default {
  deviceTypeApi,
  deviceApi,

  // 简化导出
  ...deviceApi,
};

/**
 * 使用说明：
 *
 * 旧方式（保持兼容）：
 * import { deviceTypeApi, deviceApi } from '@/api/device-v2';
 *
 * 新方式（推荐）：
 * import { deviceTypeApi, deviceApi } from '@/api/device-shared';
 *
 * 或直接使用 shared：
 * import sharedApi from '@/api/shared';
 * await sharedApi.device.getDevices({ page: 1 });
 */
