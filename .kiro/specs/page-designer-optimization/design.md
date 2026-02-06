# 页面设计器优化技术设计

## 1. 架构概述

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        页面设计器                                │
├─────────────┬─────────────────────────────┬────────────────────┤
│  组件面板    │         画布区域             │    属性面板        │
│  - 组件库    │    - 栅格布局系统            │    - 基础属性      │
│  - 大纲树    │    - 拖拽交互               │    - 样式配置      │
│  - 模板库    │    - 对齐辅助线             │    - 数据绑定      │
│             │    - 多选操作               │    - 事件配置      │
├─────────────┴─────────────────────────────┴────────────────────┤
│                        工具栏                                    │
│  撤销/重做 | 保存 | 预览 | 发布 | 设备切换 | 缩放控制            │
├────────────────────────────────────────────────────────────────┤
│                        状态管理层                                │
│  useDesignerStore | useHistoryStore | useSelectionStore        │
├────────────────────────────────────────────────────────────────┤
│                        服务层                                    │
│  PageConfigAPI | UIComponentAPI | MenuAPI | PublishService     │
└────────────────────────────────────────────────────────────────┘
```

### 1.2 核心模块

| 模块 | 职责 | 关键文件 |
|------|------|----------|
| ComponentPanel | 组件库、大纲树、模板库 | `ComponentLibrary.vue`, `OutlineTree.vue` |
| DesignerCanvas | 画布渲染、拖拽交互 | `DesignerCanvas.vue` |
| PropertyPanel | 属性编辑、数据绑定 | `PropertyPanel.vue`, `ExpressionEditor.vue` |
| PublishModule | 页面发布、路由配置 | `PublishDialog.vue`, `publishService.ts` |


---

## 2. 页面发布功能设计 (US-009)

### 2.1 发布流程

```
设计完成 → 点击发布 → 配置路由/菜单 → 验证 → 生成页面 → 注册路由 → 完成
```

### 2.2 数据模型扩展

```typescript
// 页面配置扩展字段
interface PageConfig {
  id: number;
  page_code: string;
  page_name: string;
  layout_config: LayoutConfig;
  // 新增发布相关字段
  is_published: boolean;        // 是否已发布
  route_path: string;           // 路由路径
  menu_id: number | null;       // 所属菜单ID
  permission_code: string;      // 权限编码
  published_at: string | null;  // 发布时间
  published_version: number;    // 发布版本
}

// 发布配置
interface PublishConfig {
  routePath: string;            // 如 /custom/my-page
  menuParentId: number;         // 父菜单ID
  menuName: string;             // 菜单显示名称
  menuIcon: string;             // 菜单图标
  menuOrder: number;            // 菜单排序
  permissions: string[];        // 所需权限
}
```

### 2.3 发布对话框组件

```vue
<!-- PublishDialog.vue -->
<template>
  <n-modal v-model:show="visible" preset="card" title="发布页面" style="width: 600px">
    <n-form ref="formRef" :model="publishConfig" :rules="rules">
      <n-form-item label="路由路径" path="routePath">
        <n-input v-model:value="publishConfig.routePath" placeholder="/custom/page-name">
          <template #prefix>/custom/</template>
        </n-input>
      </n-form-item>
      
      <n-form-item label="所属菜单" path="menuParentId">
        <n-tree-select
          v-model:value="publishConfig.menuParentId"
          :options="menuTree"
          placeholder="选择父级菜单"
        />
      </n-form-item>
      
      <n-form-item label="菜单名称" path="menuName">
        <n-input v-model:value="publishConfig.menuName" />
      </n-form-item>
      
      <n-form-item label="菜单图标" path="menuIcon">
        <IconPicker v-model:value="publishConfig.menuIcon" />
      </n-form-item>
      
      <n-form-item label="访问权限" path="permissions">
        <n-select v-model:value="publishConfig.permissions" multiple :options="roleOptions" />
      </n-form-item>
    </n-form>
    
    <template #footer>
      <n-space justify="end">
        <n-button @click="visible = false">取消</n-button>
        <n-button type="primary" :loading="publishing" @click="handlePublish">
          {{ pageInfo.is_published ? '更新发布' : '发布' }}
        </n-button>
      </n-space>
    </template>
  </n-modal>
</template>
```

### 2.4 后端 API 扩展

```python
# app/api/v2/page_config/publish.py

