<template>
  <div class="audit-diff-viewer">
    <div v-if="!diff || Object.keys(diff).length === 0" class="audit-diff-viewer__empty">
      无变更内容
    </div>
    <div v-else class="audit-diff-viewer__grid">
      <div
        v-for="(change, field) in diff"
        :key="field"
        class="audit-diff-viewer__row"
      >
        <div class="audit-diff-viewer__field">{{ field }}</div>
        <div class="audit-diff-viewer__values">
          <div class="audit-diff-viewer__old">
            <span class="audit-diff-viewer__label">旧值</span>
            <code>{{ formatValue(change.old) }}</code>
          </div>
          <div class="audit-diff-viewer__arrow">→</div>
          <div class="audit-diff-viewer__new">
            <span class="audit-diff-viewer__label">新值</span>
            <code>{{ formatValue(change.new) }}</code>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
export interface DiffChange {
  old: unknown;
  new: unknown;
}

export interface DiffRecord {
  [field: string]: DiffChange;
}

const props = defineProps<{
  diff: DiffRecord | null | undefined;
}>();

function formatValue(value: unknown): string {
  if (value === null || value === undefined) return "(空)";
  if (typeof value === "string") return value || "(空字符串)";
  if (typeof value === "boolean") return value ? "是" : "否";
  if (typeof value === "number") return String(value);
  try {
    return JSON.stringify(value);
  } catch {
    return String(value);
  }
}
</script>

<style scoped>
.audit-diff-viewer {
  font-size: 13px;
}

.audit-diff-viewer__empty {
  padding: 20px;
  text-align: center;
  color: var(--color-text-secondary, #6b7280);
}

.audit-diff-viewer__grid {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.audit-diff-viewer__row {
  border: 1px solid var(--color-border, #e5e7eb);
  border-radius: 6px;
  overflow: hidden;
}

.audit-diff-viewer__field {
  padding: 8px 12px;
  background: var(--color-bg, #f9fafb);
  font-weight: 600;
  border-bottom: 1px solid var(--color-border-light, #f3f4f6);
}

.audit-diff-viewer__values {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 8px;
  align-items: center;
  padding: 10px 12px;
}

.audit-diff-viewer__old,
.audit-diff-viewer__new {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.audit-diff-viewer__old code {
  padding: 6px 8px;
  background: #fef2f2;
  color: #991b1b;
  border-radius: 4px;
  font-size: 12px;
  word-break: break-all;
  text-decoration: line-through;
}

.audit-diff-viewer__new code {
  padding: 6px 8px;
  background: #ecfdf5;
  color: #065f46;
  border-radius: 4px;
  font-size: 12px;
  word-break: break-all;
}

.audit-diff-viewer__label {
  font-size: 11px;
  color: var(--color-text-secondary, #6b7280);
  text-transform: uppercase;
}

.audit-diff-viewer__arrow {
  color: var(--color-text-secondary, #6b7280);
  font-size: 14px;
  font-weight: 600;
}
</style>
