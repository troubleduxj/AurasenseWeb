<template>
  <div class="file-upload" :class="{ 'is-disabled': disabled }">
    <!-- 拖拽上传区域 -->
    <n-upload
      ref="uploadRef"
      :action="action"
      :headers="headers"
      :data="data"
      :multiple="multiple"
      :max="max"
      :accept="accept"
      :disabled="disabled"
      :show-file-list="false"
      :custom-request="customRequest"
      @change="handleChange"
      @before-upload="handleBeforeUpload"
    >
      <n-upload-dragger v-if="drag">
        <div class="upload-dragger-content">
          <n-icon size="48" :depth="3">
            <CloudUploadOutline />
          </n-icon>
          <p class="upload-text">点击或拖拽文件到此处上传</p>
          <p class="upload-hint">{{ hint }}</p>
        </div>
      </n-upload-dragger>
      
      <n-button v-else :disabled="disabled">
        <template #icon><n-icon><CloudUploadOutline /></n-icon></template>
        {{ buttonText }}
      </n-button>
    </n-upload>

    <!-- 文件列表 -->
    <div v-if="showFileList && fileList.length > 0" class="file-list">
      <div
        v-for="file in fileList"
        :key="file.id"
        class="file-item"
        :class="{ 'is-error': file.status === 'error' }"
      >
        <div class="file-info">
          <n-icon class="file-icon"><component :is="getFileIcon(file)" /></n-icon>
          <span class="file-name" :title="file.name">{{ file.name }}</span>
          <span class="file-size">{{ formatFileSize(file.size) }}</span>
        </div>

        <div class="file-actions">
          <!-- 上传进度 -->
          <n-progress
            v-if="file.status === 'uploading'"
            type="line"
            :percentage="file.percentage"
            :show-indicator="false"
            class="file-progress"
          />
          
          <!-- 状态图标 -->
          <n-icon v-if="file.status === 'finished'" class="status-icon success">
            <CheckmarkCircleOutline />
          </n-icon>
          <n-icon v-else-if="file.status === 'error'" class="status-icon error">
            <CloseCircleOutline />
          </n-icon>
          
          <!-- 操作按钮 -->
          <n-button
            v-if="file.status === 'finished' && previewable && isPreviewable(file)"
            text
            size="small"
            @click="handlePreview(file)"
          >
            <template #icon><n-icon><EyeOutline /></n-icon></template>
          </n-button>
          <n-button
            v-if="file.status === 'finished' && downloadable"
            text
            size="small"
            @click="handleDownload(file)"
          >
            <template #icon><n-icon><DownloadOutline /></n-icon></template>
          </n-button>
          <n-button
            v-if="!disabled"
            text
            size="small"
            @click="handleRemove(file)"
          >
            <template #icon><n-icon><TrashOutline /></n-icon></template>
          </n-button>
        </div>
      </div>
    </div>

    <!-- 图片预览 -->
    <n-modal v-model:show="showPreview" preset="card" style="width: auto; max-width: 90vw;">
      <img :src="previewUrl" style="max-width: 100%; max-height: 80vh;" />
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue';
import type { UploadFileInfo, UploadCustomRequestOptions } from 'naive-ui';
import {
  CloudUploadOutline,
  DocumentOutline,
  ImageOutline,
  VideocamOutline,
  MusicalNotesOutline,
  CodeSlashOutline,
  CheckmarkCircleOutline,
  CloseCircleOutline,
  EyeOutline,
  DownloadOutline,
  TrashOutline,
} from '@vicons/ionicons5';

interface FileItem {
  id: string;
  name: string;
  size: number;
  type: string;
  url?: string;
  status: 'pending' | 'uploading' | 'finished' | 'error';
  percentage: number;
  file?: File;
}

interface Props {
  modelValue?: FileItem[];
  action?: string;
  headers?: Record<string, string>;
  data?: Record<string, any>;
  multiple?: boolean;
  max?: number;
  maxSize?: number; // MB
  accept?: string;
  drag?: boolean;
  disabled?: boolean;
  showFileList?: boolean;
  previewable?: boolean;
  downloadable?: boolean;
  buttonText?: string;
  hint?: string;
  customRequest?: (options: UploadCustomRequestOptions) => void;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: () => [],
  action: '/api/v2/upload',
  headers: () => ({}),
  data: () => ({}),
  multiple: true,
  max: 10,
  maxSize: 10,
  accept: '*',
  drag: true,
  disabled: false,
  showFileList: true,
  previewable: true,
  downloadable: true,
  buttonText: '上传文件',
  hint: '',
  customRequest: undefined,
});

const emit = defineEmits<{
  (e: 'update:modelValue', value: FileItem[]): void;
  (e: 'change', files: FileItem[]): void;
  (e: 'success', file: FileItem): void;
  (e: 'error', file: FileItem, error: Error): void;
  (e: 'remove', file: FileItem): void;
  (e: 'preview', file: FileItem): void;
}>();

