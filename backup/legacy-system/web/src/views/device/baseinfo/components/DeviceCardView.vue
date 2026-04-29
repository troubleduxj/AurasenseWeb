<script setup lang="ts">
import { computed } from "vue";
import { NPagination } from "naive-ui";
import DeviceInfoSearchBar from "@/components/query-bar/DeviceInfoSearchBar.vue";
import { PermissionDataWrapper } from "@/components/Permission";
import { DeviceInfoCard } from "@/components/card";

const props = defineProps<{
  queryItems: Record<string, any>;
  deviceTypeOptions: Array<{ label: string; value: string }>;
  cardData: any[];
  loading: boolean;
  pagination: any;
  getDeviceTypeName: (type: string) => string;
  getDeviceTypeIcon: (type: string) => string;
  getDeviceTypeColorTheme: (type: string) => string;
}>();

const emit = defineEmits<{
  "update:queryItems": [value: Record<string, any>];
  search: [params: any];
  reset: [];
  pageChange: [page: number];
  pageSizeChange: [pageSize: number];
  refresh: [];
  contact: [];
  create: [];
  edit: [device: any];
  delete: [device: any];
  viewData: [device: any];
  viewRepair: [device: any];
}>();

const localQueryItems = computed({
  get: () => props.queryItems,
  set: (value) => emit("update:queryItems", value),
});
</script>

<template>
  <div class="card-container">
    <DeviceInfoSearchBar
      v-model="localQueryItems"
      :device-type-options="deviceTypeOptions"
      @search="(p) => emit('search', p)"
      @reset="emit('reset')"
    />

    <PermissionDataWrapper
      :data="cardData"
      :loading="loading"
      permission="GET /api/v2/devices"
      permission-name="设备信息查看"
      empty-title="暂无设备信息"
      empty-description="当前没有设备信息数据，您可以点击上方的【新建设备】按钮来创建第一台设备"
      loading-text="正在加载设备信息数据..."
      @refresh="emit('refresh')"
      @contact="emit('contact')"
      @create="emit('create')"
    >
      <template #default="{ data }">
        <div class="device-grid">
          <DeviceInfoCard
            v-for="device in data"
            :key="device.id"
            :device="device"
            :get-device-type-name="getDeviceTypeName"
            :get-device-type-icon="getDeviceTypeIcon"
            :color-theme="getDeviceTypeColorTheme(device.device_type)"
            @click="emit('edit', device)"
            @edit="(d) => emit('edit', d)"
            @delete="(d) => emit('delete', d)"
            @view-data="(d) => emit('viewData', d)"
            @view-repair="(d) => emit('viewRepair', d)"
          />
        </div>

        <div v-if="data.length > 0" class="mt-6 flex justify-center">
          <NPagination
            :page="pagination.page"
            :page-size="pagination.pageSize"
            :item-count="pagination.itemCount"
            :page-sizes="pagination.pageSizes"
            :show-size-picker="pagination.showSizePicker"
            :show-quick-jumper="pagination.showQuickJumper"
            :prefix="pagination.prefix"
            :suffix="pagination.suffix"
            @update:page="(p) => emit('pageChange', p)"
            @update:page-size="(s) => emit('pageSizeChange', s)"
          />
        </div>
      </template>
    </PermissionDataWrapper>
  </div>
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
    grid-template-columns: repeat(1, minmax(0, 1fr));
  }
}

@media (min-width: 641px) and (max-width: 1024px) {
  .device-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (min-width: 1025px) and (max-width: 1280px) {
  .device-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (min-width: 1281px) and (max-width: 1536px) {
  .device-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (min-width: 1537px) and (max-width: 1920px) {
  .device-grid {
    grid-template-columns: repeat(5, minmax(0, 1fr));
  }
}

@media (min-width: 1921px) {
  .device-grid {
    grid-template-columns: repeat(6, minmax(0, 1fr));
  }
}
</style>
