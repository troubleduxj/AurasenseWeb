<template>
  <n-modal
    v-model:show="visible"
    preset="card"
    title="数据绑定"
    style="width: 800px; max-width: 90vw"
    :mask-closable="false"
  >
    <div class="expression-editor">
      <!-- 左侧：数据源树 -->
      <div class="editor-left">
        <div class="section-title">
          <n-icon size="14" class="mr-1"><DatabaseIcon /></n-icon>
          数据源
        </div>
        <div class="data-source-search mb-2">
          <n-input
            v-model:value="dataSourceSearch"
            placeholder="搜索数据源..."
            size="small"
            clearable
          >
            <template #prefix>
              <n-icon size="14"><SearchIcon /></n-icon>
            </template>
          </n-input>
        </div>
        <div class="data-source-tree">
          <n-tree
            :data="filteredDataSourceTree"
            :selectable="true"
            :default-expand-all="true"
            block-line
            @update:selected-keys="handleDataSourceSelect"
          >
            <template #render-label="{ option }">
              <div class="tree-node-label">
                <n-icon size="12" class="mr-1" :class="getNodeIconClass(option)">
                  <component :is="getNodeIcon(option)" />
                </n-icon>
                <span>{{ option.label }}</span>
                <n-tag v-if="option.type" size="tiny" :bordered="false" class="ml-1 opacity-60">
                  {{ option.type }}
                </n-tag>
              </div>
            </template>
          </n-tree>
        </div>
      </div>

      <!-- 右侧：表达式编辑 -->
      <div class="editor-right">
        <!-- 表达式输入 -->
        <div class="section-title">
          <n-icon size="14" class="mr-1"><CodeIcon /></n-icon>
          表达式
        </div>
        <n-input
          ref="expressionInputRef"
          v-model:value="expression"
          type="textarea"
          :rows="4"
          placeholder="输入表达式，如: {{data.fieldName}} 或 {{formatNumber(data.value, 2)}}"
          class="expression-input mb-3"
          @input="handleExpressionChange"
        />

        <!-- 常用函数 -->
        <div class="section-title">
          <n-icon size="14" class="mr-1"><FlashIcon /></n-icon>
          常用函数
        </div>
        <div class="function-list mb-3">
          <n-tag
            v-for="fn in commonFunctions"
            :key="fn.name"
            size="small"
            :bordered="false"
            class="function-tag"
            @click="insertFunction(fn)"
          >
            <template #icon>
              <n-icon size="12"><FunctionIcon /></n-icon>
            </template>
            {{ fn.name }}
          </n-tag>
        </div>

        <!-- 快捷操作 -->
        <div class="section-title">
          <n-icon size="14" class="mr-1"><OptionsIcon /></n-icon>
          快捷操作
        </div>
        <div class="quick-actions mb-3">
          <n-button size="small" @click="wrapWithBraces">
            <template #icon><n-icon size="12"><CodeIcon /></n-icon></template>
            包裹 &#123;&#123;&#125;&#125;
          </n-button>
          <n-button size="small" @click="clearExpression">
            <template #icon><n-icon size="12"><TrashIcon /></n-icon></template>
            清空
          </n-button>
          <n-button size="small" @click="copyExpression">
            <template #icon><n-icon size="12"><CopyIcon /></n-icon></template>
            复制
          </n-button>
        </div>

        <!-- 预览结果 -->
        <div class="section-title">
          <n-icon size="14" class="mr-1"><EyeIcon /></n-icon>
          预览结果
        </div>
        <div class="preview-result">
          <div v-if="previewError" class="preview-error">
            <n-icon size="14" class="mr-1"><AlertIcon /></n-icon>
            {{ previewError }}
          </div>
          <div v-else class="preview-value">
            {{ previewResult || '(空)' }}
          </div>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="flex items-center justify-between">
        <div class="text-xs text-gray-400">
          提示：使用 &#123;&#123;fieldName&#125;&#125; 语法绑定数据
        </div>
        <n-space>
          <n-button @click="handleCancel">取消</n-button>
          <n-button type="primary" @click="handleConfirm">
            <template #icon><n-icon><CheckmarkIcon /></n-icon></template>
            确定
          </n-button>
        </n-space>
      </div>
    </template>
  </n-modal>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue';
import {
  NModal,
  NInput,
  NTree,
  NTag,
  NButton,
  NSpace,
  NIcon,
  useMessage
} from 'naive-ui';
import {
  Search as SearchIcon,
  Server as DatabaseIcon,
  Code as CodeIcon,
  Flash as FlashIcon,
  Options as OptionsIcon,
  Eye as EyeIcon,
  Trash as TrashIcon,
  Copy as CopyIcon,
  Checkmark as CheckmarkIcon,
  AlertCircle as AlertIcon,
  Folder as FolderIcon,
  Document as FieldIcon,
  Text as StringIcon,
  Calculator as NumberIcon,
  Calendar as DateIcon,
  Toggle as BooleanIcon,
  List as ArrayIcon,
  Cube as ObjectIcon,
  CodeWorking as FunctionIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  // 初始表达式
  initialExpression: {
    type: String,
    default: ''
  },
  // 数据源列表
  dataSources: {
    type: Array,
    default: () => []
  },
  // 示例数据（用于预览）
  sampleData: {
    type: Object,
    default: () => ({})
  },
  // 属性名称
  propertyName: {
    type: String,
    default: ''
  }
});

