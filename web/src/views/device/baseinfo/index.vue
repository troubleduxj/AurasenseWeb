<script setup lang="ts">
import { computed, h, onMounted, onUnmounted, ref, watch } from "vue";
import {
  NButton,
  NCard,
  NDataTable,
  NPagination,
  NTag,
  NTabs,
  NTabPane,
  NSwitch,
  NTooltip,
  useMessage,
  useDialog,
} from "naive-ui";

import CommonPage from "@/components/page/CommonPage.vue";
import CrudModal from "@/components/table/CrudModal.vue";
import TheIcon from "@/components/icon/TheIcon.vue";
import ViewToggle from "@/components/common/ViewToggle.vue";
import DeviceInfoSearchBar from "@/components/query-bar/DeviceInfoSearchBar.vue";
import { PermissionDataWrapper } from "@/components/Permission";
import PermissionButton from "@/components/Permission/PermissionButton.vue";
import DeviceBasicForm from "./components/DeviceBasicForm.vue";
import DeviceAttributeForm from "./components/DeviceAttributeForm.vue";
import DeviceAlarmRules from "./components/DeviceAlarmRules.vue";
import { DeviceInfoCard } from "@/components/card";

import { renderIcon } from "@/utils";
import { deviceApi, deviceTypeApi } from "@/api/device-shared";
import { useRouter } from "vue-router";

defineOptions({ name: "设备基础信息" });

// ==================== 类型定义 ====================

interface QueryItems {
  device_type: string;
  [key: string]: any;
}

interface DeviceType {
  type_code: string;
  type_name: string;
  [key: string]: any;
}

interface DeviceInfo {
  id?: string | number;
  device_code: string;
  device_name: string;
  device_type: string;
  device_model: string;
  manufacturer: string;
  online_address: string;
  status?: string;
  [key: string]: any;
}

const queryItems = ref<QueryItems>({
  device_type: "", // 默认选择全部设备
});
const $message = useMessage();
const dialog = useDialog();
const router = useRouter();

// 设备类型数据
const deviceTypes = ref<DeviceType[]>([]);

// 表单初始化内容
const initForm = {
  device_name: "",
  manufacturer: "",
  device_code: "",
  device_type: "", // 新建设备时设备类型默认为空
  device_model: "",
  online_address: "",
  is_virtual: false,
  is_locked: true, // 新建设备默认为锁定状态
  parent_id: null,
  attributes: {}, // 使用对象存储KV对
};

// 设备数据
const tableData = ref([]); // 用于表格视图
const cardData = ref([]); // 用于卡片视图
const loading = ref(false);

// 分页数据
const pagination = ref({
  page: 1,
  pageSize: 20, // 默认每页20个
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [20, 24, 48, 96],
  showQuickJumper: true,
  prefix: ({ itemCount }) => `共 ${itemCount} 条`,
  suffix: ({ startIndex, endIndex }) => `显示 ${startIndex}-${endIndex} 条`,
});

// 显示模式
const viewMode = ref("card"); // 'table' 或 'card'

// 是否启用数据视图（从 localStorage 读取，支持界面切换）
const enableDataView = ref(
  localStorage.getItem("device_enable_data_view") === "true"
);

// 切换数据视图模式
const toggleDataView = (value) => {
  enableDataView.value = value;
  localStorage.setItem("device_enable_data_view", value ? "true" : "false");
  if (value) {
    $message.success("已启用数据视图模式，卡片将从数据视图获取扩展数据");
  } else {
    $message.info("已关闭数据视图模式");
  }
};

// 视图切换选项
const viewOptions = [
  {
    value: "table",
    label: "表格",
    icon: "material-symbols:table-chart",
  },
  {
    value: "card",
    label: "卡片",
    icon: "material-symbols:grid-view",
  },
];

// 选中行
const checkedRowKeys = ref([]);

// 模态框状态
const modalVisible = ref(false);
const modalTitle = ref("");
const modalAction = ref("");
const modalLoading = ref(false);
const modalForm = ref({ ...initForm });
const deviceFormRef = ref(null);
const attributeFormRef = ref(null);

// 事件列表相关
const eventList = ref([]);
const eventLoading = ref(false);
const eventPagination = ref({
  page: 1,
  pageSize: 10,
  itemCount: 0,
});

const eventColumns: any[] = [
  { title: "报警时间", key: "alarm_time", width: 160 },
  { title: "报警代码", key: "alarm_code", width: 100 },
  { title: "报警内容", key: "alarm_message", ellipsis: { tooltip: true } },
  { title: "持续时间(秒)", key: "alarm_duration_sec", width: 100 },
];

