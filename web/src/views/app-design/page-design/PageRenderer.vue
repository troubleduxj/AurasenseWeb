<template>
  <div v-if="pageConfig" class="page-renderer">
    <!-- 页面头部 -->
    <div v-if="pageConfig.page_name" class="page-header mb-4">
      <h2 class="text-xl font-bold">{{ pageConfig.page_name }}</h2>
      <p v-if="pageConfig.description" class="text-gray-500">
        {{ pageConfig.description }}
      </p>
    </div>

    <!-- 布局渲染 -->
    <template v-if="pageConfig.layout_type === 'grid'">
      <n-grid x-gap="12" y-gap="12" :cols="24">
        <template v-for="(row, rowIndex) in layoutRows" :key="rowIndex">
          <n-gi
            v-for="(col, colIndex) in row.cols"
            :key="`${rowIndex}-${colIndex}`"
            :span="col.span || 24"
          >
            <!-- 动态组件渲染 -->
            <component
              :is="getComponent(col.component)"
              v-bind="col.props"
              class="h-full"
            >
              <template v-if="!getComponent(col.component)" #default>
                <n-card
                  class="h-full flex items-center justify-center bg-gray-50"
                >
                  <n-empty description="未知组件">
                    <template #extra>
                      {{ col.component }}
                    </template>
                  </n-empty>
                </n-card>
              </template>
            </component>
          </n-gi>
        </template>
      </n-grid>
    </template>

    <n-empty v-else description="暂不支持的布局类型" />
  </div>

  <div v-else-if="loading" class="h-full flex items-center justify-center">
    <n-spin size="large" />
  </div>

  <div v-else class="h-full flex items-center justify-center">
    <n-empty description="页面加载失败或不存在" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, defineAsyncComponent } from "vue";
import { useRoute } from "vue-router";
import { getPageConfigByCode } from "@/api/v2/page-config";
import { uiComponentApi } from "@/api/v2/ui-component";
import { NGrid, NGi, NCard, NEmpty, NSpin } from "naive-ui";

// 动态导入所有组件
const modules = import.meta.glob("/src/components/**/*.vue");

const route = useRoute();
const loading = ref(true);
const pageConfig = ref(null);
const componentRegistry = ref({}); // code -> component definition

const layoutRows = computed(() => {
  if (!pageConfig.value || !pageConfig.value.layout_config) return [];
  return pageConfig.value.layout_config.rows || [];
});

const getComponent = (code) => {
  if (!code) return null;

  // 1. Check if it's a basic naive-ui component (though we usually wrap them)
  if (code === "NCard") return NCard;

  // 2. Look up in registry
  const compDef = componentRegistry.value[code];
  if (!compDef) {
    // Fallback: try to find by name match in modules if no registry entry
    // This is a loose fallback
    return null;
  }

  // 3. Resolve path
  // Database stores relative path like 'components/card/DeviceMonitorCard.vue'
  // Glob keys are like '/src/components/card/DeviceMonitorCard.vue'
  let path = compDef.vue_component;
  if (!path) return null;

  // Normalize path
  // Ensure it starts with /src/ to match glob keys
  if (path.startsWith("src/")) {
    path = "/" + path;
  } else if (!path.startsWith("/src/")) {
    path = "/src/" + path;
  }

  const loader = modules[path];
  if (!loader) {
    console.warn(`Component path not found: ${path}`);
    return null;
  }

  return defineAsyncComponent(loader);
};

const fetchComponents = async () => {
  try {
    const res = await uiComponentApi.getList({
      is_active: true,
      page_size: 100,
    });
    if (res.code === 200) {
      const registry = {};
      res.data.items.forEach((comp) => {
        registry[comp.component_code] = comp;
      });
      componentRegistry.value = registry;
    }
  } catch (error) {
    console.error("Failed to load components:", error);
  }
};

const fetchConfig = async () => {
  const code = route.params.pageCode;
  if (!code) return;

  loading.value = true;
  try {
    const res = await getPageConfigByCode(code);
    if (res.code === 200) {
      pageConfig.value = res.data;
    }
  } catch (error) {
    console.error("Failed to load page config:", error);
  } finally {
    loading.value = false;
  }
};

onMounted(async () => {
  await fetchComponents();
  await fetchConfig();
});
</script>

<style scoped>
.page-renderer {
  padding: 16px;
  min-height: 100%;
}
</style>
