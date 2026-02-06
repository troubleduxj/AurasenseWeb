<template>
  <n-modal v-model:show="showModal" preset="card" :title="modalTitle" style="width: 700px">
    <n-tabs v-model:value="activeTab" type="line" animated>
      <!-- 导出标签页 -->
      <n-tab-pane name="export" tab="导出">
        <div class="export-section">
          <n-alert type="info" :bordered="false" class="mb-4">
            导出页面配置，可用于备份或迁移到其他环境
          </n-alert>

          <!-- 导出格式选择 -->
          <div class="mb-4">
            <div class="section-label mb-2">导出格式</div>
            <n-radio-group v-model:value="exportFormat" name="exportFormat">
              <n-space>
                <n-radio value="json">
                  <div class="format-option">
                    <n-icon size="20" class="mr-2"><CodeIcon /></n-icon>
                    <div>
                      <div class="font-medium">JSON 配置</div>
                      <div class="text-xs text-gray-400">标准配置格式，可导入还原</div>
                    </div>
                  </div>
                </n-radio>
                <n-radio value="vue">
                  <div class="format-option">
                    <n-icon size="20" class="mr-2"><DocumentIcon /></n-icon>
                    <div>
                      <div class="font-medium">Vue 代码</div>
                      <div class="text-xs text-gray-400">生成可运行的 Vue 组件代码</div>
                    </div>
                  </div>
                </n-radio>
              </n-space>
            </n-radio-group>
          </div>

          <!-- 导出选项 -->
          <div class="mb-4">
            <div class="section-label mb-2">导出选项</div>
            <n-checkbox-group v-model:value="exportOptions">
              <n-space vertical>
                <n-checkbox value="includeTheme">包含主题配置</n-checkbox>
                <n-checkbox value="includeBindings">包含数据绑定</n-checkbox>
                <n-checkbox value="minify" :disabled="exportFormat === 'vue'">压缩输出</n-checkbox>
              </n-space>
            </n-checkbox-group>
          </div>

          <!-- 预览区域 -->
          <div class="preview-section">
            <div class="section-label mb-2 flex items-center justify-between">
              <span>预览</span>
              <n-button size="tiny" quaternary @click="copyToClipboard">
                <template #icon><n-icon><CopyIcon /></n-icon></template>
                复制
              </n-button>
            </div>
            <n-code
              :code="exportPreview"
              :language="exportFormat === 'vue' ? 'html' : 'json'"
              class="export-preview"
            />
          </div>
        </div>
      </n-tab-pane>

      <!-- 导入标签页 -->
      <n-tab-pane name="import" tab="导入">
        <div class="import-section">
          <n-alert type="warning" :bordered="false" class="mb-4">
            导入将覆盖当前页面配置，请确保已备份重要数据
          </n-alert>

          <!-- 导入方式 -->
          <div class="mb-4">
            <div class="section-label mb-2">导入方式</div>
            <n-radio-group v-model:value="importMethod" name="importMethod">
              <n-space>
                <n-radio value="file">上传文件</n-radio>
                <n-radio value="paste">粘贴内容</n-radio>
              </n-space>
            </n-radio-group>
          </div>

          <!-- 文件上传 -->
          <div v-if="importMethod === 'file'" class="mb-4">
            <n-upload
              :max="1"
              accept=".json"
              :default-upload="false"
              @change="handleFileChange"
            >
              <n-upload-dragger>
                <div class="flex flex-col items-center py-4">
                  <n-icon size="48" class="text-gray-300 mb-2"><CloudUploadIcon /></n-icon>
                  <p class="text-gray-500">点击或拖拽 JSON 文件到此处</p>
                  <p class="text-xs text-gray-400 mt-1">仅支持 .json 格式</p>
                </div>
              </n-upload-dragger>
            </n-upload>
          </div>

          <!-- 粘贴内容 -->
          <div v-else class="mb-4">
            <n-input
              v-model:value="importContent"
              type="textarea"
              placeholder="粘贴 JSON 配置内容..."
              :rows="10"
              class="font-mono text-sm"
            />
          </div>

          <!-- 验证结果 -->
          <div v-if="validationResult" class="validation-result mb-4">
            <n-alert
              :type="validationResult.valid ? 'success' : 'error'"
              :title="validationResult.valid ? '验证通过' : '验证失败'"
              :bordered="false"
            >
              <template v-if="validationResult.valid">
                <div class="text-sm">
                  <p>页面名称：{{ validationResult.data?.page_name || '未知' }}</p>
                  <p>页面编码：{{ validationResult.data?.page_code || '未知' }}</p>
                  <p>行数：{{ validationResult.data?.layout_config?.rows?.length || 0 }}</p>
                  <p>导出时间：{{ formatExportTime(validationResult.data?.exported_at) }}</p>
                </div>
              </template>
              <template v-else>
                <ul class="text-sm list-disc pl-4">
                  <li v-for="(error, index) in validationResult.errors" :key="index">
                    {{ error }}
                  </li>
                </ul>
              </template>
            </n-alert>
          </div>

          <!-- 导入选项 -->
          <div v-if="validationResult?.valid" class="mb-4">
            <div class="section-label mb-2">导入选项</div>
            <n-checkbox-group v-model:value="importOptions">
              <n-space vertical>
                <n-checkbox value="overwriteLayout">覆盖布局配置</n-checkbox>
                <n-checkbox value="importTheme">导入主题配置</n-checkbox>
                <n-checkbox value="importBindings">导入数据绑定</n-checkbox>
              </n-space>
            </n-checkbox-group>
          </div>
        </div>
      </n-tab-pane>
    </n-tabs>

    <template #footer>
      <div class="flex justify-end gap-2">
        <n-button @click="showModal = false">取消</n-button>
        <n-button
          v-if="activeTab === 'export'"
          type="primary"
          @click="handleExport"
        >
          <template #icon><n-icon><DownloadIcon /></n-icon></template>
          下载{{ exportFormat === 'vue' ? ' Vue 文件' : ' JSON' }}
        </n-button>
        <n-button
          v-else
          type="primary"
          :disabled="!validationResult?.valid"
          @click="handleImport"
        >
          <template #icon><n-icon><CloudUploadIcon /></n-icon></template>
          确认导入
        </n-button>
      </div>
    </template>
  </n-modal>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import {
  NModal,
  NTabs,
  NTabPane,
  NButton,
  NIcon,
  NAlert,
  NRadioGroup,
  NRadio,
  NSpace,
  NCheckboxGroup,
  NCheckbox,
  NCode,
  NUpload,
  NUploadDragger,
  NInput,
  useMessage,
} from 'naive-ui';
import {
  CodeSlashOutline as CodeIcon,
  DocumentTextOutline as DocumentIcon,
  CopyOutline as CopyIcon,
  DownloadOutline as DownloadIcon,
  CloudUploadOutline as CloudUploadIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  pageInfo: {
    type: Object,
    default: () => ({}),
  },
  layout: {
    type: Object,
    default: () => ({ rows: [] }),
  },
  theme: {
    type: Object,
    default: () => ({}),
  },
});

