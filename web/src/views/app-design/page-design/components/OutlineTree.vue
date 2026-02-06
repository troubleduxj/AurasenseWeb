<template>
  <div class="outline-tree h-full flex flex-col">
    <!-- 头部 -->
    <div class="outline-header flex items-center justify-between px-3 py-2 border-b bg-gray-50/50">
      <div class="flex items-center gap-2">
        <span class="text-xs font-semibold text-gray-600">页面结构</span>
        <n-tag size="tiny" :bordered="false" type="info" round>
          {{ totalComponents }}
        </n-tag>
      </div>
      <n-button-group size="tiny">
        <n-tooltip trigger="hover">
          <template #trigger>
            <n-button quaternary @click="expandAll">
              <n-icon size="14"><ExpandIcon /></n-icon>
            </n-button>
          </template>
          全部展开
        </n-tooltip>
        <n-tooltip trigger="hover">
          <template #trigger>
            <n-button quaternary @click="collapseAll">
              <n-icon size="14"><CollapseIcon /></n-icon>
            </n-button>
          </template>
          全部折叠
        </n-tooltip>
      </n-button-group>
    </div>

    <!-- 搜索框 -->
    <div class="px-3 py-2 border-b">
      <n-input
        v-model:value="searchKeyword"
        placeholder="搜索组件..."
        size="small"
        clearable
      >
        <template #prefix>
          <n-icon size="14" class="text-gray-400"><SearchIcon /></n-icon>
        </template>
      </n-input>
    </div>

    <!-- 树形结构 -->
    <div class="flex-1 overflow-y-auto custom-scrollbar p-2">
      <n-tree
        v-if="treeData.length > 0"
        :data="filteredTreeData"
        :selected-keys="selectedKeys"
        :expanded-keys="expandedKeys"
        :node-props="nodeProps"
        block-line
        draggable
        selectable
        @update:selected-keys="handleSelect"
        @update:expanded-keys="handleExpand"
        @drop="handleDrop"
      >
        <template #render-label="{ option }">
          <div 
            class="tree-node flex items-center gap-1.5 py-1 px-1 rounded transition-colors w-full"
            :class="{ 
              'bg-blue-50': isSelected(option),
              'opacity-50': option.isEmpty
            }"
          >
            <n-icon size="14" :class="getNodeIconClass(option)">
              <component :is="getNodeIcon(option)" />
            </n-icon>
            <span class="node-label flex-1 truncate text-xs" :class="getNodeLabelClass(option)">
              {{ option.label }}
            </span>
            <n-tag 
              v-if="option.componentType && option.componentType !== 'row'" 
              size="tiny" 
              :bordered="false"
              class="opacity-60 font-mono text-[10px]"
            >
              {{ option.componentType }}
            </n-tag>
          </div>
        </template>

        <template #render-prefix="{ option }">
          <div 
            v-if="option.componentType === 'row'"
            class="w-1 h-4 rounded-full mr-1"
            :class="getRowIndicatorClass(option)"
          ></div>
        </template>
      </n-tree>

      <!-- 空状态 -->
      <div v-else class="flex flex-col items-center justify-center h-full text-gray-400">
        <n-icon size="32" class="mb-2 opacity-50"><TreeIcon /></n-icon>
        <span class="text-xs">暂无页面结构</span>
        <span class="text-[10px] mt-1">添加组件后显示</span>
      </div>
    </div>

    <!-- 底部操作 -->
    <div class="border-t bg-gray-50/50 px-3 py-2">
      <div class="flex items-center justify-between text-[10px] text-gray-400">
        <span>{{ layout.rows?.length || 0 }} 行</span>
        <span>{{ totalComponents }} 组件</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, h } from 'vue';
