<template>
  <div v-if="pageConfig" class="dynamic-page-renderer">
    <!-- 页面头部 -->
    <div v-if="showHeader && pageConfig.page_name" class="page-header mb-4">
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
              v-bind="resolveProps(col.props)"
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

  <div v-else-if="error" class="h-full flex items-center justify-center">
    <n-result status="error" :title="errorTitle" :description="errorMessage">
      <template #footer>
        <n-button @click="retryLoad">重新加载</n-button>
      </template>
    </n-result>
  </div>

  <div v-else class="h-full flex items-center justify-center">
    <n-empty description="页面加载失败或不存在" />
  </div>
</template>

<script setup>
/**
 * DynamicPageRenderer - 动态页面渲染器
 * 
 * 用于渲染通过页面设计器发布的动态页面。
 * 支持多种方式获取页面配置：
 * 1. 通过路由查询参数 pageId（菜单配置方式）
 * 2. 通过路由参数 pageCode（直接访问方式）
 * 3. 通过路由 meta 中的 pageId（动态路由方式）
 * 4. 通过 props 传入（组件嵌入方式）
 * 
 * 菜单配置示例：
 * component: "DynamicPageRenderer?pageId=123"
 * 
 * 动态路由配置示例：
 * meta: { pageId: 123, pageCode: 'my-page' }
 */
import { ref, computed, onMounted, defineAsyncComponent, watch } from "vue";
import { useRoute } from "vue-router";
import { getPageConfig, getPageConfigByCode } from "@/api/v2/page-config";
import { uiComponentApi } from "@/api/v2/ui-component";
import { NGrid, NGi, NCard, NEmpty, NSpin, NResult, NButton } from "naive-ui";

// 动态导入所有组件
const modules = import.meta.glob("/src/components/**/*.vue");

const props = defineProps({
  // 是否显示页面头部
  showHeader: {
    type: Boolean,
    default: true,
  },
  // 外部传入的页面ID（可选，优先级低于路由参数）
  pageId: {
    type: [Number, String],
    default: null,
  },
  // 外部传入的页面编码（可选，优先级低于路由参数）
  pageCode: {
    type: String,
    default: null,
  },
});

const route = useRoute();
const loading = ref(true);
const error = ref(false);
const errorTitle = ref("加载失败");
const errorMessage = ref("");
const pageConfig = ref(null);
const componentRegistry = ref({}); // code -> component definition

// 计算布局行
const layoutRows = computed(() => {
  if (!pageConfig.value || !pageConfig.value.layout_config) return [];
  return pageConfig.value.layout_config.rows || [];
});

/**
 * 从路由或props获取页面ID
 * 优先级：路由查询参数 > 路由meta > props
 */
const getPageIdFromRoute = () => {
  // 1. 优先从路由查询参数获取（菜单配置方式：DynamicPageRenderer?pageId=123）
  if (route.query.pageId) {
    return parseInt(route.query.pageId, 10);
  }
  
  // 2. 从路由 meta 获取（动态路由方式）
  if (route.meta?.pageId) {
    return parseInt(route.meta.pageId, 10);
  }
  
  // 3. 从props获取
  if (props.pageId) {
    return parseInt(props.pageId, 10);
  }
  
  return null;
};

/**
 * 从路由或props获取页面编码
 * 优先级：路由参数 > 路由查询参数 > 路由meta > props
 */
const getPageCodeFromRoute = () => {
  // 1. 优先从路由参数获取
  if (route.params.pageCode) {
    return route.params.pageCode;
  }
  
  // 2. 从路由查询参数获取
  if (route.query.pageCode) {
    return route.query.pageCode;
  }
  
  // 3. 从路由 meta 获取（动态路由方式）
  if (route.meta?.pageCode) {
    return route.meta.pageCode;
  }
  
  // 4. 从props获取
  if (props.pageCode) {
    return props.pageCode;
  }
  
  return null;
};

/**
 * 获取组件定义
 */
const getComponent = (code) => {
  if (!code) return null;

  // 1. 检查是否是基础 naive-ui 组件
  if (code === "NCard") return NCard;

  // 2. 从注册表查找
  const compDef = componentRegistry.value[code];
  if (!compDef) {
    return null;
  }

  // 3. 解析组件路径
  let path = compDef.vue_component;
  if (!path) return null;

  // 规范化路径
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

/**
 * 解析组件属性（支持数据绑定表达式）
 */
const resolveProps = (props) => {
  if (!props) return {};
  
  const resolved = {};
  for (const [key, value] of Object.entries(props)) {
    // 简单的表达式解析（后续可扩展）
    if (typeof value === 'string' && value.startsWith('{{') && value.endsWith('}}')) {
      // 表达式绑定，暂时返回原值
      // TODO: 实现完整的表达式解析
      resolved[key] = value;
    } else {
      resolved[key] = value;
    }
  }
  return resolved;
};

/**
 * 获取组件注册表
 */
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
  } catch (err) {
    console.error("Failed to load components:", err);
  }
};

/**
 * 获取页面配置
 */
const fetchConfig = async () => {
  const pageId = getPageIdFromRoute();
  const pageCode = getPageCodeFromRoute();
  
  console.log('DynamicPageRenderer: Fetching config', { pageId, pageCode, route: route.path });
  
  if (!pageId && !pageCode) {
    error.value = true;
    errorTitle.value = "参数错误";
    errorMessage.value = "缺少页面ID或页面编码参数";
    return;
  }

  loading.value = true;
  error.value = false;
  
  try {
    let res;
    
    if (pageId) {
      // 通过ID获取
      res = await getPageConfig(pageId);
    } else {
      // 通过编码获取
      res = await getPageConfigByCode(pageCode);
    }
    
    if (res.code === 200 && res.data) {
      pageConfig.value = res.data;
      
      // 检查页面是否已发布（如果是通过菜单访问的动态页面）
      if (pageId && !res.data.is_published) {
        console.warn(`Page ${pageId} is not published yet`);
      }
      
      console.log('DynamicPageRenderer: Page config loaded', { 
        pageId: res.data.id, 
        pageName: res.data.page_name,
        isPublished: res.data.is_published 
      });
    } else {
      throw new Error(res.message || "获取页面配置失败");
    }
  } catch (err) {
    console.error("Failed to load page config:", err);
    error.value = true;
    errorTitle.value = "加载失败";
    errorMessage.value = err.message || "无法加载页面配置";
  } finally {
    loading.value = false;
  }
};

/**
 * 重新加载
 */
const retryLoad = async () => {
  await fetchComponents();
  await fetchConfig();
};

// 监听路由变化，重新加载页面
watch(
  () => [route.query.pageId, route.params.pageCode, route.meta?.pageId],
  () => {
    fetchConfig();
  }
);

onMounted(async () => {
  await fetchComponents();
  await fetchConfig();
});
</script>

<style scoped>
.dynamic-page-renderer {
  padding: 16px;
  min-height: 100%;
  background-color: var(--n-color);
}

.page-header {
  margin-bottom: 16px;
}

.page-header h2 {
  margin: 0;
  font-size: 1.25rem;
  font-weight: 600;
  color: var(--n-text-color);
}

.page-header p {
  margin: 4px 0 0;
  font-size: 0.875rem;
  color: var(--n-text-color-3);
}
</style>
