/**
 * 数据视图查询 Composable
 *
 * 提供数据视图的查询、缓存管理等功能
 */
import { ref, reactive, computed } from "vue";
import { dataViewApi } from "@/api/v2/data-view";

/**
 * 数据视图查询 Hook
 * @param {string} viewCode - 视图编码
 * @param {Object} options - 配置选项
 */
export function useDataView(viewCode, options = {}) {
  const { autoLoad = false, defaultParams = {}, cacheEnabled = true } = options;

  // 状态
  const loading = ref(false);
  const error = ref(null);
  const data = ref(null);
  const viewInfo = ref(null);

  // 查询参数
  const queryParams = reactive({
    ...defaultParams,
  });

  // 计算属性
  const hasData = computed(
    () => data.value !== null && data.value !== undefined
  );
  const hasError = computed(() => error.value !== null);

  /**
   * 获取视图详情
   */
  async function fetchViewInfo() {
    if (!viewCode) return null;

    try {
      const res = await dataViewApi.getView(viewCode);
      if (res.success) {
        viewInfo.value = res.data;
        return res.data;
      }
      return null;
    } catch (err) {
      console.error("获取视图详情失败:", err);
      return null;
    }
  }

  /**
   * 执行查询
   * @param {Object} params - 查询参数
   */
  async function query(params = {}) {
    if (!viewCode) {
      error.value = new Error("视图编码不能为空");
      return null;
    }

    loading.value = true;
    error.value = null;

    try {
      const mergedParams = { ...queryParams, ...params };
      const deviceCode = mergedParams.device_code;
      const useCache = cacheEnabled && mergedParams.use_cache !== false;

      console.debug("[useDataView] 执行查询:", {
        viewCode,
        deviceCode,
        useCache,
      });

      const res = await dataViewApi.query(viewCode, deviceCode, useCache);

      console.debug("[useDataView] 查询响应:", res);

      if (res.success) {
        // 后端返回格式: { data: { data: {...实际数据}, from_cache, view_info, ... } }
        // 需要提取 res.data.data 作为实际的字段数据
        const queryResult = res.data;
        data.value = queryResult?.data || queryResult;
        // 保存视图信息（包含字段映射）
        if (queryResult?.view_info) {
          viewInfo.value = queryResult.view_info;
        }
        console.debug(
          "[useDataView] 查询成功, data:",
          data.value,
          "viewInfo:",
          viewInfo.value
        );
        return data.value;
      } else {
        error.value = new Error(res.message || "查询失败");
        console.warn("[useDataView] 查询失败:", res.message);
        return null;
      }
    } catch (err) {
      error.value = err;
      console.error("[useDataView] 查询数据视图失败:", err);
      return null;
    } finally {
      loading.value = false;
    }
  }

  /**
   * POST 方式查询（支持复杂参数）
   * @param {Object} params - 查询参数
   */
  async function queryPost(params = {}) {
    if (!viewCode) {
      error.value = new Error("视图编码不能为空");
      return null;
    }

    loading.value = true;
    error.value = null;

    try {
      const mergedParams = { ...queryParams, ...params };
      const res = await dataViewApi.queryPost(viewCode, mergedParams);
      if (res.success) {
        // 后端返回格式: { data: { data: {...实际数据}, from_cache, view_info, ... } }
        const queryResult = res.data;
        data.value = queryResult?.data || queryResult;
        return data.value;
      } else {
        error.value = new Error(res.message || "查询失败");
        return null;
      }
    } catch (err) {
      error.value = err;
      console.error("查询数据视图失败:", err);
      return null;
    } finally {
      loading.value = false;
    }
  }

  /**
   * 刷新数据（强制跳过缓存）
   */
  async function refresh() {
    return query({ use_cache: false });
  }

  /**
   * 清除缓存
   */
  async function clearCache() {
    if (!viewCode) return false;

    try {
      await dataViewApi.clearCache(viewCode);
      return true;
    } catch (err) {
      console.error("清除缓存失败:", err);
      return false;
    }
  }

  /**
   * 重置状态
   */
  function reset() {
    data.value = null;
    error.value = null;
    loading.value = false;
  }

  /**
   * 更新查询参数
   * @param {Object} params - 新参数
   */
  function setParams(params) {
    Object.assign(queryParams, params);
  }

  // 自动加载
  if (autoLoad && viewCode) {
    query();
  }

  return {
    // 状态
    loading,
    error,
    data,
    viewInfo,
    queryParams,

    // 计算属性
    hasData,
    hasError,

    // 方法
    query,
    queryPost,
    refresh,
    clearCache,
    reset,
    setParams,
    fetchViewInfo,
  };
}

/**
 * 数据视图管理 Hook
 * 提供视图的 CRUD 操作
 */
export function useDataViewManagement() {
  const loading = ref(false);
  const error = ref(null);
  const list = ref([]);
  const total = ref(0);
  const currentPage = ref(1);
  const pageSize = ref(20);

  /**
   * 获取视图列表
   */
  async function fetchList(params = {}) {
    loading.value = true;
    error.value = null;

    try {
      const res = await dataViewApi.getViews({
        page: currentPage.value,
        page_size: pageSize.value,
        ...params,
      });
      if (res.success) {
        list.value = res.data || [];
        total.value = res.pagination?.total || res.total || 0;
      }
      return res;
    } catch (err) {
      error.value = err;
      console.error("获取视图列表失败:", err);
      return null;
    } finally {
      loading.value = false;
    }
  }

  /**
   * 创建视图
   */
  async function createView(data) {
    loading.value = true;
    error.value = null;

    try {
      const res = await dataViewApi.createView(data);
      return res.data;
    } catch (err) {
      error.value = err;
      throw err;
    } finally {
      loading.value = false;
    }
  }

  /**
   * 更新视图
   */
  async function updateView(code, data) {
    loading.value = true;
    error.value = null;

    try {
      const res = await dataViewApi.updateView(code, data);
      return res.data;
    } catch (err) {
      error.value = err;
      throw err;
    } finally {
      loading.value = false;
    }
  }

  /**
   * 删除视图
   */
  async function deleteView(code) {
    loading.value = true;
    error.value = null;

    try {
      await dataViewApi.deleteView(code);
      return true;
    } catch (err) {
      error.value = err;
      throw err;
    } finally {
      loading.value = false;
    }
  }

  /**
   * 添加字段映射
   */
  async function addFieldMapping(viewCode, fieldData) {
    try {
      const res = await dataViewApi.addFieldMapping(viewCode, fieldData);
      return res.data;
    } catch (err) {
      error.value = err;
      throw err;
    }
  }

  /**
   * 更新字段映射
   */
  async function updateFieldMapping(viewCode, fieldId, fieldData) {
    try {
      const res = await dataViewApi.updateFieldMapping(
        viewCode,
        fieldId,
        fieldData
      );
      return res.data;
    } catch (err) {
      error.value = err;
      throw err;
    }
  }

  /**
   * 删除字段映射
   */
  async function deleteFieldMapping(viewCode, fieldId) {
    try {
      await dataViewApi.deleteFieldMapping(viewCode, fieldId);
      return true;
    } catch (err) {
      error.value = err;
      throw err;
    }
  }

  return {
    // 状态
    loading,
    error,
    list,
    total,
    currentPage,
    pageSize,

    // 方法
    fetchList,
    createView,
    updateView,
    deleteView,
    addFieldMapping,
    updateFieldMapping,
    deleteFieldMapping,
  };
}

export default useDataView;
