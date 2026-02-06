<template>
  <n-modal
    v-model:show="showModal"
    preset="card"
    title="页面预览"
    style="width: 95vw; max-width: 1600px"
    :bordered="false"
    class="preview-modal"
  >
    <div class="preview-container">
      <!-- 工具栏 -->
      <div class="preview-toolbar mb-4 flex items-center justify-between flex-wrap gap-3">
        <!-- 左侧：设备选择 -->
        <div class="flex items-center gap-4 flex-wrap">
          <div class="flex items-center gap-2">
            <span class="text-sm text-gray-500 whitespace-nowrap">设备：</span>
            <n-button-group size="small">
              <n-tooltip v-for="device in presetDevices" :key="device.key" trigger="hover">
                <template #trigger>
                  <n-button
                    :type="selectedDevice === device.key ? 'primary' : 'default'"
                    @click="selectDevice(device.key)"
                  >
                    <template #icon>
                      <n-icon><component :is="device.icon" /></n-icon>
                    </template>
                  </n-button>
                </template>
                {{ device.label }} ({{ device.width }}×{{ device.height }})
              </n-tooltip>
            </n-button-group>
          </div>

          <!-- 自定义尺寸 -->
          <div class="flex items-center gap-2">
            <n-tooltip trigger="hover">
              <template #trigger>
                <n-button
                  size="small"
                  :type="selectedDevice === 'custom' ? 'primary' : 'default'"
                  @click="selectedDevice = 'custom'"
                >
                  <template #icon>
                    <n-icon><ResizeIcon /></n-icon>
                  </template>
                </n-button>
              </template>
              自定义尺寸
            </n-tooltip>
            <template v-if="selectedDevice === 'custom'">
              <n-input-number
                v-model:value="customWidth"
                size="small"
                :min="320"
                :max="2560"
                :step="10"
                style="width: 100px"
                placeholder="宽度"
              >
                <template #suffix>px</template>
              </n-input-number>
              <span class="text-gray-400">×</span>
              <n-input-number
                v-model:value="customHeight"
                size="small"
                :min="480"
                :max="1600"
                :step="10"
                style="width: 100px"
                placeholder="高度"
              >
                <template #suffix>px</template>
              </n-input-number>
            </template>
          </div>

          <!-- 方向切换 -->
          <n-tooltip trigger="hover">
            <template #trigger>
              <n-button
                size="small"
                :disabled="selectedDevice === 'desktop' || selectedDevice === 'custom'"
                @click="toggleOrientation"
              >
                <template #icon>
                  <n-icon><RotateIcon /></n-icon>
                </template>
              </n-button>
            </template>
            {{ isLandscape ? '切换为竖屏' : '切换为横屏' }}
          </n-tooltip>
        </div>

        <!-- 右侧：操作按钮 -->
        <div class="flex items-center gap-2">
          <!-- 缩放控制 -->
          <div class="flex items-center gap-1 bg-gray-100 rounded px-2 py-1">
            <n-button text size="tiny" @click="zoomOut" :disabled="zoom <= 50">
              <n-icon size="14"><RemoveIcon /></n-icon>
            </n-button>
            <span class="text-xs text-gray-600 w-10 text-center">{{ zoom }}%</span>
            <n-button text size="tiny" @click="zoomIn" :disabled="zoom >= 150">
              <n-icon size="14"><AddIcon /></n-icon>
            </n-button>
            <n-button text size="tiny" @click="resetZoom" class="ml-1">
              <n-icon size="14"><ContractIcon /></n-icon>
            </n-button>
          </div>

          <n-divider vertical />

          <!-- 预览模式切换 -->
          <n-button-group size="small">
            <n-tooltip trigger="hover">
              <template #trigger>
                <n-button
                  :type="previewMode === 'current' ? 'primary' : 'default'"
                  @click="previewMode = 'current'"
                >
                  当前编辑
                </n-button>
              </template>
              预览当前编辑状态（包含未保存的更改）
            </n-tooltip>
            <n-tooltip trigger="hover">
              <template #trigger>
                <n-button
                  :type="previewMode === 'saved' ? 'primary' : 'default'"
                  @click="switchToSavedMode"
                >
                  已保存
                </n-button>
              </template>
              预览数据库中已保存的版本
            </n-tooltip>
          </n-button-group>

          <n-button size="small" @click="openInNewTab" :disabled="previewMode === 'current'">
            <template #icon>
              <n-icon><OpenOutlineIcon /></n-icon>
            </template>
            新窗口
          </n-button>
        </div>
      </div>

      <!-- 预览模式提示 -->
      <div class="mb-3 flex items-center justify-center gap-4">
        <n-tag v-if="previewMode === 'current'" type="warning" size="small">
          <template #icon><n-icon><AlertIcon /></n-icon></template>
          预览当前编辑状态（未保存的更改）
        </n-tag>
        <n-tag v-else type="success" size="small">
          <template #icon><n-icon><CheckmarkIcon /></n-icon></template>
          预览已保存版本
        </n-tag>
      </div>

      <!-- 当前尺寸显示 -->
      <div class="mb-3 flex items-center justify-center gap-4 text-xs text-gray-500">
        <span>
          <n-icon class="mr-1"><ExpandIcon /></n-icon>
          {{ currentWidth }} × {{ currentHeight }}
        </span>
        <span v-if="currentDeviceInfo">
          <n-icon class="mr-1"><component :is="currentDeviceInfo.icon" /></n-icon>
          {{ currentDeviceInfo.label }}
        </span>
        <span v-if="isLandscape && selectedDevice !== 'desktop' && selectedDevice !== 'custom'">
          <n-tag size="tiny" type="info">横屏</n-tag>
        </span>
      </div>

      <!-- 预览区域 -->
      <div class="preview-frame-wrapper flex justify-center items-start overflow-auto">
        <div
          class="preview-frame overflow-hidden rounded-lg bg-white shadow-xl transition-all duration-300"
          :class="frameClass"
          :style="frameStyle"
        >
          <!-- 设备外框装饰 -->
          <div v-if="showDeviceFrame" class="device-frame" :class="deviceFrameClass">
            <!-- 顶部摄像头/听筒 -->
            <div v-if="selectedDevice === 'mobile' || selectedDevice === 'tablet'" class="device-notch">
              <div class="notch-camera"></div>
              <div v-if="selectedDevice === 'mobile'" class="notch-speaker"></div>
            </div>
          </div>

          <!-- 浏览器标题栏 -->
          <div class="preview-header flex items-center border-b bg-gray-100 px-3 py-2 space-x-2">
            <div class="flex space-x-1.5">
              <div class="h-3 w-3 rounded-full bg-red-400"></div>
              <div class="h-3 w-3 rounded-full bg-yellow-400"></div>
              <div class="h-3 w-3 rounded-full bg-green-400"></div>
            </div>
            <div class="flex-1 mx-4">
              <div class="bg-white rounded-md px-3 py-1 text-xs text-gray-500 truncate border">
                {{ previewMode === 'current' ? '当前编辑预览' : previewUrl }}
              </div>
            </div>
          </div>

          <!-- 预览内容 - 当前编辑模式 -->
          <div
            v-if="previewMode === 'current'"
            class="preview-content overflow-auto bg-white p-4"
            :style="{ height: contentHeight }"
          >
            <!-- 直接渲染当前布局 -->
            <div v-if="currentLayout && currentLayout.rows && currentLayout.rows.length > 0" class="live-preview">
              <n-grid x-gap="12" y-gap="12" :cols="24">
                <template v-for="(row, rowIndex) in currentLayout.rows" :key="rowIndex">
                  <n-gi
                    v-for="(col, colIndex) in row.cols"
                    :key="`${rowIndex}-${colIndex}`"
                    :span="col.span || 24"
                  >
                    <div class="preview-component-wrapper">
                      <ComponentPreviewRenderer
                        v-if="col.component"
                        :component-type="col.component"
                        :props="col.props"
                        :preview-mode="true"
                      />
                      <div v-else class="empty-slot h-32 border-2 border-dashed border-gray-200 rounded-lg flex items-center justify-center text-gray-400">
                        <span class="text-sm">空列</span>
                      </div>
                    </div>
                  </n-gi>
                </template>
              </n-grid>
            </div>
            <n-empty v-else description="暂无内容" class="py-12">
              <template #extra>
                <span class="text-gray-400 text-sm">请先在画布中添加组件</span>
              </template>
            </n-empty>
          </div>

          <!-- 预览内容 - 已保存模式（使用 iframe） -->
          <div
            v-else
            class="preview-content overflow-auto bg-white"
            :style="{ height: contentHeight }"
          >
            <iframe
              ref="previewFrame"
              :src="previewUrl"
              class="h-full w-full border-0"
              :style="iframeStyle"
              sandbox="allow-scripts allow-same-origin allow-forms"
            ></iframe>
          </div>

          <!-- 设备底部装饰 -->
          <div v-if="showDeviceFrame && selectedDevice === 'mobile'" class="device-home-button">
            <div class="home-indicator"></div>
          </div>
        </div>
      </div>

      <!-- 响应式断点指示器 -->
      <div class="mt-4 flex items-center justify-center gap-2">
        <span class="text-xs text-gray-400">响应式断点：</span>
        <n-tag
          v-for="bp in breakpoints"
          :key="bp.name"
          size="tiny"
          :type="isBreakpointActive(bp) ? 'primary' : 'default'"
          :bordered="!isBreakpointActive(bp)"
        >
          {{ bp.name }} ({{ bp.min }}{{ bp.max ? `-${bp.max}` : '+' }}px)
        </n-tag>
      </div>
    </div>
  </n-modal>
