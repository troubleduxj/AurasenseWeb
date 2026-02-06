<template>
  <div class="page-designer h-full flex flex-col bg-gray-100">
    <!-- 顶部工具栏 -->
    <header
      class="flex items-center justify-between border-b bg-white px-4 py-2 shadow-sm"
    >
      <div class="flex items-center space-x-4">
        <n-button size="small" @click="handleBack">
          <template #icon
            ><n-icon><ArrowBackIcon /></n-icon
          ></template>
          返回
        </n-button>
        <div class="text-lg font-bold">
          {{ pageInfo.page_name || "未命名页面" }}
        </div>
        <n-tag size="small" :type="hasUnsavedChanges ? 'warning' : 'success'">
          {{ hasUnsavedChanges ? "未保存" : "已保存" }}
        </n-tag>
      </div>
      <div class="flex items-center space-x-2">
        <n-button size="small" @click="handlePreview">
          <template #icon
            ><n-icon><PreviewIcon /></n-icon
          ></template>
          预览
        </n-button>
        <n-button
          type="primary"
          size="small"
          :loading="saving"
          @click="handleSave"
        >
          <template #icon
            ><n-icon><SaveIcon /></n-icon
          ></template>
          保存
        </n-button>
      </div>
    </header>

    <!-- 主体区域 -->
    <div class="flex flex-1 overflow-hidden">
      <!-- 左侧组件库 -->
      <aside class="w-64 flex flex-col border-r bg-white">
        <div class="border-b p-3 text-gray-700 font-bold">组件库</div>
        <div class="flex-1 overflow-y-auto p-3 space-y-3">
          <div
            v-for="comp in componentList"
            :key="comp.component_code"
            class="component-item cursor-move border rounded bg-gray-50 p-3 transition-all hover:shadow-md"
            draggable="true"
            @dragstart="onDragStart($event, comp)"
          >
            <div class="flex items-center space-x-2">
              <n-icon size="20" class="text-gray-500">
                <component :is="comp.icon || 'AppsIcon'" />
              </n-icon>
              <span>{{ comp.component_name }}</span>
            </div>
            <div class="mt-1 text-xs text-gray-400">{{ comp.description }}</div>
          </div>
        </div>
      </aside>

      <!-- 中间画布 -->
      <main class="relative flex-1 overflow-y-auto p-4">
        <div class="canvas-container min-h-full rounded-lg bg-white p-4 shadow">
          <n-empty
            v-if="layout.rows.length === 0"
            description="暂无内容，请添加行或拖拽组件"
            class="mt-20"
          >
            <template #extra>
              <n-button dashed @click="addRow">添加一行</n-button>
            </template>
          </n-empty>

          <div
            v-for="(row, rowIndex) in layout.rows"
            :key="rowIndex"
            class="layout-row group relative mb-4 border border-gray-300 rounded border-dashed p-2 hover:border-blue-400"
          >
            <!-- 行操作栏 -->
            <div
              class="absolute right-2 hidden border rounded-full bg-white px-2 shadow -top-3 group-hover:flex space-x-1"
            >
              <n-button
                circle
                x-small
                type="error"
                @click="deleteRow(rowIndex)"
              >
                <n-icon><DeleteIcon /></n-icon>
              </n-button>
            </div>

            <n-grid x-gap="12" :cols="24">
              <n-gi
                v-for="(col, colIndex) in row.cols"
                :key="colIndex"
                :span="col.span"
                class="relative"
              >
                <!-- 列/组件容器 -->
                <div
                  class="component-wrapper h-32 flex items-center justify-center border-2 border-transparent rounded bg-gray-50 transition-all"
                  :class="{
                    'border-blue-500 bg-blue-50': selectedComponent === col,
                    'border-dashed border-gray-300': !col.component,
                    'drag-over': dragOverCol === col,
                  }"
                  @click="selectComponent(col)"
                  @dragover.prevent="onDragOver($event, col)"
                  @dragleave="onDragLeave($event, col)"
                  @drop="onDrop($event, col)"
                >
                  <template v-if="col.component">
                    <div class="text-center">
                      <div class="text-gray-700 font-bold">
                        {{ getComponentName(col.component) }}
                      </div>
                      <div class="mt-1 text-xs text-gray-500">
                        {{ col.props?.title || "未命名" }}
                      </div>
                    </div>
                    <!-- 组件移除按钮 -->
                    <n-button
                      v-if="selectedComponent === col"
                      circle
                      x-small
                      type="error"
                      class="absolute right-1 top-1 opacity-0 hover:opacity-100"
                      @click.stop="removeComponent(row, colIndex)"
                    >
                      <n-icon><CloseIcon /></n-icon>
                    </n-button>
                  </template>
                  <template v-else>
                    <div class="text-sm text-gray-400">拖拽组件到此处</div>
                  </template>
                </div>
              </n-gi>
            </n-grid>
          </div>

          <div class="mt-4 text-center">
            <n-button dashed block @click="addRow">
              <template #icon
                ><n-icon><AddIcon /></n-icon
              ></template>
              添加行 (Grid Row)
            </n-button>
          </div>
        </div>
      </main>

      <!-- 右侧属性面板 -->
      <aside class="w-80 flex flex-col border-l bg-white">
        <div class="border-b p-3 text-gray-700 font-bold">属性配置</div>
        <div class="flex-1 overflow-y-auto p-4">
          <template v-if="selectedComponent && selectedComponent.component">
            <n-form size="small" label-placement="top">
              <n-form-item label="组件类型">
                <n-tag>{{
                  getComponentName(selectedComponent.component)
                }}</n-tag>
              </n-form-item>

              <n-divider title-placement="left">基础属性</n-divider>

              <n-form-item label="标题 (Title)">
                <n-input
                  v-model:value="selectedComponent.props.title"
                  placeholder="组件标题"
                />
              </n-form-item>

              <n-form-item label="栅格占据 (Span 1-24)">
                <n-slider
                  v-model:value="selectedComponent.span"
                  :min="1"
                  :max="24"
                  :step="1"
                />
                <div class="mt-1 text-right text-xs text-gray-500">
                  {{ selectedComponent.span }} / 24
                </div>
              </n-form-item>

              <n-divider title-placement="left">组件属性</n-divider>

              <!-- 动态属性渲染 -->
              <template
                v-if="
                  getComponentDef(selectedComponent.component)?.bindable_props
                "
              >
                <div
                  v-for="prop in getComponentDef(selectedComponent.component)
                    .bindable_props"
                  :key="prop.prop_name"
                >
                  <!-- 跳过已在基础属性中处理的 title -->
                  <n-form-item
                    v-if="prop.prop_name !== 'title'"
                    :label="`${prop.description || prop.prop_name} (${
                      prop.prop_name
                    })`"
                  >
                    <!-- String Input -->
                    <n-input
                      v-if="
                        prop.prop_type === 'string' &&
                        !prop.prop_name.includes('Color')
                      "
                      v-model:value="selectedComponent.props[prop.prop_name]"
                      :placeholder="prop.description"
                    />

                    <!-- Number Input -->
                    <n-input-number
                      v-else-if="prop.prop_type === 'number'"
                      v-model:value="selectedComponent.props[prop.prop_name]"
                      class="w-full"
                    />

                    <!-- Boolean Switch -->
                    <n-switch
                      v-else-if="prop.prop_type === 'boolean'"
                      v-model:value="selectedComponent.props[prop.prop_name]"
                    />

                    <!-- Color Picker -->
                    <n-color-picker
                      v-else-if="prop.prop_name.includes('Color')"
                      v-model:value="selectedComponent.props[prop.prop_name]"
                    />

                    <!-- Fallback -->
                    <n-input
                      v-else
                      v-model:value="selectedComponent.props[prop.prop_name]"
                    />
                  </n-form-item>
                </div>
              </template>
              <div v-else class="py-2 text-center text-xs text-gray-400">
                该组件无额外可配置属性
              </div>

              <n-divider title-placement="left">数据绑定</n-divider>

              <n-form-item label="设备编码 (Device Code)">
                <n-input
                  v-model:value="selectedComponent.props.deviceCode"
                  placeholder="输入设备编码"
                />
              </n-form-item>

              <n-form-item label="数据视图 (Data View)">
                <n-select
                  v-model:value="selectedComponent.props.viewCode"
                  placeholder="选择数据视图"
                  :options="dataViewOptions"
                  filterable
                  clearable
                />
              </n-form-item>
            </n-form>
          </template>
          <template v-else>
            <div class="mt-10 text-center text-gray-400">
              <n-icon size="48"><SettingsIcon /></n-icon>
              <div class="mt-2">请选择组件以配置属性</div>
            </div>
          </template>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import {
  useMessage,
  NButton,
  NIcon,
  NTag,
  NEmpty,
  NGrid,
  NGi,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NSwitch,
  NSlider,
  NDivider,
  NSelect,
  NColorPicker,
} from "naive-ui";
import {
  ArrowBack as ArrowBackIcon,
  Save as SaveIcon,
  View as PreviewIcon,
  Apps as AppsIcon,
  Add as AddIcon,
  Trash as DeleteIcon,
  Close as CloseIcon,
  Settings as SettingsIcon,
  Image as ImageIcon,
  BarChart as ChartIcon,
  List as ListIcon,
} from "@vicons/ionicons5";
import { getPageConfigByCode, updatePageConfig } from "@/api/v2/page-config";
import { uiComponentApi } from "@/api/v2/ui-component";
import { dataViewApi } from "@/api/v2/data-view";

const route = useRoute();
const router = useRouter();
const message = useMessage();

// State
const loading = ref(false);
const saving = ref(false);
const hasUnsavedChanges = ref(false);
const pageInfo = ref({});
const layout = reactive({ rows: [] });
const selectedComponent = ref(null);
const dragOverCol = ref(null);

// Data Sources
const componentList = ref([]);
const dataViewOptions = ref([]);

const getComponentName = (code) => {
  const comp = componentList.value.find((c) => c.component_code === code);
  return comp ? comp.component_name : code;
};

// Get component definition
const getComponentDef = (code) => {
  return componentList.value.find((c) => c.component_code === code);
};

// Fetch Data
const fetchComponents = async () => {
  try {
    const res = await uiComponentApi.getList({
      is_active: true,
      page_size: 100,
    });
    if (res.code === 200) {
      componentList.value = res.data.items || [];
    }
  } catch (error) {
    console.error("Fetch components failed:", error);
    message.warning("加载组件列表失败，将使用默认组件");
  }
};

const fetchDataViews = async () => {
  try {
    const res = await dataViewApi.getViews({ is_active: true, page_size: 100 });
    if (res.code === 200) {
      dataViewOptions.value = (res.data.items || []).map((view) => ({
        label: `${view.view_name} (${view.view_code})`,
        value: view.view_code, // Use view_code as ID
        device_type: view.device_type_code,
      }));
    }
  } catch (error) {
    console.error("Fetch data views failed:", error);
  }
};

// Layout Management
const addRow = () => {
  layout.rows.push({
    cols: [
      { span: 12, component: null, props: {} },
      { span: 12, component: null, props: {} },
    ],
  });
  hasUnsavedChanges.value = true;
};

const deleteRow = (index) => {
  layout.rows.splice(index, 1);
  hasUnsavedChanges.value = true;
  selectedComponent.value = null;
};

const removeComponent = (row, colIndex) => {
  row.cols[colIndex].component = null;
  row.cols[colIndex].props = {};
  selectedComponent.value = null;
  hasUnsavedChanges.value = true;
};

const selectComponent = (col) => {
  selectedComponent.value = col;
  if (!col.props) col.props = {};
};

// Drag and Drop
const onDragStart = (event, comp) => {
  event.dataTransfer.effectAllowed = "copy";
  event.dataTransfer.setData("component_code", comp.component_code);
};

const onDragOver = (event, col) => {
  dragOverCol.value = col;
};

const onDragLeave = (event, col) => {
  if (dragOverCol.value === col) {
    dragOverCol.value = null;
  }
};

const onDrop = (event, col) => {
  dragOverCol.value = null;
  const componentCode = event.dataTransfer.getData("component_code");
  if (componentCode) {
    col.component = componentCode;
    col.props = { title: getComponentName(componentCode) }; // Default props
    selectComponent(col);
    hasUnsavedChanges.value = true;
  }
};

// Data Fetching & Saving
const fetchPageConfig = async () => {
  const code = route.params.pageCode;
  if (!code) return;

  loading.value = true;
  try {
    const res = await getPageConfigByCode(code);
    if (res.code === 200) {
      pageInfo.value = res.data;
      if (res.data.layout_config && res.data.layout_config.rows) {
        // Deep copy to reactive
        layout.rows = JSON.parse(JSON.stringify(res.data.layout_config.rows));
      }
    }
  } catch (error) {
    message.error("加载页面配置失败");
  } finally {
    loading.value = false;
  }
};

const handleSave = async () => {
  if (!pageInfo.value.id) return;

  saving.value = true;
  try {
    const updateData = {
      layout_config: { rows: layout.rows },
    };
    await updatePageConfig(pageInfo.value.id, updateData);
    message.success("保存成功");
    hasUnsavedChanges.value = false;
  } catch (error) {
    message.error("保存失败");
  } finally {
    saving.value = false;
  }
};

const handleBack = () => {
  if (hasUnsavedChanges.value) {
    if (!confirm("有未保存的修改，确定要离开吗？")) return;
  }
  router.push("/system/page-design");
};

const handlePreview = () => {
  const code = pageInfo.value.page_code;
  window.open(`/#/system/page-design/preview/${code}`, "_blank");
};

onMounted(() => {
  fetchComponents();
  fetchDataViews();
  fetchPageConfig();
});
</script>

<style scoped>
.component-wrapper {
  transition: all 0.2s;
}
.component-wrapper.drag-over {
  background-color: #e0f2fe; /* blue-100 */
  border-color: #3b82f6; /* blue-500 */
  border-style: solid;
}
</style>
