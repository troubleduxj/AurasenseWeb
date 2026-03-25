<script setup lang="ts">
import { h, onMounted, ref } from "vue";
import {
  NButton,
  NInput,
  NSelect,
  NTag,
  NPagination,
  useDialog,
  useMessage,
} from "naive-ui";

import CommonPage from "@/components/page/CommonPage.vue";
import QueryBarItem from "@/components/page/QueryBarItem.vue";
import CrudTable from "@/components/table/CrudTable.vue";
import PermissionButton from "@/components/Permission/PermissionButton.vue";
import DeviceTypeEditor from "./components/DeviceTypeEditor.vue";
import DeleteProgressDialog from "@/components/dialog/DeleteProgressDialog.vue";
import ViewToggle from "@/components/common/ViewToggle.vue";
import DeviceTypeCard from "@/components/card/DeviceTypeCard.vue";
import { PermissionDataWrapper } from "@/components/Permission";

import { formatDateTime, renderIcon } from "@/utils";
import { deviceTypeApi, deviceApi } from "@/api/device-shared";
import TheIcon from "@/components/icon/TheIcon.vue";
import { useRouter } from "vue-router";
import type { DeviceTypeRecord } from "./useDeviceTypeEditor";

defineOptions({ name: "设备类型管理" });

const router = useRouter();
const dialog = useDialog();
const message = useMessage();

const $table = ref(null);
const checkedRowKeys = ref([]);
const queryItems = ref({
  type_name: "",
  type_code: "",
  is_active: undefined,
});

// 视图模式
const viewMode = ref("card"); // 'table' 或 'card'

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

// 卡片视图数据
const cardData = ref([]);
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

// ========== DeviceTypeEditor 状态 ==========
const editorVisible = ref(false);
const editorMode = ref<'add' | 'edit'>('add');
const currentDeviceType = ref<DeviceTypeRecord | undefined>(undefined);

// ========== DeleteProgressDialog 状态 ==========
const deleteDialogVisible = ref(false);
const deleteDialogRef = ref(null);
const deleteDialogTitle = ref('删除确认');
const deleteDialogMessage = ref('');
const deleteDialogTotalCount = ref(0);
const pendingDeleteAction = ref<(() => Promise<void>) | null>(null);

/** 新建 - 打开编辑器 */
const handleAdd = () => {
  editorMode.value = 'add';
  currentDeviceType.value = undefined;
  editorVisible.value = true;
};

/** 编辑 - 打开编辑器并传入已有数据 */
const handleEdit = (row: any) => {
  editorMode.value = 'edit';
  currentDeviceType.value = row as DeviceTypeRecord;
  editorVisible.value = true;
};

/** 编辑器保存成功后刷新列表 */
const handleEditorSaved = () => {
  if (viewMode.value === 'table') {
  $table.value?.handleSearch();
  } else {
    loadCardData();
  }
};

// 加载卡片数据
const loadCardData = async () => {
  loading.value = true;
  try {
    const params = {
      ...queryItems.value,
      page: pagination.value.page,
      page_size: pagination.value.pageSize,
    };
    const response = await deviceTypeApi.list(params);
    if (response && response.data) {
      const dataItems = Array.isArray(response.data)
        ? response.data
        : response.data.items || [];
      cardData.value = dataItems;
      pagination.value.itemCount =
        response.total ||
        response.meta?.total ||
        response.data.total ||
        dataItems.length;
    } else {
      cardData.value = [];
      pagination.value.itemCount = 0;
    }
  } catch (error) {
    console.error("获取设备类型列表失败:", error);
    message.error(`获取设备类型列表失败: ${error.message || "未知错误"}`);
    cardData.value = [];
    pagination.value.itemCount = 0;
  } finally {
    loading.value = false;
  }
};

const handleCardSearch = (params: any) => {
  queryItems.value = { ...params };
  pagination.value.page = 1;
  loadCardData();
};

const handleCardReset = () => {
  queryItems.value = {
    type_name: "",
    type_code: "",
    is_active: undefined,
  };
  pagination.value.page = 1;
  loadCardData();
};

const handlePageChange = (page: number) => {
  pagination.value.page = page;
  loadCardData();
};

const handlePageSizeChange = (pageSize: number) => {
  pagination.value.pageSize = pageSize;
  pagination.value.page = 1;
  loadCardData();
};

const handleContactAdmin = () => {
  message.info("请联系系统管理员获取设备类型查看权限");
};

