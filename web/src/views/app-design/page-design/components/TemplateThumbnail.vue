<template>
  <div class="template-thumbnail-content w-full h-full p-2">
    <!-- 简化的布局预览 -->
    <div class="thumbnail-layout">
      <div
        v-for="(row, rowIndex) in previewRows"
        :key="rowIndex"
        class="thumbnail-row"
      >
        <div
          v-for="(col, colIndex) in row.cols"
          :key="colIndex"
          class="thumbnail-col"
          :style="getColStyle(col)"
        >
          <div class="thumbnail-component" :class="getComponentClass(col.component)">
            <n-icon v-if="getComponentIcon(col.component)" size="16" class="component-icon">
              <component :is="getComponentIcon(col.component)" />
            </n-icon>
          </div>
        </div>
      </div>
    </div>

    <!-- 分类标识 -->
    <div class="category-badge" :class="categoryClass">
      {{ categoryLabel }}
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import { NIcon } from 'naive-ui';
import {
  StatsChartOutline as StatsIcon,
  SearchOutline as FilterIcon,
  GridOutline as GridIcon,
  ListOutline as TableIcon,
  PersonOutline as WelcomeIcon,
  AppsOutline as DefaultIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  template: {
    type: Object,
    required: true
  }
});

// 限制预览的行数
const previewRows = computed(() => {
  const rows = props.template.config?.rows || [];
  return rows.slice(0, 3); // 最多显示3行
});

// 获取列样式
const getColStyle = (col) => {
  const span = col.span || 24;
  const widthPercent = (span / 24) * 100;
  return {
    width: `${widthPercent}%`,
  };
};

// 获取组件样式类
const getComponentClass = (componentType) => {
  if (!componentType) return 'empty';
  
  const typeMap = {
    'stat-card': 'stat',
    'filter-form': 'filter',
    'module-card': 'module',
    'welcome-card': 'welcome',
    'data-table': 'table',
  };
  
  return typeMap[componentType] || 'default';
};

// 获取组件图标
const getComponentIcon = (componentType) => {
  if (!componentType) return null;
  
  const iconMap = {
    'stat-card': StatsIcon,
    'filter-form': FilterIcon,
    'module-card': GridIcon,
    'welcome-card': WelcomeIcon,
    'data-table': TableIcon,
  };
  
  return iconMap[componentType] || DefaultIcon;
};

// 分类样式
const categoryClass = computed(() => {
  const classMap = {
    'layout': 'category-layout',
    'form': 'category-form',
    'data': 'category-data',
    'custom': 'category-custom',
  };
  return classMap[props.template.category] || 'category-default';
});

// 分类标签
const categoryLabel = computed(() => {
  const labelMap = {
    'layout': '布局',
    'form': '表单',
    'data': '数据',
    'custom': '自定义',
  };
  return labelMap[props.template.category] || '模板';
});
</script>

<style scoped>
.template-thumbnail-content {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.thumbnail-layout {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.thumbnail-row {
  display: flex;
  gap: 4px;
  min-height: 28px;
}

.thumbnail-col {
  flex-shrink: 0;
}

.thumbnail-component {
  height: 100%;
  min-height: 24px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.thumbnail-component.empty {
  background: #f3f4f6;
  border: 1px dashed #d1d5db;
}

.thumbnail-component.stat {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  border: 1px solid #93c5fd;
}

.thumbnail-component.filter {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border: 1px solid #fcd34d;
}

.thumbnail-component.module {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  border: 1px solid #6ee7b7;
}

.thumbnail-component.welcome {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
  border: 1px solid #a5b4fc;
}

.thumbnail-component.table {
  background: linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%);
  border: 1px solid #d8b4fe;
}

.thumbnail-component.default {
  background: linear-gradient(135deg, #f1f5f9 0%, #e2e8f0 100%);
  border: 1px solid #cbd5e1;
}

.component-icon {
  opacity: 0.6;
}

.category-badge {
  position: absolute;
  bottom: 4px;
  right: 4px;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 10px;
  font-weight: 500;
}

.category-layout {
  background: #dcfce7;
  color: #166534;
}

.category-form {
  background: #fef9c3;
  color: #854d0e;
}

.category-data {
  background: #dbeafe;
  color: #1e40af;
}

.category-custom {
  background: #f3e8ff;
  color: #7c3aed;
}

.category-default {
  background: #f1f5f9;
  color: #475569;
}
</style>