const emit = defineEmits(['confirm', 'cancel']);

const message = useMessage();

// 状态
const visible = ref(false);
const expression = ref('');
const dataSourceSearch = ref('');
const previewResult = ref('');
const previewError = ref('');
const expressionInputRef = ref(null);

// 常用函数列表
const commonFunctions = [
  { name: 'formatNumber', template: 'formatNumber({{value}}, 2)', description: '格式化数字，保留2位小数' },
  { name: 'formatDate', template: 'formatDate({{value}}, "YYYY-MM-DD")', description: '格式化日期' },
  { name: 'formatTime', template: 'formatTime({{value}}, "HH:mm:ss")', description: '格式化时间' },
  { name: 'formatPercent', template: 'formatPercent({{value}})', description: '格式化为百分比' },
  { name: 'formatCurrency', template: 'formatCurrency({{value}})', description: '格式化为货币' },
  { name: 'toFixed', template: '{{value}}.toFixed(2)', description: '保留小数位' },
  { name: 'toUpperCase', template: '{{value}}.toUpperCase()', description: '转大写' },
  { name: 'toLowerCase', template: '{{value}}.toLowerCase()', description: '转小写' },
  { name: 'concat', template: '{{a}} + " " + {{b}}', description: '字符串拼接' },
  { name: 'ifEmpty', template: '{{value}} || "默认值"', description: '空值默认' },
  { name: 'ternary', template: '{{condition}} ? "是" : "否"', description: '三元表达式' },
];

// 默认数据源树
const defaultDataSourceTree = computed(() => {
  if (props.dataSources.length > 0) {
    return props.dataSources;
  }
  
  // 默认数据源结构
  return [
    {
      key: 'page',
      label: '页面数据',
      type: 'object',
      children: [
        { key: 'page.title', label: 'title', type: 'string' },
        { key: 'page.code', label: 'code', type: 'string' },
      ]
    },
    {
      key: 'user',
      label: '用户信息',
      type: 'object',
      children: [
        { key: 'user.name', label: 'name', type: 'string' },
        { key: 'user.role', label: 'role', type: 'string' },
        { key: 'user.avatar', label: 'avatar', type: 'string' },
      ]
    },
    {
      key: 'data',
      label: '组件数据',
      type: 'object',
      children: [
        { key: 'data.value', label: 'value', type: 'any' },
        { key: 'data.label', label: 'label', type: 'string' },
        { key: 'data.items', label: 'items', type: 'array' },
      ]
    },
    {
      key: 'props',
      label: '组件属性',
      type: 'object',
      children: [
        { key: 'props.title', label: 'title', type: 'string' },
        { key: 'props.visible', label: 'visible', type: 'boolean' },
      ]
    },
  ];
});

// 过滤后的数据源树
const filteredDataSourceTree = computed(() => {
  if (!dataSourceSearch.value.trim()) {
    return defaultDataSourceTree.value;
  }
  
  const keyword = dataSourceSearch.value.toLowerCase();
  
  const filterTree = (nodes) => {
    return nodes.reduce((acc, node) => {
      const labelMatch = node.label.toLowerCase().includes(keyword);
      const keyMatch = node.key.toLowerCase().includes(keyword);
      
      if (node.children) {
        const filteredChildren = filterTree(node.children);
        if (filteredChildren.length > 0 || labelMatch || keyMatch) {
          acc.push({
            ...node,
            children: filteredChildren.length > 0 ? filteredChildren : node.children
          });
        }
      } else if (labelMatch || keyMatch) {
        acc.push(node);
      }
      
      return acc;
    }, []);
  };
  
  return filterTree(defaultDataSourceTree.value);
});

// 获取节点图标
const getNodeIcon = (option) => {
  if (option.children) return FolderIcon;
  
  switch (option.type) {
    case 'string': return StringIcon;
    case 'number': return NumberIcon;
    case 'date': return DateIcon;
    case 'boolean': return BooleanIcon;
    case 'array': return ArrayIcon;
    case 'object': return ObjectIcon;
    default: return FieldIcon;
  }
};

// 获取节点图标样式
const getNodeIconClass = (option) => {
  if (option.children) return 'text-amber-500';
  
  switch (option.type) {
    case 'string': return 'text-green-500';
    case 'number': return 'text-blue-500';
    case 'date': return 'text-purple-500';
    case 'boolean': return 'text-orange-500';
    case 'array': return 'text-cyan-500';
    case 'object': return 'text-indigo-500';
    default: return 'text-gray-500';
  }
};

