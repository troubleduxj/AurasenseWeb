<template>
  <header
    class="designer-header z-10 flex items-center justify-between border-b bg-white px-4 py-2 shadow-sm"
  >
    <div class="flex items-center space-x-4">
      <!-- 操作按钮组 -->
      <n-button-group size="small">
        <n-button
          :disabled="!canUndo"
          title="撤销 (Ctrl+Z)"
          @click="emit('undo')"
        >
          <template #icon>
            <n-icon><ReturnUpBackIcon /></n-icon>
          </template>
        </n-button>
        <n-button
          :disabled="!canRedo"
          title="重做 (Ctrl+Y)"
          @click="emit('redo')"
        >
          <template #icon>
            <n-icon><ReturnUpForwardIcon /></n-icon>
          </template>
        </n-button>
        <n-divider vertical />
        <n-button @click="emit('create')">
          <template #icon>
            <n-icon><AddIcon /></n-icon>
          </template>
          新建
        </n-button>
        <n-button @click="emit('open')">
          <template #icon>
            <n-icon><FolderOpenIcon /></n-icon>
          </template>
          打开
        </n-button>
        <n-button
          :disabled="!pageInfo.id"
          :loading="saving"
          @click="emit('save')"
        >
          <template #icon>
            <n-icon><SaveIcon /></n-icon>
          </template>
          保存
        </n-button>
      </n-button-group>

      <div class="ml-4 min-w-0 flex flex-1 items-center space-x-2">
        <div class="truncate text-xl font-bold" :title="pageInfo.page_name">
          {{ pageInfo.page_name || "未选择页面" }}
        </div>
        <n-tag
          v-if="pageInfo.page_code"
          size="small"
          :bordered="false"
          class="flex-shrink-0"
        >
          {{ pageInfo.page_code }}
        </n-tag>
      </div>
      <n-tag
        v-if="pageInfo.id"
        size="small"
        :type="hasUnsavedChanges ? 'warning' : 'success'"
      >
        {{ hasUnsavedChanges ? "未保存" : "已保存" }}
      </n-tag>
      <!-- 自动保存状态 -->
      <n-tooltip v-if="pageInfo.id">
        <template #trigger>
          <div class="flex items-center">
            <n-tag
              v-if="isAutoSaving"
              size="small"
              :bordered="false"
              class="ml-2"
            >
              <template #icon>
                <n-icon class="text-blue-500"><CloudUploadIcon /></n-icon>
              </template>
              保存中...
            </n-tag>
            <n-tag
              v-else-if="lastAutoSaveTime"
              size="small"
              :bordered="false"
              type="info"
              class="ml-2"
            >
              <template #icon>
                <n-icon class="text-green-500"><CheckmarkCircleIcon /></n-icon>
              </template>
              {{ getDraftTimeDescription(lastAutoSaveTime) }}
            </n-tag>
          </div>
        </template>
        {{
          lastAutoSaveTime
            ? `自动保存于 ${lastAutoSaveTime.toLocaleTimeString()}`
            : "自动保存已启用"
        }}
      </n-tooltip>
    </div>
    <div v-if="pageInfo.id" class="flex items-center space-x-2">
      <n-button size="small" @click="emit('preview')">
        <template #icon>
          <n-icon><PreviewIcon /></n-icon>
        </template>
        预览
      </n-button>
    </div>
  </header>
</template>

<script setup>
import { h } from "vue";
import {
  NButton,
  NButtonGroup,
  NIcon,
  NTag,
  NDivider,
  NTooltip,
} from "naive-ui";
import {
  Save as SaveIcon,
  Eye as PreviewIcon,
  Add as AddIcon,
  Trash as DeleteIcon,
  Close as CloseIcon,
  FolderOpen as FolderOpenIcon,
  ReturnUpBack as ReturnUpBackIcon,
  ReturnUpForward as ReturnUpForwardIcon,
  CloudOutline as CloudUploadIcon,
  CheckmarkCircle as CheckmarkCircleIcon,
} from "@vicons/ionicons5";

const props = defineProps({
  pageInfo: {
    type: Object,
    default: () => ({}),
  },
  hasUnsavedChanges: {
    type: Boolean,
    default: false,
  },
  saving: {
    type: Boolean,
    default: false,
  },
  isAutoSaving: {
    type: Boolean,
    default: false,
  },
  lastAutoSaveTime: {
    type: Date,
    default: null,
  },
  canUndo: {
    type: Boolean,
    default: false,
  },
  canRedo: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["create", "open", "save", "preview", "undo", "redo"]);

const getDraftTimeDescription = (date) => {
  const diff = Date.now() - date.getTime();
  if (diff < 60000) {
    return "刚刚";
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)} 分钟前`;
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)} 小时前`;
  } else {
    return `${Math.floor(diff / 86400000)} 天前`;
  }
};
</script>

<style scoped>
.designer-header {
  background: linear-gradient(
    180deg,
    rgba(255, 255, 255, 1),
    rgba(249, 250, 251, 1)
  );
}
</style>
