<template>
  <n-modal
    v-model:show="showModal"
    preset="dialog"
    title="发现未保存的草稿"
    style="width: 480px"
    :show-icon="false"
    :mask-closable="false"
    :close-on-esc="false"
  >
    <div class="py-4">
      <div class="flex items-start space-x-4">
        <div class="mt-1 flex-shrink-0">
          <n-icon size="32" class="text-amber-500">
            <BackupRestoreIcon />
          </n-icon>
        </div>
        <div class="flex-1">
          <p class="mb-2 text-gray-700">
            您在
            <span class="font-medium">{{ draftTime }}</span>
            有一个未保存的草稿，是否要恢复？
          </p>
          <p class="text-sm text-gray-500">
            如果不恢复，将从服务器加载最新版本。
          </p>
        </div>
      </div>
    </div>
    <template #action>
      <n-space justify="end">
        <n-button @click="discardDraft"> 放弃草稿 </n-button>
        <n-button type="primary" @click="restoreDraft"> 恢复草稿 </n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup>
import { ref, computed } from "vue";
import { NModal, NButton, NIcon, NSpace } from "naive-ui";
import { RefreshOutline as BackupRestoreIcon } from "@vicons/ionicons5";

const showModal = ref(false);
const draftTime = ref("");
const draftData = ref(null);
const onRestore = ref(null);
const onDiscard = ref(null);

const formatDraftTime = (dateStr) => {
  if (!dateStr) return "未知时间";
  const date = new Date(dateStr);
  const now = new Date();
  const diff = now.getTime() - date.getTime();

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

const open = (draft, onRestoreCallback, onDiscardCallback) => {
  draftData.value = draft;
  draftTime.value = formatDraftTime(draft.savedAt);
  onRestore.value = onRestoreCallback;
  onDiscard.value = onDiscardCallback;
  showModal.value = true;
};

const restoreDraft = () => {
  if (onRestore.value) {
    onRestore.value(draftData.value);
  }
  showModal.value = false;
};

const discardDraft = () => {
  if (onDiscard.value) {
    onDiscard.value();
  }
  showModal.value = false;
};

defineExpose({ open });
</script>
