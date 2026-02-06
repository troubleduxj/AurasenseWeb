<template>
  <aside
    class="component-library z-10 flex flex-col flex-shrink-0 bg-white transition-all"
    :class="showPanel ? 'border-r' : 'border-r-0'"
    :style="{
      width: showPanel ? `${panelWidth}px` : '0px',
      minWidth: showPanel ? `${panelWidth}px` : '0px',
      overflow: 'hidden',
    }"
  >
    <!-- TAB 标签页头部 - 2026-01-17 修复版本 v2 -->
    <div class="tab-navigation-header" style="border-bottom: 2px solid #3b82f6; background: linear-gradient(to right, #eff6ff, #ffffff);">
      <!-- TAB 按钮区域 -->
      <div style="display: flex; align-items: center; padding: 8px 12px; gap: 4px;">
        <button
          v-for="tab in tabList"
          :key="tab.key"
          type="button"
          class="tab-nav-btn"
          :class="{ 'tab-nav-btn-active': activeTab === tab.key }"
          @click="activeTab = tab.key"
        >
          <n-icon size="16"><component :is="tab.icon" /></n-icon>
          <span>{{ tab.label }}</span>
        </button>
      </div>
    </div>

    <!-- 组件库面板 -->
    <div v-show="activeTab === 'components'" class="flex-1 flex flex-col overflow-hidden">
      <!-- 搜索和视图切换 -->
      <div class="px-3 py-2 border-b bg-gray-50/30">
        <div class="flex items-center gap-2 mb-2">
          <n-input
            v-model:value="searchKeyword"
            placeholder="搜索组件..."
            clearable
            size="small"
            class="flex-1 component-search-input"
          >
            <template #prefix>
              <n-icon class="text-gray-400" size="14"><SearchIcon /></n-icon>
            </template>
          </n-input>
          <n-button-group size="tiny">
            <n-tooltip trigger="hover">
              <template #trigger>
                <n-button :type="viewMode === 'grid' ? 'primary' : 'default'" quaternary @click="viewMode = 'grid'">
                  <n-icon size="14"><GridIcon /></n-icon>
                </n-button>
              </template>
              网格视图
            </n-tooltip>
            <n-tooltip trigger="hover">
              <template #trigger>
                <n-button :type="viewMode === 'list' ? 'primary' : 'default'" quaternary @click="viewMode = 'list'">
                  <n-icon size="14"><ListIcon /></n-icon>
                </n-button>
              </template>
              列表视图
            </n-tooltip>
          </n-button-group>
        </div>
        <div v-if="searchKeyword" class="text-xs text-blue-600">
          找到 {{ filteredComponentCount }} 个匹配组件
        </div>
      </div>

      <!-- 组件列表区域 -->
      <div class="flex-1 overflow-y-auto custom-scrollbar p-3">
        <template v-for="category in visibleCategories" :key="category.key">
          <div v-if="getComponentsByCategory(category.key).length > 0" class="mb-4 last:mb-0">
            <div
              class="flex items-center justify-between mb-2 cursor-pointer group"
              @click="toggleExpand(category.key)"
            >
              <div class="flex items-center gap-1.5">
                <div :class="['w-1.5 h-5 rounded-full', category.color]"></div>
                <span style="font-size: 14px; font-weight: 600;" class="text-gray-700">{{ category.label }}</span>
                <n-tag size="tiny" :bordered="false" class="opacity-60">
                  {{ getComponentsByCategory(category.key).length }}
                </n-tag>
              </div>
              <n-icon
                size="16"
                class="text-gray-400 transition-transform"
                :class="{ 'rotate-180': expandedCategories.includes(category.key) }"
              >
                <ChevronDownIcon />
              </n-icon>
            </div>

            <div
              v-show="expandedCategories.includes(category.key)"
              :class="viewMode === 'grid' ? 'grid grid-cols-2 gap-2' : 'space-y-1.5'"
            >
              <template v-if="viewMode === 'grid'">
                <div
                  v-for="comp in getComponentsByCategory(category.key)"
                  :key="comp.component_code"
                  class="component-card group relative flex flex-col border border-gray-100 rounded-lg bg-white cursor-grab transition-all duration-200 hover:border-blue-300 hover:shadow-lg overflow-hidden"
                  :class="{
                    'opacity-40 scale-95': dragInfo.isDragging && dragInfo.currentCode !== comp.component_code,
                    'scale-105 shadow-xl ring-2 ring-blue-400 border-blue-500 z-20': dragInfo.currentCode === comp.component_code,
                  }"
                  draggable="true"
                  @dragstart="onDragStart($event, comp)"
                  @dragend="onDragEnd"
                >
                  <div
                    v-if="dragInfo.currentCode === comp.component_code"
                    class="absolute top-1 right-1 z-30 flex items-center gap-1 px-1.5 py-0.5 rounded-full bg-blue-500 text-white text-[10px] font-medium shadow-lg"
                  >
                    <n-icon size="10"><MoveIcon /></n-icon>
                    拖拽中
                  </div>
                  <div class="component-icon-area flex-1 flex items-center justify-center py-3 bg-gradient-to-br from-gray-50 to-white group-hover:from-blue-50/50 group-hover:to-indigo-50/30 transition-all">
                    <div :class="['w-10 h-10 rounded-xl flex items-center justify-center transition-all group-hover:scale-110', category.iconBg]">
                      <n-icon size="24" :class="category.iconColor">
                        <component :is="getComponentIcon(comp.icon)" />
                      </n-icon>
                    </div>
                  </div>
                  <div class="component-name-area px-2 py-1.5 border-t border-gray-100 bg-white text-center">
                    <span style="font-size: 12px;" class="font-medium text-gray-700 truncate block group-hover:text-blue-600 transition-colors">
                      {{ getShortName(comp.component_name) }}
                    </span>
                  </div>
                  <div class="component-tooltip pointer-events-none absolute left-1/2 -bottom-12 z-40 whitespace-nowrap rounded-lg bg-gray-900 px-3 py-1.5 text-xs text-white opacity-0 transition-all -translate-x-1/2 translate-y-1 group-hover:opacity-100 group-hover:translate-y-0 shadow-xl">
                    <div class="font-medium">{{ comp.component_name }}</div>
                    <div class="text-gray-400 text-[10px] mt-0.5">{{ comp.description || '拖拽到画布添加' }}</div>
                    <div class="absolute -top-1.5 left-1/2 w-3 h-3 -translate-x-1/2 rotate-45 bg-gray-900"></div>
                  </div>
                </div>
              </template>
              <template v-else>
                <div
                  v-for="comp in getComponentsByCategory(category.key)"
                  :key="comp.component_code"
                  class="component-list-item group flex items-center p-2 border border-gray-100 rounded-lg bg-white cursor-grab transition-all duration-200 hover:border-blue-300 hover:shadow-md hover:bg-blue-50/30"
                  :class="{
                    'opacity-40': dragInfo.isDragging && dragInfo.currentCode !== comp.component_code,
                    'shadow-lg ring-2 ring-blue-400 border-blue-500 bg-blue-50': dragInfo.currentCode === comp.component_code,
                  }"
                  draggable="true"
                  @dragstart="onDragStart($event, comp)"
                  @dragend="onDragEnd"
                >
                  <div :class="['w-8 h-8 rounded-lg flex items-center justify-center mr-2.5 flex-shrink-0 transition-all', category.iconBg]">
                    <n-icon size="16" :class="category.iconColor">
                      <component :is="getComponentIcon(comp.icon)" />
                    </n-icon>
                  </div>
                  <div class="flex-1 min-w-0">
                    <div class="text-xs font-medium text-gray-700 truncate group-hover:text-blue-700">
                      {{ comp.component_name }}
                    </div>
                    <div class="text-[10px] text-gray-400 truncate">
                      {{ comp.description || comp.component_code }}
                    </div>
                  </div>
                  <n-icon size="14" class="text-gray-300 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
                    <MoveIcon />
                  </n-icon>
                </div>
              </template>
            </div>
          </div>
        </template>
        <div v-if="filteredComponentCount === 0" class="py-8 text-center">
          <n-empty description="未找到匹配的组件" size="small">
            <template #extra>
              <n-button size="small" @click="searchKeyword = ''">清除搜索</n-button>
            </template>
          </n-empty>
        </div>
      </div>
      <div class="border-t bg-gray-50/50 px-3 py-2">
        <div class="flex items-center justify-center text-[11px] text-gray-400">
          <n-icon size="12" class="mr-1"><MoveIcon /></n-icon>
          拖拽组件到画布添加
        </div>
      </div>
    </div>

    <!-- 大纲树面板 -->
    <div v-show="activeTab === 'outline'" class="flex-1 overflow-hidden">
      <OutlineTree
        :layout="layout"
        :selected-component="selectedComponent"
        :component-list="componentList"
        @select="handleOutlineSelect"
        @reorder="handleOutlineReorder"
      />
    </div>

    <!-- 模板库面板 -->
    <div v-show="activeTab === 'templates'" class="flex-1 overflow-hidden">
      <TemplatePanel
        @apply="handleTemplateApply"
        @preview="handleTemplatePreview"
      />
    </div>
  </aside>
