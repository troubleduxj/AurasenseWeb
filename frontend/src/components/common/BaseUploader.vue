<template>
  <div
    class="base-uploader"
    :class="{ 'base-uploader--dragover': isDragOver, 'base-uploader--disabled': disabled }"
    @dragenter.prevent="handleDragEnter"
    @dragover.prevent="handleDragOver"
    @dragleave.prevent="handleDragLeave"
    @drop.prevent="handleDrop"
    @click="handleClick"
  >
    <input
      ref="fileInput"
      type="file"
      :accept="accept"
      :multiple="multiple"
      :disabled="disabled"
      class="base-uploader__input"
      @change="handleFileChange"
    />
    <div class="base-uploader__content">
      <slot name="default">
        <div class="base-uploader__placeholder">
          <svg class="base-uploader__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
            <polyline points="17 8 12 3 7 8" />
            <line x1="12" y1="3" x2="12" y2="15" />
          </svg>
          <p class="base-uploader__text">
            {{ dragText }}
          </p>
          <p v-if="hint" class="base-uploader__hint">{{ hint }}</p>
        </div>
      </slot>
    </div>

    <ul v-if="fileList.length" class="base-uploader__list">
      <li
        v-for="(file, index) in fileList"
        :key="file.name + index"
        class="base-uploader__item"
      >
        <span class="base-uploader__item-name">{{ file.name }}</span>
        <span class="base-uploader__item-size">{{ formatSize(file.size) }}</span>
        <button
          type="button"
          class="base-uploader__item-remove"
          :disabled="disabled"
          @click.stop="removeFile(index)"
        >
          ×
        </button>
        <div v-if="file.status === 'uploading'" class="base-uploader__progress">
          <div class="base-uploader__progress-bar" :style="{ width: file.percent + '%' }" />
        </div>
        <span v-else-if="file.status === 'success'" class="base-uploader__item-status success">
          ✓
        </span>
        <span v-else-if="file.status === 'error'" class="base-uploader__item-status error">
          ✗
        </span>
      </li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";

export interface UploadFile {
  name: string;
  size: number;
  raw: File;
  status?: "ready" | "uploading" | "success" | "error";
  percent?: number;
}

const props = withDefaults(
  defineProps<{
    accept?: string;
    multiple?: boolean;
    disabled?: boolean;
    maxSize?: number; // bytes
    dragText?: string;
    hint?: string;
  }>(),
  {
    accept: "*",
    multiple: false,
    disabled: false,
    dragText: "点击或拖拽文件到此处上传",
    hint: "",
  },
);

const emit = defineEmits<{
  (e: "change", files: UploadFile[]): void;
  (e: "remove", file: UploadFile, index: number): void;
  (e: "exceed-size", file: File): void;
}>();

const fileInput = ref<HTMLInputElement | null>(null);
const fileList = ref<UploadFile[]>([]);
const isDragOver = ref(false);
const dragCounter = ref(0);

function handleClick() {
  if (props.disabled) return;
  fileInput.value?.click();
}

function handleDragEnter() {
  if (props.disabled) return;
  dragCounter.value++;
  isDragOver.value = true;
}

function handleDragOver() {
  if (props.disabled) return;
  isDragOver.value = true;
}

function handleDragLeave() {
  if (props.disabled) return;
  dragCounter.value--;
  if (dragCounter.value <= 0) {
    isDragOver.value = false;
    dragCounter.value = 0;
  }
}

function handleDrop(event: DragEvent) {
  if (props.disabled) return;
  isDragOver.value = false;
  dragCounter.value = 0;
  const files = event.dataTransfer?.files;
  if (files) {
    addFiles(Array.from(files));
  }
}

function handleFileChange(event: Event) {
  const input = event.target as HTMLInputElement;
  if (input.files) {
    addFiles(Array.from(input.files));
  }
  input.value = "";
}

function addFiles(files: File[]) {
  const newFiles: UploadFile[] = [];
  for (const raw of files) {
    if (props.maxSize && raw.size > props.maxSize) {
      emit("exceed-size", raw);
      continue;
    }
    newFiles.push({ name: raw.name, size: raw.size, raw, status: "ready", percent: 0 });
  }
  fileList.value.push(...newFiles);
  emit("change", fileList.value);
}

function removeFile(index: number) {
  const removed = fileList.value.splice(index, 1)[0];
  emit("remove", removed, index);
  emit("change", fileList.value);
}

function updateFileStatus(index: number, status: UploadFile["status"], percent?: number) {
  const file = fileList.value[index];
  if (file) {
    file.status = status;
    if (percent !== undefined) file.percent = percent;
  }
}

function formatSize(bytes: number): string {
  if (bytes === 0) return "0 B";
  const k = 1024;
  const sizes = ["B", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
}

defineExpose({ fileList, updateFileStatus, clear: () => (fileList.value = []) });
</script>

<style scoped>
.base-uploader {
  border: 2px dashed var(--color-border, #d1d5db);
  border-radius: 8px;
  padding: 24px;
  cursor: pointer;
  transition: border-color 0.2s, background-color 0.2s;
  background-color: var(--color-surface, #fff);
}

.base-uploader:hover:not(.base-uploader--disabled) {
  border-color: var(--color-primary, #3b82f6);
}

.base-uploader--dragover {
  border-color: var(--color-primary, #3b82f6);
  background-color: var(--color-primary-50, #eff6ff);
}

.base-uploader--disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.base-uploader__input {
  display: none;
}

.base-uploader__placeholder {
  text-align: center;
  color: var(--color-text-secondary, #6b7280);
}

.base-uploader__icon {
  width: 40px;
  height: 40px;
  margin: 0 auto 12px;
  opacity: 0.5;
}

.base-uploader__text {
  font-size: 14px;
  margin: 0;
}

.base-uploader__hint {
  font-size: 12px;
  margin: 8px 0 0;
  opacity: 0.7;
}

.base-uploader__list {
  list-style: none;
  margin: 16px 0 0;
  padding: 0;
}

.base-uploader__item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: var(--color-bg, #f3f4f6);
  border-radius: 6px;
  margin-bottom: 8px;
  font-size: 13px;
  position: relative;
  overflow: hidden;
}

.base-uploader__item-name {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.base-uploader__item-size {
  color: var(--color-text-secondary, #6b7280);
  font-size: 12px;
}

.base-uploader__item-remove {
  background: none;
  border: none;
  color: var(--color-text-secondary, #6b7280);
  cursor: pointer;
  font-size: 18px;
  line-height: 1;
  padding: 0 4px;
}

.base-uploader__item-remove:hover {
  color: var(--color-danger, #ef4444);
}

.base-uploader__progress {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: rgba(0, 0, 0, 0.05);
}

.base-uploader__progress-bar {
  height: 100%;
  background: var(--color-primary, #3b82f6);
  transition: width 0.2s;
}

.base-uploader__item-status.success {
  color: var(--color-success, #10b981);
}

.base-uploader__item-status.error {
  color: var(--color-danger, #ef4444);
}
</style>
