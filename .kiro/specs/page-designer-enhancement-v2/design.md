# 页面设计器增强技术设计文档 V2

## 1. 架构概述

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        PageDesigner V2                          │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │ ComponentLib│  │   Canvas    │  │    PropertyPanel        │  │
│  │ + 组件市场  │  │ + 自由布局 │  │ + 事件配置              │  │
│  │ + 模板库   │  │ + 栅格布局 │  │ + 逻辑编排入口          │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│                      Core Services                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │LayoutMgr │ │ EventBus │ │ DataBind │ │ LogicOrchestrator│   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
├─────────────────────────────────────────────────────────────────┤
│                      Component Registry                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │  Basic   │ │ Business │ │  Charts  │ │  Custom  │           │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

### 1.2 目录结构

```
web/src/views/app-design/page-design/
├── components/
│   ├── basic/                    # 基础组件
│   ├── business/                 # 业务组件
│   ├── charts/                   # 图表组件 (新增)
│   │   ├── LineChart.vue
│   │   ├── BarChart.vue
│   │   ├── PieChart.vue
│   │   ├── GaugeChart.vue
│   │   ├── ProgressBar.vue
│   │   └── NumberFlip.vue
│   ├── media/                    # 媒体组件 (新增)
│   │   ├── RichTextEditor.vue
│   │   ├── ImageViewer.vue
│   │   ├── VideoPlayer.vue
│   │   ├── FileUpload.vue
│   │   └── QRCode.vue
│   ├── advanced/                 # 高级组件 (新增)
│   │   ├── EditableTable.vue
│   │   ├── TreeTable.vue
│   │   └── VirtualTable.vue
│   ├── layout/
│   │   ├── FreeCanvas.vue        # 自由布局画布 (新增)
│   │   └── ...
│   ├── form/                     # 表单组件 (新增)
│   │   ├── FormDesigner.vue
│   │   ├── FormField.vue
│   │   └── FormValidator.vue
│   ├── logic/                    # 逻辑编排 (新增)
│   │   ├── EventBindingPanel.vue
│   │   ├── LogicEditor.vue
│   │   └── ActionConfig.vue
│   └── market/                   # 组件市场 (新增)
│       ├── ComponentMarket.vue
│       └── ComponentInstaller.vue
├── composables/
│   ├── useFreeLayout.ts          # 自由布局 (新增)
│   ├── useEventBinding.ts        # 事件绑定 (新增)
│   ├── useLogicOrchestrator.ts   # 逻辑编排 (新增)
│   ├── useFormDesigner.ts        # 表单设计 (新增)
│   └── useComponentMarket.ts     # 组件市场 (新增)
├── stores/
│   ├── pageDesignerStore.ts      # 设计器状态 (增强)
│   └── componentMarketStore.ts   # 市场状态 (新增)
└── types/
    ├── free-layout.ts            # 自由布局类型 (新增)
    ├── event-binding.ts          # 事件绑定类型 (新增)
    └── logic-flow.ts             # 逻辑流类型 (新增)
```

## 2. 自由布局模式设计

### 2.1 数据结构

```typescript
// types/free-layout.ts
interface FreeLayoutComponent {
  id: string;
  type: string;
  // 位置信息
  position: {
    x: number;
    y: number;
  };
  // 尺寸信息
  size: {
    width: number;
    height: number;
  };
  // 层级
  zIndex: number;
  // 锁定状态
  locked: boolean;
  // 组合ID
  groupId?: string;
  // 组件配置
  props: Record<string, any>;
}

interface FreeLayoutState {
  mode: 'grid' | 'free';
  components: FreeLayoutComponent[];
  selectedIds: string[];
  clipboard: FreeLayoutComponent[];
  guides: {
    horizontal: number[];
    vertical: number[];
  };
}
```

### 2.2 FreeCanvas 组件

