<template>
  <n-modal
    v-model:show="visible"
    preset="card"
    title="保存为模板"
    style="width: 500px; max-width: 90vw"
    :mask-closable="false"
  >
    <n-form
      ref="formRef"
      :model="formData"
      :rules="formRules"
      label-placement="left"
      label-width="80"
    >
      <n-form-item label="模板名称" path="name">
        <n-input
          v-model:value="formData.name"
          placeholder="请输入模板名称"
          maxlength="50"
          show-count
        />
      </n-form-item>

      <n-form-item label="模板描述" path="description">
        <n-input
          v-model:value="formData.description"
          type="textarea"
          placeholder="请输入模板描述（可选）"
          :rows="3"
          maxlength="200"
          show-count
        />
      </n-form-item>

      <n-form-item label="标签" path="tags">
        <n-dynamic-tags v-model:value="formData.tags" :max="5">
          <template #trigger="{ activate, disabled }">
            <n-button
              size="small"
              type="primary"
              dashed
              :disabled="disabled"
              @click="activate()"
            >
              <template #icon>
                <n-icon><AddIcon /></n-icon>
              </template>
              添加标签
            </n-button>
          </template>
        </n-dynamic-tags>
        <template #feedback>
          <span class="text-xs text-gray-400">最多添加5个标签，便于搜索和分类</span>
        </template>
      </n-form-item>

      <!-- 布局预览 -->
      <n-form-item label="布局预览">
        <div class="layout-preview">
          <div v-if="layoutConfig && layoutConfig.rows && layoutConfig.rows.length > 0" class="preview-content">
            <div
              v-for="(row, rowIndex) in layoutConfig.rows.slice(0, 3)"
              :key="rowIndex"
              class="preview-row"
            >
              <div
                v-for="(col, colIndex) in row.cols"
                :key="colIndex"
                class="preview-col"
                :style="{ width: `${(col.span / 24) * 100}%` }"
              >
                <div class="preview-component" :class="col.component ? 'has-component' : 'empty'">
                  {{ col.component ? getComponentName(col.component) : '空' }}
                </div>
              </div>
            </div>
            <div v-if="layoutConfig.rows.length > 3" class="preview-more">
              +{{ layoutConfig.rows.length - 3 }} 行...
            </div>
          </div>
          <div v-else class="preview-empty">
            <n-icon size="24" class="text-gray-300"><GridIcon /></n-icon>
            <span class="text-xs text-gray-400 mt-1">暂无布局内容</span>
          </div>
        </div>
      </n-form-item>
    </n-form>

    <template #footer>
      <n-space justify="end">
        <n-button @click="handleCancel">取消</n-button>
        <n-button type="primary" :loading="saving" @click="handleSave">
          <template #icon>
            <n-icon><SaveIcon /></n-icon>
          </template>
          保存模板
        </n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup>
import { ref, reactive, watch } from 'vue';
import {
  NModal,
  NForm,
  NFormItem,
  NInput,
  NDynamicTags,
  NButton,
  NIcon,
  NSpace,
  useMessage,
} from 'naive-ui';
import {
  Add as AddIcon,
  Save as SaveIcon,
  GridOutline as GridIcon,
} from '@vicons/ionicons5';
import { useCustomTemplates } from '../composables/useCustomTemplates';

const props = defineProps({
  layoutConfig: {
    type: Object,
    default: () => ({ rows: [] })
  }
});

const emit = defineEmits(['saved', 'cancel']);

const message = useMessage();
const { saveLayoutAsTemplate } = useCustomTemplates();

// 状态
const visible = ref(false);
const saving = ref(false);
const formRef = ref(null);

// 表单数据
const formData = reactive({
  name: '',
  description: '',
  tags: [],
});

// 表单验证规则
const formRules = {
  name: [
    { required: true, message: '请输入模板名称', trigger: 'blur' },
    { min: 2, max: 50, message: '名称长度应在2-50个字符之间', trigger: 'blur' },
  ],
};

// 获取组件显示名称
const getComponentName = (componentCode) => {
  const nameMap = {
    'stat-card': '统计卡片',
    'filter-form': '筛选表单',
    'module-card': '模块卡片',
    'welcome-card': '欢迎卡片',
    'data-table': '数据表格',
  };
  return nameMap[componentCode] || componentCode;
};

// 打开对话框
const open = (defaultName = '') => {
  formData.name = defaultName || `自定义模板 ${new Date().toLocaleDateString()}`;
  formData.description = '';
  formData.tags = [];
  visible.value = true;
};

// 关闭对话框
const close = () => {
  visible.value = false;
};

// 取消
const handleCancel = () => {
  close();
  emit('cancel');
};

// 保存
const handleSave = async () => {
  try {
    await formRef.value?.validate();
  } catch (e) {
    return;
  }

  saving.value = true;

  try {
    const template = saveLayoutAsTemplate(
      props.layoutConfig,
      formData.name,
      formData.description,
      formData.tags
    );

    message.success('模板保存成功');
    emit('saved', template);
    close();
  } catch (e) {
    console.error('Failed to save template:', e);
    message.error('保存模板失败');
  } finally {
    saving.value = false;
  }
};

// 暴露方法
defineExpose({
  open,
  close,
});
</script>

<style scoped>
.layout-preview {
  width: 100%;
  min-height: 120px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #f9fafb;
  padding: 12px;
}

.preview-content {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.preview-row {
  display: flex;
  gap: 6px;
}

.preview-col {
  flex-shrink: 0;
}

.preview-component {
  height: 32px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 10px;
  padding: 0 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.preview-component.has-component {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  border: 1px solid #93c5fd;
  color: #1e40af;
}

.preview-component.empty {
  background: #f3f4f6;
  border: 1px dashed #d1d5db;
  color: #9ca3af;
}

.preview-more {
  text-align: center;
  font-size: 12px;
  color: #6b7280;
  padding: 4px;
}

.preview-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 80px;
}
</style>
