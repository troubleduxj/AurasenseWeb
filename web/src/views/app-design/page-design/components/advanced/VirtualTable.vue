<template>
  <div class="virtual-table" :style="containerStyle">
    <n-data-table
      ref="tableRef"
      :columns="tableColumns"
      :data="tableData"
      :loading="loading"
      :row-key="rowKey"
      :bordered="bordered"
      :single-line="singleLine"
      :striped="striped"
      :size="size"
      :max-height="maxHeight"
      :min-height="minHeight"
      :virtual-scroll="virtualScroll"
      :scroll-x="scrollX"
      :pagination="paginationConfig"
      :row-props="rowProps"
      :summary="summaryFn"
      @update:page="handlePageChange"
      @update:page-size="handlePageSizeChange"
      @update:sorter="handleSorterChange"
      @update:filters="handleFiltersChange"
    />
    
    <!-- 导出按钮 -->
    <div v-if="showExport" class="export-actions">
      <n-dropdown trigger="click" :options="exportOptions" @select="handleExport">
        <n-button size="small">
          <template #icon><n-icon><DownloadIcon /></n-icon></template>
          导出
        </n-button>
      </n-dropdown>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, h, nextTick } from 'vue';
import {
  NDataTable,
  NButton,
  NIcon,
  NDropdown,
  NInput,
  NSelect,
  NDatePicker,
  useMessage,
} from 'naive-ui';
import {
  DownloadOutline as DownloadIcon,
  FunnelOutline as FilterIcon,
  SwapVerticalOutline as SortIcon,
} from '@vicons/ionicons5';

interface Column {
  key: string;
  title: string;
  width?: number;
  minWidth?: number;
  fixed?: 'left' | 'right';
  sortable?: boolean;
  filterable?: boolean;
  filterType?: 'input' | 'select' | 'date';
  filterOptions?: { label: string; value: any }[];
  resizable?: boolean;
  render?: (row: any, rowIndex: number) => any;
  sorter?: boolean | 'default' | ((a: any, b: any) => number);
  filter?: boolean | ((value: any, row: any) => boolean);
  filterMultiple?: boolean;
}

interface Props {
  columns?: Column[];
  data?: any[];
  dataSource?: string;
  rowKey?: string;
  bordered?: boolean;
  singleLine?: boolean;
  striped?: boolean;
  size?: 'small' | 'medium' | 'large';
  maxHeight?: number | string;
  minHeight?: number | string;
  virtualScroll?: boolean;
  scrollX?: number | string;
  pagination?: boolean;
  pageSize?: number;
  showExport?: boolean;
  showSummary?: boolean;
  summaryColumns?: string[];
  height?: number | string;
  width?: number | string;
}

const props = withDefaults(defineProps<Props>(), {
  columns: () => [],
  data: () => [],
  rowKey: 'id',
  bordered: true,
  singleLine: true,
  striped: false,
  size: 'medium',
  maxHeight: 600,
  virtualScroll: true,
  pagination: false,
  pageSize: 50,
  showExport: true,
  showSummary: false,
  summaryColumns: () => [],
});

const emit = defineEmits<{
  (e: 'sort-change', sorter: any): void;
  (e: 'filter-change', filters: any): void;
  (e: 'row-click', row: any, rowIndex: number): void;
}>();

const message = useMessage();
const tableRef = ref();

// 状态
const loading = ref(false);
const tableData = ref<any[]>([]);
const currentPage = ref(1);
const currentPageSize = ref(props.pageSize);
const currentSorter = ref<any>(null);
const currentFilters = ref<Record<string, any>>({});

// 列宽拖拽状态
const columnWidths = ref<Record<string, number>>({});

// 容器样式
const containerStyle = computed(() => ({
  width: props.width ? (typeof props.width === 'number' ? `${props.width}px` : props.width) : '100%',
  height: props.height ? (typeof props.height === 'number' ? `${props.height}px` : props.height) : 'auto',
  position: 'relative' as const,
}));

// 分页配置
const paginationConfig = computed(() => {
  if (!props.pagination) return false;
  return {
    page: currentPage.value,
    pageSize: currentPageSize.value,
    showSizePicker: true,
    pageSizes: [20, 50, 100, 200, 500],
    itemCount: tableData.value.length,
  };
});

// 导出选项
const exportOptions = [
  { label: '导出 Excel (.xlsx)', key: 'excel' },
  { label: '导出 CSV (.csv)', key: 'csv' },
];

