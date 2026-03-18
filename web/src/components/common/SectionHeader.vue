<template>
  <div class="section-header">
    <div class="section-header-left">
      <div class="section-title-wrapper">
        <div class="section-icon" :class="`section-icon-${type}`">
          <TheIcon :icon="icon" :size="18" />
        </div>
        <h3 class="section-title">{{ title }}</h3>
      </div>
      <n-tag 
        v-if="count !== undefined" 
        :type="tagType" 
        size="small" 
        :bordered="false"
        class="section-count"
      >
        {{ count }} 个字段
      </n-tag>
    </div>
    <div v-if="$slots.actions" class="section-header-actions">
      <slot name="actions"></slot>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import { NTag } from 'naive-ui';
import TheIcon from '@/components/icon/TheIcon.vue';

interface Props {
  title: string;
  type?: 'tag' | 'col' | 'default';
  count?: number;
  icon?: string;
}

const props = withDefaults(defineProps<Props>(), {
  type: 'default',
  icon: 'material-symbols:folder-outline',
});

const tagType = computed(() => {
  switch (props.type) {
    case 'tag':
      return 'info';
    case 'col':
      return 'success';
    default:
      return 'default';
  }
});
</script>

<style scoped>
.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  margin-bottom: 12px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.section-header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-title-wrapper {
  display: flex;
  align-items: center;
  gap: 10px;
}

.section-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 6px;
  transition: all 0.3s ease;
}

.section-icon-tag {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(59, 130, 246, 0.3);
}

.section-icon-col {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
}

.section-icon-default {
  background: linear-gradient(135deg, #64748b 0%, #475569 100%);
  color: white;
  box-shadow: 0 2px 8px rgba(100, 116, 139, 0.3);
}

.section-title {
  margin: 0;
  font-size: 15px;
  font-weight: 600;
  color: #1e293b;
  letter-spacing: 0.3px;
}

.section-count {
  font-weight: 500;
  padding: 4px 10px;
  font-size: 12px;
}

.section-header-actions {
  display: flex;
  gap: 8px;
}

/* 悬停效果 */
.section-header:hover {
  border-color: #cbd5e1;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
}

.section-header:hover .section-icon {
  transform: translateY(-1px);
}
</style>

