<template>
  <div class="rich-text-editor" :class="{ 'is-readonly': readonly, 'is-disabled': disabled }">
    <!-- 工具栏 -->
    <div v-if="!readonly && showToolbar" class="editor-toolbar">
      <n-space>
        <!-- 字体样式 -->
        <n-button-group size="small">
          <n-button :disabled="disabled" @click="execCommand('bold')">
            <template #icon><n-icon><BoldOutline /></n-icon></template>
          </n-button>
          <n-button :disabled="disabled" @click="execCommand('italic')">
            <template #icon><n-icon><ItalicOutline /></n-icon></template>
          </n-button>
          <n-button :disabled="disabled" @click="execCommand('underline')">
            <template #icon><n-icon><UnderlineOutline /></n-icon></template>
          </n-button>
          <n-button :disabled="disabled" @click="execCommand('strikeThrough')">
            <template #icon><n-icon><StrikethroughOutline /></n-icon></template>
          </n-button>
        </n-button-group>

        <!-- 标题 -->
        <n-select
          v-model:value="currentHeading"
          :options="headingOptions"
          size="small"
          style="width: 100px"
          :disabled="disabled"
          @update:value="handleHeadingChange"
        />

        <!-- 对齐 -->
        <n-button-group size="small">
          <n-button :disabled="disabled" @click="execCommand('justifyLeft')">
            <template #icon><n-icon><AlignLeftOutline /></n-icon></template>
          </n-button>
          <n-button :disabled="disabled" @click="execCommand('justifyCenter')">
            <template #icon><n-icon><AlignCenterOutline /></n-icon></template>
          </n-button>
          <n-button :disabled="disabled" @click="execCommand('justifyRight')">
            <template #icon><n-icon><AlignRightOutline /></n-icon></template>
          </n-button>
        </n-button-group>

        <!-- 列表 -->
        <n-button-group size="small">
          <n-button :disabled="disabled" @click="execCommand('insertUnorderedList')">
            <template #icon><n-icon><ListOutline /></n-icon></template>
          </n-button>
          <n-button :disabled="disabled" @click="execCommand('insertOrderedList')">
            <template #icon><n-icon><ListNumberedOutline /></n-icon></template>
          </n-button>
        </n-button-group>

        <!-- 插入 -->
        <n-button-group size="small">
          <n-button :disabled="disabled" @click="showLinkDialog = true">
            <template #icon><n-icon><LinkOutline /></n-icon></template>
          </n-button>
          <n-upload
            :show-file-list="false"
            :custom-request="handleImageUpload"
            accept="image/*"
            :disabled="disabled"
          >
            <n-button :disabled="disabled">
              <template #icon><n-icon><ImageOutline /></n-icon></template>
            </n-button>
          </n-upload>
        </n-button-group>

        <!-- 颜色 -->
        <n-color-picker
          v-model:value="textColor"
          size="small"
          :disabled="disabled"
          @update:value="handleColorChange"
        />

        <!-- 清除格式 -->
        <n-button size="small" :disabled="disabled" @click="execCommand('removeFormat')">
          <template #icon><n-icon><CloseCircleOutline /></n-icon></template>
        </n-button>
      </n-space>
    </div>

    <!-- 编辑区域 -->
    <div
      ref="editorRef"
      class="editor-content"
      :contenteditable="!readonly && !disabled"
      :style="{ minHeight: minHeight + 'px', maxHeight: maxHeight ? maxHeight + 'px' : 'none' }"
      @input="handleInput"
      @paste="handlePaste"
      @blur="handleBlur"
    />

    <!-- 字数统计 -->
    <div v-if="showCount" class="editor-footer">
      <span :class="{ 'count-exceed': maxLength && charCount > maxLength }">
        {{ charCount }}{{ maxLength ? ` / ${maxLength}` : '' }}
      </span>
    </div>

    <!-- 链接对话框 -->
    <n-modal v-model:show="showLinkDialog" preset="dialog" title="插入链接">
      <n-form>
        <n-form-item label="链接文本">
          <n-input v-model:value="linkText" placeholder="请输入链接文本" />
        </n-form-item>
        <n-form-item label="链接地址">
          <n-input v-model:value="linkUrl" placeholder="请输入链接地址" />
        </n-form-item>
      </n-form>
      <template #action>
        <n-button @click="showLinkDialog = false">取消</n-button>
        <n-button type="primary" @click="insertLink">确定</n-button>
      </template>
    </n-modal>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, nextTick } from 'vue';
import {
  TextOutline,
  ListOutline,
  LinkOutline,
  ImageOutline,
  CloseCircleOutline,
} from '@vicons/ionicons5';

// 使用可用图标作为替代
const BoldOutline = TextOutline;
const ItalicOutline = TextOutline;
const UnderlineOutline = TextOutline;
const StrikethroughOutline = TextOutline;
const AlignLeftOutline = ListOutline;
const AlignCenterOutline = ListOutline;
const AlignRightOutline = ListOutline;
const ListNumberedOutline = ListOutline;