const uploadRef = ref();
const fileList = ref<FileItem[]>([...props.modelValue]);
const showPreview = ref(false);
const previewUrl = ref('');

// 文件图标映射
function getFileIcon(file: FileItem) {
  const type = file.type || '';
  if (type.startsWith('image/')) return ImageOutline;
  if (type.startsWith('video/')) return VideocamOutline;
  if (type.startsWith('audio/')) return MusicalNotesOutline;
  if (type.includes('javascript') || type.includes('json') || type.includes('xml')) return CodeSlashOutline;
  return DocumentOutline;
}

// 格式化文件大小
function formatFileSize(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 是否可预览
function isPreviewable(file: FileItem): boolean {
  return file.type?.startsWith('image/') || false;
}

// 上传前校验
function handleBeforeUpload({ file }: { file: UploadFileInfo }): boolean {
  // 检查文件大小
  if (props.maxSize && file.file && file.file.size > props.maxSize * 1024 * 1024) {
    window.$message?.error(`文件大小不能超过 ${props.maxSize}MB`);
    return false;
  }
  
  // 检查文件数量
  if (props.max && fileList.value.length >= props.max) {
    window.$message?.error(`最多只能上传 ${props.max} 个文件`);
    return false;
  }
  
  return true;
}

// 处理文件变化
function handleChange({ file, fileList: list }: { file: UploadFileInfo; fileList: UploadFileInfo[] }) {
  const fileItem: FileItem = {
    id: file.id,
    name: file.name,
    size: file.file?.size || 0,
    type: file.file?.type || '',
    url: file.url,
    status: file.status as FileItem['status'],
    percentage: file.percentage || 0,
    file: file.file as File,
  };
  
  const index = fileList.value.findIndex(f => f.id === file.id);
  if (index > -1) {
    fileList.value[index] = fileItem;
  } else {
    fileList.value.push(fileItem);
  }
  
  if (file.status === 'finished') {
    emit('success', fileItem);
  } else if (file.status === 'error') {
    emit('error', fileItem, new Error('Upload failed'));
  }
  
  emit('update:modelValue', fileList.value);
  emit('change', fileList.value);
}

// 预览文件
function handlePreview(file: FileItem) {
  if (file.url) {
    previewUrl.value = file.url;
    showPreview.value = true;
    emit('preview', file);
  } else if (file.file) {
    previewUrl.value = URL.createObjectURL(file.file);
    showPreview.value = true;
    emit('preview', file);
  }
}

// 下载文件
function handleDownload(file: FileItem) {
  if (file.url) {
    const link = document.createElement('a');
    link.href = file.url;
    link.download = file.name;
    link.click();
  }
}

// 删除文件
function handleRemove(file: FileItem) {
  const index = fileList.value.findIndex(f => f.id === file.id);
  if (index > -1) {
    fileList.value.splice(index, 1);
    emit('update:modelValue', fileList.value);
    emit('change', fileList.value);
    emit('remove', file);
  }
}

// 清空文件列表
function clearFiles() {
  fileList.value = [];
  emit('update:modelValue', []);
  emit('change', []);
}

// 监听外部值变化
watch(() => props.modelValue, (val) => {
  fileList.value = [...val];
}, { deep: true });

// 暴露方法
defineExpose({
  clearFiles,
  getFiles: () => fileList.value,
  upload: () => uploadRef.value?.submit(),
});
</script>

<style scoped lang="scss">
.file-upload {
  &.is-disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}

.upload-dragger-content {
  padding: 24px;
  text-align: center;
}

.upload-text {
  margin: 8px 0 4px;
  font-size: 14px;
  color: var(--n-text-color-1);
}

.upload-hint {
  font-size: 12px;
  color: var(--n-text-color-3);
}

.file-list {
  margin-top: 12px;
}

.file-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 8px 12px;
  margin-bottom: 8px;
  background: var(--n-color-modal);
  border-radius: 4px;
  transition: background 0.3s;

  &:hover {
    background: var(--n-color-hover);
  }

  &.is-error {
    background: var(--n-error-color-hover);
  }
}

.file-info {
  display: flex;
  align-items: center;
  gap: 8px;
  flex: 1;
  min-width: 0;
}

.file-icon {
  flex-shrink: 0;
  color: var(--n-primary-color);
}

.file-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.file-size {
  flex-shrink: 0;
  font-size: 12px;
  color: var(--n-text-color-3);
}

.file-actions {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-left: 12px;
}

.file-progress {
  width: 100px;
}

.status-icon {
  &.success {
    color: var(--n-success-color);
  }
  &.error {
    color: var(--n-error-color);
  }
}
</style>