```vue
<!-- components/layout/FreeCanvas.vue -->
<template>
  <div 
    class="free-canvas"
    :style="canvasStyle"
    @mousedown="handleCanvasMouseDown"
    @mousemove="handleCanvasMouseMove"
    @mouseup="handleCanvasMouseUp"
  >
    <!-- 网格背景 -->
    <div v-if="showGrid" class="canvas-grid" />
    
    <!-- 对齐辅助线 -->
    <AlignmentGuides 
      v-if="showGuides"
      :guides="alignmentGuides"
    />
    
    <!-- 组件渲染 -->
    <FreeLayoutItem
      v-for="comp in components"
      :key="comp.id"
      :component="comp"
      :selected="selectedIds.includes(comp.id)"
      @select="handleSelect"
      @drag="handleDrag"
      @resize="handleResize"
      @contextmenu="handleContextMenu"
    />
    
    <!-- 框选区域 -->
    <SelectionBox 
      v-if="isSelecting"
      :start="selectionStart"
      :end="selectionEnd"
    />
    
    <!-- 坐标/尺寸提示 -->
    <PositionTooltip 
      v-if="draggingComponent"
      :position="draggingComponent.position"
      :size="draggingComponent.size"
    />
  </div>
</template>
```

### 2.3 useFreeLayout Composable

```typescript
// composables/useFreeLayout.ts
export function useFreeLayout() {
  const state = reactive<FreeLayoutState>({
    mode: 'grid',
    components: [],
    selectedIds: [],
    clipboard: [],
    guides: { horizontal: [], vertical: [] }
  });

  // 切换布局模式
  function toggleMode() {
    state.mode = state.mode === 'grid' ? 'free' : 'grid';
  }

  // 移动组件
  function moveComponent(id: string, position: { x: number; y: number }) {
    const comp = state.components.find(c => c.id === id);
    if (comp && !comp.locked) {
      comp.position = snapToGrid(position);
    }
  }

  // 调整尺寸
  function resizeComponent(id: string, size: { width: number; height: number }) {
    const comp = state.components.find(c => c.id === id);
    if (comp && !comp.locked) {
      comp.size = snapToGrid(size);
    }
  }

  // 层级操作
  function bringToFront(id: string) { /* ... */ }
  function sendToBack(id: string) { /* ... */ }
  function bringForward(id: string) { /* ... */ }
  function sendBackward(id: string) { /* ... */ }

  // 组合操作
  function groupComponents(ids: string[]) { /* ... */ }
  function ungroupComponents(groupId: string) { /* ... */ }

  // 对齐操作
  function alignComponents(ids: string[], direction: 'left' | 'center' | 'right' | 'top' | 'middle' | 'bottom') { /* ... */ }
  function distributeComponents(ids: string[], direction: 'horizontal' | 'vertical') { /* ... */ }

  return {
    state,
    toggleMode,
    moveComponent,
    resizeComponent,
    bringToFront,
    sendToBack,
    groupComponents,
    ungroupComponents,
    alignComponents,
    distributeComponents
  };
}
```

## 3. 图表组件设计

### 3.1 图表组件基类

```typescript
// components/charts/BaseChart.ts
interface ChartProps {
  // 数据源
  dataSource?: string;  // DataView ID
  data?: any[];         // 静态数据
  
  // 图表配置
  title?: string;
  legend?: boolean;
  tooltip?: boolean;
  
  // 样式配置
  theme?: 'light' | 'dark' | 'custom';
  colors?: string[];
  
  // 尺寸
  width?: string | number;
  height?: string | number;
  
  // 事件
  onDataClick?: (data: any) => void;
}
```

### 3.2 折线图组件

```vue
<!-- components/charts/LineChart.vue -->
<template>
  <div class="chart-container" ref="chartRef">
    <div v-if="loading" class="chart-loading">
      <n-spin />
    </div>
    <div v-else-if="error" class="chart-error">
      {{ error }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue';
import * as echarts from 'echarts';
import { useDataView } from '@/composables/useDataView';

const props = defineProps<{
  dataSource?: string;
  data?: any[];
  xField: string;
  yField: string | string[];
  title?: string;
  smooth?: boolean;
  area?: boolean;
  theme?: string;
}>();

const chartRef = ref<HTMLElement>();
let chart: echarts.ECharts;

// 数据获取
const { data: viewData, loading, error } = props.dataSource 
  ? useDataView(props.dataSource)
  : { data: ref(props.data), loading: ref(false), error: ref(null) };

// 图表初始化
onMounted(() => {
  chart = echarts.init(chartRef.value, props.theme);
  updateChart();
});

// 数据变化时更新
watch(viewData, updateChart);

function updateChart() {
  const option = {
    title: { text: props.title },
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: viewData.value?.map(d => d[props.xField])
    },
    yAxis: { type: 'value' },
    series: buildSeries()
  };
  chart.setOption(option);
}

function buildSeries() {
  const yFields = Array.isArray(props.yField) ? props.yField : [props.yField];
  return yFields.map(field => ({
    name: field,
    type: 'line',
    smooth: props.smooth,
    areaStyle: props.area ? {} : undefined,
    data: viewData.value?.map(d => d[field])
  }));
}
</script>
```