const emit = defineEmits(['import']);

const message = useMessage();
const showModal = ref(false);
const activeTab = ref('export');

// 导出相关
const exportFormat = ref('json');
const exportOptions = ref(['includeTheme', 'includeBindings']);

// 导入相关
const importMethod = ref('file');
const importContent = ref('');
const importOptions = ref(['overwriteLayout', 'importTheme', 'importBindings']);
const validationResult = ref(null);

// 模态框标题
const modalTitle = computed(() => {
  return activeTab.value === 'export' ? '导出页面配置' : '导入页面配置';
});

// 生成导出数据
const generateExportData = () => {
  const data = {
    version: '1.0',
    page_code: props.pageInfo.page_code,
    page_name: props.pageInfo.page_name,
    description: props.pageInfo.description,
    layout_config: {
      rows: props.layout.rows || [],
    },
    exported_at: new Date().toISOString(),
  };

  if (exportOptions.value.includes('includeTheme')) {
    data.theme = props.theme;
  }

  return data;
};

// 生成 Vue 代码
const generateVueCode = () => {
  const rows = props.layout.rows || [];
  
  let template = `<template>
  <div class="dynamic-page">
`;

  rows.forEach((row, rowIndex) => {
    template += `    <n-grid :cols="24" x-gap="12" class="mb-4">\n`;
    row.cols.forEach((col) => {
      if (col.component) {
        const propsStr = col.props 
          ? Object.entries(col.props)
              .map(([key, value]) => {
                if (typeof value === 'string') {
                  return `${key}="${value}"`;
                } else if (typeof value === 'boolean') {
                  return value ? key : `:${key}="false"`;
                } else {
                  return `:${key}="${JSON.stringify(value)}"`;
                }
              })
              .join(' ')
          : '';
        template += `      <n-gi :span="${col.span}">\n`;
        template += `        <${col.component} ${propsStr} />\n`;
        template += `      </n-gi>\n`;
      }
    });
    template += `    </n-grid>\n`;
  });

  template += `  </div>
</template>

<script setup>
import { NGrid, NGi } from 'naive-ui';
// 根据实际使用的组件添加导入
<\/script>

<style scoped>
.dynamic-page {
  padding: 16px;
}
</style>
`;

  return template;
};