@router.post("/{page_id}/publish")
async def publish_page(
    page_id: int,
    config: PublishConfigSchema,
    current_user: User = Depends(get_current_user)
):
    """发布页面到系统"""
    # 1. 验证页面配置完整性
    page = await PageConfig.get(id=page_id)
    validate_page_config(page)
    
    # 2. 创建/更新菜单
    menu = await create_or_update_menu(
        parent_id=config.menu_parent_id,
        name=config.menu_name,
        path=config.route_path,
        icon=config.menu_icon,
        order=config.menu_order,
        page_id=page_id
    )
    
    # 3. 配置权限
    await setup_page_permissions(page_id, config.permissions)
    
    # 4. 更新页面发布状态
    page.is_published = True
    page.route_path = config.route_path
    page.menu_id = menu.id
    page.published_at = datetime.now()
    page.published_version += 1
    await page.save()
    
    return {"success": True, "menu_id": menu.id}
```


---

## 3. 组件库扩展设计 (US-012)

### 3.1 新增业务组件

| 组件名称 | 组件编码 | 分类 | 用途 |
|---------|---------|------|------|
| 欢迎卡片 | welcome-card | business | 工作台欢迎区域 |
| 统计卡片 | stat-card | business | 数据统计展示 |
| 功能模块卡片 | module-card | business | 功能入口展示 |
| 筛选表单 | filter-form | business | 数据筛选条件 |
| 视图切换器 | view-toggle | basic | 卡片/表格切换 |
| 状态指示器 | status-indicator | basic | 连接状态显示 |
| 响应式栅格 | responsive-grid | layout | 响应式布局容器 |

### 3.2 统计卡片组件设计

```vue
<!-- StatCard.vue -->
<template>
  <n-card class="stat-card" :bordered="false">
    <div class="stat-content">
      <div class="stat-icon" :class="iconType">
        <n-icon :component="iconComponent" />
      </div>
      <div class="stat-info">
        <div class="stat-value">{{ formatValue(value) }}</div>
        <div class="stat-label">{{ label }}</div>
        <div class="stat-trend" :class="trendClass">
          {{ trendIcon }} {{ trendValue }} {{ trendLabel }}
        </div>
      </div>
    </div>
  </n-card>
</template>

<script setup>
const props = defineProps({
  value: { type: [Number, String], default: 0 },
  label: { type: String, default: '' },
  icon: { type: String, default: 'CheckCircle' },
  iconType: { type: String, default: 'success' }, // success, warning, error, info
  trend: { type: Number, default: 0 },
  trendLabel: { type: String, default: '较昨日' },
  format: { type: String, default: 'number' } // number, percent, currency
});
</script>
```

### 3.3 组件属性配置 Schema

```typescript
// 统计卡片属性配置
const statCardSchema = {
  basic: [
    { key: 'value', label: '数值', type: 'expression', default: '0' },
    { key: 'label', label: '标签', type: 'string', default: '统计项' },
    { key: 'icon', label: '图标', type: 'icon', default: 'CheckCircle' },
    { key: 'iconType', label: '图标类型', type: 'select', 
      options: ['success', 'warning', 'error', 'info'] },
  ],
  trend: [
    { key: 'trend', label: '趋势值', type: 'expression', default: '0' },
    { key: 'trendLabel', label: '趋势说明', type: 'string', default: '较昨日' },
  ],
  style: [
    { key: 'format', label: '格式化', type: 'select',
      options: ['number', 'percent', 'currency'] },
  ]
};
```

---

## 4. 组件模板库设计 (US-007)

### 4.1 模板数据结构

```typescript
interface ComponentTemplate {
  id: string;
  name: string;
  category: 'layout' | 'form' | 'data' | 'custom';
  description: string;
  thumbnail: string;
  config: LayoutConfig;  // 复用现有布局配置结构
  tags: string[];
}
```

### 4.2 预设模板

```typescript
const presetTemplates: ComponentTemplate[] = [
  {
    id: 'stats-row',
    name: '统计卡片行',
    category: 'data',
    description: '4列统计卡片，适用于数据概览',
    config: {
      rows: [{
        cols: [
          { span: 6, component: 'stat-card', props: { iconType: 'success' } },
          { span: 6, component: 'stat-card', props: { iconType: 'warning' } },
          { span: 6, component: 'stat-card', props: { iconType: 'error' } },
          { span: 6, component: 'stat-card', props: { iconType: 'info' } },
        ]
      }]
    }
  },
  {
    id: 'filter-section',
    name: '筛选区域',
    category: 'form',
    description: '带查询重置按钮的筛选表单',
    config: {
      rows: [{
        cols: [{ span: 24, component: 'filter-form', props: { fields: [] } }]
      }]
    }
  },
  {
    id: 'card-grid',
    name: '卡片网格',
    category: 'layout',
    description: '响应式卡片网格布局',
    config: {
      rows: [{
        cols: [
          { span: 6, component: 'module-card' },
          { span: 6, component: 'module-card' },
          { span: 6, component: 'module-card' },
          { span: 6, component: 'module-card' },
        ]
      }]
    }
  }
];
```

### 4.3 模板面板组件

```vue
<!-- TemplatePanel.vue -->
<template>
  <div class="template-panel">
    <div class="template-header">
      <n-input v-model:value="searchKeyword" placeholder="搜索模板..." size="small">
        <template #prefix><n-icon><SearchIcon /></n-icon></template>
      </n-input>
    </div>
    
    <n-tabs v-model:value="activeCategory" type="segment" size="small">
      <n-tab-pane name="all" tab="全部" />
      <n-tab-pane name="layout" tab="布局" />
      <n-tab-pane name="form" tab="表单" />
      <n-tab-pane name="data" tab="数据" />
      <n-tab-pane name="custom" tab="自定义" />
    </n-tabs>
    
    <div class="template-grid">
      <div
        v-for="template in filteredTemplates"
        :key="template.id"
        class="template-card"
        draggable="true"
        @dragstart="onDragStart($event, template)"
      >
        <img :src="template.thumbnail" :alt="template.name" />
        <div class="template-info">
          <div class="template-name">{{ template.name }}</div>
          <div class="template-desc">{{ template.description }}</div>
        </div>
      </div>
    </div>
  </div>
