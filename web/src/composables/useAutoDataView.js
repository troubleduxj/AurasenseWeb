/**
 * 自动数据视图绑定 Composable
 *
 * 根据设备分类自动匹配对应的数据视图
 * 实现"约定优于配置"的绑定模式
 */
import { ref, computed, watch, onMounted } from "vue";
import { useDataView } from "./useDataView";
import { dataViewApi } from "@/api/v2/data-view";

/**
 * 自动数据视图绑定 Hook
 *
 * @param {string|Ref<string>} deviceTypeCode - 设备分类编码
 * @param {Object} options - 配置选项
 * @param {string} options.fallbackViewCode - 无匹配时的降级视图编码
 * @param {string} options.preferredViewType - 优先选择的视图类型 (simple|composite|computed)
 * @param {boolean} options.autoLoad - 是否自动加载数据
 * @param {Object} options.defaultParams - 默认查询参数
 *
 * @example
 * // 基础用法
 * const { data, loading, query } = useAutoDataView('welding')
 *
 * // 带降级视图
 * const { data, viewCode } = useAutoDataView('welding', {
 *   fallbackViewCode: 'default_device_view'
 * })
 */
export function useAutoDataView(deviceTypeCode, options = {}) {
  const {
    fallbackViewCode = null,
    preferredViewType = null,
    autoLoad = false,
    defaultParams = {},
  } = options;

  // 匹配状态
  const matchedViewCode = ref(null);
  const matchedView = ref(null);
  const matchLoading = ref(false);
  const matchError = ref(null);
  const isMatched = ref(false);

  // 内部 useDataView 实例
  let dataViewInstance = null;

  // 数据状态（代理）
  const data = ref(null);
  const loading = ref(false);
  const error = ref(null);
  const viewInfo = ref(null);

  /**
   * 查找匹配的视图
   */
  async function findMatchingView() {
    const typeCode =
      typeof deviceTypeCode === "string"
        ? deviceTypeCode
        : deviceTypeCode?.value;

    console.debug("[useAutoDataView] 开始匹配视图, deviceTypeCode:", typeCode);

    if (!typeCode) {
      console.debug(
        "[useAutoDataView] 没有设备类型编码，使用降级视图:",
        fallbackViewCode
      );
      matchedViewCode.value = fallbackViewCode;
      isMatched.value = false;
      return null;
    }

    matchLoading.value = true;
    matchError.value = null;

    try {
      // 查询该设备分类关联的视图
      console.debug("[useAutoDataView] 查询视图列表, params:", {
        device_type_code: typeCode,
        is_active: true,
      });
      const res = await dataViewApi.getViews({
        device_type_code: typeCode,
        is_active: true,
      });

      console.debug("[useAutoDataView] 视图列表响应:", res);

      let views = res.success ? res.data || [] : [];

      // 如果指定了优先视图类型，先过滤
      if (preferredViewType) {
        const filtered = views.filter((v) => v.view_type === preferredViewType);
        if (filtered.length > 0) {
          views = filtered;
        }
      }

      if (views.length > 0) {
        // 优先级排序：simple > composite > computed
        const priorityOrder = ["simple", "composite", "computed"];
        const sorted = [...views].sort((a, b) => {
          const aIndex = priorityOrder.indexOf(a.view_type);
          const bIndex = priorityOrder.indexOf(b.view_type);
          return aIndex - bIndex;
        });

        matchedViewCode.value = sorted[0].view_code;
        matchedView.value = sorted[0];
        isMatched.value = true;
        console.debug("[useAutoDataView] 匹配成功:", matchedViewCode.value);
      } else {
        // 无匹配，使用降级视图
        matchedViewCode.value = fallbackViewCode;
        matchedView.value = null;
        isMatched.value = false;
        console.debug(
          "[useAutoDataView] 无匹配视图，使用降级视图:",
          fallbackViewCode
        );
      }

      return matchedViewCode.value;
    } catch (err) {
      console.error("[useAutoDataView] 自动匹配数据视图失败:", err);
      matchError.value = err;
      matchedViewCode.value = fallbackViewCode;
      isMatched.value = false;
      return null;
    } finally {
      matchLoading.value = false;
    }
  }

  /**
   * 初始化或更新 dataView 实例
   */
  function initDataView() {
    if (!matchedViewCode.value) {
      dataViewInstance = null;
      return;
    }

    // 创建新的 useDataView 实例
    dataViewInstance = useDataView(matchedViewCode.value, {
      autoLoad: false,
      defaultParams,
    });

    // 同步状态
    viewInfo.value = dataViewInstance.viewInfo.value;
  }

  /**
   * 执行查询
   * @param {Object} params - 查询参数
   */
  async function query(params = {}) {
    if (!matchedViewCode.value) {
      // 尝试先匹配视图
      await findMatchingView();
      initDataView();
    }

    if (!dataViewInstance) {
      // 没有匹配到视图，返回 null 而不是抛出错误
      // 这样调用方可以使用设备原始数据
      error.value = null;
      return null;
    }

    loading.value = true;
    error.value = null;

    try {
      const result = await dataViewInstance.query(params);
      data.value = result;
      error.value = dataViewInstance.error.value;
      // 同步视图信息（包含字段映射）
      viewInfo.value = dataViewInstance.viewInfo.value;
      return result;
    } catch (err) {
      // 静默处理错误，让调用方决定如何处理
      error.value = err;
      return null;
    } finally {
      loading.value = false;
    }
  }

  /**
   * 刷新数据
   */
  async function refresh() {
    if (dataViewInstance) {
      loading.value = true;
      try {
        const result = await dataViewInstance.refresh();
        data.value = result;
        return result;
      } finally {
        loading.value = false;
      }
    }
    return null;
  }

  /**
   * 重新匹配视图
   */
  async function rematch() {
    await findMatchingView();
    initDataView();
  }

  /**
   * 获取视图详情
   */
  async function fetchViewInfo() {
    if (dataViewInstance) {
      const info = await dataViewInstance.fetchViewInfo();
      viewInfo.value = info;
      return info;
    }
    return null;
  }

  /**
   * 重置状态
   */
  function reset() {
    data.value = null;
    error.value = null;
    loading.value = false;
    if (dataViewInstance) {
      dataViewInstance.reset();
    }
  }

  // 监听设备分类变化，自动重新匹配
  if (typeof deviceTypeCode !== "string") {
    watch(deviceTypeCode, async () => {
      await rematch();
    });
  }

  // 初始化
  onMounted(async () => {
    await findMatchingView();
    initDataView();

    if (autoLoad && matchedViewCode.value) {
      await query(defaultParams);
    }
  });

  return {
    // 匹配状态
    viewCode: matchedViewCode,
    matchedView,
    matchLoading,
    matchError,
    isMatched,

    // 数据状态
    data,
    loading: computed(() => matchLoading.value || loading.value),
    error: computed(() => matchError.value || error.value),
    viewInfo,

    // 计算属性
    hasData: computed(() => data.value !== null && data.value !== undefined),
    hasError: computed(() => error.value !== null || matchError.value !== null),

    // 方法
    query,
    refresh,
    reset,
    rematch,
    fetchViewInfo,
    findMatchingView,
  };
}

export default useAutoDataView;