const loadEvents = async (deviceCode) => {
  if (!deviceCode) return;
  eventLoading.value = true;
  try {
    const params = {
      device_code: deviceCode,
      page: eventPagination.value.page,
      page_size: eventPagination.value.pageSize,
    };
    const res = await deviceApi.getAlarms(params);
    eventList.value = res.data || [];
    eventPagination.value.itemCount = res.total || 0;
  } catch (error) {
    console.error("获取事件记录失败:", error);
  } finally {
    eventLoading.value = false;
  }
};

const handleEventPageChange = (page: number) => {
  eventPagination.value.page = page;
  if (modalForm.value.device_code) {
    loadEvents(modalForm.value.device_code);
  }
};

// 处理添加设备
const handleAdd = () => {
  modalAction.value = "add";
  modalTitle.value = "新建设备";
  modalForm.value = { ...initForm };
  modalVisible.value = true;
  eventList.value = []; // 清空事件
};

// 处理编辑设备
const handleEdit = async (row: DeviceInfo) => {
  modalAction.value = "edit";
  modalTitle.value = "编辑设备";

  // 处理 attributes
  let attributes = {};
  if (row.attributes) {
    try {
      attributes =
        typeof row.attributes === "string"
          ? JSON.parse(row.attributes)
          : row.attributes;
    } catch (e) {
      console.error("解析属性失败", e);
    }
  }

  modalForm.value = {
    ...initForm,
    ...row,
    attributes,
  };
  modalVisible.value = true;

  // 重置事件分页并加载
  eventPagination.value.page = 1;
  loadEvents(row.device_code);
};

// 处理删除设备
const handleDelete = async (ids) => {
  const idList = Array.isArray(ids) ? ids : [ids];
  if (idList.length === 0) return;

  const executeDelete = async () => {
    try {
      if (idList.length > 1) {
        await deviceApi.batchDelete(idList);
      } else {
        await deviceApi.delete(idList[0]);
      }
      $message?.success("删除设备成功");
      checkedRowKeys.value = []; // 清空选中
      loadTableData();
    } catch (error) {
      console.error("删除设备失败:", error);
      $message?.error(`删除设备失败: ${error.message || "未知错误"}`);
    }
  };

  // 1. 单个删除：检查关联数据
  if (idList.length === 1) {
    try {
      const id = idList[0];
      // 尝试获取关联统计
      const { data: counts } = await deviceApi.getRelatedCounts(id);

      const hasRelations = Object.values(counts || {}).some((v: any) => v > 0);

      if (hasRelations) {
        const details = [];
        if ((counts as any)?.process_monitoring > 0)
          details.push(`工艺监控数据 (${(counts as any).process_monitoring})`);
        if ((counts as any)?.process_executions > 0)
          details.push(`工艺执行记录 (${(counts as any).process_executions})`);
        if ((counts as any)?.processes > 0)
          details.push(`工艺定义 (${(counts as any).processes})`);
        if ((counts as any)?.maintenance_reminders > 0)
          details.push(`维护提醒 (${(counts as any).maintenance_reminders})`);
        if ((counts as any)?.maintenance_plans > 0)
          details.push(`维护计划 (${(counts as any).maintenance_plans})`);
        if ((counts as any)?.repair_records > 0)
          details.push(`维修记录 (${(counts as any).repair_records})`);
        if ((counts as any)?.maintenance_records > 0)
          details.push(`维护记录 (${(counts as any).maintenance_records})`);
        if ((counts as any)?.alarm_history > 0)
          details.push(`报警历史 (${(counts as any).alarm_history})`);

        dialog.warning({
          title: "关联数据删除确认",
          content: `检测到该设备包含以下关联数据：\n\n${details.join(
            "、"
          )}\n\n删除设备将自动清理这些数据且不可恢复，是否继续？`,
          positiveText: "确认删除",
          negativeText: "取消",
          onPositiveClick: executeDelete,
        });
        return;
      }
    } catch (e) {
      console.warn("获取关联统计失败，降级处理", e);
    }
  }

  // 2. 批量删除或无关联数据：普通确认
  dialog.warning({
    title: "删除确认",
    content: `确定删除选中的 ${idList.length} 台设备吗？此操作不可恢复。`,
    positiveText: "确认删除",
    negativeText: "取消",
    onPositiveClick: executeDelete,
  });
};