import { NTree, NIcon, NInput, NButton, NButtonGroup, NTooltip, NTag } from 'naive-ui';
import {
  Search as SearchIcon,
  ChevronDown as ExpandIcon,
  ChevronUp as CollapseIcon,
  GitBranch as TreeIcon,
  Layers as RowIcon,
  Square as EmptyIcon,
  Apps as AppsIcon,
  BarChart as ChartIcon,
  Reader as TextIcon,
  Image as ImageIcon,
  CodeWorking as ButtonIcon,
  Grid as TableIcon,
  StatsChartOutline as StatsChartIcon,
  PersonOutline as PersonIcon,
  FunnelOutline as FilterIcon,
  AppsOutline as ModuleIcon,
  ToggleOutline as ToggleIcon,
  EllipseOutline as StatusIcon,
  GridOutline as GridIcon,
  LayersOutline as FlexIcon,
  CardOutline as CardIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  layout: {
    type: Object,
    required: true,
    default: () => ({ rows: [] })
  },
  selectedComponent: {
    type: Object,
    default: null
  },
  componentList: {
    type: Array,
    default: () => []
  }
});

const emit = defineEmits(['select', 'reorder']);

// 状态
const searchKeyword = ref('');
const expandedKeys = ref([]);
const selectedKeys = ref([]);

// 组件图标映射
const componentIconMap = {
  'stat-card': StatsChartIcon,
  'welcome-card': PersonIcon,
  'module-card': ModuleIcon,
  'filter-form': FilterIcon,
  'view-toggle': ToggleIcon,
  'status-indicator': StatusIcon,
  'responsive-grid': GridIcon,
  'flex-container': FlexIcon,
  'card-container': CardIcon,
  'table': TableIcon,
  'chart': ChartIcon,
  'text': TextIcon,
  'image': ImageIcon,
  'button': ButtonIcon,
};

// 获取组件名称
const getComponentName = (componentCode) => {
  if (!componentCode) return '空列';
  const comp = props.componentList.find(c => c.component_code === componentCode);
  return comp?.component_name || componentCode;
};

// 获取组件图标
const getComponentIcon = (componentCode) => {
  if (!componentCode) return EmptyIcon;
  
  // 先从映射中查找
  for (const [key, icon] of Object.entries(componentIconMap)) {
    if (componentCode.includes(key)) return icon;
  }
  
  // 从组件列表中查找
  const comp = props.componentList.find(c => c.component_code === componentCode);
  if (comp?.icon) {
    // 这里可以扩展更多图标映射
    return AppsIcon;
  }
  
  return AppsIcon;
};

// 计算总组件数
const totalComponents = computed(() => {
  if (!props.layout.rows) return 0;
  return props.layout.rows.reduce((total, row) => {
    return total + row.cols.filter(col => col.component).length;
  }, 0);
});

// 将布局转换为树形数据
const treeData = computed(() => {
  if (!props.layout.rows) return [];
  
  return props.layout.rows.map((row, rowIndex) => {
    const rowKey = `row-${rowIndex}`;
    const hasComponents = row.cols.some(col => col.component);
    
    return {
      key: rowKey,
      label: `行 ${rowIndex + 1}`,
      componentType: 'row',
      rowIndex,
      isEmpty: !hasComponents,
      children: row.cols.map((col, colIndex) => {
        const colKey = `row-${rowIndex}-col-${colIndex}`;
        return {
          key: colKey,
          label: col.props?.title || getComponentName(col.component),
          componentType: col.component || 'empty',
          isEmpty: !col.component,
          rowIndex,
          colIndex,
          span: col.span,
          data: { row, col, rowIndex, colIndex }
        };
      })
    };
  });
});

// 过滤后的树形数据
const filteredTreeData = computed(() => {
  if (!searchKeyword.value.trim()) return treeData.value;
  
  const keyword = searchKeyword.value.toLowerCase();
  
  return treeData.value.map(row => {
    const filteredChildren = row.children.filter(col => {
      return col.label.toLowerCase().includes(keyword) ||
             col.componentType.toLowerCase().includes(keyword);
    });
    
    if (filteredChildren.length > 0) {
      return { ...row, children: filteredChildren };
    }
    return null;
  }).filter(Boolean);
});