onMounted(() => {
  if (viewMode.value === 'card') {
    loadCardData();
  } else {
  $table.value?.handleSearch();
  }
});

const handleDeleteType = async (row) => {
  try {
    // 查询关联设备数量
    const res = await deviceApi.list({
      device_type: row.type_code,
      page: 1,
      page_size: 1,
    });
    const count = res.total ?? res.meta?.total ?? res.data?.total ?? 0;

    if (count > 0) {
      // 有关联设备，显示进度对话框
      deleteDialogTitle.value = '关联设备删除确认';
      deleteDialogMessage.value = `检测到该类型下有 ${count} 台关联设备。\n\n删除设备类型将自动删除所有关联设备及其数据（不可恢复），是否继续？`;
      deleteDialogTotalCount.value = count + 1; // 设备数量 + 类型本身
      
      // 保存删除操作
      pendingDeleteAction.value = async () => {
        await executeDeleteWithProgress(row.type_code, count);
      };
      
      deleteDialogVisible.value = true;
    } else {
      // 无关联设备，使用简单确认
      dialog.warning({
        title: "删除确认",
        content: "确定删除该设备类型吗？",
        positiveText: "确认",
        negativeText: "取消",
        onPositiveClick: async () => {
          try {
            await deviceTypeApi.delete(row.type_code, { cascade: false });
            message.success("删除成功");
            $table.value?.handleSearch();
          } catch (error: any) {
            message.error(`删除失败: ${error.message || "未知错误"}`);
          }
        },
      });
    }
  } catch (e) {
    console.error('查询关联设备失败:', e);
    // 降级处理
    dialog.warning({
      title: "删除确认",
      content: "确定删除该设备类型吗？",
      positiveText: "确认",
      negativeText: "取消",
      onPositiveClick: async () => {
        try {
          await deviceTypeApi.delete(row.type_code, { cascade: true });
          message.success("删除成功");
          $table.value?.handleSearch();
        } catch (error: any) {
          message.error(`删除失败: ${error.message || "未知错误"}`);
        }
      },
    });
  }
};

