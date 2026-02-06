<template>
  <n-drawer v-model:show="showDrawer" :width="400" placement="right">
    <n-drawer-content title="主题配置" closable>
      <template #header>
        <div class="flex items-center gap-2">
          <n-icon size="20"><ColorPaletteIcon /></n-icon>
          <span>主题配置</span>
        </div>
      </template>

      <div class="theme-config-content">
        <!-- 主题模式切换 -->
        <div class="config-section">
          <div class="section-title">主题模式</div>
          <div class="flex gap-3">
            <div
              v-for="mode in themeModes"
              :key="mode.value"
              class="mode-card"
              :class="{ active: themeConfig.mode === mode.value }"
              @click="themeConfig.mode = mode.value"
            >
              <div class="mode-preview" :class="mode.value">
                <div class="preview-header"></div>
                <div class="preview-sidebar"></div>
                <div class="preview-content"></div>
              </div>
              <span class="mode-label">{{ mode.label }}</span>
            </div>
          </div>
        </div>

        <!-- 主题色配置 -->
        <div class="config-section">
          <div class="section-title">主题色</div>
          <div class="color-presets">
            <div
              v-for="color in presetColors"
              :key="color.value"
              class="color-preset"
              :class="{ active: themeConfig.primaryColor === color.value }"
              :style="{ backgroundColor: color.value }"
              @click="themeConfig.primaryColor = color.value"
            >
              <n-icon v-if="themeConfig.primaryColor === color.value" color="#fff" size="14">
                <CheckmarkIcon />
              </n-icon>
            </div>
            <n-popover trigger="click" placement="bottom">
              <template #trigger>
                <div class="color-preset custom" :style="{ backgroundColor: themeConfig.primaryColor }">
                  <n-icon size="14"><AddIcon /></n-icon>
                </div>
              </template>
              <n-color-picker
                v-model:value="themeConfig.primaryColor"
                :show-alpha="false"
                :modes="['hex']"
              />
            </n-popover>
          </div>
        </div>

        <!-- 圆角配置 -->
        <div class="config-section">
          <div class="section-title">圆角大小</div>
          <n-slider
            v-model:value="themeConfig.borderRadius"
            :min="0"
            :max="24"
            :step="2"
            :marks="{ 0: '0', 8: '8', 16: '16', 24: '24' }"
          />
          <div class="mt-3 flex gap-2">
            <div
              v-for="radius in radiusPresets"
              :key="radius.value"
              class="radius-preview"
              :class="{ active: themeConfig.borderRadius === radius.value }"
              :style="{ borderRadius: `${radius.value}px` }"
              @click="themeConfig.borderRadius = radius.value"
            >
              {{ radius.label }}
            </div>
          </div>
        </div>

        <!-- 字体配置 -->
        <div class="config-section">
          <div class="section-title">字体设置</div>
          <n-form-item label="字体族" :show-feedback="false">
            <n-select
              v-model:value="themeConfig.fontFamily"
              :options="fontFamilyOptions"
              size="small"
            />
          </n-form-item>
          <n-form-item label="基础字号" :show-feedback="false" class="mt-2">
            <n-input-number
              v-model:value="themeConfig.fontSize"
              :min="12"
              :max="18"
              size="small"
            >
              <template #suffix>px</template>
            </n-input-number>
          </n-form-item>
        </div>

        <!-- 间距配置 -->
        <div class="config-section">
          <div class="section-title">间距设置</div>
          <n-form-item label="组件间距" :show-feedback="false">
            <n-select
              v-model:value="themeConfig.spacing"
              :options="spacingOptions"
              size="small"
            />
          </n-form-item>
        </div>

        <!-- 阴影配置 -->
        <div class="config-section">
          <div class="section-title">阴影效果</div>
          <div class="shadow-presets">
            <div
              v-for="shadow in shadowPresets"
              :key="shadow.value"
              class="shadow-preview"
              :class="{ active: themeConfig.shadow === shadow.value }"
              :style="{ boxShadow: shadow.style }"
              @click="themeConfig.shadow = shadow.value"
            >
              {{ shadow.label }}
            </div>
          </div>
        </div>

        <!-- 预览区域 -->
        <div class="config-section">
          <div class="section-title">效果预览</div>
          <div class="theme-preview" :style="previewStyle">
            <div class="preview-card" :style="cardStyle">
              <div class="preview-card-header">卡片标题</div>
              <div class="preview-card-content">
                <n-button :color="themeConfig.primaryColor" size="small">主要按钮</n-button>
                <n-button size="small">次要按钮</n-button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <template #footer>
        <div class="flex justify-between w-full">
          <n-button @click="resetTheme">
            <template #icon><n-icon><RefreshIcon /></n-icon></template>
            重置
          </n-button>
          <div class="flex gap-2">
            <n-button @click="showDrawer = false">取消</n-button>
            <n-button type="primary" @click="applyTheme">
              <template #icon><n-icon><CheckmarkIcon /></n-icon></template>
              应用
            </n-button>
          </div>
        </div>
      </template>
    </n-drawer-content>
  </n-drawer>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue';
