<template>
  <div class="page-design-list">
    <n-card title="页面配置管理" :bordered="false">
      <template #header-extra>
        <n-button type="primary" @click="handleCreate">
          <template #icon>
            <n-icon><AddIcon /></n-icon>
          </template>
          新建页面
        </n-button>
      </template>

      <n-data-table
        :columns="columns"
        :data="data"
        :loading="loading"
        :pagination="pagination"
        @update:page="handlePageChange"
      />
    </n-card>

    <!-- 编辑/创建弹窗 -->
    <n-modal
      v-model:show="showModal"
      preset="card"
      :title="modalTitle"
      style="width: 600px"
    >
      <n-form
        ref="formRef"
        :model="formValue"
        :rules="rules"
        label-placement="left"
        label-width="100"
      >
        <n-form-item label="页面编码" path="page_code">
          <n-input
            v-model:value="formValue.page_code"
            placeholder="请输入页面编码（唯一）"
            :disabled="!!formValue.id"
          />
        </n-form-item>
        <n-form-item label="页面名称" path="page_name">
          <n-input
            v-model:value="formValue.page_name"
            placeholder="请输入页面名称"
          />
        </n-form-item>
        <n-form-item label="页面描述" path="description">
          <n-input
            v-model:value="formValue.description"
            type="textarea"
            placeholder="请输入页面描述"
          />
        </n-form-item>
        <n-form-item label="布局类型" path="layout_type">
          <n-select
            v-model:value="formValue.layout_type"
            :options="layoutOptions"
          />
        </n-form-item>
        <n-form-item label="启用状态" path="is_active">
          <n-switch v-model:value="formValue.is_active" />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showModal = false">取消</n-button>
          <n-button type="primary" :loading="submitting" @click="handleSubmit"
            >确定</n-button
          >
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, h } from "vue";
import {
  NButton,
  NSpace,
  NTag,
  useMessage,
  NIcon,
  NCard,
  NDataTable,
  NModal,
  NForm,
  NFormItem,
  NInput,
  NSelect,
  NSwitch,
} from "naive-ui";
import {
  Add as AddIcon,
  Create as EditIcon,
  Trash as DeleteIcon,
  Eye as PreviewIcon,
  Construct as DesignIcon,
} from "@vicons/ionicons5";
import {
  getPageConfigList,
  createPageConfig,
  updatePageConfig,
  deletePageConfig,
} from "@/api/v2/page-config";
import { useRouter } from "vue-router";

const router = useRouter();
const message = useMessage();

const loading = ref(false);
const data = ref([]);
const pagination = reactive({
  page: 1,
  pageSize: 10,
  itemCount: 0,
  showSizePicker: true,
  pageSizes: [10, 20, 50],
});

const columns = [
  { title: "页面名称", key: "page_name" },
  { title: "编码", key: "page_code" },
  { title: "布局类型", key: "layout_type" },
  {
    title: "状态",
    key: "is_active",
    render(row) {
      return h(
        NTag,
        { type: row.is_active ? "success" : "error", bordered: false },
        { default: () => (row.is_active ? "启用" : "停用") }
      );
    },
  },
  { title: "更新时间", key: "updated_at" },
  {
    title: "操作",
    key: "actions",
    render(row) {
      return h(NSpace, null, {
        default: () => [
          h(
            NButton,
            {
              size: "small",
              type: "success",
              secondary: true,
              onClick: () => handleDesign(row),
            },
            {
              icon: () => h(NIcon, null, { default: () => h(DesignIcon) }),
              default: () => "设计",
            }
          ),
          h(
            NButton,
            {
              size: "small",
              type: "info",
              secondary: true,
              onClick: () => handlePreview(row),
            },
            {
              icon: () => h(NIcon, null, { default: () => h(PreviewIcon) }),
              default: () => "预览",
            }
          ),
          h(
            NButton,
            {
              size: "small",
              type: "primary",
              secondary: true,
              onClick: () => handleEdit(row),
            },
            {
              icon: () => h(NIcon, null, { default: () => h(EditIcon) }),
              default: () => "编辑",
            }
          ),
          h(
            NButton,
            {
              size: "small",
              type: "error",
              secondary: true,
              disabled: row.is_system,
              onClick: () => handleDelete(row),
            },
            {
              icon: () => h(NIcon, null, { default: () => h(DeleteIcon) }),
              default: () => "删除",
            }
          ),
        ],
      });
    },
  },
];

// Modal Logic
const showModal = ref(false);
const modalTitle = ref("新建页面");
const submitting = ref(false);
const formRef = ref(null);
const formValue = ref({
  id: null,
  page_code: "",
  page_name: "",
  description: "",
  layout_type: "grid",
  is_active: true,
  layout_config: {},
});

const layoutOptions = [
  { label: "栅格布局 (Grid)", value: "grid" },
  { label: "弹性布局 (Flex)", value: "flex" },
  { label: "自由布局 (Custom)", value: "custom" },
];

const rules = {
  page_code: [{ required: true, message: "请输入页面编码", trigger: "blur" }],
  page_name: [{ required: true, message: "请输入页面名称", trigger: "blur" }],
};

const fetchData = async () => {
  loading.value = true;
  try {
    const res = await getPageConfigList({
      page: pagination.page,
      page_size: pagination.pageSize,
    });
    if (res.code === 200) {
      data.value = res.data;
      pagination.itemCount = res.total;
    }
  } finally {
    loading.value = false;
  }
};

const handlePageChange = (page) => {
  pagination.page = page;
  fetchData();
};

const handleCreate = () => {
  modalTitle.value = "新建页面";
  formValue.value = {
    id: null,
    page_code: "",
    page_name: "",
    description: "",
    layout_type: "grid",
    is_active: true,
    layout_config: { rows: [] }, // Default config
  };
  showModal.value = true;
};

const handleEdit = (row) => {
  modalTitle.value = "编辑页面";
  formValue.value = { ...row };
  showModal.value = true;
};

const handleDelete = async (row) => {
  if (!confirm(`确认删除页面 ${row.page_name}?`)) return;
  try {
    await deletePageConfig(row.id);
    message.success("删除成功");
    fetchData();
  } catch (error) {
    message.error("删除失败");
  }
};

const handleSubmit = async () => {
  formRef.value?.validate(async (errors) => {
    if (!errors) {
      submitting.value = true;
      try {
        if (formValue.value.id) {
          await updatePageConfig(formValue.value.id, formValue.value);
          message.success("更新成功");
        } else {
          await createPageConfig(formValue.value);
          message.success("创建成功");
        }
        showModal.value = false;
        fetchData();
      } catch (error) {
        message.error("操作失败");
      } finally {
        submitting.value = false;
      }
    }
  });
};

const handlePreview = (row) => {
  window.open(`/#/app-design/page-design/preview/${row.page_code}`, "_blank");
};

const handleDesign = (row) => {
  router.push(`/app-design/page-design?code=${row.page_code}`);
};

onMounted(() => {
  fetchData();
});
</script>

<style scoped>
.page-design-list {
  padding: 16px;
}
</style>
