import { computed, h, onMounted, onUnmounted, ref, watch } from "vue";
import { NTag, useDialog, useMessage } from "naive-ui";
import { useRouter } from "vue-router";
import { renderIcon } from "@/utils";
import { deviceApi, deviceTypeApi } from "@/api/device-shared";
import {
  alarmRecordsApi,
  AlarmLevelOptions,
  AlarmStatusOptions,
} from "@/api/alarm-records";
import PermissionButton from "@/components/Permission/PermissionButton.vue";
import {
  DEFAULT_DEVICE_TYPE_COLOR_THEME_MAP,
  DEFAULT_DEVICE_TYPE_ICON_MAP,
  DEFAULT_DEVICE_TYPE_NAME_MAP,
  DEFAULT_DEVICE_TYPE_OPTIONS,
} from "../constants/deviceTypes";

export interface QueryItems {
  device_type: string;
  [key: string]: any;
}

export interface DeviceType {
  type_code: string;
  type_name: string;
  icon?: string;
  extended_info?: Record<string, any>;
  [key: string]: any;
}

export interface DeviceInfo {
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

export function useDeviceData() {
  const queryItems = ref<QueryItems>({
    device_type: "",
  });
  const $message = useMessage();
  const dialog = useDialog();
  const router = useRouter();
  const deviceTypes = ref<DeviceType[]>([]);

  const initForm = {
    device_name: "",
    manufacturer: "",
    device_code: "",
    device_type: "",
    device_model: "",
    online_address: "",
    is_virtual: false,
    is_locked: true,
    parent_id: null,
    attributes: {},
  };

  const tableData = ref<any[]>([]);
  const cardData = ref<any[]>([]);
  const loading = ref(false);
  const pagination = ref({
    page: 1,
    pageSize: 20,
    itemCount: 0,
    showSizePicker: true,
    pageSizes: [20, 24, 48, 96],
    showQuickJumper: true,
    prefix: ({ itemCount }) => `共 ${itemCount} 条`,
    suffix: ({ startIndex, endIndex }) => `显示 ${startIndex}-${endIndex} 条`,
  });
  const viewMode = ref("card");
  const viewOptions = [
    { value: "table", label: "表格", icon: "material-symbols:table-chart" },
    { value: "card", label: "卡片", icon: "material-symbols:grid-view" },
  ];
  const checkedRowKeys = ref<any[]>([]);
  const modalVisible = ref(false);
  const modalTitle = ref("");
  const modalAction = ref("");
  const modalLoading = ref(false);
  const modalForm = ref({ ...initForm });
  const deviceFormRef = ref<any>(null);
  const attributeFormRef = ref<any>(null);

  const eventList = ref<any[]>([]);
  const eventLoading = ref(false);
  const eventPagination = ref({
    page: 1,
    pageSize: 10,
    itemCount: 0,
  });

  const eventColumns: any[] = [
    {
      title: "触发时间",
      key: "triggered_at",
      width: 160,
      render: (row) => row.triggered_at || "-",
    },
    {
      title: "报警标题",
      key: "alarm_title",
      width: 150,
      ellipsis: { tooltip: true },
    },
    {
      title: "报警级别",
      key: "alarm_level",
      width: 100,
      render(row) {
        const levelOption = AlarmLevelOptions.find(
          (opt) => opt.value === row.alarm_level
        );
        if (!levelOption) return "-";
        return h(
          NTag,
          {
            type:
              row.alarm_level === "emergency"
                ? "error"
                : row.alarm_level === "critical"
                ? "error"
                : row.alarm_level === "warning"
                ? "warning"
                : "default",
            size: "small",
          },
          { default: () => levelOption.label }
        );
      },
    },
    {
      title: "状态",
      key: "status",
      width: 100,
      render(row) {
        const statusOption = AlarmStatusOptions.find(
          (opt) => opt.value === row.status
        );
        if (!statusOption) return "-";
        return h(
          NTag,
          {
            type:
              row.status === "active"
                ? "error"
                : row.status === "acknowledged"
                ? "warning"
                : row.status === "resolved"
                ? "success"
                : "default",
            size: "small",
          },
          { default: () => statusOption.label }
        );
      },
    },
    {
      title: "触发值",
      key: "trigger_value",
      width: 100,
      render: (row) => row.trigger_value ?? "-",
    },
    { title: "报警内容", key: "alarm_message", ellipsis: { tooltip: true } },
  ];

  const loadEvents = async (deviceCode) => {
    if (!deviceCode) return;
    eventLoading.value = true;
    try {
      const res = await alarmRecordsApi.list({
        device_code: deviceCode,
        page: eventPagination.value.page,
        page_size: eventPagination.value.pageSize,
      });
      const dataItems = Array.isArray(res?.data)
        ? res.data
        : res?.data?.items || [];
      eventList.value = Array.isArray(dataItems) ? dataItems : [];
      // 使用类型断言处理响应格式
      const responseData = res as any;
      eventPagination.value.itemCount =
        responseData?.total || responseData?.meta?.total || responseData?.data?.total || eventList.value.length || 0;
    } catch (error) {
      console.error("获取报警历史失败:", error);
      eventList.value = [];
      eventPagination.value.itemCount = 0;
    } finally {
      eventLoading.value = false;
    }
  };

  const handleEventPageChange = (page: number) => {
    eventPagination.value.page = page;
    if (modalForm.value.device_code) loadEvents(modalForm.value.device_code);
  };

  const handleAdd = () => {
    modalAction.value = "add";
    modalTitle.value = "新建设备";
    modalForm.value = { ...initForm };
    modalVisible.value = true;
    eventList.value = [];
  };

  const handleEdit = async (row: DeviceInfo) => {
    modalAction.value = "edit";
    modalTitle.value = "编辑设备";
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
    modalForm.value = { ...initForm, ...row, attributes };
    modalVisible.value = true;
    eventPagination.value.page = 1;
    loadEvents(row.device_code);
  };

  const getDevices = async () => {
    loading.value = true;
    try {
      const response = await deviceApi.list({
        ...queryItems.value,
        page: pagination.value.page,
        page_size: pagination.value.pageSize,
      });
      const dataItems = Array.isArray(response?.data)
        ? response.data
        : response?.data?.items || [];
      tableData.value = Array.isArray(dataItems) ? dataItems : [];
      cardData.value = tableData.value;
      pagination.value.itemCount =
        response?.total ||
        response?.meta?.total ||
        response?.data?.total ||
        tableData.value.length ||
        0;
    } catch (error) {
      console.error("获取设备列表失败:", error);
      $message?.error(`获取设备列表失败: ${error?.message || "未知错误"}`);
      tableData.value = [];
      cardData.value = [];
      pagination.value.itemCount = 0;
    } finally {
      loading.value = false;
    }
  };

  const loadTableData = () => getDevices();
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

  const getDeviceTypeName = (typeCode) => {
    const matched = deviceTypes.value.find(
      (type) => type.type_code === typeCode
    );
    return (
      matched?.type_name || DEFAULT_DEVICE_TYPE_NAME_MAP[typeCode] || typeCode
    );
  };

  const getDeviceTypeIcon = (typeCode) => {
    if (DEFAULT_DEVICE_TYPE_ICON_MAP[typeCode]) {
      return DEFAULT_DEVICE_TYPE_ICON_MAP[typeCode];
    }
    const matched = deviceTypes.value.find(
      (type) => type.type_code === typeCode
    );
    return (
      matched?.icon ||
      "material-symbols:precision-manufacturing"
    );
  };

  const getDeviceTypeColorTheme = (typeCode) => {
    const matched = deviceTypes.value.find(
      (type) => type.type_code === typeCode
    );
    if (matched?.extended_info?.card_color_theme)
      return matched.extended_info.card_color_theme;
    if (DEFAULT_DEVICE_TYPE_COLOR_THEME_MAP[typeCode])
      return DEFAULT_DEVICE_TYPE_COLOR_THEME_MAP[typeCode];
    const colors = [
      "blue",
      "orange",
      "purple",
      "teal",
      "indigo",
      "pink",
      "cyan",
      "lime",
    ];
    let hash = 0;
    for (let i = 0; i < typeCode.length; i++)
      hash = typeCode.charCodeAt(i) + ((hash << 5) - hash);
    return colors[Math.abs(hash) % colors.length];
  };

  const handleContactAdmin = () => {
    $message.info("请联系系统管理员获取设备信息查看权限");
  };

  const loadDeviceTypes = async () => {
    try {
      const response = await deviceTypeApi.list();
      const typeData = Array.isArray(response?.data)
        ? response.data
        : response?.data?.items || [];
      deviceTypes.value = typeData;
    } catch (error) {
      console.warn("获取设备类型失败，使用默认选项:", error);
    }
  };

  const handleViewDeviceData = (device) => {
    if (!device?.id) return;
    router.push({
      path: `/device-monitor/monitor`,
      query: {
        device_id: String(device.id),
        device_code: device.device_code,
        device_name: device.device_name,
        device_type: device.device_type,
        from: "device-baseinfo",
      },
    });
  };

  const handleViewRepairRecords = (device) => {
    router.push({
      path: "/device-maintenance/repair-records",
      query: { device_number: device.device_code },
    });
  };

  const handleDelete = async (ids) => {
    const idList = Array.isArray(ids) ? ids : [ids];
    if (idList.length === 0) return;
    const executeDelete = async () => {
      try {
        if (idList.length > 1) await deviceApi.batchDelete(idList);
        else await deviceApi.delete(idList[0]);
        $message?.success("删除设备成功");
        checkedRowKeys.value = [];
        loadTableData();
      } catch (error) {
        console.error("删除设备失败:", error);
        $message?.error(`删除设备失败: ${error.message || "未知错误"}`);
      }
    };
    if (idList.length === 1) {
      try {
        const id = idList[0];
        const { data: counts } = await deviceApi.getRelatedCounts(id);
        const hasRelations = Object.values(counts || {}).some(
          (v: any) => v > 0
        );
        if (hasRelations) {
          const details = [];
          if ((counts as any)?.process_monitoring > 0)
            details.push(
              `工艺监控数据 (${(counts as any).process_monitoring})`
            );
          if ((counts as any)?.process_executions > 0)
            details.push(
              `工艺执行记录 (${(counts as any).process_executions})`
            );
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
    dialog.warning({
      title: "删除确认",
      content: `确定删除选中的 ${idList.length} 台设备吗？此操作不可恢复。`,
      positiveText: "确认删除",
      negativeText: "取消",
      onPositiveClick: executeDelete,
    });
  };

  const handleSave = async () => {
    try {
      await deviceFormRef.value?.validate();
      modalLoading.value = true;
      const basicData = { ...modalForm.value };
      if (attributeFormRef.value)
        basicData.attributes = attributeFormRef.value.getAttributes();
      if (modalAction.value === "add") {
        await deviceApi.create(basicData);
        $message?.success("新建设备成功");
      } else {
        await deviceApi.update((basicData as any).id, basicData);
        $message?.success("编辑设备成功");
      }
      modalVisible.value = false;
      getDevices();
    } catch (error) {
      console.error("保存设备失败:", error);
      if (!error?.errorFields)
        $message?.error(`保存设备失败: ${error.message || "未知错误"}`);
    } finally {
      modalLoading.value = false;
    }
  };

  const deviceTypeOptions = computed(() => {
    const baseOptions = [{ label: "全部设备", value: "" }];
    if (deviceTypes.value.length > 0) {
      return [
        ...baseOptions,
        ...deviceTypes.value.map((type) => ({
          label: type.type_name,
          value: type.type_code,
        })),
      ];
    }
    return [...baseOptions, ...DEFAULT_DEVICE_TYPE_OPTIONS];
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

  onMounted(async () => {
    try {
      await loadDeviceTypes();
      await getDevices();
    } catch (error) {
      console.error("设备数据加载失败:", error);
    }
  });

  const stopWatchViewMode = watch(viewMode, () => {
    pagination.value.pageSize = 20;
    pagination.value.page = 1;
    getDevices();
  });

  onUnmounted(() => {
    stopWatchViewMode();
    tableData.value = [];
    cardData.value = [];
  });

  return {
    queryItems,
    deviceTypes,
    tableData,
    cardData,
    loading,
    pagination,
    viewMode,
    viewOptions,
    checkedRowKeys,
    modalVisible,
    modalTitle,
    modalAction,
    modalLoading,
    modalForm,
    deviceFormRef,
    attributeFormRef,
    eventList,
    eventLoading,
    eventPagination,
    eventColumns,
    deviceTypeOptions,
    columns,
    handleAdd,
    handleEdit,
    handleDelete,
    handleSave,
    loadTableData,
    handleSearch,
    handleReset,
    handlePageChange,
    handlePageSizeChange,
    getDeviceTypeName,
    getDeviceTypeIcon,
    getDeviceTypeColorTheme,
    handleContactAdmin,
    handleViewDeviceData,
    handleViewRepairRecords,
    handleEventPageChange,
  };
}