interface Props {
  modelValue?: string;
  placeholder?: string;
  readonly?: boolean;
  disabled?: boolean;
  showToolbar?: boolean;
  showCount?: boolean;
  minHeight?: number;
  maxHeight?: number;
  maxLength?: number;
  outputFormat?: 'html' | 'text';
  uploadUrl?: string;
}

const props = withDefaults(defineProps<Props>(), {
  modelValue: '',
  placeholder: '请输入内容...',
  readonly: false,
  disabled: false,
  showToolbar: true,
  showCount: false,
  minHeight: 200,
  maxHeight: undefined,
  maxLength: undefined,
  outputFormat: 'html',
  uploadUrl: '/api/v2/upload',
});

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void;
  (e: 'change', value: string): void;
  (e: 'blur'): void;
}>();

const editorRef = ref<HTMLElement>();
const currentHeading = ref('p');
const textColor = ref('#000000');
const showLinkDialog = ref(false);
const linkText = ref('');
const linkUrl = ref('');

const headingOptions = [
  { label: '正文', value: 'p' },
  { label: '标题1', value: 'h1' },
  { label: '标题2', value: 'h2' },
  { label: '标题3', value: 'h3' },
  { label: '标题4', value: 'h4' },
];

const charCount = computed(() => {
  if (!editorRef.value) return 0;
  return editorRef.value.innerText?.length || 0;
});

// 执行编辑命令
function execCommand(command: string, value?: string) {
  document.execCommand(command, false, value);
  editorRef.value?.focus();
}

// 处理标题变化
function handleHeadingChange(value: string) {
  execCommand('formatBlock', value);
}

// 处理颜色变化
function handleColorChange(color: string) {
  execCommand('foreColor', color);
}

// 处理输入
function handleInput() {
  const content = props.outputFormat === 'html' 
    ? editorRef.value?.innerHTML || ''
    : editorRef.value?.innerText || '';
  emit('update:modelValue', content);
  emit('change', content);
}

// 处理粘贴
function handlePaste(e: ClipboardEvent) {
  e.preventDefault();
  const text = e.clipboardData?.getData('text/plain') || '';
  document.execCommand('insertText', false, text);
}

// 处理失焦
function handleBlur() {
  emit('blur');
}

// 插入链接
function insertLink() {
  if (linkUrl.value) {
    const html = `<a href="${linkUrl.value}" target="_blank">${linkText.value || linkUrl.value}</a>`;
    execCommand('insertHTML', html);
  }
  showLinkDialog.value = false;
  linkText.value = '';
  linkUrl.value = '';
}

// 处理图片上传
async function handleImageUpload({ file }: { file: { file: File } }) {
  try {
    const formData = new FormData();
    formData.append('file', file.file);
    
    const response = await fetch(props.uploadUrl, {
      method: 'POST',
      body: formData,
    });
    
    if (response.ok) {
      const data = await response.json();
      const imgUrl = data.url || data.data?.url;
      if (imgUrl) {
        execCommand('insertImage', imgUrl);
      }
    }
  } catch (error) {
    console.error('Image upload failed:', error);
  }
}

// 初始化内容
onMounted(() => {
  if (editorRef.value && props.modelValue) {
    editorRef.value.innerHTML = props.modelValue;
  }
});

// 监听外部值变化
watch(() => props.modelValue, (newVal) => {
  if (editorRef.value && editorRef.value.innerHTML !== newVal) {
    editorRef.value.innerHTML = newVal || '';
  }
});

// 暴露方法
defineExpose({
  getContent: () => editorRef.value?.innerHTML || '',
  getText: () => editorRef.value?.innerText || '',
  setContent: (html: string) => {
    if (editorRef.value) {
      editorRef.value.innerHTML = html;
    }
  },
  clear: () => {
    if (editorRef.value) {
      editorRef.value.innerHTML = '';
    }
  },
  focus: () => editorRef.value?.focus(),
});
</script>

<style scoped lang="scss">
.rich-text-editor {
  border: 1px solid var(--n-border-color);
  border-radius: 4px;
  background: var(--n-color);

  &.is-readonly {
    .editor-content {
      background: var(--n-color-disabled);
    }
  }

  &.is-disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}

.editor-toolbar {
  padding: 8px;
  border-bottom: 1px solid var(--n-border-color);
  background: var(--n-color-modal);
}

.editor-content {
  padding: 12px;
  overflow-y: auto;
  outline: none;
  line-height: 1.6;

  &:empty::before {
    content: attr(placeholder);
    color: var(--n-placeholder-color);
  }

  :deep(img) {
    max-width: 100%;
    height: auto;
  }

  :deep(a) {
    color: var(--n-primary-color);
    text-decoration: underline;
  }
}

.editor-footer {
  padding: 4px 12px;
  text-align: right;
  font-size: 12px;
  color: var(--n-text-color-3);
  border-top: 1px solid var(--n-border-color);

  .count-exceed {
    color: var(--n-error-color);
  }
}
</style>