</template>
```


---

## 5. 组件大纲树设计 (US-001)

### 5.1 大纲树组件

```vue
<!-- OutlineTree.vue -->
<template>
  <div class="outline-tree">
    <div class="outline-header">
      <span class="title">页面结构</span>
      <n-button-group size="tiny">
        <n-button quaternary @click="expandAll">
          <n-icon><ExpandIcon /></n-icon>
        </n-button>
        <n-button quaternary @click="collapseAll">
          <n-icon><CollapseIcon /></n-icon>
        </n-button>
      </n-button-group>
    </div>
    
    <n-tree
      :data="treeData"
      :selected-keys="selectedKeys"
      :expanded-keys="expandedKeys"
      draggable
      block-line
      @update:selected-keys="handleSelect"
      @update:expanded-keys="handleExpand"
      @drop="handleDrop"
    >
      <template #render-label="{ option }">
        <div class="tree-node" :class="{ selected: isSelected(option) }">
          <n-icon size="14" class="node-icon">
            <component :is="getComponentIcon(option.component)" />
          </n-icon>
          <span class="node-label">{{ option.label }}</span>
          <span class="node-type">{{ option.component }}</span>
        </div>
      </template>
    </n-tree>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';

const props = defineProps({
  layout: { type: Object, required: true },
  selectedComponent: { type: Object, default: null }
});

const emit = defineEmits(['select', 'reorder']);

// 将布局转换为树形数据
const treeData = computed(() => {
  return props.layout.rows.map((row, rowIndex) => ({
    key: `row-${rowIndex}`,
    label: `行 ${rowIndex + 1}`,
    component: 'row',
    children: row.cols.map((col, colIndex) => ({
      key: `row-${rowIndex}-col-${colIndex}`,
      label: col.props?.title || getComponentName(col.component) || '空列',
      component: col.component || 'empty',
      data: { row, col, rowIndex, colIndex }
    }))
  }));
});

const handleSelect = (keys) => {
  const key = keys[0];
  if (key) {
    const [, rowIndex, , colIndex] = key.split('-');
    const col = props.layout.rows[rowIndex]?.cols[colIndex];
    if (col) emit('select', col);
  }
};

const handleDrop = ({ node, dragNode, dropPosition }) => {
  emit('reorder', { node, dragNode, dropPosition });
};
</script>
```

---

## 6. 右键菜单设计 (US-002)

### 6.1 上下文菜单组件

```vue
<!-- ContextMenu.vue -->
<template>
  <n-dropdown
    trigger="manual"
    placement="bottom-start"
    :show="visible"
    :x="position.x"
    :y="position.y"
    :options="menuOptions"
    @select="handleSelect"
    @clickoutside="visible = false"
  />
</template>

<script setup>
import { computed, ref } from 'vue';
import { h } from 'vue';
import { NIcon } from 'naive-ui';

const props = defineProps({
  component: { type: Object, default: null },
  canPaste: { type: Boolean, default: false }
});

const emit = defineEmits(['copy', 'paste', 'delete', 'duplicate', 'moveUp', 'moveDown', 'lock', 'hide']);

const visible = ref(false);
const position = ref({ x: 0, y: 0 });