## 4. 事件与逻辑编排设计

### 4.1 事件绑定数据结构

```typescript
// types/event-binding.ts
interface EventBinding {
  id: string;
  componentId: string;
  eventName: string;  // click, change, submit, etc.
  actions: EventAction[];
}

interface EventAction {
  id: string;
  type: 'api' | 'navigate' | 'modal' | 'message' | 'setVariable' | 'logic' | 'code';
  config: ActionConfig;
}

type ActionConfig = 
  | ApiActionConfig
  | NavigateActionConfig
  | ModalActionConfig
  | MessageActionConfig
  | SetVariableActionConfig
  | LogicActionConfig
  | CodeActionConfig;

interface ApiActionConfig {
  method: 'GET' | 'POST' | 'PUT' | 'DELETE';
  url: string;
  params?: Record<string, any>;
  body?: Record<string, any>;
  onSuccess?: EventAction[];
  onError?: EventAction[];
}

interface LogicActionConfig {
  flowId: string;  // 关联 workflow-design 的流程ID
  inputs?: Record<string, any>;
}

interface CodeActionConfig {
  code: string;  // JavaScript 代码
}
```

### 4.2 事件绑定面板

```vue
<!-- components/logic/EventBindingPanel.vue -->
<template>
  <div class="event-binding-panel">
    <n-collapse>
      <n-collapse-item 
        v-for="event in availableEvents" 
        :key="event.name"
        :title="event.label"
      >
        <div class="event-actions">
          <div 
            v-for="action in getEventActions(event.name)" 
            :key="action.id"
            class="action-item"
          >
            <n-icon :component="getActionIcon(action.type)" />
            <span>{{ getActionLabel(action) }}</span>
            <n-button text @click="editAction(action)">编辑</n-button>
            <n-button text type="error" @click="removeAction(action)">删除</n-button>
          </div>
          
          <n-button dashed block @click="addAction(event.name)">
            <template #icon><n-icon :component="AddIcon" /></template>
            添加动作
          </n-button>
        </div>
      </n-collapse-item>
    </n-collapse>
    
    <!-- 动作配置对话框 -->
    <ActionConfigDialog
      v-model:visible="actionDialogVisible"
      :action="currentAction"
      @save="handleActionSave"
    />
    
    <!-- 逻辑编排器入口 -->
    <n-button 
      v-if="hasComplexLogic"
      type="primary"
      @click="openLogicEditor"
    >
      <template #icon><n-icon :component="FlowIcon" /></template>
      打开逻辑编排器
    </n-button>
  </div>
</template>
```

### 4.3 逻辑编排器集成

复用现有的 `workflow-design` 模块，通过适配层集成：

```typescript
// composables/useLogicOrchestrator.ts
import { useWorkflowStore } from '@/views/flow-settings/workflow-design/stores/workflowStore';

export function useLogicOrchestrator(pageId: string) {
  const workflowStore = useWorkflowStore();
  
  // 页面逻辑流程列表
  const pageFlows = ref<LogicFlow[]>([]);
  
  // 创建新逻辑流程
  async function createFlow(name: string): Promise<string> {
    const flow = {
      id: generateId(),
      name,
      pageId,
      nodes: [],
      connections: []
    };
    pageFlows.value.push(flow);
    return flow.id;
  }
  
  // 打开逻辑编排器
  function openFlowEditor(flowId: string) {
    // 在新窗口或抽屉中打开 workflow-design
    const flow = pageFlows.value.find(f => f.id === flowId);
    if (flow) {
      workflowStore.loadWorkflow(flow);
    }
  }
  
  // 执行逻辑流程
  async function executeFlow(flowId: string, context: Record<string, any>) {
    const flow = pageFlows.value.find(f => f.id === flowId);
    if (!flow) return;
    
    // 使用流程执行引擎
    const engine = new FlowExecutionEngine(flow, context);
    return await engine.execute();
  }
  
  return {
    pageFlows,
    createFlow,
    openFlowEditor,
    executeFlow
  };
}
```