</template>

<script setup>
import { ref, computed, nextTick } from "vue";
import {
  NModal,
  NButton,
  NButtonGroup,
  NIcon,
  NTooltip,
  NInputNumber,
  NDivider,
  NTag,
  NGrid,
  NGi,
  NEmpty,
} from "naive-ui";
import {
  DesktopOutline as DesktopIcon,
  TabletPortraitOutline as TabletIcon,
  PhonePortraitOutline as PhoneMobileIcon,
  OpenOutline as OpenOutlineIcon,
  ResizeOutline as ResizeIcon,
  SyncOutline as RotateIcon,
  Remove as RemoveIcon,
  Add as AddIcon,
  Contract as ContractIcon,
  ExpandOutline as ExpandIcon,
  LaptopOutline as LaptopIcon,
  AlertCircleOutline as AlertIcon,
  CheckmarkCircleOutline as CheckmarkIcon,
} from "@vicons/ionicons5";
import ComponentPreviewRenderer from "./ComponentPreviewRenderer.vue";

const props = defineProps({
  pageInfo: {
    type: Object,
    default: () => ({}),
  },
  // 当前编辑的布局数据
  layout: {
    type: Object,
    default: () => ({ rows: [] }),
  },
});

const showModal = ref(false);
const selectedDevice = ref("desktop");
const isLandscape = ref(false);
const zoom = ref(100);
const customWidth = ref(1024);
const customHeight = ref(768);
const previewFrame = ref(null);
const showDeviceFrame = ref(true);
const previewMode = ref("current"); // 'current' | 'saved'