// 初始化展开所有行
watch(() => props.layout.rows, () => {
  if (props.layout.rows) {
    expandedKeys.value = props.layout.rows.map((_, i) => `row-${i}`);
  }
}, { immediate: true });

// 同步选中状态
watch(() => props.selectedComponent, (newVal) => {
  if (newVal) {
    // 查找选中组件对应的key
    for (let rowIndex = 0; rowIndex < (props.layout.rows?.length || 0); rowIndex++) {
      const row = props.layout.rows[rowIndex];
      for (let colIndex = 0; colIndex < row.cols.length; colIndex++) {
        if (row.cols[colIndex] === newVal) {
          selectedKeys.value = [`row-${rowIndex}-col-${colIndex}`];
          return;
        }
      }
    }
  } else {
    selectedKeys.value = [];
  }
}, { immediate: true });

// 判断是否选中
const isSelected = (option) => {
  return selectedKeys.value.includes(option.key);
};

// 获取节点图标
const getNodeIcon = (option) => {
  if (option.componentType === 'row') return RowIcon;
  if (option.isEmpty) return EmptyIcon;
  return getComponentIcon(option.componentType);
};

// 获取节点图标样式
const getNodeIconClass = (option) => {
  if (option.componentType === 'row') return 'text-blue-500';
  if (option.isEmpty) return 'text-gray-300';
  return 'text-gray-500';
};

// 获取节点标签样式
const getNodeLabelClass = (option) => {
  if (option.isEmpty) return 'text-gray-400 italic';
  return 'text-gray-700';
};

// 获取行指示器样式
const getRowIndicatorClass = (option) => {
  if (option.isEmpty) return 'bg-gray-300';
  return 'bg-blue-500';
};

// 节点属性
const nodeProps = ({ option }) => {
  return {
    onClick: () => {
      if (option.data) {
        emit('select', option.data.col);
      }
    }
  };
};

// 处理选择
const handleSelect = (keys) => {
  selectedKeys.value = keys;
  const key = keys[0];
  if (key && key.includes('col')) {
    const parts = key.split('-');
    const rowIndex = parseInt(parts[1]);
    const colIndex = parseInt(parts[3]);
    const col = props.layout.rows?.[rowIndex]?.cols?.[colIndex];
    if (col) {
      emit('select', col);
    }
  }
};

// 处理展开
const handleExpand = (keys) => {
  expandedKeys.value = keys;
};

// 处理拖拽排序
const handleDrop = ({ node, dragNode, dropPosition }) => {
  emit('reorder', { 
    node, 
    dragNode, 
    dropPosition,
    // 提供更详细的位置信息
    targetRowIndex: node.rowIndex,
    targetColIndex: node.colIndex,
    sourceRowIndex: dragNode.rowIndex,
    sourceColIndex: dragNode.colIndex,
  });
};

// 全部展开
const expandAll = () => {
  expandedKeys.value = treeData.value.map(row => row.key);
};

// 全部折叠
const collapseAll = () => {
  expandedKeys.value = [];
};

// 暴露方法
defineExpose({
  expandAll,
  collapseAll,
  selectNode: (rowIndex, colIndex) => {
    selectedKeys.value = [`row-${rowIndex}-col-${colIndex}`];
  }
});
</script>

<style scoped>
.outline-tree {
  background: linear-gradient(180deg, #fff 0%, #f9fafb 100%);
}

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.08);
  border-radius: 2px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.15);
}

.tree-node {
  min-height: 28px;
}

:deep(.n-tree-node-content) {
  padding: 0 !important;
}

:deep(.n-tree-node-wrapper) {
  padding: 1px 0;
}

:deep(.n-tree-node-indent) {
  width: 16px;
}

:deep(.n-tree-node-switcher) {
  width: 20px;
  height: 20px;
}
</style>
