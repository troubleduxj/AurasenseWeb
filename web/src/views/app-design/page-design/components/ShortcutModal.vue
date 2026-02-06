<template>
  <n-modal
    v-model:show="visible"
    preset="card"
    title="快捷键提示"
    style="width: 500px"
    :mask-closable="true"
    @close="emit('close')"
  >
    <div class="shortcut-modal">
      <n-alert type="info" :show-icon="false" class="mb-4">
        <template #header>键盘快捷键</template>
        <span class="text-sm">使用快捷键可以大幅提升页面设计效率</span>
      </n-alert>

      <div class="shortcut-list space-y-2">
        <div
          v-for="(shortcut, index) in shortcuts"
          :key="index"
          class="shortcut-item flex items-center justify-between rounded-lg bg-gray-50 px-4 py-3"
        >
          <div class="flex items-center gap-3">
            <div
              class="shortcut-icon h-8 w-8 flex items-center justify-center rounded-lg bg-white shadow-sm"
            >
              <n-icon :size="16" class="text-gray-500"><KeyboardIcon /></n-icon>
            </div>
            <span class="text-sm text-gray-700">{{
              shortcut.description
            }}</span>
          </div>
          <kbd
            class="shortcut-keys rounded-lg bg-white px-3 py-1.5 text-sm font-mono font-medium shadow-sm border border-gray-200"
          >
            {{ shortcut.keys }}
          </kbd>
        </div>
      </div>

      <n-divider />

      <n-alert type="warning" :show-icon="false">
        <template #header>使用提示</template>
        <ul class="list-disc space-y-1 text-sm text-gray-600 pl-4">
          <li>快捷键在输入框中可能不生效</li>
          <li>部分快捷键可能与浏览器或系统快捷键冲突</li>
          <li>按 <kbd class="px-1 mx-1">?</kbd> 键可快速打开此面板</li>
        </ul>
      </n-alert>

      <div class="mt-4 text-center">
        <n-button type="primary" @click="visible = false">知道了</n-button>
      </div>
    </div>
  </n-modal>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted } from "vue";
import { NModal, NAlert, NButton, NDivider, NIcon } from "naive-ui";
import { Keypad as KeyboardIcon } from "@vicons/ionicons5";

const props = defineProps({
  show: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["close"]);

const visible = ref(false);

const shortcuts = [
  { keys: "Ctrl + S", description: "保存当前页面配置" },
  { keys: "Ctrl + Z", description: "撤销上一步操作" },
  { keys: "Ctrl + Y", description: "重做已撤销的操作" },
  { keys: "Ctrl + K", description: "聚焦组件搜索框" },
  { keys: "Ctrl + C", description: "复制选中组件" },
  { keys: "Ctrl + V", description: "粘贴组件" },
  { keys: "Delete / Backspace", description: "删除选中组件" },
  { keys: "Escape", description: "取消选中状态" },
  { keys: "?", description: "打开快捷键提示面板" },
];

// 监听 ? 键
const handleKeydown = (e) => {
  if (e.key === "?" && !e.target.closest("input, textarea")) {
    e.preventDefault();
    visible.value = true;
  }
};

// 监听 props.show 变化
watch(
  () => props.show,
  (newVal) => {
    visible.value = newVal;
  }
);

// 监听 visible 变化
watch(visible, (newVal) => {
  if (!newVal) {
    emit("close");
  }
});

onMounted(() => {
  window.addEventListener("keydown", handleKeydown);
});

onUnmounted(() => {
  window.removeEventListener("keydown", handleKeydown);
});
</script>

<style scoped>
.shortcut-modal {
  max-height: 70vh;
  overflow-y: auto;
}

.shortcut-item {
  border: 1px solid transparent;
  transition: all 0.2s;
}

.shortcut-item:hover {
  background-color: rgba(59, 130, 246, 0.05);
  border-color: rgba(59, 130, 246, 0.2);
}

.shortcut-keys {
  min-width: 80px;
  text-align: center;
}

kbd {
  font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas,
    "Liberation Mono", monospace;
}
</style>
