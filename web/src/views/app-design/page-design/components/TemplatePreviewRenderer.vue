<template>
  <div class="template-preview-renderer">
    <div
      v-for="(row, rowIndex) in config.rows"
      :key="rowIndex"
      class="preview-row"
    >
      <n-grid :x-gap="12" :cols="24">
        <n-gi
          v-for="(col, colIndex) in row.cols"
          :key="colIndex"
          :span="col.span || 24"
        >
          <div class="preview-component">
            <ComponentPreviewRenderer
              v-if="col.component"
              :component-type="col.component"
              :props="col.props"
            />
            <div v-else class="empty-placeholder">
              <n-icon size="24" class="text-gray-300"><AddIcon /></n-icon>
              <span class="text-xs text-gray-400 mt-1">空列</span>
            </div>
          </div>
        </n-gi>
      </n-grid>
    </div>

    <div v-if="!config.rows || config.rows.length === 0" class="empty-state">
      <n-empty description="模板配置为空" size="small" />
    </div>
  </div>
</template>

<script setup>
import { NGrid, NGi, NIcon, NEmpty } from 'naive-ui';
import { Add as AddIcon } from '@vicons/ionicons5';
import ComponentPreviewRenderer from './ComponentPreviewRenderer.vue';

const props = defineProps({
  config: {
    type: Object,
    required: true,
    default: () => ({ rows: [] })
  }
});
</script>

<style scoped>
.template-preview-renderer {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.preview-row {
  width: 100%;
}

.preview-component {
  min-height: 100px;
  border-radius: 8px;
  overflow: hidden;
}

.empty-placeholder {
  height: 100px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #f9fafb;
  border: 1px dashed #e5e7eb;
  border-radius: 8px;
}

.empty-state {
  padding: 40px;
  text-align: center;
}
</style>
