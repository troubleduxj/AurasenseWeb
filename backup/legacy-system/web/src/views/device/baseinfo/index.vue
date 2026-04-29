<script setup lang="ts">
import { NDataTable, NPagination, NTabPane, NTabs } from "naive-ui";
import CommonPage from "@/components/page/CommonPage.vue";
import CrudModal from "@/components/table/CrudModal.vue";
import TheIcon from "@/components/icon/TheIcon.vue";
import ViewToggle from "@/components/common/ViewToggle.vue";
import PermissionButton from "@/components/Permission/PermissionButton.vue";
import DeviceBasicForm from "./components/DeviceBasicForm.vue";
import DeviceAttributeForm from "./components/DeviceAttributeForm.vue";
import DeviceAlarmRules from "./components/DeviceAlarmRules.vue";
import DeviceTableView from "./components/DeviceTableView.vue";
import DeviceCardView from "./components/DeviceCardView.vue";
import { useDeviceData } from "./composables/useDeviceData";

defineOptions({ name: "设备基础信息" });

const {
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
  handleViewRepairRecords,
  handleEventPageChange,
  handleViewDeviceData,
} = useDeviceData();
</script>

<template>
  <CommonPage show-footer>
    <template #action>
      <div class="w-full flex items-center justify-between">
        <div class="flex items-center gap-2"></div>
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

    <DeviceTableView
      v-if="viewMode === 'table'"
      v-model:query-items="queryItems"
      v-model:checked-row-keys="checkedRowKeys"
      :device-type-options="deviceTypeOptions"
      :table-data="tableData"
      :loading="loading"
      :columns="columns"
      :pagination="pagination"
      @search="handleSearch"
      @reset="handleReset"
      @page-change="handlePageChange"
      @page-size-change="handlePageSizeChange"
      @refresh="loadTableData"
      @contact="handleContactAdmin"
      @create="handleAdd"
    />

    <DeviceCardView
      v-if="viewMode === 'card'"
      v-model:query-items="queryItems"
      :device-type-options="deviceTypeOptions"
      :card-data="cardData"
      :loading="loading"
      :pagination="pagination"
      :get-device-type-name="getDeviceTypeName"
      :get-device-type-icon="getDeviceTypeIcon"
      :get-device-type-color-theme="getDeviceTypeColorTheme"
      @search="handleSearch"
      @reset="handleReset"
      @page-change="handlePageChange"
      @page-size-change="handlePageSizeChange"
      @refresh="loadTableData"
      @contact="handleContactAdmin"
      @create="handleAdd"
      @edit="handleEdit"
      @delete="(d) => handleDelete([d.id])"
      @view-data="handleViewDeviceData"
      @view-repair="handleViewRepairRecords"
    />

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

        <NTabPane
          name="attributes"
          :tab="
            modalAction === 'edit' && modalForm.device_code ? '指标' : '属性'
          "
        >
          <div class="h-[500px] overflow-y-auto pr-4">
            <DeviceAttributeForm
              ref="attributeFormRef"
              v-model="modalForm.attributes"
              :device-type="modalForm.device_type"
              :device-type-name="getDeviceTypeName(modalForm.device_type)"
              :device-code="modalForm.device_code"
              class="pt-4"
            />
          </div>
        </NTabPane>

        <NTabPane name="rules" tab="报警规则" :disabled="modalAction === 'add'">
          <div class="pt-4">
            <DeviceAlarmRules
              v-if="modalVisible && modalForm.device_code"
              :device-code="modalForm.device_code"
              :device-type="modalForm.device_type"
            />
          </div>
        </NTabPane>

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
.card-container {
  width: 100%;
  overflow: hidden;
}

.device-grid {
  display: grid;
  gap: 16px;
  grid-auto-rows: 1fr;
  width: 100%;
}

@media (max-width: 640px) {
  .device-grid {
    grid-template-columns: repeat(1, 1fr);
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
