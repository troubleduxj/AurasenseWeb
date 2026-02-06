<template>
  <div class="code-editor" :style="{ height: `${height}px` }">
    <div class="editor-header" v-if="showHeader">
      <span class="editor-title">{{ title }}</span>
      <div class="editor-actions">
        <n-tooltip>
          <template #trigger>
            <n-button text size="small" @click="formatCode">
              <n-icon><CodeOutline /></n-icon>
            </n-button>
          </template>
          格式化代码
        </n-tooltip>
        <n-tooltip>
          <template #trigger>
            <n-button text size="small" @click="copyCode">
              <n-icon><CopyOutline /></n-icon>
            </n-button>
          </template>
          复制代码
        </n-tooltip>
        <n-tooltip v-if="showRun">
          <template #trigger>
            <n-button text size="small" type="primary" @click="runCode">
              <n-icon><PlayOutline /></n-icon>
            </n-button>
          </template>
          运行代码
        </n-tooltip>
      </div>
    </div>
    <div ref="editorContainer" class="editor-container"></div>
    <div v-if="showOutput && output" class="editor-output">
      <div class="output-header">
        <span>输出</span>
        <n-button text size="tiny" @click="clearOutput">清空</n-button>
      </div>
      <pre class="output-content">{{ output }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch, nextTick } from 'vue';
import { NButton, NIcon, NTooltip, useMessage } from 'naive-ui';
import {
  CodeOutline,
  CopyOutline,
  PlayOutline,
} from '@vicons/ionicons5';

// Monaco Editor 类型
interface IStandaloneCodeEditor {
  getValue(): string;
  setValue(value: string): void;
  dispose(): void;
  layout(): void;
  getModel(): any;
}

interface Monaco {
  editor: {
    create(element: HTMLElement, options: any): IStandaloneCodeEditor;
    defineTheme(name: string, theme: any): void;
    setTheme(name: string): void;
  };
  languages: {
    typescript: {
      javascriptDefaults: {
        setDiagnosticsOptions(options: any): void;
        setCompilerOptions(options: any): void;
        addExtraLib(content: string, filePath?: string): void;
      };
    };
  };
}

const props = withDefaults(
  defineProps<{
    /** 代码内容 */
    modelValue: string;
    /** 编程语言 */
    language?: string;
    /** 编辑器高度 */
    height?: number;
    /** 是否只读 */
    readonly?: boolean;
    /** 是否显示头部 */
    showHeader?: boolean;
    /** 标题 */
    title?: string;
    /** 是否显示运行按钮 */
    showRun?: boolean;
    /** 是否显示输出 */
    showOutput?: boolean;
    /** 主题 */
    theme?: 'vs' | 'vs-dark' | 'hc-black';
    /** 上下文变量（用于代码提示） */
    contextVariables?: Record<string, any>;
  }>(),
  {
    language: 'javascript',
    height: 200,
    readonly: false,
    showHeader: true,
    title: '代码编辑器',
    showRun: false,
    showOutput: false,
    theme: 'vs-dark',
    contextVariables: () => ({}),
  }
);

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void;
  (e: 'run', code: string): void;
  (e: 'change', code: string): void;
}>();

const message = useMessage();
const editorContainer = ref<HTMLElement>();
const output = ref('');

let editor: IStandaloneCodeEditor | null = null;
let monaco: Monaco | null = null;

// 初始化编辑器
async function initEditor() {
  if (!editorContainer.value) return;

  try {
    // 动态导入 Monaco Editor
    const monacoModule = await import('monaco-editor');
    monaco = monacoModule as unknown as Monaco;

    // 配置 JavaScript/TypeScript 语言服务
    if (props.language === 'javascript' || props.language === 'typescript') {
      monaco.languages.typescript.javascriptDefaults.setDiagnosticsOptions({
        noSemanticValidation: true,
        noSyntaxValidation: false,
      });

      monaco.languages.typescript.javascriptDefaults.setCompilerOptions({
        target: 99, // ESNext
        allowNonTsExtensions: true,
        moduleResolution: 2, // NodeJs
        module: 99, // ESNext
        noEmit: true,
        esModuleInterop: true,
        allowJs: true,
        checkJs: false,
      });

      // 添加上下文变量的类型定义
      const contextTypeDefs = generateContextTypeDefs();
      monaco.languages.typescript.javascriptDefaults.addExtraLib(
        contextTypeDefs,
        'context.d.ts'
      );
    }

    // 创建编辑器实例
    editor = monaco.editor.create(editorContainer.value, {
      value: props.modelValue,
      language: props.language,
      theme: props.theme,
      readOnly: props.readonly,
      minimap: { enabled: false },
      lineNumbers: 'on',
      scrollBeyondLastLine: false,
      automaticLayout: true,
      tabSize: 2,
      fontSize: 13,
      fontFamily: 'Consolas, Monaco, "Courier New", monospace',
      wordWrap: 'on',
      folding: true,
      renderLineHighlight: 'line',
      scrollbar: {
        vertical: 'auto',
        horizontal: 'auto',
        verticalScrollbarSize: 8,
        horizontalScrollbarSize: 8,
      },
      suggest: {
        showKeywords: true,
        showSnippets: true,
      },
    });

    // 监听内容变化
    editor.getModel()?.onDidChangeContent(() => {
      const value = editor?.getValue() || '';
      emit('update:modelValue', value);
      emit('change', value);
    });
  } catch (error) {
    console.error('Failed to initialize Monaco Editor:', error);
    // 降级为普通 textarea
    createFallbackEditor();
  }
}