// 跳转到设备维修记录
const handleViewRepairRecords = (device) => {
  router.push({
    path: "/device-maintenance/repair-records",
    query: {
      device_id: device.id,
      device_name: device.device_name,
      device_code: device.device_code,
    },
  });
};

// 卡片样式辅助函数
const getDeviceCardClass = (is_locked) => {
  const baseClass = "device-card";
  return is_locked
    ? `${baseClass} device-card--locked`
    : `${baseClass} device-card--inuse`;
};

const getStatusClass = (is_locked) => {
  return is_locked ? "status-locked" : "status-active";
};

const getStatusGradientClass = (is_locked) => {
  return is_locked ? "from-red-400 to-red-600" : "from-green-400 to-green-600";
};

const getAccentColorClass = (deviceType) => {
  const colorMap = {
    welding: "accent-blue",
    cutting: "accent-orange",
    assembly: "accent-purple",
    server: "accent-gray",
    network: "accent-teal",
    storage: "accent-indigo",
    security: "accent-red",
    other: "accent-slate",
  };
  return colorMap[deviceType] || "accent-blue";
};

const getIconBgClass = (deviceType) => {
  const bgMap = {
    welding: "icon-blue",
    cutting: "icon-orange",
    assembly: "icon-purple",
    server: "icon-gray",
    network: "icon-teal",
    storage: "icon-indigo",
    security: "icon-red",
    other: "icon-slate",
  };
  return bgMap[deviceType] || "icon-blue";
};

const getCardHeaderBgClass = (deviceType) => {
  const bgMap = {
    welding: "bg-gradient-to-r from-blue-50 to-indigo-50",
    cutting: "bg-gradient-to-r from-orange-50 to-amber-50",
    assembly: "bg-gradient-to-r from-purple-50 to-pink-50",
    server: "bg-gradient-to-r from-gray-50 to-slate-50",
    network: "bg-gradient-to-r from-teal-50 to-cyan-50",
    storage: "bg-gradient-to-r from-indigo-50 to-violet-50",
    security: "bg-gradient-to-r from-red-50 to-rose-50",
    other: "bg-gradient-to-r from-slate-50 to-gray-50",
  };
  return bgMap[deviceType] || "bg-gradient-to-r from-blue-50 to-indigo-50";
};

const getDeviceIconBgClass = (deviceType) => {
  const iconBgMap = {
    welding: "from-blue-500 to-blue-600",
    cutting: "from-orange-500 to-orange-600",
    assembly: "from-purple-500 to-purple-600",
    server: "from-gray-500 to-gray-600",
    network: "from-teal-500 to-teal-600",
    storage: "from-indigo-500 to-indigo-600",
    security: "from-red-500 to-red-600",
    other: "from-slate-500 to-slate-600",
  };
  return iconBgMap[deviceType] || "from-blue-500 to-blue-600";
};

const getOnlineStatusClass = (is_locked) => {
  return is_locked ? "bg-red-500" : "bg-green-500";
};

const getStatusBadgeClass = (is_locked) => {
  return is_locked
    ? "bg-red-50 text-red-700 border-red-200"
    : "bg-green-50 text-green-700 border-green-200";
};

const getStatusDotClass = (is_locked) => {
  return is_locked ? "bg-red-500" : "bg-green-500";
};

const getStatusTagType = (is_locked) => {
  return is_locked ? "error" : "success";
};

const getStatusText = (is_locked) => {
  return is_locked ? "锁定" : "在用";
};

// 处理保存设备
const handleSave = async () => {
  try {
    // 1. 验证基础信息
    await deviceFormRef.value?.validate();
    modalLoading.value = true;

    // 2. 获取基础表单数据
    const basicData = { ...modalForm.value };

    // 3. 获取并合并属性数据
    // attributeFormRef 可能会因为 Tab 未加载而为 null (如果用户只改了基础信息没切过去)
    // 但是 attributes 已经通过 v-model 双向绑定在 modalForm.attributes 上了
    // 不过，为了确保自定义属性(kv pair)被正确合并，最好调用 getAttributes (如果组件已挂载)
    // 如果组件未挂载，说明用户没动属性，直接用 modalForm.attributes 即可吗？
    // 注意：DeviceAttributeForm 内部逻辑是把 defined 和 custom 分离了，
    // 如果不切过去，modalForm.attributes 是原始数据（对象），这是OK的。
    // 如果切过去了，v-model 会更新。
    // 唯一的问题是 customAttributes 在组件内部维护，需要合并回对象。

    if (attributeFormRef.value) {
      const mergedAttributes = attributeFormRef.value.getAttributes();
      basicData.attributes = mergedAttributes;
    }

    if (modalAction.value === "add") {
      await deviceApi.create(basicData);
      $message?.success("新建设备成功");
    } else {
      await deviceApi.update((basicData as any).id, basicData);
      $message?.success("编辑设备成功");
    }

    modalVisible.value = false;
    getDevices(); // 统一刷新
  } catch (error) {
    console.error("保存设备失败:", error);
    // 如果是验证错误，不需要弹出toast，表单组件会有提示
    if (!error?.errorFields) {
      $message?.error(`保存设备失败: ${error.message || "未知错误"}`);
    }
  } finally {
    modalLoading.value = false;
  }
};