// 执行带进度的删除操作
const executeDeleteWithProgress = async (typeCode: string, deviceCount: number) => {
  deleteDialogRef.value?.startDelete();
  
  try {
    // 1. 先获取所有关联设备列表
    const devicesRes = await deviceApi.list({
      device_type: typeCode,
      page: 1,
      page_size: deviceCount,
    });
    
    const devices = Array.isArray(devicesRes.data) 
      ? devicesRes.data 
      : devicesRes.data?.items || [];
    
    // 2. 逐个删除设备（显示进度）
    for (let i = 0; i < devices.length; i++) {
      const device = devices[i];
      try {
        await deviceApi.delete(device.id);
        deleteDialogRef.value?.updateProgress(
          i + 1,
          deviceCount + 1,
          `${device.device_name} (${device.device_code})`
        );
      } catch (error: any) {
        deleteDialogRef.value?.addError(
          `${device.device_name} (${device.device_code})`,
          error.message || '删除失败'
        );
      }
      
      // 添加小延迟，避免请求过快
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    
    // 3. 最后删除设备类型
    try {
      await deviceTypeApi.delete(typeCode, { cascade: false });
      deleteDialogRef.value?.updateProgress(
        deviceCount + 1,
        deviceCount + 1,
        `设备类型: ${typeCode}`
      );
    } catch (error: any) {
      deleteDialogRef.value?.addError(
        `设备类型: ${typeCode}`,
        error.message || '删除失败'
      );
    }
    
    // 4. 完成
    deleteDialogRef.value?.finishDelete();
    
    // 5. 刷新列表
    setTimeout(() => {
      $table.value?.handleSearch();
    }, 500);
    
  } catch (error: any) {
    message.error(`删除过程出错: ${error.message || "未知错误"}`);
    deleteDialogRef.value?.finishDelete();
  }
};

// 确认删除
const handleConfirmDelete = () => {
  if (pendingDeleteAction.value) {
    pendingDeleteAction.value();
  }
};

// 取消删除
const handleCancelDelete = () => {
  pendingDeleteAction.value = null;
};

const handleBatchDeleteType = async () => {
  if (checkedRowKeys.value.length === 0) return;

  try {
    // 统计所有选中类型的关联设备数量
    let totalDeviceCount = 0;
    const typeDeviceCounts = new Map<string, number>();
    
    for (const typeCode of checkedRowKeys.value) {
      const res = await deviceApi.list({
        device_type: typeCode,
        page: 1,
        page_size: 1,
      });
      const count = res.total ?? res.meta?.total ?? res.data?.total ?? 0;
      typeDeviceCounts.set(typeCode, count);
      totalDeviceCount += count;
    }

    if (totalDeviceCount > 0) {
      // 有关联设备，显示进度对话框
      deleteDialogTitle.value = '批量删除确认';
      deleteDialogMessage.value = `确定删除选中的 ${checkedRowKeys.value.length} 个设备类型吗？\n\n检测到共有 ${totalDeviceCount} 台关联设备。\n\n⚠️ 注意：这将自动级联删除这些类型下的所有关联设备及其数据，且操作不可恢复！`;
      deleteDialogTotalCount.value = totalDeviceCount + checkedRowKeys.value.length;
      
      // 保存删除操作
      pendingDeleteAction.value = async () => {
        await executeBatchDeleteWithProgress(checkedRowKeys.value, typeDeviceCounts);
      };
      
      deleteDialogVisible.value = true;
    } else {
      // 无关联设备，使用简单确认
      dialog.warning({
        title: "批量删除确认",
        content: `确定删除选中的 ${checkedRowKeys.value.length} 个设备类型吗？`,
        positiveText: "确认删除",
        negativeText: "取消",
        onPositiveClick: async () => {
          try {
            await deviceTypeApi.batchDelete(checkedRowKeys.value, { cascade: false });
            message.success("批量删除成功");
            checkedRowKeys.value = [];
            $table.value?.handleSearch();
          } catch (e: any) {
            message.error(`批量删除失败: ${e.message}`);
          }
        },
      });
    }
  } catch (error: any) {
    message.error(`查询关联设备失败: ${error.message || "未知错误"}`);
  }
};

// 执行带进度的批量删除操作
const executeBatchDeleteWithProgress = async (
  typeCodes: string[],
  typeDeviceCounts: Map<string, number>
) => {
  deleteDialogRef.value?.startDelete();
  
  let completedCount = 0;
  const totalCount = Array.from(typeDeviceCounts.values()).reduce((a, b) => a + b, 0) + typeCodes.length;
  
  try {
    // 遍历每个设备类型
    for (const typeCode of typeCodes) {
      const deviceCount = typeDeviceCounts.get(typeCode) || 0;
      
      if (deviceCount > 0) {
        // 获取该类型的所有设备
        const devicesRes = await deviceApi.list({
          device_type: typeCode,
          page: 1,
          page_size: deviceCount,
        });
        
        const devices = Array.isArray(devicesRes.data) 
          ? devicesRes.data 
          : devicesRes.data?.items || [];
        
        // 删除该类型的所有设备
        for (const device of devices) {
          try {
            await deviceApi.delete(device.id);
            completedCount++;
            deleteDialogRef.value?.updateProgress(
              completedCount,
              totalCount,
              `${device.device_name} (${device.device_code})`
            );
          } catch (error: any) {
            deleteDialogRef.value?.addError(
              `${device.device_name} (${device.device_code})`,
              error.message || '删除失败'
            );
          }
          
          // 添加小延迟
          await new Promise(resolve => setTimeout(resolve, 50));
        }
      }
      
      // 删除设备类型
      try {
        await deviceTypeApi.delete(typeCode, { cascade: false });
        completedCount++;
        deleteDialogRef.value?.updateProgress(
          completedCount,
          totalCount,
          `设备类型: ${typeCode}`
        );
      } catch (error: any) {
        deleteDialogRef.value?.addError(
          `设备类型: ${typeCode}`,
          error.message || '删除失败'
        );
      }
      
      // 添加小延迟
      await new Promise(resolve => setTimeout(resolve, 50));
    }
    
    // 完成
    deleteDialogRef.value?.finishDelete();
    
    // 清空选中并刷新列表
    checkedRowKeys.value = [];
    setTimeout(() => {
      $table.value?.handleSearch();
    }, 500);
    
  } catch (error: any) {
    message.error(`批量删除过程出错: ${error.message || "未知错误"}`);
    deleteDialogRef.value?.finishDelete();
  }
};

const columns = [
  { type: "selection" },
  {
    title: "图标",
    key: "icon",
    width: 80,
    align: "center",
    render(row) {
      const typeCodeIconMap = {
        welding: "material-symbols:precision-manufacturing",
        cutting: "material-symbols:content-cut",
        assembly: "material-symbols:build",
        cnc_cut: "material-symbols:content-cut",
        argon_weld: "material-symbols:precision-manufacturing",
        submerged_arc: "material-symbols:electric-bolt",
      };
      return h(TheIcon, {
        icon:
          typeCodeIconMap[row.type_code] ||
          row.icon ||
          "material-symbols:precision-manufacturing",
        size: 24,
        class: "text-primary",
      });
    },
  },
  {
    title: "类型名称",
    key: "type_name",
    width: 150,
    align: "center",
    ellipsis: { tooltip: true },
  },
  {
    title: "类型编码",
    key: "type_code",
    width: 200,
    align: "center",
    ellipsis: { tooltip: true },
    render(row) {
      return h(NTag, { type: "info" }, { default: () => row.type_code });
    },
  },
  {
    title: "TDengine超级表",
    key: "tdengine_stable_name",
    width: 200,
    align: "center",
    ellipsis: { tooltip: true },
    render(row) {
      return h(
        NTag,
        { type: "warning" },
        { default: () => row.tdengine_stable_name }
      );
    },
  },
  {
    title: "状态",
    key: "is_active",
    width: 80,
    align: "center",
    render(row) {
      return h(
        NTag,
        { type: row.is_active ? "success" : "error" },
        { default: () => (row.is_active ? "激活" : "禁用") }
      );
    },
  },
  {
    title: "描述",
    key: "description",
    minWidth: 200,
    align: "left",
    ellipsis: { tooltip: true },
  },
  {
    title: "创建时间",
    key: "created_at",
    width: 180,
    align: "center",
    render(row) {
      return h("span", formatDateTime(row.created_at));
    },
  },
  {
    title: "更新时间",
    key: "updated_at",
    width: 180,
    align: "center",
    render(row) {
      return h("span", formatDateTime(row.updated_at));
    },
  },
  {
    title: "操作",
    key: "actions",
    width: 200,
    align: "center",
    fixed: "right",
    render(row) {
      return [
        h(
          PermissionButton,
          {
            permission: "PUT /api/v2/devices/types/{id}",
            size: "small",
            type: "primary",
            style: "margin-right: 8px;",
            onClick: () => handleEdit(row),
          },
          {
            default: () => "编辑",
            icon: renderIcon("material-symbols:edit-outline", { size: 16 }),
          }
        ),
        h(
          PermissionButton,
          {
            permission: "DELETE /api/v2/devices/types/{id}",
            size: "small",
            type: "error",
            onClick: () => handleDeleteType(row),
          },
          {
            default: () => "删除",
            icon: renderIcon("material-symbols:delete-outline", { size: 16 }),
          }
        ),
      ];
    },
  },
];
</script>

<template>
  <CommonPage show-footer title="设备类型列表">
    <template #action>
      <div class="w-full flex items-center justify-between">
        <!-- 左侧：占位 -->
        <div class="flex items-center gap-2"></div>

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
        permission="DELETE /api/v2/devices/types/{id}"
        type="error"
        :disabled="checkedRowKeys.length === 0"
        class="mr-4"
        @click="handleBatchDeleteType"
      >
        <TheIcon icon="material-symbols:delete-outline" :size="18" class="mr-5" />批量删除
      </PermissionButton>
      <PermissionButton
        permission="POST /api/v2/devices/types"
        type="primary"
        @click="handleAdd"
      >
        <TheIcon icon="material-symbols:add" :size="18" class="mr-5" />新建设备类型
      </PermissionButton>
        </div>
      </div>
    </template>

    <!-- 表格视图 -->
    <div v-if="viewMode === 'table'" class="table-container">
    <CrudTable
      ref="$table"
      v-model:query-items="queryItems"
      v-model:checked-row-keys="checkedRowKeys"
      :columns="columns"
      :get-data="deviceTypeApi.list"
    >
      <template #queryBar>
        <QueryBarItem label="类型名称" :label-width="70">
          <NInput
            v-model:value="queryItems.type_name"
            clearable
            type="text"
            placeholder="请输入类型名称"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="类型编码" :label-width="70">
          <NInput
            v-model:value="queryItems.type_code"
            clearable
            type="text"
            placeholder="请输入类型编码"
            @keypress.enter="$table?.handleSearch()"
          />
        </QueryBarItem>
        <QueryBarItem label="激活状态" :label-width="70">
          <NSelect
            v-model:value="queryItems.is_active"
            clearable
            placeholder="请选择状态"
            :options="[
              { label: '激活', value: true },
              { label: '禁用', value: false },
            ]"
            @update:value="$table?.handleSearch()"
          />
        </QueryBarItem>
      </template>
    </CrudTable>
    </div>

    <!-- 卡片视图 -->
    <div v-if="viewMode === 'card'" class="card-container">
      <!-- 搜索栏 -->
      <div class="query-bar-card">
        <QueryBarItem label="类型名称" :label-width="70">
          <NInput
            v-model:value="queryItems.type_name"
            clearable
            type="text"
            placeholder="请输入类型名称"
            @keypress.enter="handleCardSearch(queryItems)"
          />
        </QueryBarItem>
        <QueryBarItem label="类型编码" :label-width="70">
          <NInput
            v-model:value="queryItems.type_code"
            clearable
            type="text"
            placeholder="请输入类型编码"
            @keypress.enter="handleCardSearch(queryItems)"
          />
        </QueryBarItem>
        <QueryBarItem label="激活状态" :label-width="70">
          <NSelect
            v-model:value="queryItems.is_active"
            clearable
            placeholder="请选择状态"
            :options="[
              { label: '激活', value: true },
              { label: '禁用', value: false },
            ]"
            @update:value="handleCardSearch(queryItems)"
          />
        </QueryBarItem>
        <div class="query-bar-actions">
          <NButton type="primary" @click="handleCardSearch(queryItems)">
            <TheIcon icon="material-symbols:search" :size="16" class="mr-1" />
            查询
          </NButton>
          <NButton @click="handleCardReset">
            <TheIcon icon="material-symbols:refresh" :size="16" class="mr-1" />
            重置
          </NButton>
        </div>
      </div>

      <PermissionDataWrapper
        :data="cardData"
        :loading="loading"
        permission="GET /api/v2/devices/types"
        permission-name="设备类型查看"
        empty-title="暂无设备类型"
        empty-description="当前没有设备类型数据，您可以点击上方的【新建设备类型】按钮来创建第一个设备类型"
        loading-text="正在加载设备类型数据..."
        @refresh="loadCardData"
        @contact="handleContactAdmin"
        @create="handleAdd"
      >
        <template #default="{ data }">
          <div class="device-type-grid">
            <DeviceTypeCard
              v-for="deviceType in data"
              :key="deviceType.type_code"
              :device-type="deviceType"
              @click="handleEdit(deviceType)"
              @edit="handleEdit"
              @delete="handleDeleteType"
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

    <DeviceTypeEditor
      v-model:visible="editorVisible"
      :mode="editorMode"
      :device-type="currentDeviceType"
      @saved="handleEditorSaved"
    />

    <DeleteProgressDialog
      ref="deleteDialogRef"
      v-model:visible="deleteDialogVisible"
      :title="deleteDialogTitle"
      :message="deleteDialogMessage"
      :total-count="deleteDialogTotalCount"
      @confirm="handleConfirmDelete"
      @cancel="handleCancelDelete"
    />
  </CommonPage>
</template>

<style scoped>
/* 卡片容器 */
.card-container {
  width: 100%;
  overflow: hidden;
}

/* 卡片视图搜索栏 */
.query-bar-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #ffffff;
  border-radius: 12px;
  margin-bottom: 16px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
  flex-wrap: wrap;
}

.query-bar-actions {
  display: flex;
  gap: 8px;
  margin-left: auto;
}

/* 响应式网格布局 */
.device-type-grid {
  display: grid;
  gap: 20px;
  grid-auto-rows: 1fr;
  width: 100%;
}

@media (max-width: 640px) {
  .device-type-grid {
    grid-template-columns: repeat(1, 1fr);
  }
}
@media (min-width: 641px) and (max-width: 1024px) {
  .device-type-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
@media (min-width: 1025px) and (max-width: 1280px) {
  .device-type-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
@media (min-width: 1281px) and (max-width: 1536px) {
  .device-type-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
@media (min-width: 1537px) and (max-width: 1920px) {
  .device-type-grid {
    grid-template-columns: repeat(5, 1fr);
  }
}
@media (min-width: 1921px) {
  .device-type-grid {
    grid-template-columns: repeat(6, 1fr);
  }
}

/* 表格容器 */
.table-container {
  width: 100%;
}
</style>
