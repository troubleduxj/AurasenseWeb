<template>
  <main class="designer-workspace relative flex-1 overflow-y-auto p-6">
    <div
      class="canvas-container mx-auto max-w-5xl min-h-full border border-gray-200 rounded-2xl bg-white shadow-xl transition-all"
    >
      <n-empty v-if="layout.rows.length === 0" class="pt-32">
        <template #icon>
          <n-icon :size="48" color="#ccc"><ConstructIcon /></n-icon>
        </template>
        <template #default>
          <div class="text-base text-gray-400">画布为空，开始构建你的页面</div>
        </template>
        <template #extra>
          <div class="mt-4 flex flex-col items-center space-y-2">
            <n-button type="primary" dashed @click="emit('addRow')">
              <template #icon>
                <n-icon><AddIcon /></n-icon>
              </template>
              添加一行
            </n-button>
          </div>
        </template>
      </n-empty>

      <div
        v-for="(row, rowIndex) in layout.rows"
        :key="rowIndex"
        class="group layout-row relative mb-4 border border-gray-200 rounded-xl bg-white p-2 transition-colors hover:border-blue-400"
        :class="{ 'bg-blue-50/30': dragOverRow === rowIndex }"
      >
        <!-- 行操作栏 -->
        <div
          class="absolute z-10 hidden border rounded-full bg-white px-2 py-1 shadow-sm -right-3 -top-3 group-hover:flex space-x-1"
        >
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button
                circle
                x-small
                type="error"
                @click="emit('deleteRow', rowIndex)"
              >
                <n-icon><DeleteIcon /></n-icon>
              </n-button>
            </template>
            删除整行
          </n-tooltip>
        </div>

        <n-grid x-gap="12" :cols="24">
          <n-gi
            v-for="(col, colIndex) in row.cols"
            :key="colIndex"
            :span="col.span"
            class="relative transition-all duration-300"
          >
            <!-- 列/组件容器 -->
            <div
              class="component-wrapper relative min-h-[120px] flex flex-col cursor-pointer overflow-hidden border-2 border-transparent rounded-xl bg-gray-50 transition-all"
              :class="{
                'border-blue-500 ring-2 ring-blue-100':
                  selectedComponent === col,
                'border-dashed border-gray-300 hover:border-gray-400':
                  !col.component && dragOverCol !== col,
                'drag-over bg-blue-50 border-blue-400 border-dashed':
                  dragOverCol === col && !col.component,
                'drag-over-filled bg-blue-50 border-blue-400':
                  dragOverCol === col && col.component,
              }"
              @click.stop="emit('select', col)"
              @dragover.prevent="emit('dragOver', col)"
              @dragleave="emit('dragLeave', col)"
              @drop="emit('drop', col, $event)"
            >
              <!-- 拖拽放置指示器 -->
              <div
                v-if="dragOverCol === col && !col.component"
                class="absolute inset-0 z-10 flex items-center justify-center border-2 border-blue-400 rounded-xl border-dashed bg-blue-50/90"
              >
                <div class="flex flex-col items-center text-blue-500">
                  <n-icon :size="32"><AddIcon /></n-icon>
                  <span class="mt-1 text-sm font-medium">放置组件</span>
                </div>
              </div>

              <template v-if="col.component">
                <!-- 组件标题栏 -->
                <div
                  class="flex items-center justify-between border-b border-gray-200 bg-gray-100 px-3 py-2 text-sm text-gray-700"
                >
                  <div class="flex items-center truncate font-bold">
                    <n-icon class="mr-1"
                      ><component :is="getComponentIcon(col.component)"
                    /></n-icon>
                    {{ col.props?.title || getComponentName(col.component) }}
                  </div>
                  <n-tag
                    size="tiny"
                    :bordered="false"
                    class="ml-2 opacity-70"
                    >{{ getComponentName(col.component) }}</n-tag
                  >
                </div>

                <!-- 组件内容占位 -->
                <div class="flex flex-1 items-center justify-center p-4">
                  <div class="w-full">
                    <ComponentPreviewRenderer
                      :component-type="col.component"
                      :props="col.props"
                    />
                  </div>
                </div>

                <!-- 选中状态下的操作 -->
                <div
                  v-if="selectedComponent === col"
                  class="absolute right-1 top-1"
                >
                  <n-button
                    circle
                    x-small
                    type="error"
                    class="shadow-sm"
                    @click.stop="emit('removeComponent', row, colIndex)"
                  >
                    <n-icon><CloseIcon /></n-icon>
                  </n-button>
                </div>
              </template>

              <!-- 空状态 -->
              <template v-else>
                <div
                  class="flex flex-col flex-1 items-center justify-center text-gray-400 transition-colors hover:text-blue-500"
                >
                  <n-icon size="24" class="mb-2"><AddIcon /></n-icon>
                  <span class="text-sm">拖拽组件到此处</span>
                </div>
              </template>
            </div>
          </n-gi>
        </n-grid>
      </div>

      <div v-if="layout.rows.length > 0" class="mt-8 text-center">
        <n-divider dashed>
          <n-button dashed size="small" @click="emit('addRow')">
            <template #icon>
              <n-icon><AddIcon /></n-icon>
            </template>
            添加新行
          </n-button>
        </n-divider>
      </div>
    </div>
  </main>
</template>

<script setup lang="ts">
import {
  NGrid,
  NGi,
  NEmpty,
  NButton,
  NIcon,
  NTag,
  NDivider,
  NTooltip,
} from "naive-ui";
import {
  Add as AddIcon,
  Trash as DeleteIcon,
  Close as CloseIcon,
  Construct as ConstructIcon,
} from "@vicons/ionicons5";
import ComponentPreviewRenderer from "./ComponentPreviewRenderer.vue";

interface Column {
  span: number;
  component: string | null;
  props: Record<string, any>;
}

interface Row {
  cols: Column[];
}

interface Layout {
  rows: Row[];
}

const props = defineProps<{
  layout: Layout;
  selectedComponent: Column | null;
  dragOverCol: Column | null;
  dragOverRow: number | null;
  componentList: any[];
}>();

const emit = defineEmits<{
  (e: "addRow"): void;
  (e: "deleteRow", index: number): void;
  (e: "select", col: Column): void;
  (e: "dragOver", col: Column): void;
  (e: "dragLeave", col: Column): void;
  (e: "drop", col: Column, event: DragEvent): void;
  (e: "removeComponent", row: Row, colIndex: number): void;
}>();

const getComponentIcon = (iconName: string) => {
  // 默认返回 AppsIcon
  return "AppsIcon";
};

const getComponentName = (code: string) => {
  const comp = props.componentList.find((c) => c.component_code === code);
  return comp ? comp.component_name : code;
};
</script>

<style scoped>
.designer-workspace {
  background: radial-gradient(
      circle at 12px 12px,
      rgba(59, 130, 246, 0.12) 1px,
      transparent 1px
    ),
    radial-gradient(
      circle at 12px 12px,
      rgba(17, 24, 39, 0.04) 1px,
      transparent 1px
    );
  background-size: 24px 24px, 24px 24px;
  background-position: 0 0, 0 0;
}

.component-wrapper {
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

.component-wrapper:hover {
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
    0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

/* 拖拽状态样式 */
.component-wrapper.drag-over {
  transform: scale(1.02);
  box-shadow: 0 8px 16px rgba(59, 130, 246, 0.15);
}
</style>