// 统一获取数据
const getDevices = async () => {
  loading.value = true;
  const params = {
    ...queryItems.value,
    page: pagination.value.page,
    page_size: pagination.value.pageSize,
  };
  try {
    const response = await deviceApi.list(params);
    if (response && response.data) {
      const dataItems = Array.isArray(response.data)
        ? response.data
        : response.data.items || [];
      if (Array.isArray(dataItems)) {
        tableData.value = dataItems;
        cardData.value = dataItems;
        pagination.value.itemCount =
          response.total ||
          response.meta?.total ||
          response.data.total ||
          dataItems.length;
      } else {
        tableData.value = [];
        cardData.value = [];
        pagination.value.itemCount = 0;
      }
    } else {
      tableData.value = [];
      cardData.value = [];
      pagination.value.itemCount = 0;
    }
  } catch (error) {
    console.error("获取设备列表失败:", error);
    $message?.error(`获取设备列表失败: ${error.message || "未知错误"}`);
    tableData.value = [];
    cardData.value = [];
    pagination.value.itemCount = 0;
  } finally {
    loading.value = false;
  }
};

const loadTableData = () => {
  getDevices();
};

const handleSearch = (params: any) => {
  queryItems.value = { ...params };
  pagination.value.page = 1;
  getDevices();
};

const handleReset = () => {
  queryItems.value = { device_type: "" };
  pagination.value.page = 1;
  getDevices();
};

const handlePageChange = (page: number) => {
  pagination.value.page = page;
  getDevices();
};

const handlePageSizeChange = (pageSize: number) => {
  pagination.value.pageSize = pageSize;
  pagination.value.page = 1;
  getDevices();
};

// 设备类型代码映射为中文名称
const getDeviceTypeName = (typeCode) => {
  if (deviceTypes.value && deviceTypes.value.length > 0) {
    const deviceType = deviceTypes.value.find(
      (type) => type.type_code === typeCode
    );
    if (deviceType) {
      return deviceType.type_name;
    }
  }

  const defaultTypeMap = {
    welding: "焊机",
    cutting: "切割设备",
    assembly: "装配设备",
    server: "服务器",
    network: "网络设备",
    storage: "存储设备",
    security: "安全设备",
    other: "其他",
  };

  return defaultTypeMap[typeCode] || typeCode;
};

// 获取设备类型图标
const getDeviceTypeIcon = (typeCode) => {
  if (deviceTypes.value && deviceTypes.value.length > 0) {
    const deviceType = deviceTypes.value.find(
      (type) => type.type_code === typeCode
    );
    if (deviceType && deviceType.icon) {
      return deviceType.icon;
    }
  }

  const defaultIconMap = {
    welding: "material-symbols:precision-manufacturing",
    cutting: "material-symbols:content-cut",
    assembly: "material-symbols:build",
    server: "material-symbols:dns",
    network: "material-symbols:router",
    storage: "material-symbols:storage",
    security: "material-symbols:security",
    other: "material-symbols:devices",
  };

  return defaultIconMap[typeCode] || "material-symbols:precision-manufacturing";
};

const handleContactAdmin = () => {
  $message.info("请联系系统管理员获取设备信息查看权限");
};

// 加载设备类型数据
const loadDeviceTypes = async () => {
  try {
    const response = await deviceTypeApi.list();
    if (response && response.data) {
      const typeData = Array.isArray(response.data)
        ? response.data
        : response.data.items || [];
      deviceTypes.value = typeData;
    }
  } catch (error) {
    console.warn("获取设备类型失败，使用默认选项:", error);
  }
};

onMounted(async () => {
  try {
    await loadDeviceTypes();
    await getDevices();
  } catch (error) {
    console.error("设备数据加载失败:", error);
  }
});

// 监听视图模式切换
const stopWatchViewMode = watch(viewMode, (newMode) => {
  pagination.value.pageSize = 20;
  pagination.value.page = 1;
  getDevices();
});