// 当前布局数据
const currentLayout = ref({ rows: [] });

// 预设设备配置
const presetDevices = [
  { key: "desktop", label: "桌面", width: 1920, height: 1080, icon: DesktopIcon },
  { key: "laptop", label: "笔记本", width: 1366, height: 768, icon: LaptopIcon },
  { key: "tablet", label: "iPad", width: 768, height: 1024, icon: TabletIcon },
  { key: "mobile", label: "iPhone", width: 375, height: 812, icon: PhoneMobileIcon },
];

// 响应式断点
const breakpoints = [
  { name: "xs", min: 0, max: 576 },
  { name: "sm", min: 576, max: 768 },
  { name: "md", min: 768, max: 992 },
  { name: "lg", min: 992, max: 1200 },
  { name: "xl", min: 1200, max: 1400 },
  { name: "xxl", min: 1400, max: null },
];

// 当前设备信息
const currentDeviceInfo = computed(() => {
  return presetDevices.find((d) => d.key === selectedDevice.value);
});

// 当前宽度
const currentWidth = computed(() => {
  if (selectedDevice.value === "custom") {
    return customWidth.value;
  }
  const device = currentDeviceInfo.value;
  if (!device) return customWidth.value;
  return isLandscape.value ? device.height : device.width;
});

// 当前高度
const currentHeight = computed(() => {
  if (selectedDevice.value === "custom") {
    return customHeight.value;
  }
  const device = currentDeviceInfo.value;
  if (!device) return customHeight.value;
  return isLandscape.value ? device.width : device.height;
});

// 框架样式类
const frameClass = computed(() => {
  const classes = [];
  if (selectedDevice.value === "mobile") {
    classes.push("device-mobile");
  } else if (selectedDevice.value === "tablet") {
    classes.push("device-tablet");
  } else {
    classes.push("device-desktop");
  }
  if (isLandscape.value && selectedDevice.value !== "desktop" && selectedDevice.value !== "custom") {
    classes.push("landscape");
  }
  return classes;
});

// 设备外框样式类
const deviceFrameClass = computed(() => {
  return {
    "frame-mobile": selectedDevice.value === "mobile",
    "frame-tablet": selectedDevice.value === "tablet",
  };
});

