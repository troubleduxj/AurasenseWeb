<template>
  <div class="editable-table">
    <n-data-table
      ref="tableRef"
      :columns="tableColumns"
      :data="tableData"
      :loading="loading"
      :pagination="paginationConfig"
      :row-key="rowKey"
      :bordered="bordered"
      :single-line="singleLine"
      :striped="striped"
      :size="size"
      :max-height="maxHeight"
      @update:page="handlePageChange"
      @update:page-size="handlePageSizeChange"
    />
    
    <!-- 编辑对话框 (行编辑模式) -->
    <n-modal
      v-model:show="showEditModal"
      preset="card"
      :title="editModalTitle"
      style="width: 600px"
      :mask-closable="false"
    >
      <n-form
        ref="editFormRef"
        :model="editFormData"
        :rules="editFormRules"
        label-placement="left"
        label-width="100"
      >
        <n-form-item
          v-for="col in editableColumns"
          :key="col.key"
          :label="col.title"
          :path="col.key"
        >
          <component
            :is="getEditorComponent(col)"
            v-model:value="editFormData[col.key]"
            v-bind="getEditorProps(col)"
          />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="handleCancelEdit">取消</n-button>
          <n-button type="primary" :loading="saving" @click="handleSaveEdit">保存</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, h, nextTick } from 'vue';
import {
  NDataTable,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NSelect,
  NDatePicker,
  NSwitch,
  NButton,
  NSpace,
  NIcon,
  NPopconfirm,
  useMessage,
} from 'naive-ui';
import {
  CreateOutline as EditIcon,
  TrashOutline as DeleteIcon,
  CheckmarkOutline as SaveIcon,
  CloseOutline as CancelIcon,
} from '@vicons/ionicons5';

interface Column {
  key: string;
  title: string;
  width?: number;
  editable?: boolean;
  editorType?: 'input' | 'number' | 'select' | 'date' | 'switch';
  editorProps?: Record<string, any>;
  rules?: any[];
  render?: (row: any) => any;
}

interface Props {
  columns?: Column[];
  data?: any[];
  dataSource?: string;
  rowKey?: string;
  editMode?: 'row' | 'cell';
  bordered?: boolean;
  singleLine?: boolean;
  striped?: boolean;
  size?: 'small' | 'medium' | 'large';
  maxHeight?: number | string;
  pagination?: boolean;
  pageSize?: number;
  showActions?: boolean;
  editable?: boolean;
  deletable?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  columns: () => [],
  data: () => [],
  rowKey: 'id',
  editMode: 'row',
  bordered: true,
  singleLine: true,
  striped: false,
  size: 'medium',
  pagination: true,
  pageSize: 10,
  showActions: true,
  editable: true,
  deletable: true,
});

const emit = defineEmits<{
  (e: 'update:data', data: any[]): void;
  (e: 'save', row: any, isNew: boolean): void;
  (e: 'delete', row: any): void;
  (e: 'cell-change', row: any, key: string, value: any): void;
}>();

const message = useMessage();
const tableRef = ref();
const editFormRef = ref();

// 状态
const loading = ref(false);
const saving = ref(false);
const tableData = ref<any[]>([]);
const showEditModal = ref(false);
const editFormData = ref<Record<string, any>>({});
const editingRowIndex = ref<number | null>(null);
const isNewRow = ref(false);

// 单元格编辑状态
const editingCell = ref<{ rowIndex: number; key: string } | null>(null);
const cellEditValue = ref<any>(null);

// 分页配置
const currentPage = ref(1);
const currentPageSize = ref(props.pageSize);

const paginationConfig = computed(() => {
  if (!props.pagination) return false;
  return {
    page: currentPage.value,
    pageSize: currentPageSize.value,
    showSizePicker: true,
    pageSizes: [10, 20, 50, 100],
  };
});

// 可编辑列
const editableColumns = computed(() => {
  return props.columns.filter(col => col.editable !== false);
});

// 编辑表单规则
const editFormRules = computed(() => {
  const rules: Record<string, any> = {};
  editableColumns.value.forEach(col => {
    if (col.rules) {
      rules[col.key] = col.rules;
    }
  });
  return rules;
});

// 编辑弹窗标题
const editModalTitle = computed(() => {
  return isNewRow.value ? '新增数据' : '编辑数据';
});