## 5. 表单设计器设计

### 5.1 表单 Schema 结构

```typescript
// types/form-schema.ts
interface FormSchema {
  id: string;
  name: string;
  layout: 'horizontal' | 'vertical' | 'inline';
  labelWidth: number;
  fields: FormField[];
  rules: FormRules;
  actions: FormAction[];
}

interface FormField {
  id: string;
  name: string;
  label: string;
  type: FormFieldType;
  defaultValue?: any;
  placeholder?: string;
  required?: boolean;
  disabled?: boolean;
  hidden?: boolean;
  span?: number;  // 栅格占比
  props?: Record<string, any>;
  // 联动配置
  linkage?: FieldLinkage[];
}

type FormFieldType = 
  | 'input' | 'textarea' | 'number' | 'password'
  | 'select' | 'radio' | 'checkbox' | 'switch'
  | 'date' | 'datetime' | 'daterange' | 'time'
  | 'upload' | 'cascader' | 'tree-select'
  | 'rich-text' | 'code-editor';

interface FieldLinkage {
  trigger: string;  // 触发字段
  condition: string;  // 条件表达式
  action: 'show' | 'hide' | 'enable' | 'disable' | 'setValue';
  value?: any;
}
```

### 5.2 表单设计器组件

```vue
<!-- components/form/FormDesigner.vue -->
<template>
  <div class="form-designer">
    <!-- 左侧字段库 -->
    <div class="field-library">
      <n-collapse default-expanded-names="basic">
        <n-collapse-item title="基础字段" name="basic">
          <div class="field-list">
            <div 
              v-for="field in basicFields"
              :key="field.type"
              class="field-item"
              draggable="true"
              @dragstart="handleFieldDragStart(field)"
            >
              <n-icon :component="field.icon" />
              <span>{{ field.label }}</span>
            </div>
          </div>
        </n-collapse-item>
        <n-collapse-item title="高级字段" name="advanced">
          <!-- ... -->
        </n-collapse-item>
      </n-collapse>
    </div>
    
    <!-- 中间表单画布 -->
    <div class="form-canvas">
      <n-form
        :model="formModel"
        :rules="formRules"
        :label-width="schema.labelWidth"
        :label-placement="schema.layout === 'horizontal' ? 'left' : 'top'"
      >
        <n-grid :cols="24" :x-gap="16">
          <n-form-item-gi
            v-for="field in schema.fields"
            :key="field.id"
            :span="field.span || 24"
            :label="field.label"
            :path="field.name"
            :class="{ selected: selectedFieldId === field.id }"
            @click="selectField(field)"
          >
            <component 
              :is="getFieldComponent(field.type)"
              v-model:value="formModel[field.name]"
              v-bind="field.props"
            />
          </n-form-item-gi>
        </n-grid>
      </n-form>
    </div>
    
    <!-- 右侧属性面板 -->
    <div class="field-properties">
      <FieldPropertyEditor
        v-if="selectedField"
        :field="selectedField"
        @update="handleFieldUpdate"
      />
    </div>
  </div>
</template>
```

## 6. 组件市场设计

### 6.1 后端 API

```python
# app/api/v2/component_market/views.py
from fastapi import APIRouter, Depends
from app.models.component_market import MarketComponent

router = APIRouter(prefix="/component-market", tags=["组件市场"])

@router.get("/components")
async def list_components(
    category: str = None,
    keyword: str = None,
    page: int = 1,
    page_size: int = 20
):
    """获取组件列表"""
    pass

@router.get("/components/{component_id}")
async def get_component_detail(component_id: int):
    """获取组件详情"""
    pass

@router.post("/components/{component_id}/install")
async def install_component(component_id: int):
    """安装组件"""
    pass

@router.post("/components")
async def publish_component(data: ComponentPublishRequest):
    """发布组件（管理员）"""
    pass
```

### 6.2 组件市场前端