// 框架样式
const frameStyle = computed(() => {
  const scale = zoom.value / 100;
  const width = currentWidth.value;
  
  return {
    width: `${width}px`,
    maxWidth: "100%",
    transform: `scale(${scale})`,
    transformOrigin: "top center",
  };
});

// 内容高度
const contentHeight = computed(() => {
  let headerHeight = 44;
  if (selectedDevice.value === "mobile") {
    headerHeight += 40;
  }
  return `${currentHeight.value - headerHeight}px`;
});

// iframe样式
const iframeStyle = computed(() => {
  return {
    minHeight: contentHeight.value,
  };
});

// 预览URL
const previewUrl = computed(() => {
  const code = props.pageInfo.page_code;
  if (!code) return "about:blank";
  return `#/app-design/page-design/preview/${code}`;
});

// 检查断点是否激活
const isBreakpointActive = (bp) => {
  const width = currentWidth.value;
  if (bp.max === null) {
    return width >= bp.min;
  }
  return width >= bp.min && width < bp.max;
};

// 选择设备
const selectDevice = (key) => {
  selectedDevice.value = key;
  if (key === "desktop" || key === "laptop") {
    isLandscape.value = false;
  }
};

// 切换方向
const toggleOrientation = () => {
  isLandscape.value = !isLandscape.value;
};

// 缩放控制
const zoomIn = () => {
  zoom.value = Math.min(150, zoom.value + 10);
};

const zoomOut = () => {
  zoom.value = Math.max(50, zoom.value - 10);
};

const resetZoom = () => {
  zoom.value = 100;
};

// 切换到已保存模式
const switchToSavedMode = () => {
  previewMode.value = "saved";
  nextTick(() => {
    if (previewFrame.value) {
      previewFrame.value.src = previewUrl.value;
    }
  });
};

// 新窗口打开
const openInNewTab = () => {
  const code = props.pageInfo.page_code;
  if (code) {
    window.open(`/#/app-design/page-design/preview/${code}`, "_blank");
  }
};

// 打开弹窗
const open = (layoutData) => {
  // 接收当前布局数据
  if (layoutData) {
    currentLayout.value = JSON.parse(JSON.stringify(layoutData));
  } else if (props.layout) {
    currentLayout.value = JSON.parse(JSON.stringify(props.layout));
  }
  
  // 默认使用当前编辑模式
  previewMode.value = "current";
  showModal.value = true;
};

defineExpose({ open });
</script>


<style scoped>
.preview-modal :deep(.n-card__content) {
  padding: 16px;
}

.preview-modal :deep(.n-card-header) {
  padding: 12px 16px;
  border-bottom: 1px solid #eee;
}

.preview-frame-wrapper {
  min-height: 500px;
  max-height: calc(100vh - 350px);
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 24px;
  overflow: auto;
}

.preview-frame {
  transition: all 0.3s ease;
  position: relative;
}

/* 桌面设备样式 */
.device-desktop {
  border: 2px solid #374151;
  border-radius: 8px;
}

/* 平板设备样式 */
.device-tablet {
  border: 12px solid #1f2937;
  border-radius: 24px;
}

/* 手机设备样式 */
.device-mobile {
  border: 8px solid #111827;
  border-radius: 32px;
}

/* 横屏模式 */
.landscape {
  box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.3);
}

/* 设备外框装饰 */
.device-frame {
  position: absolute;
  pointer-events: none;
}

.device-notch {
  position: absolute;
  top: -4px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 8px;
  z-index: 10;
}

.notch-camera {
  width: 8px;
  height: 8px;
  background: #374151;
  border-radius: 50%;
}

.notch-speaker {
  width: 40px;
  height: 4px;
  background: #374151;
  border-radius: 2px;
}

.device-home-button {
  position: absolute;
  bottom: -20px;
  left: 50%;
  transform: translateX(-50%);
  padding: 8px 0;
}

.home-indicator {
  width: 100px;
  height: 4px;
  background: #374151;
  border-radius: 2px;
}

.preview-header {
  height: 36px;
  flex-shrink: 0;
  background: linear-gradient(to bottom, #f9fafb, #f3f4f6);
}

.preview-content {
  background: white;
}

.live-preview {
  min-height: 200px;
}

.preview-component-wrapper {
  min-height: 100px;
}

.empty-slot {
  background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%);
}

/* 响应式断点标签 */
.n-tag {
  transition: all 0.2s ease;
}
</style>