// 表格列配置
const tableColumns = computed(() => {
  const cols = props.columns.map(col => {
    const column: any = {
      key: col.key,
      title: col.title,
      width: col.width,
    };

    // 单元格编辑模式
    if (props.editMode === 'cell' && col.editable !== false) {
      column.render = (row: any, rowIndex: number) => {
        const isEditing = editingCell.value?.rowIndex === rowIndex && editingCell.value?.key === col.key;
        
        if (isEditing) {
          return h('div', { class: 'cell-editor' }, [
            h(getEditorComponent(col), {
              value: cellEditValue.value,
              'onUpdate:value': (val: any) => { cellEditValue.value = val; },
              size: 'small',
              ...getEditorProps(col),
            }),
            h('div', { class: 'cell-editor-actions' }, [
              h(NButton, {
                size: 'tiny',
                type: 'primary',
                circle: true,
                onClick: () => handleCellSave(row, col.key, rowIndex),
              }, { icon: () => h(NIcon, null, { default: () => h(SaveIcon) }) }),
              h(NButton, {
                size: 'tiny',
                circle: true,
                onClick: () => handleCellCancel(),
              }, { icon: () => h(NIcon, null, { default: () => h(CancelIcon) }) }),
            ]),
          ]);
        }

        return h('div', {
          class: 'cell-content editable-cell',
          onDblclick: () => handleCellEdit(row, col.key, rowIndex),
        }, col.render ? col.render(row) : row[col.key]);
      };
    } else if (col.render) {
      column.render = col.render;
    }

    return column;
  });

  // 添加操作列
  if (props.showActions && (props.editable || props.deletable)) {
    cols.push({
      key: 'actions',
      title: '操作',
      width: 120,
      fixed: 'right',
      render: (row: any, rowIndex: number) => {
        return h(NSpace, { size: 'small' }, {
          default: () => [
            props.editable && h(NButton, {
              size: 'small',
              quaternary: true,
              type: 'primary',
              onClick: () => handleRowEdit(row, rowIndex),
            }, { icon: () => h(NIcon, null, { default: () => h(EditIcon) }) }),
            props.deletable && h(NPopconfirm, {
              onPositiveClick: () => handleRowDelete(row, rowIndex),
            }, {
              trigger: () => h(NButton, {
                size: 'small',
                quaternary: true,
                type: 'error',
              }, { icon: () => h(NIcon, null, { default: () => h(DeleteIcon) }) }),
              default: () => '确定删除此行数据吗？',
            }),
          ].filter(Boolean),
        });
      },
    });
  }

  return cols;
});

// 获取编辑器组件
function getEditorComponent(col: Column) {
  const typeMap: Record<string, any> = {
    input: NInput,
    number: NInputNumber,
    select: NSelect,
    date: NDatePicker,
    switch: NSwitch,
  };
  return typeMap[col.editorType || 'input'] || NInput;
}

// 获取编辑器属性
function getEditorProps(col: Column) {
  return col.editorProps || {};
}

// 行编辑
function handleRowEdit(row: any, rowIndex: number) {
  editingRowIndex.value = rowIndex;
  isNewRow.value = false;
  editFormData.value = { ...row };
  showEditModal.value = true;
}

// 新增行
function handleAddRow() {
  isNewRow.value = true;
  editingRowIndex.value = null;
  editFormData.value = {};
  showEditModal.value = true;
}

// 取消编辑
function handleCancelEdit() {
  showEditModal.value = false;
  editFormData.value = {};
  editingRowIndex.value = null;
}

// 保存编辑
async function handleSaveEdit() {
  try {
    await editFormRef.value?.validate();
    saving.value = true;

    if (isNewRow.value) {
      const newRow = { ...editFormData.value };
      if (!newRow[props.rowKey]) {
        newRow[props.rowKey] = Date.now();
      }
      tableData.value.push(newRow);
      emit('save', newRow, true);
    } else if (editingRowIndex.value !== null) {
      const row = tableData.value[editingRowIndex.value];
      Object.assign(row, editFormData.value);
      emit('save', row, false);
    }

    emit('update:data', [...tableData.value]);
    message.success('保存成功');
    handleCancelEdit();
  } catch (error) {
    // 验证失败
  } finally {
    saving.value = false;
  }
}

// 删除行
function handleRowDelete(row: any, rowIndex: number) {
  tableData.value.splice(rowIndex, 1);
  emit('delete', row);
  emit('update:data', [...tableData.value]);
  message.success('删除成功');
}

// 单元格编辑
function handleCellEdit(row: any, key: string, rowIndex: number) {
  editingCell.value = { rowIndex, key };
  cellEditValue.value = row[key];
}

// 单元格保存
function handleCellSave(row: any, key: string, rowIndex: number) {
  const oldValue = row[key];
  row[key] = cellEditValue.value;
  editingCell.value = null;
  
  if (oldValue !== cellEditValue.value) {
    emit('cell-change', row, key, cellEditValue.value);
    emit('update:data', [...tableData.value]);
  }
}

// 单元格取消
function handleCellCancel() {
  editingCell.value = null;
  cellEditValue.value = null;
}

// 分页
function handlePageChange(page: number) {
  currentPage.value = page;
}

function handlePageSizeChange(pageSize: number) {
  currentPageSize.value = pageSize;
  currentPage.value = 1;
}

// 监听数据变化
watch(() => props.data, (newData) => {
  tableData.value = [...newData];
}, { immediate: true, deep: true });

// 暴露方法
defineExpose({
  addRow: handleAddRow,
  refresh: () => { tableData.value = [...props.data]; },
});
</script>

<style scoped>
.editable-table {
  width: 100%;
}

.cell-content.editable-cell {
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 0.2s;
}

.cell-content.editable-cell:hover {
  background-color: #f5f5f5;
}

.cell-editor {
  display: flex;
  align-items: center;
  gap: 4px;
}

.cell-editor-actions {
  display: flex;
  gap: 2px;
}
</style>
