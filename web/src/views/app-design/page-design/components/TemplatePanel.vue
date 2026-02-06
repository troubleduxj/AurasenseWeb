<template>
  <div class="template-panel h-full flex flex-col">
    <!-- 搜索区域 -->
    <div class="px-3 py-2 bg-gray-50/50 border-b">
      <n-input
        v-model:value="searchKeyword"
        placeholder="搜索模板..."
        clearable
        size="small"
        class="template-search-input"
      >
        <template #prefix>
          <n-icon class="text-gray-400" size="14"><SearchIcon /></n-icon>
        </template>
      </n-input>
    </div>

    <!-- 分类标签页 -->
    <div class="px-3 py-2 border-b">
      <n-tabs
        v-model:value="activeCategory"
        type="segment"
        size="small"
        animated
      >
        <n-tab-pane
          v-for="cat in templateCategories"
          :key="cat.value"
          :name="cat.value"
          :tab="cat.label"
        />
      </n-tabs>
    </div>

    <!-- 模板列表 -->
    <div class="flex-1 overflow-y-auto custom-scrollbar p-3">
      <div v-if="filteredTemplates.length === 0" class="py-8">
        <n-empty description="暂无匹配模板" size="small">
          <template #extra>
            <n-button size="small" @click="resetFilter">重置筛选</n-button>
          </template>
        </n-empty>
      </div>

      <div v-else class="template-grid">
        <div
          v-for="template in filteredTemplates"
          :key="template.id"
          class="template-card group"
          draggable="true"
          @dragstart="onDragStart($event, template)"
          @dragend="onDragEnd"
          @click="handleTemplateClick(template)"
        >
          <!-- 缩略图区域 -->
          <div class="template-thumbnail">
            <TemplateThumbnail :template="template" />
            <!-- 拖拽指示器 -->
            <div
              v-if="dragInfo.currentId === template.id"
              class="absolute inset-0 bg-blue-500/10 border-2 border-blue-500 rounded-lg flex items-center justify-center"
            >
              <div class="px-2 py-1 rounded-full bg-blue-500 text-white text-xs font-medium shadow-lg">
                <n-icon size="12" class="mr-1"><MoveIcon /></n-icon>
                拖拽中
              </div>
            </div>
            <!-- 悬浮操作 -->
            <div class="template-actions opacity-0 group-hover:opacity-100 transition-opacity">
              <n-tooltip trigger="hover">
                <template #trigger>
                  <n-button
                    size="tiny"
                    circle
                    type="primary"
                    @click.stop="applyTemplate(template)"
                  >
                    <template #icon><n-icon size="12"><AddIcon /></n-icon></template>
                  </n-button>
                </template>
                添加到画布
              </n-tooltip>
              <n-tooltip trigger="hover">
                <template #trigger>
                  <n-button
                    size="tiny"
                    circle
                    @click.stop="previewTemplate(template)"
                  >
                    <template #icon><n-icon size="12"><EyeIcon /></n-icon></template>
                  </n-button>
                </template>
                预览模板
              </n-tooltip>
              <!-- 删除按钮（仅自定义模板显示） -->
              <n-tooltip v-if="!template.isPreset" trigger="hover">
                <template #trigger>
                  <n-button
                    size="tiny"
                    circle
                    type="error"
                    @click.stop="confirmDeleteTemplate(template)"
                  >
                    <template #icon><n-icon size="12"><TrashIcon /></n-icon></template>
                  </n-button>
                </template>
                删除模板
              </n-tooltip>
            </div>
            <!-- 自定义标识 -->
            <div v-if="!template.isPreset" class="custom-badge">
              自定义
            </div>
          </div>

          <!-- 模板信息 -->
          <div class="template-info">
            <div class="template-name">{{ template.name }}</div>
            <div class="template-desc">{{ template.description }}</div>
            <div class="template-tags">
              <n-tag
                v-for="tag in template.tags.slice(0, 3)"
                :key="tag"
                size="tiny"
                :bordered="false"
                round
              >
                {{ tag }}
              </n-tag>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 底部提示 -->
    <div class="border-t bg-gradient-to-r from-gray-50 to-white px-3 py-2">
      <div class="flex items-center justify-between text-[10px] text-gray-400">
        <span>{{ filteredTemplates.length }} 个模板</span>
        <span class="flex items-center gap-1">
          拖拽模板到画布
          <n-icon size="12"><ArrowForwardIcon /></n-icon>
        </span>
      </div>
    </div>

    <!-- 模板预览弹窗 -->
    <n-modal
      v-model:show="showPreviewModal"
      preset="card"
      :title="previewingTemplate?.name || '模板预览'"
      style="width: 800px; max-width: 90vw"
    >
      <div v-if="previewingTemplate" class="template-preview-content">
        <div class="preview-description mb-4">
          <p class="text-gray-600">{{ previewingTemplate.description }}</p>
          <div class="flex flex-wrap gap-1 mt-2">
            <n-tag
              v-for="tag in previewingTemplate.tags"
              :key="tag"
              size="small"
              :bordered="false"
            >
              {{ tag }}
            </n-tag>
          </div>
        </div>
        <div class="preview-layout border rounded-lg p-4 bg-gray-50 min-h-[300px]">
          <TemplatePreviewRenderer :config="previewingTemplate.config" />
        </div>
      </div>
      <template #footer>
        <n-space justify="end">
          <!-- 删除按钮（仅自定义模板） -->
          <n-button
            v-if="previewingTemplate && !previewingTemplate.isPreset"
            type="error"
            ghost
            @click="confirmDeleteTemplate(previewingTemplate)"
          >
            <template #icon><n-icon><TrashIcon /></n-icon></template>
            删除
          </n-button>
          <n-button @click="showPreviewModal = false">关闭</n-button>
          <n-button type="primary" @click="applyPreviewingTemplate">
            <template #icon><n-icon><AddIcon /></n-icon></template>
            添加到画布
          </n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue';
