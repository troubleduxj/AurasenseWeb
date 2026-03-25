<script setup lang="ts">
import { computed } from "vue";
import { NDataTable, NPagination } from "naive-ui";
import DeviceInfoSearchBar from "@/components/query-bar/DeviceInfoSearchBar.vue";
import { PermissionDataWrapper } from "@/components/Permission";

const props = defineProps<{
  queryItems: Record<string, any>;
  deviceTypeOptions: Array<{ label: string; value: string }>;
  tableData: any[];
  loading: boolean;
  columns: any[];
  checkedRowKeys: Array<string | number>;
  pagination: any;
}>();

const emit = defineEmits<{
  "update:queryItems": [value: Record<string, any>];
  "update:checkedRowKeys": [value: Array<string | number>];
  search: [params: any];
  reset: [];
  pageChange: [page: number];
  pageSizeChange: [pageSize: number];
  refresh: [];
  contact: [];
  create: [];
}>();

const localQueryItems = computed({
  get: () => props.queryItems,
  set: (value) => emit("update:queryItems", value),
});

const localCheckedRowKeys = computed({
  get: () => props.checkedRowKeys,
  set: (value) =>
    emit("update:checkedRowKeys", value as Array<string | number>),
});
</script>

<template>
  <div class="table-container">
    <DeviceInfoSearchBar
      v-model="localQueryItems"
      :device-type-options="deviceTypeOptions"
      @search="(p) => emit('search', p)"
      @reset="emit('reset')"
    />

    <PermissionDataWrapper
      :data="tableData"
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
        <n-data-table
          v-model:checked-row-keys="localCheckedRowKeys"
          :columns="columns"
          :data="data"
          :loading="loading"
          :row-key="(row) => row.id"
        />

        <div v-if="data.length > 0" class="mt-6 flex justify-center">
          <n-pagination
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