</template>


<script setup>
import { ref, reactive, computed } from "vue";
import {
  NInput,
  NIcon,
  NTooltip,
  NButton,
  NButtonGroup,
  NTag,
  NEmpty,
} from "naive-ui";
import {
  Search as SearchIcon,
  Apps as AppsIcon,
  Grid as GridIcon,
  List as ListIcon,
  ChevronDown as ChevronDownIcon,
  Move as MoveIcon,
  Cube as CubeIcon,
  BarChart as ChartIcon,
  Business as BusinessIcon,
  Image as ImageIcon,
  CodeWorking as ButtonIcon,
  Reader as TextIcon,
  Remove as DividerIcon,
  PieChart as PieChartIcon,
  ToggleOutline as ToggleIcon,
  CalendarOutline as CalendarIcon,
  StarOutline as StarIcon,
  OptionsOutline as OptionsIcon,
  PrismOutline as PrismIcon,
  NotificationsOutline as NotificationsIcon,
  PersonOutline as PersonIcon,
  SquareOutline as SquareIcon,
  NavigateOutline as NavigateIcon,
  BanOutline as BanIcon,
  StatsChartOutline as StatsChartIcon,
  SpeedometerOutline as SpeedometerIcon,
  HardwareChipOutline as HardwareChipIcon,
  AlertCircleOutline as AlertCircleIcon,
  GridOutline as TableIcon2,
  Time as TimeIcon,
  GitNetworkOutline as TreeIcon,
  LayersOutline as TemplateIcon,
} from "@vicons/ionicons5";
import OutlineTree from "./OutlineTree.vue";
import TemplatePanel from "./TemplatePanel.vue";