import {
  NInput,
  NIcon,
  NTabs,
  NTabPane,
  NEmpty,
  NButton,
  NTooltip,
  NTag,
  NModal,
  NSpace,
  useMessage,
  useDialog,
} from 'naive-ui';
import {
  Search as SearchIcon,
  Add as AddIcon,
  Eye as EyeIcon,
  Move as MoveIcon,
  ArrowForward as ArrowForwardIcon,
  Trash as TrashIcon,
} from '@vicons/ionicons5';
import {
  presetTemplates,
  templateCategories,
} from '../templates';
import { useCustomTemplates } from '../composables/useCustomTemplates';
import TemplateThumbnail from './TemplateThumbnail.vue';
import TemplatePreviewRenderer from './TemplatePreviewRenderer.vue';

const props = defineProps({
  // 外部传入的自定义模板列表（可选，用于覆盖内部管理）
  externalCustomTemplates: {
    type: Array,
    default: null
  }
});

const emit = defineEmits(['apply', 'preview', 'delete']);

const message = useMessage();
const dialog = useDialog();
const { templates: internalCustomTemplates, deleteTemplate: deleteCustomTemplate } = useCustomTemplates();

// 状态
const searchKeyword = ref('');
const activeCategory = ref('all');
const showPreviewModal = ref(false);
const previewingTemplate = ref(null);

// 拖拽状态
const dragInfo = reactive({
  isDragging: false,
  currentId: null,
});

// 使用外部传入的自定义模板或内部管理的模板
const customTemplates = computed(() => {
  return props.externalCustomTemplates || internalCustomTemplates.value;
});

// 合并预设模板和自定义模板
const allTemplates = computed(() => {
  const custom = customTemplates.value.map(t => ({
    ...t,
    category: 'custom',
    isPreset: false,
  }));
  return [...presetTemplates, ...custom];
});

// 筛选后的模板列表
const filteredTemplates = computed(() => {
  let templates = allTemplates.value;

  // 按分类筛选
  if (activeCategory.value !== 'all') {
    templates = templates.filter(t => t.category === activeCategory.value);
  }

  // 按关键词搜索
  if (searchKeyword.value.trim()) {
    const keyword = searchKeyword.value.toLowerCase();
    templates = templates.filter(t =>
      t.name.toLowerCase().includes(keyword) ||
      t.description.toLowerCase().includes(keyword) ||
      t.tags.some(tag => tag.toLowerCase().includes(keyword))
    );
  }

  return templates;
});

// 重置筛选
const resetFilter = () => {
  searchKeyword.value = '';
  activeCategory.value = 'all';
};

// 拖拽开始
const onDragStart = (event, template) => {
  dragInfo.isDragging = true;
  dragInfo.currentId = template.id;
  
  // 设置拖拽数据
  event.dataTransfer.effectAllowed = 'copy';
  event.dataTransfer.setData('template_id', template.id);
  event.dataTransfer.setData('template_config', JSON.stringify(template.config));
  event.dataTransfer.setData('drag_type', 'template');
};

// 拖拽结束
const onDragEnd = () => {
  dragInfo.isDragging = false;
  dragInfo.currentId = null;
};

// 点击模板
const handleTemplateClick = (template) => {
  previewTemplate(template);
};

// 预览模板
const previewTemplate = (template) => {
  previewingTemplate.value = template;
  showPreviewModal.value = true;
  emit('preview', template);
};

// 应用模板到画布
const applyTemplate = (template) => {
  emit('apply', template);
};

// 应用预览中的模板
const applyPreviewingTemplate = () => {
  if (previewingTemplate.value) {
    applyTemplate(previewingTemplate.value);
    showPreviewModal.value = false;
  }
};

// 确认删除模板
const confirmDeleteTemplate = (template) => {
  dialog.warning({
    title: '删除模板',
    content: `确定要删除模板"${template.name}"吗？此操作不可恢复。`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: () => {
      handleDeleteTemplate(template);
    },
  });
};

// 删除模板
const handleDeleteTemplate = (template) => {
  const success = deleteCustomTemplate(template.id);
  
  if (success) {
    message.success('模板已删除');
    emit('delete', template);
    
    // 如果正在预览被删除的模板，关闭预览
    if (previewingTemplate.value?.id === template.id) {
      showPreviewModal.value = false;
      previewingTemplate.value = null;
    }
  } else {
    message.error('删除模板失败');
  }
};

// 暴露方法
defineExpose({
  resetFilter,
  applyTemplate,
});
</script>

<style scoped>
.template-panel {
  background: linear-gradient(180deg, #fff 0%, #f9fafb 100%);
}

.template-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.template-card {
  position: relative;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: white;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.2s ease;
}

.template-card:hover {
  border-color: #3b82f6;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
  transform: translateY(-2px);
}

.template-card:active {
  cursor: grabbing;
}

.template-thumbnail {
  position: relative;
  height: 120px;
  background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.template-actions {
  position: absolute;
  top: 8px;
  right: 8px;
  display: flex;
  gap: 4px;
}

.custom-badge {
  position: absolute;
  top: 8px;
  left: 8px;
  padding: 2px 8px;
  border-radius: 4px;
  background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
  color: white;
  font-size: 10px;
  font-weight: 500;
}

.template-info {
  padding: 12px;
}

.template-name {
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 4px;
}

.template-desc {
  font-size: 12px;
  color: #6b7280;
  line-height: 1.4;
  margin-bottom: 8px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.template-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.preview-layout {
  max-height: 500px;
  overflow-y: auto;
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
</style>
