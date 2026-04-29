<template>
  <MonitorModalShell
    v-if="open"
    :open="open"
    :title="t('import.title')"
    description=""
    @close="$emit('close')"
  >
    <div class="schema-import-modal">
      <BaseUploader
        ref="uploader"
        :accept="accept"
        :multiple="false"
        :drag-text="t('import.dragText')"
        :hint="hint"
        @change="handleFileChange"
        @exceed-size="handleExceedSize"
      />

      <div v-if="previewRows.length" class="schema-import-modal__preview">
        <p class="schema-import-modal__subtitle">{{ t('import.preview') }}</p>
        <div class="schema-import-modal__table-wrap">
          <table class="schema-import-modal__table">
            <thead>
              <tr>
                <th v-for="col in previewColumns" :key="col">{{ col }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in previewRows" :key="idx">
                <td v-for="col in previewColumns" :key="col">{{ row[col] ?? '' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="schema-import-modal__count">
          {{ t('import.totalRows', { count: totalRows }) }}
        </p>
      </div>

      <div v-if="errors.length" class="schema-import-modal__errors">
        <p class="schema-import-modal__subtitle error">{{ t('import.errors') }}</p>
        <ul>
          <li v-for="(err, idx) in errors.slice(0, 10)" :key="idx">{{ err }}</li>
          <li v-if="errors.length > 10">… {{ t('import.moreErrors', { count: errors.length - 10 }) }}</li>
        </ul>
      </div>

      <div class="schema-import-modal__footer">
        <BaseButton variant="secondary" @click="$emit('close')">
          {{ t('import.cancel') }}
        </BaseButton>
        <BaseButton
          variant="primary"
          :disabled="!canConfirm"
          @click="handleConfirm"
        >
          {{ t('import.confirm') }}
        </BaseButton>
      </div>
    </div>
  </MonitorModalShell>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import MonitorModalShell from "@/features/monitor/components/MonitorModalShell.vue";
import BaseUploader from "./BaseUploader.vue";
import BaseButton from "./BaseButton.vue";

const props = defineProps<{
  open: boolean;
  accept?: string;
  hint?: string;
  previewColumns?: string[];
  validateRow?: (row: Record<string, unknown>) => string | null;
}>();

const emit = defineEmits<{
  (e: "close"): void;
  (e: "confirm", rows: Record<string, unknown>[]): void;
}>();

const uploader = ref<InstanceType<typeof BaseUploader> | null>(null);
const previewRows = ref<Record<string, unknown>[]>([]);
const totalRows = ref(0);
const errors = ref<string[]>([]);

const canConfirm = computed(() => previewRows.value.length > 0 && errors.value.length === 0);

function handleFileChange(files: Array<{ raw: File }>) {
  const file = files[0]?.raw;
  if (!file) return;
  parseFile(file);
}

function handleExceedSize(file: File) {
  errors.value.push(`文件 ${file.name} 超过大小限制`);
}

async function parseFile(file: File) {
  errors.value = [];
  const text = await file.text();
  const lines = text.split(/\r?\n/).filter((l) => l.trim());
  if (lines.length < 2) {
    errors.value.push("文件内容不足（至少需要表头和一行数据）");
    return;
  }

  const headers = lines[0].split(",").map((h) => h.trim());
  const rows: Record<string, unknown>[] = [];
  const errs: string[] = [];

  for (let i = 1; i < lines.length; i++) {
    const values = lines[i].split(",").map((v) => v.trim());
    const row: Record<string, unknown> = {};
    headers.forEach((h, idx) => (row[h] = values[idx] ?? ""));
    if (props.validateRow) {
      const err = props.validateRow(row);
      if (err) errs.push(`第 ${i + 1} 行: ${err}`);
    }
    rows.push(row);
  }

  previewRows.value = rows.slice(0, 5);
  totalRows.value = rows.length;
  errors.value = errs;
}

function handleConfirm() {
  emit("confirm", previewRows.value);
  previewRows.value = [];
  totalRows.value = 0;
  errors.value = [];
  uploader.value?.clear();
  emit("close");
}

function t(key: string, params?: Record<string, unknown>) {
  const dict: Record<string, string> = {
    "import.title": "导入数据",
    "import.confirm": "确认导入",
    "import.cancel": "取消",
    "import.dragText": "点击或拖拽 CSV 文件到此处",
    "import.preview": "数据预览（前 5 行）",
    "import.totalRows": "共 {count} 行",
    "import.errors": "校验错误",
    "import.moreErrors": "还有 {count} 条错误…",
  };
  let text = dict[key] || key;
  if (params) {
    Object.entries(params).forEach(([k, v]) => {
      text = text.replace(`{${k}}`, String(v));
    });
  }
  return text;
}
</script>

<style scoped>
.schema-import-modal__preview {
  margin-top: 16px;
}

.schema-import-modal__subtitle {
  font-size: 13px;
  font-weight: 600;
  margin: 0 0 8px;
}

.schema-import-modal__subtitle.error {
  color: var(--color-danger, #ef4444);
}

.schema-import-modal__table-wrap {
  overflow-x: auto;
  border: 1px solid var(--color-border, #e5e7eb);
  border-radius: 6px;
}

.schema-import-modal__table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.schema-import-modal__table th,
.schema-import-modal__table td {
  padding: 8px 12px;
  text-align: left;
  border-bottom: 1px solid var(--color-border-light, #f3f4f6);
  white-space: nowrap;
}

.schema-import-modal__table th {
  background: var(--color-bg, #f9fafb);
  font-weight: 600;
}

.schema-import-modal__count {
  font-size: 12px;
  color: var(--color-text-secondary, #6b7280);
  margin: 6px 0 0;
}

.schema-import-modal__errors {
  margin-top: 12px;
  padding: 10px 12px;
  background: var(--color-danger-50, #fef2f2);
  border-radius: 6px;
  font-size: 12px;
  color: var(--color-danger, #ef4444);
}

.schema-import-modal__errors ul {
  margin: 4px 0 0;
  padding-left: 16px;
}

.schema-import-modal__footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 20px;
}
</style>