onUnmounted(() => {
  stopWatchViewMode();
  tableData.value = [];
  cardData.value = [];
});

const deviceTypeOptions = computed(() => {
  const baseOptions = [{ label: "全部设备", value: "" }];
  if (deviceTypes.value && deviceTypes.value.length > 0) {
    const dynamicOptions = deviceTypes.value.map((type) => ({
      label: type.type_name,
      value: type.type_code,
    }));
    return [...baseOptions, ...dynamicOptions];
  }
  const defaultOptions = [
    { label: "焊机", value: "welding" },
    { label: "切割设备", value: "cutting" },
    { label: "装配设备", value: "assembly" },
    { label: "服务器", value: "server" },
    { label: "网络设备", value: "network" },
    { label: "存储设备", value: "storage" },
    { label: "安全设备", value: "security" },
    { label: "其他", value: "other" },
  ];
  return [...baseOptions, ...defaultOptions];
});

const columns: any[] = [
  { type: "selection" },
  {
    title: "设备名称",
    key: "device_name",
    width: 150,
    ellipsis: { tooltip: true },
    align: "center",
  },
  {
    title: "设备厂家",
    key: "manufacturer",
    width: 120,
    ellipsis: { tooltip: true },
    align: "center",
  },
  {
    title: "设备编码",
    key: "device_code",
    width: 180,
    ellipsis: { tooltip: true },
    align: "center",
  },
  {
    title: "设备类型",
    key: "device_type",
    width: 120,
    align: "center",
    render(row: DeviceInfo) {
      return h(
        NTag,
        { type: "info" },
        { default: () => getDeviceTypeName(row.device_type) }
      );
    },
  },
  {
    title: "设备型号",
    key: "device_model",
    width: 150,
    ellipsis: { tooltip: true },
    align: "center",
  },
  {
    title: "在线地址",
    key: "online_address",
    width: 140,
    ellipsis: { tooltip: true },
    align: "center",
  },
  {
    title: "操作",
    key: "actions",
    width: 360,
    align: "center",
    fixed: "right",
    hideInExcel: true,
    render(row: DeviceInfo) {
      return [
        h(
          PermissionButton,
          {
            permission: "GET /api/v2/device/maintenance/repair-records",
            size: "small",
            type: "info",
            secondary: true,
            onClick: () => handleViewRepairRecords(row),
          },
          {
            default: () => "维修记录",
            icon: renderIcon("mdi:clipboard-text-outline", { size: 14 }),
          }
        ),
        h(
          PermissionButton,
          {
            permission: "GET /api/v2/devices/{device_id}/history",
            size: "small",
            type: "info",
            secondary: true,
            style: "margin-left: 8px;",
            onClick: () => {
              router.push({
                path: "/data-model/preview",
                query: {
                  device_code: row.device_code,
                  device_name: row.device_name,
                  device_type: row.device_type,
                },
              });
            },
          },
          {
            default: () => "查看数据",
            icon: renderIcon("mdi:chart-line", { size: 14 }),
          }
        ),
        h(
          PermissionButton,
          {
            permission: "PUT /api/v2/devices/{id}",
            size: "small",
            type: "primary",
            secondary: true,
            style: "margin-left: 8px;",
            onClick: () => handleEdit(row),
          },
          {
            default: () => "编辑",
            icon: renderIcon("material-symbols:edit-outline", { size: 14 }),
          }
        ),
        h(
          PermissionButton,
          {
            permission: "DELETE /api/v2/devices/{id}",
            size: "small",
            type: "error",
            style: "margin-left: 8px;",
            onClick: () => handleDelete([row.id!]),
          },
          {
            default: () => "删除",
            icon: renderIcon("material-symbols:delete-outline", { size: 14 }),
          }
        ),
      ];
    },
  },
];
</script>