```vue
<!-- components/market/ComponentMarket.vue -->
<template>
  <n-drawer v-model:show="visible" width="800" title="组件市场">
    <!-- 搜索和筛选 -->
    <div class="market-header">
      <n-input v-model:value="searchKeyword" placeholder="搜索组件...">
        <template #prefix><n-icon :component="SearchIcon" /></template>
      </n-input>
      <n-select v-model:value="selectedCategory" :options="categories" />
    </div>
    
    <!-- 组件列表 -->
    <div class="component-grid">
      <n-card 
        v-for="comp in components"
        :key="comp.id"
        class="component-card"
        hoverable
      >
        <template #cover>
          <img :src="comp.thumbnail" :alt="comp.name" />
        </template>
        <n-card-meta :title="comp.name" :description="comp.description" />
        <template #footer>
          <div class="card-footer">
            <span class="downloads">{{ comp.downloads }} 次安装</span>
            <n-button 
              type="primary" 
              size="small"
              :loading="installing === comp.id"
              @click="installComponent(comp)"
            >
              {{ isInstalled(comp.id) ? '已安装' : '安装' }}
            </n-button>
          </div>
        </template>
      </n-card>
    </div>
    
    <!-- 分页 -->
    <n-pagination
      v-model:page="currentPage"
      :page-count="totalPages"
      @update:page="loadComponents"
    />
  </n-drawer>
</template>
```

## 7. 性能优化设计

### 7.1 组件懒加载

```typescript
// 组件注册时使用动态导入
const componentRegistry = {
  'line-chart': () => import('./components/charts/LineChart.vue'),
  'bar-chart': () => import('./components/charts/BarChart.vue'),
  'rich-text': () => import('./components/media/RichTextEditor.vue'),
  // ...
};

// 渲染时按需加载
const AsyncComponent = defineAsyncComponent({
  loader: componentRegistry[componentType],
  loadingComponent: ComponentSkeleton,
  errorComponent: ComponentError,
  delay: 200,
  timeout: 10000
});
```

### 7.2 画布虚拟渲染

```typescript
// composables/useVirtualCanvas.ts
export function useVirtualCanvas(components: Ref<Component[]>, viewport: Ref<Viewport>) {
  // 只渲染视口内的组件
  const visibleComponents = computed(() => {
    const { x, y, width, height, scale } = viewport.value;
    const viewBounds = {
      left: x,
      top: y,
      right: x + width / scale,
      bottom: y + height / scale
    };
    
    return components.value.filter(comp => {
      return isIntersecting(comp.bounds, viewBounds);
    });
  });
  
  return { visibleComponents };
}
```

## 8. 数据库设计

### 8.1 组件市场表

```sql
-- 组件市场表
CREATE TABLE market_component (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT,
    thumbnail VARCHAR(500),
    version VARCHAR(20) NOT NULL,
    author VARCHAR(100),
    downloads INTEGER DEFAULT 0,
    rating DECIMAL(2,1) DEFAULT 0,
    component_config JSONB NOT NULL,
    is_official BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 已安装组件表
CREATE TABLE installed_component (
    id SERIAL PRIMARY KEY,
    component_id INTEGER REFERENCES market_component(id),
    user_id INTEGER,
    installed_version VARCHAR(20),
    installed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 8.2 页面逻辑流程表

```sql
-- 页面逻辑流程表
CREATE TABLE page_logic_flow (
    id SERIAL PRIMARY KEY,
    page_id INTEGER REFERENCES page_config(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    flow_data JSONB NOT NULL,  -- 流程节点和连接
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 9. 接口设计

### 9.1 自由布局 API

```typescript
// 保存自由布局配置
POST /api/v2/page-config/{id}/layout
{
  "mode": "free",
  "components": [
    {
      "id": "comp-1",
      "type": "stat-card",
      "position": { "x": 100, "y": 50 },
      "size": { "width": 200, "height": 120 },
      "zIndex": 1,
      "props": { ... }
    }
  ]
}
```

### 9.2 事件绑定 API

```typescript
// 保存事件绑定配置
POST /api/v2/page-config/{id}/events
{
  "bindings": [
    {
      "componentId": "btn-1",
      "eventName": "click",
      "actions": [
        {
          "type": "api",
          "config": {
            "method": "POST",
            "url": "/api/v2/data",
            "body": { "name": "${form.name}" }
          }
        }
      ]
    }
  ]
}
```

## 10. 测试策略

### 10.1 单元测试

- 自由布局 composable 测试
- 事件绑定逻辑测试
- 图表数据转换测试
- 表单验证规则测试

### 10.2 集成测试

- 组件拖拽放置测试
- 事件触发执行测试
- 数据绑定更新测试
- 逻辑流程执行测试

### 10.3 E2E 测试

- 完整页面设计流程
- 发布和预览流程
- 组件市场安装流程
