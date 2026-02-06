<template>
  <div class="tree-table">
    <n-data-table
      ref="tableRef"
      :columns="tableColumns"
      :data="treeData"
      :loading="loading"
      :row-key="rowKey"
      :bordered="bordered"
      :single-line="singleLine"
      :striped="striped"
      :size="size"
      :max-height="maxHeight"
      :default-expanded-row-keys="defaultExpandedKeys"
      :expanded-row-keys="expandedKeys"
      :indent="indent"
      :cascade="cascade"
      @update:expanded-row-keys="handleExpandedChange"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, h } from 'vue';
import {
  NDataTable,
  NButton,
  NIcon,
  NSpace,
  NSpin,
  useMessage,
} from 'naive-ui';
import {
  ChevronForwardOutline as ExpandIcon,
  ChevronDownOutline as CollapseIcon,
  FolderOutline as FolderIcon,
  DocumentOutline as FileIcon,
} from '@vicons/ionicons5';

interface Column {
  key: string;
  title: string;
  width?: number;
  render?: (row: any) => any;
}

interface TreeNode {
  [key: string]: any;
  children?: TreeNode[];
  isLeaf?: boolean;
}

interface Props {
  columns?: Column[];
  data?: TreeNode[];
  dataSource?: string;
  rowKey?: string;
  childrenKey?: string;
  bordered?: boolean;
  singleLine?: boolean;
  striped?: boolean;
  size?: 'small' | 'medium' | 'large';
  maxHeight?: number | string;
  indent?: number;
  cascade?: boolean;
  defaultExpandAll?: boolean;
  defaultExpandedKeys?: (string | number)[];
  lazyLoad?: boolean;
  loadChildren?: (node: TreeNode) => Promise<TreeNode[]>;
  showIcon?: boolean;
}

const props = withDefaults(defineProps<Props>(), {
  columns: () => [],
  data: () => [],
  rowKey: 'id',
  childrenKey: 'children',
  bordered: true,
  singleLine: true,
  striped: false,
  size: 'medium',
  indent: 24,
  cascade: true,
  defaultExpandAll: false,
  defaultExpandedKeys: () => [],
  lazyLoad: false,
  showIcon: true,
});

const emit = defineEmits<{
  (e: 'expand', keys: (string | number)[], row: TreeNode | null): void;
  (e: 'load-children', node: TreeNode): void;
}>();

const message = useMessage();
const tableRef = ref();

// 状态
const loading = ref(false);
const treeData = ref<TreeNode[]>([]);
const expandedKeys = ref<(string | number)[]>([]);
const loadingNodes = ref<Set<string | number>>(new Set());

// 默认展开的 keys
const defaultExpandedKeys = computed(() => {
  if (props.defaultExpandAll) {
    return getAllKeys(props.data);
  }
  return props.defaultExpandedKeys;
});

// 获取所有节点的 key
function getAllKeys(nodes: TreeNode[]): (string | number)[] {
  const keys: (string | number)[] = [];
  const traverse = (items: TreeNode[]) => {
    items.forEach(item => {
      keys.push(item[props.rowKey]);
      if (item[props.childrenKey]?.length) {
        traverse(item[props.childrenKey]);
      }
    });
  };
  traverse(nodes);
  return keys;
}

// 表格列配置
const tableColumns = computed(() => {
  return props.columns.map((col, index) => {
    const column: any = {
      key: col.key,
      title: col.title,
      width: col.width,
    };

    // 第一列添加树形展开图标
    if (index === 0 && props.showIcon) {
      column.render = (row: TreeNode) => {
        const hasChildren = row[props.childrenKey]?.length > 0 || (props.lazyLoad && !row.isLeaf);
        const isLoading = loadingNodes.value.has(row[props.rowKey]);
        
        return h('div', { class: 'tree-cell' }, [
          hasChildren && h('span', { class: 'tree-icon' }, [
            isLoading 
              ? h(NSpin, { size: 'small' })
              : h(NIcon, { size: 16 }, { 
                  default: () => h(expandedKeys.value.includes(row[props.rowKey]) ? FolderIcon : FolderIcon) 
                }),
          ]),
          !hasChildren && props.showIcon && h('span', { class: 'tree-icon leaf-icon' }, [
            h(NIcon, { size: 16 }, { default: () => h(FileIcon) }),
          ]),
          h('span', { class: 'tree-label' }, col.render ? col.render(row) : row[col.key]),
        ]);
      };
    } else if (col.render) {
      column.render = col.render;
    }

    return column;
  });
});

// 处理展开/折叠
async function handleExpandedChange(keys: (string | number)[], meta: { node: TreeNode | null; action: 'expand' | 'collapse' }) {
  const { node, action } = meta;
  
  // 懒加载子节点
  if (action === 'expand' && node && props.lazyLoad && props.loadChildren) {
    const nodeKey = node[props.rowKey];
    const hasChildren = node[props.childrenKey]?.length > 0;
    
    if (!hasChildren && !node.isLeaf) {
      try {
        loadingNodes.value.add(nodeKey);
        const children = await props.loadChildren(node);
        
        // 更新节点的子节点
        const updateNode = (items: TreeNode[]): boolean => {
          for (const item of items) {
            if (item[props.rowKey] === nodeKey) {
              item[props.childrenKey] = children;
              if (children.length === 0) {
                item.isLeaf = true;
              }
              return true;
            }
            if (item[props.childrenKey]?.length) {
              if (updateNode(item[props.childrenKey])) {
                return true;
              }
            }
          }
          return false;
        };
        
        updateNode(treeData.value);
        emit('load-children', node);
      } catch (error) {
        message.error('加载子节点失败');
        // 移除展开的 key
        keys = keys.filter(k => k !== nodeKey);
      } finally {
        loadingNodes.value.delete(nodeKey);
      }
    }
  }
  
  expandedKeys.value = keys;
  emit('expand', keys, node);
}

// 展开所有
function expandAll() {
  expandedKeys.value = getAllKeys(treeData.value);
}

// 折叠所有
function collapseAll() {
  expandedKeys.value = [];
}

// 展开到指定层级
function expandToLevel(level: number) {
  const keys: (string | number)[] = [];
  const traverse = (items: TreeNode[], currentLevel: number) => {
    if (currentLevel >= level) return;
    items.forEach(item => {
      if (item[props.childrenKey]?.length) {
        keys.push(item[props.rowKey]);
        traverse(item[props.childrenKey], currentLevel + 1);
      }
    });
  };
  traverse(treeData.value, 0);
  expandedKeys.value = keys;
}

// 监听数据变化
watch(() => props.data, (newData) => {
  treeData.value = JSON.parse(JSON.stringify(newData));
  if (props.defaultExpandAll) {
    expandedKeys.value = getAllKeys(treeData.value);
  } else {
    expandedKeys.value = [...props.defaultExpandedKeys];
  }
}, { immediate: true, deep: true });

// 暴露方法
defineExpose({
  expandAll,
  collapseAll,
  expandToLevel,
  getExpandedKeys: () => expandedKeys.value,
});
</script>

<style scoped>
.tree-table {
  width: 100%;
}

.tree-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tree-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  color: #666;
}

.tree-icon.leaf-icon {
  color: #999;
}

.tree-label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