// 表格列配置
const tableColumns = computed(() => {
  return props.columns.map(col => {
    const column: any = {
      key: col.key,
      title: col.title,
      width: columnWidths.value[col.key] || col.width,
      minWidth: col.minWidth,
      fixed: col.fixed,
      resizable: col.resizable !== false,
    };

    // 排序
    if (col.sortable) {
      column.sorter = col.sorter || 'default';
    }

    // 筛选
    if (col.filterable) {
      column.filter = true;
      column.filterMultiple = col.filterMultiple !== false;
      
      if (col.filterOptions) {
        column.filterOptions = col.filterOptions;
      }
    }

    // 自定义渲染
    if (col.render) {
      column.render = col.render;
    }

    return column;
  });
});

// 汇总行
const summaryFn = computed(() => {
  if (!props.showSummary || props.summaryColumns.length === 0) return undefined;
  
  return () => {
    return {
      [props.rowKey]: {
        value: h('span', { style: { fontWeight: 'bold' } }, '合计'),
        colSpan: 1,
      },
      ...props.summaryColumns.reduce((acc, key) => {
        const sum = tableData.value.reduce((total, row) => {
          const val = parseFloat(row[key]);
          return total + (isNaN(val) ? 0 : val);
        }, 0);
        acc[key] = {
          value: h('span', { style: { fontWeight: 'bold' } }, sum.toLocaleString()),
        };
        return acc;
      }, {} as Record<string, any>),
    };
  };
});

// 行属性
const rowProps = (row: any, rowIndex: number) => ({
  onClick: () => emit('row-click', row, rowIndex),
});

// 分页处理
function handlePageChange(page: number) {
  currentPage.value = page;
}

function handlePageSizeChange(pageSize: number) {
  currentPageSize.value = pageSize;
  currentPage.value = 1;
}

// 排序处理
function handleSorterChange(sorter: any) {
  currentSorter.value = sorter;
  emit('sort-change', sorter);
}

// 筛选处理
function handleFiltersChange(filters: Record<string, any>) {
  currentFilters.value = filters;
  emit('filter-change', filters);
}

// 导出处理
async function handleExport(key: string) {
  try {
    loading.value = true;
    
    if (key === 'excel') {
      await exportToExcel();
    } else if (key === 'csv') {
      await exportToCsv();
    }
    
    message.success('导出成功');
  } catch (error) {
    message.error('导出失败');
    console.error('Export error:', error);
  } finally {
    loading.value = false;
  }
}

// 导出 Excel
async function exportToExcel() {
  // 动态导入 xlsx 库
  const XLSX = await import('xlsx');
  
  const headers = props.columns.map(col => col.title);
  const keys = props.columns.map(col => col.key);
  
  const data = tableData.value.map(row => 
    keys.map(key => row[key])
  );
  
  const ws = XLSX.utils.aoa_to_sheet([headers, ...data]);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Sheet1');
  
  XLSX.writeFile(wb, `export_${Date.now()}.xlsx`);
}

// 导出 CSV
async function exportToCsv() {
  const headers = props.columns.map(col => col.title);
  const keys = props.columns.map(col => col.key);
  
  const csvContent = [
    headers.join(','),
    ...tableData.value.map(row => 
      keys.map(key => {
        const value = row[key];
        // 处理包含逗号或引号的值
        if (typeof value === 'string' && (value.includes(',') || value.includes('"'))) {
          return `"${value.replace(/"/g, '""')}"`;
        }
        return value;
      }).join(',')
    ),
  ].join('\n');
  
  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8;' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `export_${Date.now()}.csv`;
  link.click();
  URL.revokeObjectURL(link.href);
}

// 滚动到指定行
function scrollToRow(rowKey: string | number) {
  const index = tableData.value.findIndex(row => row[props.rowKey] === rowKey);
  if (index >= 0) {
    tableRef.value?.scrollTo({ index });
  }
}

// 刷新数据
function refresh() {
  tableData.value = [...props.data];
}

// 监听数据变化
watch(() => props.data, (newData) => {
  tableData.value = [...newData];
}, { immediate: true, deep: true });

// 暴露方法
defineExpose({
  scrollToRow,
  refresh,
  exportToExcel,
  exportToCsv,
  getTableRef: () => tableRef.value,
});
</script>

<style scoped>
.virtual-table {
  width: 100%;
}

.export-actions {
  position: absolute;
  top: -40px;
  right: 0;
}

:deep(.n-data-table-th) {
  user-select: none;
}

:deep(.n-data-table-th--sortable) {
  cursor: pointer;
}

:deep(.n-data-table-th--filterable) {
  cursor: pointer;
}
</style>