// 处理数据源选择
const handleDataSourceSelect = (keys) => {
  if (keys.length === 0) return;
  
  const key = keys[0];
  // 插入字段引用
  insertAtCursor(`{{${key}}}`);
};

// 在光标位置插入文本
const insertAtCursor = (text) => {
  const input = expressionInputRef.value?.$el?.querySelector('textarea');
  if (!input) {
    expression.value += text;
    return;
  }
  
  const start = input.selectionStart;
  const end = input.selectionEnd;
  const before = expression.value.substring(0, start);
  const after = expression.value.substring(end);
  
  expression.value = before + text + after;
  
  // 设置光标位置
  nextTick(() => {
    input.focus();
    input.setSelectionRange(start + text.length, start + text.length);
  });
};

// 插入函数
const insertFunction = (fn) => {
  insertAtCursor(fn.template);
  message.info(fn.description);
};

// 包裹双花括号
const wrapWithBraces = () => {
  const input = expressionInputRef.value?.$el?.querySelector('textarea');
  if (!input) return;
  
  const start = input.selectionStart;
  const end = input.selectionEnd;
  const selectedText = expression.value.substring(start, end);
  
  if (selectedText) {
    const before = expression.value.substring(0, start);
    const after = expression.value.substring(end);
    expression.value = before + '{{' + selectedText + '}}' + after;
  } else {
    insertAtCursor('{{}}');
    // 将光标移到花括号中间
    nextTick(() => {
      input.setSelectionRange(start + 2, start + 2);
    });
  }
};

// 清空表达式
const clearExpression = () => {
  expression.value = '';
  previewResult.value = '';
  previewError.value = '';
};

// 复制表达式
const copyExpression = async () => {
  if (!expression.value) {
    message.warning('表达式为空');
    return;
  }
  
  try {
    await navigator.clipboard.writeText(expression.value);
    message.success('已复制到剪贴板');
  } catch (e) {
    message.error('复制失败');
  }
};

// 处理表达式变化
const handleExpressionChange = () => {
  evaluateExpression();
};

// 计算表达式预览
const evaluateExpression = () => {
  if (!expression.value.trim()) {
    previewResult.value = '';
    previewError.value = '';
    return;
  }
  
  try {
    // 简单的表达式解析预览
    let result = expression.value;
    
    // 替换 {{xxx}} 为示例值
    result = result.replace(/\{\{([^}]+)\}\}/g, (match, path) => {
      // 尝试从示例数据获取值
      const value = getValueByPath(props.sampleData, path.trim());
      if (value !== undefined) {
        return typeof value === 'string' ? value : JSON.stringify(value);
      }
      return `[${path.trim()}]`;
    });
    
    previewResult.value = result;
    previewError.value = '';
  } catch (e) {
    previewError.value = e.message || '表达式解析错误';
    previewResult.value = '';
  }
};

// 根据路径获取值
const getValueByPath = (obj, path) => {
  if (!obj || !path) return undefined;
  
  const keys = path.split('.');
  let value = obj;
  
  for (const key of keys) {
    if (value === null || value === undefined) return undefined;
    value = value[key];
  }
  
  return value;
};

// 打开编辑器
const open = (initialValue = '') => {
  expression.value = initialValue || props.initialExpression;
  visible.value = true;
  evaluateExpression();
};

// 关闭编辑器
const close = () => {
  visible.value = false;
};

// 确认
const handleConfirm = () => {
  emit('confirm', expression.value);
  close();
};

// 取消
const handleCancel = () => {
  emit('cancel');
  close();
};

// 监听初始表达式变化
watch(() => props.initialExpression, (newVal) => {
  if (visible.value) {
    expression.value = newVal;
    evaluateExpression();
  }
});

// 暴露方法
defineExpose({
  open,
  close,
  expression
});
</script>

<style scoped>
.expression-editor {
  display: flex;
  gap: 16px;
  min-height: 400px;
}

.editor-left {
  width: 240px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
}

.editor-right {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.section-title {
  display: flex;
  align-items: center;
  font-size: 12px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
  padding-bottom: 4px;
  border-bottom: 1px solid #e5e7eb;
}

.data-source-tree {
  flex: 1;
  overflow-y: auto;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  background: #f9fafb;
}

.tree-node-label {
  display: flex;
  align-items: center;
  font-size: 12px;
}

.expression-input :deep(textarea) {
  font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
  font-size: 13px;
}

.function-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.function-tag {
  cursor: pointer;
  transition: all 0.2s;
}

.function-tag:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.quick-actions {
  display: flex;
  gap: 8px;
}

.preview-result {
  padding: 12px;
  border-radius: 8px;
  background: #f3f4f6;
  font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
  font-size: 13px;
  min-height: 60px;
  word-break: break-all;
}

.preview-value {
  color: #059669;
}

.preview-error {
  color: #dc2626;
  display: flex;
  align-items: center;
}
</style>