const props = defineProps({
  showPanel: { type: Boolean, default: true },
  panelWidth: { type: Number, default: 280 },
  componentList: { type: Array, default: () => [] },
  layout: { type: Object, default: () => ({ rows: [] }) },
  selectedComponent: { type: Object, default: null },
});

const emit = defineEmits([
  "drag-change",
  "select-component",
  "reorder-component",
  "apply-template",
  "preview-template",
]);

// 状态
const activeTab = ref("components");
const searchKeyword = ref("");
const viewMode = ref("grid");
const expandedCategories = ref(["basic", "chart", "business", "mobile"]);

// TAB 列表配置
const tabList = [
  { key: "components", label: "组件", icon: AppsIcon },
  { key: "outline", label: "大纲", icon: TreeIcon },
  { key: "templates", label: "模板", icon: TemplateIcon },
];

// 拖拽状态
const dragInfo = reactive({
  isDragging: false,
  currentCode: null,
});

// 分类配置
const categories = [
  { key: "basic", label: "基础组件", color: "bg-blue-500", iconBg: "bg-blue-50", iconColor: "text-blue-500", icon: CubeIcon },
  { key: "chart", label: "图表组件", color: "bg-indigo-500", iconBg: "bg-indigo-50", iconColor: "text-indigo-500", icon: ChartIcon },
  { key: "business", label: "业务组件", color: "bg-emerald-500", iconBg: "bg-emerald-50", iconColor: "text-emerald-500", icon: BusinessIcon },
  { key: "mobile", label: "移动端组件", color: "bg-orange-500", iconBg: "bg-orange-50", iconColor: "text-orange-500", icon: NavigateIcon },
];

// 图标映射
const iconMap = {
  AppsIcon, ImageIcon, ChartIcon, ListIcon, ButtonIcon, TextIcon, DividerIcon,
  PieChartIcon, ToggleIcon, CalendarIcon, StarIcon, OptionsIcon, PrismIcon,
  NotificationsIcon, PersonIcon, SquareIcon, ChevronDownIcon, NavigateIcon,
  BanIcon, TableIcon: TableIcon2, TimeIcon, StatsChartIcon, SpeedometerIcon,
  HardwareChipIcon, AlertCircleIcon, CubeIcon, BusinessIcon,
};

const getComponentIcon = (iconName) => iconMap[iconName] || AppsIcon;