const menuOptions = computed(() => [
  { label: '复制', key: 'copy', icon: renderIcon(CopyIcon), shortcut: 'Ctrl+C' },
  { label: '粘贴', key: 'paste', icon: renderIcon(PasteIcon), shortcut: 'Ctrl+V', disabled: !props.canPaste },
  { label: '复制组件', key: 'duplicate', icon: renderIcon(DuplicateIcon), shortcut: 'Ctrl+D' },
  { type: 'divider' },
  { label: '上移', key: 'moveUp', icon: renderIcon(ArrowUpIcon) },
  { label: '下移', key: 'moveDown', icon: renderIcon(ArrowDownIcon) },
  { type: 'divider' },
  { label: props.component?.locked ? '解锁' : '锁定', key: 'lock', icon: renderIcon(LockIcon) },
  { label: props.component?.hidden ? '显示' : '隐藏', key: 'hide', icon: renderIcon(EyeIcon) },
  { type: 'divider' },
  { label: '删除', key: 'delete', icon: renderIcon(DeleteIcon), shortcut: 'Delete', props: { style: { color: '#e03e3e' } } }
]);

const show = (x, y) => {
  position.value = { x, y };
  visible.value = true;
};

const handleSelect = (key) => {
  emit(key);
  visible.value = false;
};

defineExpose({ show });
</script>
```

---

## 7. 数据绑定表达式编辑器 (US-008)

### 7.1 表达式编辑器组件

```vue
<!-- ExpressionEditor.vue -->
<template>
  <n-modal v-model:show="visible" preset="card" title="数据绑定" style="width: 700px">
    <div class="expression-editor">
      <div class="editor-left">
        <div class="section-title">数据源</div>
        <n-tree
          :data="dataSourceTree"
          selectable
          @update:selected-keys="insertField"
        />
      </div>
      
      <div class="editor-right">
        <div class="section-title">表达式</div>
        <n-input
          v-model:value="expression"
          type="textarea"
          :rows="4"
          placeholder="输入表达式，如: {{data.field}}"
          class="expression-input"
        />
        
        <div class="section-title">常用函数</div>
        <div class="function-list">
          <n-tag v-for="fn in commonFunctions" :key="fn.name" size="small" @click="insertFunction(fn)">
            {{ fn.name }}
          </n-tag>
        </div>
        
        <div class="section-title">预览结果</div>
        <div class="preview-result">{{ previewResult }}</div>
      </div>
    </div>
    
    <template #footer>
      <n-space justify="end">
        <n-button @click="visible = false">取消</n-button>
        <n-button type="primary" @click="confirm">确定</n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup>
const commonFunctions = [
  { name: 'formatNumber', template: 'formatNumber({{value}}, 2)' },
  { name: 'formatDate', template: 'formatDate({{value}}, "YYYY-MM-DD")' },
  { name: 'formatPercent', template: 'formatPercent({{value}})' },
  { name: 'toFixed', template: '{{value}}.toFixed(2)' },
  { name: 'concat', template: '{{a}} + {{b}}' }
];
</script>
```

---

## 8. 文件结构

```
web/src/views/app-design/page-design/
├── PageDesigner.vue              # 主设计器组件（已存在，需扩展）
├── components/
│   ├── ComponentLibrary.vue      # 组件库（已存在，需扩展）
│   ├── PropertyPanel.vue         # 属性面板（已存在，需扩展）
│   ├── DesignerCanvas.vue        # 画布组件（已存在）
│   ├── OutlineTree.vue           # 新增：大纲树
│   ├── TemplatePanel.vue         # 新增：模板面板
│   ├── ContextMenu.vue           # 新增：右键菜单
│   ├── PublishDialog.vue         # 新增：发布对话框
│   ├── ExpressionEditor.vue      # 新增：表达式编辑器
│   └── business/                 # 新增：业务组件
│       ├── StatCard.vue
│       ├── WelcomeCard.vue
│       ├── ModuleCard.vue
│       └── FilterForm.vue
├── composables/
│   ├── useHistory.ts             # 已存在
│   ├── useShortcuts.ts           # 已存在，需扩展
│   ├── useSelection.ts           # 新增：多选管理
│   ├── useClipboard.ts           # 新增：剪贴板
│   └── usePublish.ts             # 新增：发布逻辑
└── templates/
    └── presets.ts                # 新增：预设模板
```

---

## 9. API 扩展

### 9.1 页面发布 API

```
POST /api/v2/page-config/{id}/publish     # 发布页面
POST /api/v2/page-config/{id}/unpublish   # 取消发布
GET  /api/v2/page-config/{id}/publish-status  # 获取发布状态
```

### 9.2 模板 API

```
GET  /api/v2/page-templates               # 获取模板列表
POST /api/v2/page-templates               # 保存自定义模板
DELETE /api/v2/page-templates/{id}        # 删除模板
```