// 导出预览
const exportPreview = computed(() => {
  if (exportFormat.value === 'vue') {
    return generateVueCode();
  }
  
  const data = generateExportData();
  if (exportOptions.value.includes('minify')) {
    return JSON.stringify(data);
  }
  return JSON.stringify(data, null, 2);
});

// 复制到剪贴板
const copyToClipboard = async () => {
  try {
    await navigator.clipboard.writeText(exportPreview.value);
    message.success('已复制到剪贴板');
  } catch (err) {
    message.error('复制失败');
  }
};

// 处理导出
const handleExport = () => {
  const content = exportPreview.value;
  const filename = exportFormat.value === 'vue'
    ? `${props.pageInfo.page_code || 'page'}.vue`
    : `${props.pageInfo.page_code || 'page'}_config.json`;
  
  const blob = new Blob([content], { 
    type: exportFormat.value === 'vue' ? 'text/plain' : 'application/json' 
  });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
  
  message.success(`已导出 ${filename}`);
  showModal.value = false;
};

// 处理文件选择
const handleFileChange = ({ fileList }) => {
  if (fileList.length === 0) {
    validationResult.value = null;
    return;
  }

  const file = fileList[0].file;
  const reader = new FileReader();
  reader.onload = (e) => {
    importContent.value = e.target.result;
    validateImportContent();
  };
  reader.readAsText(file);
};

// 验证导入内容
const validateImportContent = () => {
  if (!importContent.value.trim()) {
    validationResult.value = null;
    return;
  }

  const errors = [];
  let data = null;

  try {
    data = JSON.parse(importContent.value);
  } catch (e) {
    errors.push('JSON 格式无效：' + e.message);
    validationResult.value = { valid: false, errors, data: null };
    return;
  }

  // 验证必要字段
  if (!data.layout_config) {
    errors.push('缺少 layout_config 字段');
  } else if (!Array.isArray(data.layout_config.rows)) {
    errors.push('layout_config.rows 必须是数组');
  }

  // 验证版本
  if (data.version && data.version !== '1.0') {
    errors.push(`不支持的配置版本：${data.version}`);
  }

  // 验证行结构
  if (data.layout_config?.rows) {
    data.layout_config.rows.forEach((row, rowIndex) => {
      if (!Array.isArray(row.cols)) {
        errors.push(`第 ${rowIndex + 1} 行缺少 cols 数组`);
      } else {
        row.cols.forEach((col, colIndex) => {
          if (typeof col.span !== 'number') {
            errors.push(`第 ${rowIndex + 1} 行第 ${colIndex + 1} 列缺少 span 属性`);
          }
        });
      }
    });
  }

  validationResult.value = {
    valid: errors.length === 0,
    errors,
    data,
  };
};

// 监听导入内容变化
watch(importContent, () => {
  if (importMethod.value === 'paste') {
    validateImportContent();
  }
});

// 格式化导出时间
const formatExportTime = (isoString) => {
  if (!isoString) return '未知';
  return new Date(isoString).toLocaleString('zh-CN');
};

// 处理导入
const handleImport = () => {
  if (!validationResult.value?.valid) return;

  const data = validationResult.value.data;
  const importData = {
    layout: importOptions.value.includes('overwriteLayout') 
      ? data.layout_config 
      : null,
    theme: importOptions.value.includes('importTheme') 
      ? data.theme 
      : null,
  };

  emit('import', importData);
  message.success('导入成功');
  showModal.value = false;
};

// 打开对话框
const open = (tab = 'export') => {
  activeTab.value = tab;
  importContent.value = '';
  validationResult.value = null;
  showModal.value = true;
};

defineExpose({ open });
</script>

<style scoped>
.section-label {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}

.format-option {
  display: flex;
  align-items: flex-start;
  padding: 8px 12px;
  border: 1px solid #e5e5e5;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.format-option:hover {
  border-color: #2080f0;
  background: #f0f7ff;
}

.export-preview {
  max-height: 300px;
  overflow: auto;
  border-radius: 8px;
}

.export-preview :deep(pre) {
  margin: 0;
  padding: 12px;
  font-size: 12px;
  line-height: 1.5;
}

.validation-result {
  border-radius: 8px;
}
</style>