<template>
  <CommonPage show-footer>
    <template #action>
      <div class="w-full flex items-center justify-between">
        <!-- 左侧：数据视图开关（仅卡片模式显示） -->
        <div class="flex items-center gap-2">
          <template v-if="viewMode === 'card'">
            <NTooltip trigger="hover">
              <template #trigger>
                <div
                  class="flex items-center gap-2 rounded-md bg-gray-50 px-3 py-1 dark:bg-gray-800"
                >
                  <TheIcon
                    icon="material-symbols:database"
                    :size="16"
                    class="text-gray-500"
                  />
                  <span class="text-sm text-gray-600 dark:text-gray-400"
                    >数据视图</span
                  >
                  <NSwitch
                    :value="enableDataView"
                    size="small"
                    @update:value="toggleDataView"
                  />
                </div>
              </template>
              <div class="max-w-xs">
                <p class="mb-1 font-medium">数据视图模式</p>
                <p class="text-xs text-gray-300">
                  启用后，设备卡片将从数据视图获取扩展数据，支持跨数据源字段展示。
                </p>
                <p class="mt-1 text-xs text-gray-400">
                  可在"元数据管理 > 数据视图管理"中配置数据视图。
                </p>
              </div>
            </NTooltip>
          </template>
        </div>

        <!-- 右侧：操作按钮 -->
        <div class="flex items-center gap-10">
          <ViewToggle
            v-model="viewMode"
            :options="viewOptions"
            size="small"
            :show-label="false"
            :icon-size="16"
            align="right"
          />
          <PermissionButton
            v-if="viewMode === 'table'"
            permission="DELETE /api/v2/devices/{id}"
            type="error"
            :disabled="checkedRowKeys.length === 0"
            class="mr-4"
            @click="() => handleDelete(checkedRowKeys)"
          >
            <TheIcon
              icon="material-symbols:delete-outline"
              :size="18"
              class="mr-5"
            />批量删除
          </PermissionButton>
          <PermissionButton
            permission="POST /api/v2/devices"
            type="primary"
            @click="handleAdd"
          >
            <TheIcon
              icon="material-symbols:add"
              :size="18"
              class="mr-5"
            />新建设备
          </PermissionButton>
        </div>
      </div>
    </template>

    <!-- 表格视图 -->
    <div v-if="viewMode === 'table'" class="table-container">
      <DeviceInfoSearchBar
        :model-value="queryItems"
        :device-type-options="deviceTypeOptions"
        @update:model-value="(val) => (queryItems = val)"
        @search="handleSearch"
        @reset="handleReset"
      />

      <PermissionDataWrapper
        :data="tableData"
        :loading="loading"
        permission="GET /api/v2/devices"
        permission-name="设备信息查看"
        empty-title="暂无设备信息"
        empty-description="当前没有设备信息数据，您可以点击上方的【新建设备】按钮来创建第一台设备"
        loading-text="正在加载设备信息数据..."
        @refresh="loadTableData"
        @contact="handleContactAdmin"
        @create="handleAdd"
      >
        <template #default="{ data }">
          <n-data-table
            v-model:checked-row-keys="checkedRowKeys"
            :columns="columns"
            :data="data"
            :loading="loading"
            :row-key="(row) => row.id"
          />

          <div v-if="data.length > 0" class="mt-6 flex justify-center">
            <n-pagination
              v-model:page="pagination.page"
              v-model:page-size="pagination.pageSize"
              :item-count="pagination.itemCount"
              :page-sizes="pagination.pageSizes"
              :show-size-picker="pagination.showSizePicker"
              :show-quick-jumper="pagination.showQuickJumper"
              :prefix="pagination.prefix"
              :suffix="pagination.suffix"
              @update:page="handlePageChange"
              @update:page-size="handlePageSizeChange"
            />
          </div>
        </template>
      </PermissionDataWrapper>
    </div>

    <!-- 卡片视图 -->
    <div v-if="viewMode === 'card'" class="card-container">
      <DeviceInfoSearchBar
        :model-value="queryItems"
        :device-type-options="deviceTypeOptions"
        @update:model-value="(val) => (queryItems = val)"
        @search="handleSearch"
        @reset="handleReset"
      />

      <PermissionDataWrapper
        :data="cardData"
        :loading="loading"
        permission="GET /api/v2/devices"
        permission-name="设备信息查看"
        empty-title="暂无设备信息"
        empty-description="当前没有设备信息数据，您可以点击上方的【新建设备】按钮来创建第一台设备"
        loading-text="正在加载设备信息数据..."
        @refresh="loadTableData"
        @contact="handleContactAdmin"
        @create="handleAdd"
      >
        <template #default="{ data }">
          <div
            class="device-grid grid grid-cols-2 gap-4 2xl:grid-cols-6 lg:grid-cols-4 sm:grid-cols-3 xl:grid-cols-5"
          >
            <DeviceInfoCard
              v-for="device in (data as DeviceInfo[])"
              :key="device.id"
              :device="device"
              :use-data-view="enableDataView"
              :data-view-config="{
                autoMatch: true,
                fallbackViewCode: 'device_info_view',
              }"
              :get-device-type-name="getDeviceTypeName"
              :get-device-type-icon="getDeviceTypeIcon"
              @click="handleEdit(device)"
              @edit="handleEdit"
              @delete="(d) => handleDelete([d.id])"
              @view-data="
                (d) =>
                  router.push({
                    path: '/data-model/preview',
                    query: {
                      device_code: d.device_code,
                      device_name: d.device_name,
                      device_type: d.device_type,
                    },
                  })
              "
              @view-repair="handleViewRepairRecords"
            />
          </div>

          <div v-if="data.length > 0" class="mt-6 flex justify-center">
            <NPagination
              v-model:page="pagination.page"
              v-model:page-size="pagination.pageSize"
              :item-count="pagination.itemCount"
              :page-sizes="pagination.pageSizes"
              :show-size-picker="pagination.showSizePicker"
              :show-quick-jumper="pagination.showQuickJumper"
              :prefix="pagination.prefix"
              :suffix="pagination.suffix"
              @update:page="handlePageChange"
              @update:page-size="handlePageSizeChange"
            />
          </div>
        </template>
      </PermissionDataWrapper>
    </div>

    <!-- 新增/编辑弹窗 -->
    <CrudModal
      v-model:visible="modalVisible"
      :title="modalTitle"
      :loading="modalLoading"
      :width="'800px'"
      @save="handleSave"
    >
      <NTabs
        type="line"
        animated
        class="h-full flex flex-col"
        pane-class="flex-1 overflow-hidden flex flex-col"
      >
        <!-- Tab 1: 基础信息 -->
        <NTabPane name="basic" tab="基础信息">
          <div class="h-[500px] overflow-y-auto pr-4">
            <DeviceBasicForm
              ref="deviceFormRef"
              v-model="modalForm"
              :action="modalAction"
              :device-types="deviceTypes"
              class="pt-4"
            />
          </div>
        </NTabPane>

        <!-- Tab 2: 属性 -->
        <NTabPane name="attributes" tab="属性">
          <div class="h-[500px] overflow-y-auto pr-4">
            <DeviceAttributeForm
              ref="attributeFormRef"
              v-model="modalForm.attributes"
              :device-type="modalForm.device_type"
              :device-type-name="getDeviceTypeName(modalForm.device_type)"
              class="pt-4"
            />
          </div>
        </NTabPane>

        <!-- Tab 3: 报警规则 -->
        <NTabPane name="rules" tab="报警规则" :disabled="modalAction === 'add'">
          <div class="pt-4">
            <DeviceAlarmRules
              v-if="modalVisible && modalForm.device_code"
              :device-code="modalForm.device_code"
              :device-type="modalForm.device_type"
            />
          </div>
        </NTabPane>

        <!-- Tab 3: 报警记录 -->
        <NTabPane
          name="history"
          tab="报警历史"
          :disabled="modalAction === 'add'"
        >
          <div class="h-500 overflow-y-auto pt-4">
            <NDataTable
              :columns="eventColumns"
              :data="eventList"
              :loading="eventLoading"
              :pagination="false"
              :max-height="400"
              size="small"
            />
            <div class="mt-4 flex justify-end">
              <NPagination
                v-model:page="eventPagination.page"
                :page-size="eventPagination.pageSize"
                :item-count="eventPagination.itemCount"
                size="small"
                @update:page="handleEventPageChange"
              />
            </div>
          </div>
        </NTabPane>
      </NTabs>
    </CrudModal>
  </CommonPage>