import {
  NDrawer,
  NDrawerContent,
  NButton,
  NIcon,
  NSlider,
  NSelect,
  NFormItem,
  NInputNumber,
  NColorPicker,
  NPopover,
} from 'naive-ui';
import {
  ColorPaletteOutline as ColorPaletteIcon,
  Checkmark as CheckmarkIcon,
  Add as AddIcon,
  RefreshOutline as RefreshIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  pageTheme: {
    type: Object,
    default: () => ({}),
  },
});

const emit = defineEmits(['update:pageTheme', 'apply']);

const showDrawer = ref(false);

// 默认主题配置
const defaultTheme = {
  mode: 'light',
  primaryColor: '#2080f0',
  borderRadius: 8,
  fontFamily: 'system',
  fontSize: 14,
  spacing: 'medium',
  shadow: 'medium',
};

// 当前主题配置
const themeConfig = reactive({ ...defaultTheme });

// 主题模式选项
const themeModes = [
  { value: 'light', label: '浅色' },
  { value: 'dark', label: '深色' },
  { value: 'auto', label: '跟随系统' },
];

// 预设颜色
const presetColors = [
  { value: '#2080f0', label: '默认蓝' },
  { value: '#18a058', label: '绿色' },
  { value: '#f0a020', label: '橙色' },
  { value: '#d03050', label: '红色' },
  { value: '#8b5cf6', label: '紫色' },
  { value: '#06b6d4', label: '青色' },
  { value: '#ec4899', label: '粉色' },
  { value: '#64748b', label: '灰色' },
];

// 圆角预设
const radiusPresets = [
  { value: 0, label: '直角' },
  { value: 4, label: '小' },
  { value: 8, label: '中' },
  { value: 16, label: '大' },
];

// 字体选项
const fontFamilyOptions = [
  { value: 'system', label: '系统默认' },
  { value: 'inter', label: 'Inter' },
  { value: 'roboto', label: 'Roboto' },
  { value: 'noto-sans', label: 'Noto Sans SC' },
];

// 间距选项
const spacingOptions = [
  { value: 'compact', label: '紧凑' },
  { value: 'medium', label: '适中' },
  { value: 'loose', label: '宽松' },
];

// 阴影预设
const shadowPresets = [
  { value: 'none', label: '无', style: 'none' },
  { value: 'small', label: '小', style: '0 1px 2px rgba(0,0,0,0.1)' },
  { value: 'medium', label: '中', style: '0 4px 6px rgba(0,0,0,0.1)' },
  { value: 'large', label: '大', style: '0 10px 15px rgba(0,0,0,0.1)' },
];

// 预览样式
const previewStyle = computed(() => ({
  backgroundColor: themeConfig.mode === 'dark' ? '#1f1f1f' : '#f5f5f5',
  padding: '16px',
  borderRadius: '8px',
}));

// 卡片样式
const cardStyle = computed(() => {
  const shadowConfig = shadowPresets.find(s => s.value === themeConfig.shadow);
  return {
    backgroundColor: themeConfig.mode === 'dark' ? '#2d2d2d' : '#ffffff',
    color: themeConfig.mode === 'dark' ? '#ffffff' : '#333333',
    borderRadius: `${themeConfig.borderRadius}px`,
    boxShadow: shadowConfig?.style || 'none',
    padding: themeConfig.spacing === 'compact' ? '12px' : themeConfig.spacing === 'loose' ? '24px' : '16px',
    fontSize: `${themeConfig.fontSize}px`,
  };
});