const getShortName = (name) => {
  if (!name) return "";
  const match = name.match(/^([^(（]+)/);
  return match ? match[1].trim() : name;
};

const getCategory = (comp) => {
  if (comp.category) return comp.category;
  const code = comp.component_code.toLowerCase();
  const name = comp.component_name.toLowerCase();
  if (code.includes("bottom-nav") || code.includes("pull-refresh") || 
      code.includes("infinite-scroll") || code.includes("swipe-cell") ||
      name.includes("底部导航") || name.includes("下拉刷新") || 
      name.includes("无限滚动") || name.includes("滑动")) return "mobile";
  if (code.includes("chart") || code.includes("graph") || name.includes("图")) return "chart";
  if (code.includes("device") || code.includes("monitor") || name.includes("设备") || 
      name.includes("监测") || name.includes("卡片") || name.includes("表格") || name.includes("告警")) return "business";
  return "basic";
};

const visibleCategories = computed(() => categories);

const filteredComponentCount = computed(() => {
  let count = 0;
  for (const cat of categories) {
    count += getComponentsByCategory(cat.key).length;
  }
  return count;
});

const getComponentsByCategory = (category) => {
  return props.componentList.filter((c) => {
    const compCategory = getCategory(c);
    let match = compCategory === category;
    if (searchKeyword.value.trim()) {
      const keyword = searchKeyword.value.toLowerCase();
      match = match && (
        c.component_code.toLowerCase().includes(keyword) ||
        c.component_name.toLowerCase().includes(keyword) ||
        (c.description && c.description.toLowerCase().includes(keyword))
      );
    }
    return match;
  });
};

const toggleExpand = (key) => {
  const idx = expandedCategories.value.indexOf(key);
  if (idx > -1) {
    expandedCategories.value.splice(idx, 1);
  } else {
    expandedCategories.value.push(key);
  }
};

// 拖拽事件
const onDragStart = (event, comp) => {
  dragInfo.isDragging = true;
  dragInfo.currentCode = comp.component_code;
  event.dataTransfer.effectAllowed = "copy";
  event.dataTransfer.setData("component_code", comp.component_code);
  event.dataTransfer.setData("text/plain", comp.component_code);
  emit("drag-change", { isDragging: true, currentCode: comp.component_code });
};

const onDragEnd = () => {
  dragInfo.isDragging = false;
  dragInfo.currentCode = null;
  emit("drag-change", { isDragging: false, currentCode: null });
};

// 大纲树事件处理
const handleOutlineSelect = (component) => {
  emit("select-component", component);
};

const handleOutlineReorder = (data) => {
  emit("reorder-component", data);
};

// 模板事件处理
const handleTemplateApply = (template) => {
  emit("apply-template", template);
};

const handleTemplatePreview = (template) => {
  emit("preview-template", template);
};

// 切换到指定标签页
const switchTab = (tab) => {
  activeTab.value = tab;
};

// 暴露方法供外部调用
defineExpose({
  switchTab,
  activeTab,
});
</script>


<style scoped>
.component-library {
  background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
  box-shadow: 4px 0 20px rgba(0, 0, 0, 0.04);
}

/* TAB 导航按钮样式 */
.tab-navigation-header {
  flex-shrink: 0;
}

.tab-nav-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  font-size: 13px;
  font-weight: 500;
  color: #6b7280;
  border: none;
  border-radius: 6px;
  background: transparent;
  cursor: pointer;
  transition: all 0.2s ease;
}

.tab-nav-btn:hover {
  color: #3b82f6;
  background: rgba(59, 130, 246, 0.08);
}

.tab-nav-btn-active {
  color: #2563eb;
  background: rgba(37, 99, 235, 0.12);
  font-weight: 600;
}

/* TAB 按钮样式 - 旧版保留 */
.tab-header {
  background: #fff;
}

.tab-btn {
  position: relative;
  border: none;
  background: transparent;
  cursor: pointer;
  outline: none;
}

.tab-btn.tab-active {
  background: rgba(59, 130, 246, 0.05);
}

.tab-btn:not(.tab-active):hover {
  background: rgba(0, 0, 0, 0.02);
}

/* 组件卡片 */
.component-card {
  min-height: 72px;
  background: #ffffff;
  border: 1px solid rgba(0, 0, 0, 0.06);
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03);
}

.component-card:hover {
  background: #ffffff;
  border-color: rgba(99, 102, 241, 0.3);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.12);
  transform: translateY(-1px);
}

.component-card:active,
.component-list-item:active {
  cursor: grabbing;
  transform: scale(0.98);
}

.component-icon-area {
  min-height: 48px;
}

.component-name-area {
  background: linear-gradient(180deg, #fafbfc 0%, #ffffff 100%);
}

.component-list-item {
  background: linear-gradient(135deg, #ffffff 0%, #fafbfc 100%);
  border: 1px solid rgba(0, 0, 0, 0.04);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.component-list-item:hover {
  background: linear-gradient(135deg, #ffffff 0%, #f0f4ff 100%);
  border-color: rgba(99, 102, 241, 0.25);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.1);
}

.component-tooltip {
  max-width: 200px;
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
}

.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(0, 0, 0, 0.06);
  border-radius: 3px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: rgba(0, 0, 0, 0.1);
}

.component-search-input :deep(.n-input) {
  --n-border-radius: 8px;
  background: rgba(255, 255, 255, 0.8);
}

.component-search-input :deep(.n-input:focus-within) {
  background: #ffffff;
  box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1);
}

:deep(.n-tag) {
  transition: all 0.15s ease;
}

:deep(.n-empty) {
  padding: 24px 16px;
}
</style>