</template>

<style scoped>
/* ==================== 设备卡片 - 主题色适配设计 ==================== */

/* 卡片容器 */
.device-card {
  position: relative;
}

/* 卡片内部 */
.card-inner {
  position: relative;
  display: flex;
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08), 0 1px 2px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  border: 1px solid #e5e7eb;
}

.device-card:hover .card-inner {
  box-shadow: 0 10px 40px -10px rgba(0, 0, 0, 0.15),
    0 4px 12px -4px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
  border-color: var(--primary-color, #3b82f6);
}

/* 左侧彩色边条 - 统一使用主题色 */
.card-accent {
  width: 4px;
  flex-shrink: 0;
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}

/* 保留设备类型区分的边条颜色（可选，作为备用） */
.accent-blue {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-orange {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-purple {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-gray {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-teal {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-indigo {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-red {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.accent-slate {
  background: linear-gradient(
    180deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}

/* 内容区域 */
.card-content {
  flex: 1;
  padding: 12px;
  min-width: 0;
}

/* 头部区域 */
.card-header {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 12px;
}

/* 设备图标 - 统一使用主题色 */
.device-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  flex-shrink: 0;
  box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.15);
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}

/* 保留设备类型区分的图标颜色（可选，作为备用） */
.icon-blue {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-orange {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-purple {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-gray {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-teal {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-indigo {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-red {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}
.icon-slate {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
}

/* 设备信息 */
.device-info {
  flex: 1;
  min-width: 0;
}

.device-name-row {
  display: flex;
  align-items: center;
  gap: 6px;
}

.device-name {
  font-size: 14px;
  font-weight: 700;
  color: #1e293b;
  line-height: 1.3;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 虚拟设备标识 */
.virtual-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  border-radius: 4px;
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
  color: white;
  flex-shrink: 0;
  box-shadow: 0 2px 4px rgba(139, 92, 246, 0.3);
}

.device-code {
  font-size: 11px;
  color: #94a3b8;
  font-family: "SF Mono", Monaco, monospace;
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 状态标签 */
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 3px 8px;
  border-radius: 20px;
  font-size: 11px;
  font-weight: 600;
  flex-shrink: 0;
}

.status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  animation: pulse-status 2s ease-in-out infinite;
}

.status-active {
  background: linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%);
  color: #15803d;
  border: 1px solid #86efac;
}

.status-active .status-dot {
  background: #22c55e;
  box-shadow: 0 0 6px #22c55e;
}

.status-locked {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  color: #b91c1c;
  border: 1px solid #fca5a5;
}

.status-locked .status-dot {
  background: #ef4444;
  box-shadow: 0 0 6px #ef4444;
}

@keyframes pulse-status {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

/* 详情区域 */
.card-details {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px 12px;
  padding: 10px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 8px;
  margin-bottom: 10px;
}

.detail-row {
  display: flex;
  align-items: center;
  gap: 6px;
  min-width: 0;
}

.detail-label {
  font-size: 11px;
  color: #94a3b8;
  flex-shrink: 0;
  width: 24px;
}

.detail-value {
  font-size: 12px;
  color: #334155;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.detail-mono {
  font-family: "SF Mono", Monaco, monospace;
  font-size: 11px;
}

/* 操作按钮区域 */
.card-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  padding-top: 10px;
  border-top: 1px solid #f1f5f9;
}

.action-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  border: none;
  cursor: pointer;
  transition: all 0.2s ease;
}

.action-btn span {
  display: none;
}

@media (min-width: 1280px) {
  .action-btn span {
    display: inline;
  }
}

.action-data {
  background: color-mix(in srgb, var(--primary-color, #3b82f6) 10%, white);
  color: var(--primary-color, #2563eb);
}
.action-data:hover {
  background: color-mix(in srgb, var(--primary-color, #3b82f6) 20%, white);
  color: var(--primary-color-dark, #1d4ed8);
}

.action-repair {
  background: #fef3c7;
  color: #d97706;
}
.action-repair:hover {
  background: #fde68a;
  color: #b45309;
}

.action-edit {
  background: linear-gradient(
    135deg,
    var(--primary-color, #3b82f6) 0%,
    var(--primary-color-dark, #2563eb) 100%
  );
  color: white;
  box-shadow: 0 2px 8px -2px color-mix(in srgb, var(--primary-color, #3b82f6)
        40%, transparent);
  margin-left: auto;
}
.action-edit:hover {
  background: linear-gradient(
    135deg,
    var(--primary-color-dark, #2563eb) 0%,
    var(--primary-color-dark, #1d4ed8) 100%
  );
  box-shadow: 0 4px 12px -2px color-mix(in srgb, var(--primary-color, #3b82f6)
        50%, transparent);
  transform: translateY(-1px);
}

.action-delete {
  background: transparent;
  color: #94a3b8;
  padding: 6px;
}
.action-delete:hover {
  background: #fef2f2;
  color: #ef4444;
}

/* 响应式网格 */
@media (max-width: 640px) {
  .device-grid {
    grid-template-columns: repeat(1, 1fr);
    gap: 12px;
  }
}
@media (min-width: 641px) and (max-width: 1024px) {
  .device-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (min-width: 1025px) and (max-width: 1280px) {
  .device-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
@media (min-width: 1281px) and (max-width: 1536px) {
  .device-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
@media (min-width: 1537px) and (max-width: 1920px) {
  .device-grid {
    grid-template-columns: repeat(5, 1fr);
  }
}
@media (min-width: 1921px) {
  .device-grid {
    grid-template-columns: repeat(6, 1fr);
  }
}
</style>