// 重置主题
const resetTheme = () => {
  Object.assign(themeConfig, defaultTheme);
};

// 应用主题
const applyTheme = () => {
  emit('apply', { ...themeConfig });
  showDrawer.value = false;
};

// 打开面板
const open = (currentTheme = {}) => {
  Object.assign(themeConfig, defaultTheme, currentTheme);
  showDrawer.value = true;
};

// 监听外部主题变化
watch(
  () => props.pageTheme,
  (newTheme) => {
    if (newTheme && Object.keys(newTheme).length > 0) {
      Object.assign(themeConfig, newTheme);
    }
  },
  { immediate: true, deep: true }
);

defineExpose({ open });
</script>

<style scoped>
.theme-config-content {
  padding: 0 4px;
}

.config-section {
  margin-bottom: 24px;
}

.section-title {
  font-size: 13px;
  font-weight: 600;
  color: #333;
  margin-bottom: 12px;
}

/* 主题模式卡片 */
.mode-card {
  flex: 1;
  cursor: pointer;
  border: 2px solid #e5e5e5;
  border-radius: 8px;
  padding: 8px;
  transition: all 0.2s;
}

.mode-card:hover {
  border-color: #c0c0c0;
}

.mode-card.active {
  border-color: var(--primary-color, #2080f0);
}

.mode-preview {
  width: 100%;
  height: 60px;
  border-radius: 4px;
  position: relative;
  overflow: hidden;
}

.mode-preview.light {
  background: #f5f5f5;
}

.mode-preview.light .preview-header {
  background: #fff;
  height: 12px;
  border-bottom: 1px solid #e5e5e5;
}

.mode-preview.light .preview-sidebar {
  position: absolute;
  left: 0;
  top: 12px;
  width: 20px;
  height: 100%;
  background: #fff;
  border-right: 1px solid #e5e5e5;
}

.mode-preview.light .preview-content {
  position: absolute;
  right: 8px;
  top: 20px;
  width: 40px;
  height: 24px;
  background: #fff;
  border-radius: 2px;
}

.mode-preview.dark {
  background: #1f1f1f;
}

.mode-preview.dark .preview-header {
  background: #2d2d2d;
  height: 12px;
  border-bottom: 1px solid #3d3d3d;
}

.mode-preview.dark .preview-sidebar {
  position: absolute;
  left: 0;
  top: 12px;
  width: 20px;
  height: 100%;
  background: #2d2d2d;
  border-right: 1px solid #3d3d3d;
}

.mode-preview.dark .preview-content {
  position: absolute;
  right: 8px;
  top: 20px;
  width: 40px;
  height: 24px;
  background: #2d2d2d;
  border-radius: 2px;
}

.mode-preview.auto {
  background: linear-gradient(135deg, #f5f5f5 50%, #1f1f1f 50%);
}

.mode-label {
  display: block;
  text-align: center;
  font-size: 12px;
  color: #666;
  margin-top: 6px;
}

/* 颜色预设 */
.color-presets {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.color-preset {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.color-preset:hover {
  transform: scale(1.1);
}

.color-preset.active {
  border-color: #333;
  box-shadow: 0 0 0 2px rgba(0,0,0,0.1);
}

.color-preset.custom {
  border: 2px dashed #ccc;
  background: #f5f5f5 !important;
  color: #999;
}

/* 圆角预览 */
.radius-preview {
  flex: 1;
  height: 40px;
  background: #e5e5e5;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #666;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.radius-preview:hover {
  background: #d5d5d5;
}

.radius-preview.active {
  background: var(--primary-color, #2080f0);
  color: #fff;
  border-color: var(--primary-color, #2080f0);
}

/* 阴影预设 */
.shadow-presets {
  display: flex;
  gap: 8px;
}

.shadow-preview {
  flex: 1;
  height: 48px;
  background: #fff;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  color: #666;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.shadow-preview:hover {
  border-color: #e5e5e5;
}

.shadow-preview.active {
  border-color: var(--primary-color, #2080f0);
  color: var(--primary-color, #2080f0);
}

/* 预览卡片 */
.preview-card {
  transition: all 0.3s;
}

.preview-card-header {
  font-weight: 600;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(0,0,0,0.1);
}

.preview-card-content {
  display: flex;
  gap: 8px;
}
</style>