// 创建降级编辑器
function createFallbackEditor() {
  if (!editorContainer.value) return;

  const textarea = document.createElement('textarea');
  textarea.value = props.modelValue;
  textarea.style.cssText = `
    width: 100%;
    height: 100%;
    padding: 12px;
    border: none;
    resize: none;
    font-family: Consolas, Monaco, "Courier New", monospace;
    font-size: 13px;
    line-height: 1.5;
    background: #1e1e1e;
    color: #d4d4d4;
    outline: none;
  `;

  textarea.addEventListener('input', () => {
    emit('update:modelValue', textarea.value);
    emit('change', textarea.value);
  });

  editorContainer.value.appendChild(textarea);
}

// 生成上下文类型定义
function generateContextTypeDefs(): string {
  const vars = props.contextVariables;
  let typeDefs = `
    declare const event: any;
    declare const page: Record<string, any>;
    declare const global: Record<string, any>;
    declare const components: Record<string, any>;
    declare function setPageVariable(name: string, value: any): void;
    declare function setGlobalVariable(name: string, value: any): void;
    declare const console: {
      log(...args: any[]): void;
      warn(...args: any[]): void;
      error(...args: any[]): void;
    };
  `;

  // 添加自定义变量
  for (const [key, value] of Object.entries(vars)) {
    const type = typeof value;
    typeDefs += `declare const ${key}: ${type};\n`;
  }

  return typeDefs;
}

// 格式化代码
function formatCode() {
  if (!editor) return;

  // 简单的格式化（实际应该使用 prettier 或其他格式化工具）
  try {
    const code = editor.getValue();
    // 这里可以集成 prettier 进行格式化
    // 暂时只做简单处理
    message.info('格式化功能需要集成 Prettier');
  } catch (error) {
    message.error('格式化失败');
  }
}

// 复制代码
async function copyCode() {
  if (!editor) return;

  try {
    const code = editor.getValue();
    await navigator.clipboard.writeText(code);
    message.success('代码已复制');
  } catch (error) {
    message.error('复制失败');
  }
}

// 运行代码
function runCode() {
  if (!editor) return;

  const code = editor.getValue();
  output.value = '';

  try {
    // 创建沙箱环境
    const sandbox = {
      event: {},
      page: {},
      global: {},
      components: {},
      setPageVariable: (name: string, value: any) => {
        output.value += `[setPageVariable] ${name} = ${JSON.stringify(value)}\n`;
      },
      setGlobalVariable: (name: string, value: any) => {
        output.value += `[setGlobalVariable] ${name} = ${JSON.stringify(value)}\n`;
      },
      console: {
        log: (...args: any[]) => {
          output.value += args.map(a => JSON.stringify(a)).join(' ') + '\n';
        },
        warn: (...args: any[]) => {
          output.value += '[WARN] ' + args.map(a => JSON.stringify(a)).join(' ') + '\n';
        },
        error: (...args: any[]) => {
          output.value += '[ERROR] ' + args.map(a => JSON.stringify(a)).join(' ') + '\n';
        },
      },
      ...props.contextVariables,
    };

    // 执行代码
    const fn = new Function(...Object.keys(sandbox), code);
    const result = fn(...Object.values(sandbox));

    if (result !== undefined) {
      output.value += `[Result] ${JSON.stringify(result)}\n`;
    }

    emit('run', code);
  } catch (error: any) {
    output.value = `[Error] ${error.message}`;
  }
}

// 清空输出
function clearOutput() {
  output.value = '';
}

// 监听 modelValue 变化
watch(
  () => props.modelValue,
  (newValue) => {
    if (editor && editor.getValue() !== newValue) {
      editor.setValue(newValue);
    }
  }
);

// 监听主题变化
watch(
  () => props.theme,
  (newTheme) => {
    if (monaco) {
      monaco.editor.setTheme(newTheme);
    }
  }
);

onMounted(() => {
  nextTick(() => {
    initEditor();
  });
});

onBeforeUnmount(() => {
  if (editor) {
    editor.dispose();
    editor = null;
  }
});

// 暴露方法
defineExpose({
  getValue: () => editor?.getValue() || props.modelValue,
  setValue: (value: string) => editor?.setValue(value),
  format: formatCode,
  run: runCode,
});
</script>

<style scoped>
.code-editor {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--n-border-color);
  border-radius: 6px;
  overflow: hidden;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: var(--n-color-embedded);
  border-bottom: 1px solid var(--n-border-color);
}

.editor-title {
  font-size: 12px;
  font-weight: 500;
  color: var(--n-text-color-2);
}

.editor-actions {
  display: flex;
  gap: 4px;
}

.editor-container {
  flex: 1;
  min-height: 100px;
}

.editor-output {
  border-top: 1px solid var(--n-border-color);
  background: #1e1e1e;
  max-height: 150px;
  overflow: auto;
}

.output-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 12px;
  background: #252526;
  font-size: 11px;
  color: #999;
}

.output-content {
  margin: 0;
  padding: 8px 12px;
  font-family: Consolas, Monaco, "Courier New", monospace;
  font-size: 12px;
  line-height: 1.5;
  color: #d4d4d4;
  white-space: pre-wrap;
  word-break: break-all;
}
</style>
