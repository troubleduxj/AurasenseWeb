<template>
  <div class="system-management-page theme-management-page">
    <div class="page-header">
      <div class="header-left">
        <h1 class="page-title">
          <the-icon icon="material-symbols:colorize" size="28" />
          主题管理
        </h1>
        <p class="page-description">自定义系统主题、配色方案及视觉风格</p>
      </div>
      <div class="header-actions">
        <n-button type="default" @click="resetToDefault" class="action-btn">
          <template #icon>
            <the-icon icon="material-symbols:restart-alt" size="18" />
          </template>
          恢复默认
        </n-button>
        <n-button type="primary" @click="exportTheme" class="action-btn">
          <template #icon>
            <the-icon icon="material-symbols:download" size="18" />
          </template>
          导出主题
        </n-button>
        <n-button type="info" @click="importTheme" class="action-btn">
          <template #icon>
            <the-icon icon="material-symbols:upload" size="18" />
          </template>
          导入主题
        </n-button>
      </div>
    </div>

    <div class="page-content">
      <n-tabs type="line" animated class="theme-tabs">
        <!-- 预设主题 -->
        <n-tab-pane name="presets" tab="预设主题">
          <div class="section-header">
            <h2 class="section-title">
              <the-icon icon="material-symbols:palette" size="20" />
              选择主题预设
            </h2>
            <p class="section-desc">点击应用快速切换系统配色方案</p>
          </div>
          
          <div class="presets-grid">
            <div
              v-for="preset in themePresets"
              :key="preset.key"
              class="preset-card"
              :class="{ active: currentPreset?.key === preset.key }"
              @click="applyPreset(preset.key)"
            >
              <div class="preset-preview" :style="getPresetPreviewStyle(preset)">
                <div class="preview-header"></div>
                <div class="preview-content">
                  <div class="preview-button"></div>
                  <div class="preview-text"></div>
                </div>
              </div>
              <div class="preset-info">
                <div class="preset-name">{{ preset.name }}</div>
                <div class="preset-description">{{ preset.description }}</div>
                <div class="preset-tags">
                  <n-tag v-if="preset.isDefault" type="success" size="small">默认</n-tag>
                  <n-tag v-if="preset.category" :type="getCategoryType(preset.category)" size="small">{{ preset.category }}</n-tag>
                </div>
              </div>
              <div class="preset-actions">
                <n-button
                  v-if="currentPreset?.key === preset.key"
                  type="success"
                  size="small"
                  class="apply-btn"
                  disabled
                >
                  <template #icon>
                    <the-icon icon="material-symbols:check" size="14" />
                  </template>
                  已应用
                </n-button>
                <n-button
                  v-else
                  type="primary"
                  size="small"
                  :loading="applyingPreset === preset.key"
                  class="apply-btn"
                  @click.stop="applyPreset(preset.key)"
                >
                  应用
                </n-button>
              </div>
            </div>
          </div>
        </n-tab-pane>

        <!-- 自定义颜色 -->
        <n-tab-pane name="colors" tab="自定义颜色">
          <div class="section-header">
            <h2 class="section-title">
              <the-icon icon="material-symbols:format-color-fill" size="20" />
              自定义颜色
            </h2>
            <p class="section-desc">调整系统主色调和辅助颜色</p>
          </div>

          <div class="color-settings">
            <div class="color-group">
              <h3 class="group-title">主色调</h3>
              <div class="color-grid">
                <div class="color-item">
                  <label>主题色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.primary"
                      :show-alpha="false"
                      @update:value="updatePrimaryColor"
                    />
                    <span class="color-value">{{ customColors.primary }}</span>
                  </div>
                </div>
                <div class="color-item">
                  <label>成功色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.success"
                      :show-alpha="false"
                      @update:value="updateSemanticColor('success', $event)"
                    />
                    <span class="color-value">{{ customColors.success }}</span>
                  </div>
                </div>
                <div class="color-item">
                  <label>警告色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.warning"
                      :show-alpha="false"
                      @update:value="updateSemanticColor('warning', $event)"
                    />
                    <span class="color-value">{{ customColors.warning }}</span>
                  </div>
                </div>
                <div class="color-item">
                  <label>错误色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.error"
                      :show-alpha="false"
                      @update:value="updateSemanticColor('error', $event)"
                    />
                    <span class="color-value">{{ customColors.error }}</span>
                  </div>
                </div>
                <div class="color-item">
                  <label>信息色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.info"
                      :show-alpha="false"
                      @update:value="updateSemanticColor('info', $event)"
                    />
                    <span class="color-value">{{ customColors.info }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="color-group">
              <h3 class="group-title">中性色</h3>
              <div class="color-grid">
                <div class="color-item">
                  <label>文字主色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.textPrimary"
                      :show-alpha="false"
                      @update:value="updateNeutralColor('textPrimary', $event)"
                    />
                    <span class="color-value">{{ customColors.textPrimary }}</span>
                  </div>
                </div>
                <div class="color-item">
                  <label>背景色</label>
                  <div class="color-picker-wrapper">
                    <n-color-picker
                      v-model:value="customColors.background"
                      :show-alpha="false"
                      @update:value="updateNeutralColor('background', $event)"
                    />
                    <span class="color-value">{{ customColors.background }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </n-tab-pane>

        <!-- 显示设置 -->
        <n-tab-pane name="display" tab="显示设置">
          <div class="section-header">
            <h2 class="section-title">
              <the-icon icon="material-symbols:display-settings" size="20" />
              显示设置
            </h2>
            <p class="section-desc">调整系统显示模式和视觉参数</p>
          </div>

          <div class="display-settings">
            <div class="setting-group">
              <h3 class="group-title">主题模式</h3>
              <div class="mode-selector">
                <div
                  class="mode-option"
                  :class="{ active: themeMode === 'light' }"
                  @click="setThemeMode('light')"
                >
                  <the-icon icon="material-symbols:light-mode" size="32" />
                  <span>亮色模式</span>
                </div>
                <div
                  class="mode-option"
                  :class="{ active: themeMode === 'dark' }"
                  @click="setThemeMode('dark')"
                >
                  <the-icon icon="material-symbols:dark-mode" size="32" />
                  <span>暗色模式</span>
                </div>
                <div
                  class="mode-option"
                  :class="{ active: themeMode === 'auto' }"
                  @click="setThemeMode('auto')"
                >
                  <the-icon icon="material-symbols:brightness-auto" size="32" />
                  <span>跟随系统</span>
                </div>
              </div>
            </div>

            <div class="setting-group">
              <h3 class="group-title">视觉参数</h3>
              <div class="parameter-list">
                <div class="parameter-item">
                  <div class="parameter-info">
                    <label>圆角大小</label>
                    <span class="parameter-value">{{ displaySettings.borderRadius }}px</span>
                  </div>
                  <n-slider
                    v-model:value="displaySettings.borderRadius"
                    :min="0"
                    :max="24"
                    :step="2"
                    @update:value="updateBorderRadius"
                  />
                </div>
                <div class="parameter-item">
                  <div class="parameter-info">
                    <label>字体大小基准</label>
                    <span class="parameter-value">{{ displaySettings.fontSize }}px</span>
                  </div>
                  <n-slider
                    v-model:value="displaySettings.fontSize"
                    :min="12"
                    :max="18"
                    :step="1"
                    @update:value="updateFontSize"
                  />
                </div>
                <div class="parameter-item">
                  <div class="parameter-info">
                    <label>阴影强度</label>
                    <span class="parameter-value">{{ displaySettings.shadowIntensity }}%</span>
                  </div>
                  <n-slider
                    v-model:value="displaySettings.shadowIntensity"
                    :min="0"
                    :max="100"
                    :step="10"
                    @update:value="updateShadowIntensity"
                  />
                </div>
              </div>
            </div>
          </div>
        </n-tab-pane>

        <!-- 实时预览 -->
        <n-tab-pane name="preview" tab="实时预览">
          <div class="section-header">
            <h2 class="section-title">
              <the-icon icon="material-symbols:preview" size="20" />
              实时预览
            </h2>
            <p class="section-desc">查看当前主题在实际组件中的效果</p>
          </div>

          <div class="preview-container">
            <div class="preview-section">
              <h3 class="preview-title">按钮组件</h3>
              <div class="preview-row">
                <n-button type="primary">主要按钮</n-button>
                <n-button type="success">成功按钮</n-button>
                <n-button type="warning">警告按钮</n-button>
                <n-button type="error">错误按钮</n-button>
                <n-button type="info">信息按钮</n-button>
                <n-button type="default">默认按钮</n-button>
              </div>
            </div>

            <div class="preview-section">
              <h3 class="preview-title">标签组件</h3>
              <div class="preview-row">
                <n-tag type="primary">主要标签</n-tag>
                <n-tag type="success">成功标签</n-tag>
                <n-tag type="warning">警告标签</n-tag>
                <n-tag type="error">错误标签</n-tag>
                <n-tag type="info">信息标签</n-tag>
                <n-tag type="default">默认标签</n-tag>
              </div>
            </div>

            <div class="preview-section">
              <h3 class="preview-title">输入组件</h3>
              <div class="preview-row">
                <n-input placeholder="请输入内容" style="width: 200px" />
                <n-input placeholder="成功状态" status="success" style="width: 200px" />
                <n-input placeholder="警告状态" status="warning" style="width: 200px" />
                <n-input placeholder="错误状态" status="error" style="width: 200px" />
              </div>
            </div>

            <div class="preview-section">
              <h3 class="preview-title">卡片组件</h3>
              <div class="preview-row">
                <n-card title="卡片标题" style="width: 300px">
                  这是卡片内容示例，展示当前主题的卡片样式效果。
                </n-card>
              </div>
            </div>

            <div class="preview-section">
              <h3 class="preview-title">提示组件</h3>
              <div class="preview-row">
                <n-alert type="info" title="信息提示">这是一条信息提示消息</n-alert>
                <n-alert type="success" title="成功提示">这是一条成功提示消息</n-alert>
                <n-alert type="warning" title="警告提示">这是一条警告提示消息</n-alert>
                <n-alert type="error" title="错误提示">这是一条错误提示消息</n-alert>
              </div>
            </div>
          </div>
        </n-tab-pane>

        <!-- 主题信息 -->
        <n-tab-pane name="info" tab="主题信息">
          <div class="section-header">
            <h2 class="section-title">
              <the-icon icon="material-symbols:info" size="20" />
              当前主题配置
            </h2>
          </div>

          <div class="theme-info">
            <n-descriptions bordered :column="2">
              <n-descriptions-item label="当前预设">{{ currentPreset?.name || '自定义' }}</n-descriptions-item>
              <n-descriptions-item label="主色调">
                <div class="color-display">
                  <div class="color-dot" :style="{ backgroundColor: customColors.primary }"></div>
                  {{ customColors.primary }}
                </div>
              </n-descriptions-item>
              <n-descriptions-item label="主题模式">{{ themeMode === 'light' ? '亮色' : themeMode === 'dark' ? '暗色' : '跟随系统' }}</n-descriptions-item>
              <n-descriptions-item label="圆角大小">{{ displaySettings.borderRadius }}px</n-descriptions-item>
              <n-descriptions-item label="字体大小">{{ displaySettings.fontSize }}px</n-descriptions-item>
              <n-descriptions-item label="阴影强度">{{ displaySettings.shadowIntensity }}%</n-descriptions-item>
              <n-descriptions-item label="最后修改">{{ lastModified }}</n-descriptions-item>
              <n-descriptions-item label="CSS变量数">{{ cssVariableCount }} 个</n-descriptions-item>
            </n-descriptions>
          </div>
        </n-tab-pane>
      </n-tabs>
    </div>

    <!-- 导入主题对话框 -->
    <n-modal
      v-model:show="showImportModal"
      title="导入主题"
      preset="card"
      style="width: 500px"
    >
      <n-form>
        <n-form-item label="主题配置JSON">
          <n-input
            v-model:value="importJson"
            type="textarea"
            :rows="10"
            placeholder="粘贴主题配置JSON..."
          />
        </n-form-item>
      </n-form>
      <template #footer>
        <n-space justify="end">
          <n-button @click="showImportModal = false">取消</n-button>
          <n-button type="primary" :loading="importing" @click="confirmImport">导入</n-button>
        </n-space>
      </template>
    </n-modal>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useMessage } from 'naive-ui'
import { useThemeStore } from '@/store/theme'
import TheIcon from '@/components/icon/TheIcon.vue'

const message = useMessage()
const themeStore = useThemeStore()

// 状态
const applyingPreset = ref(null)
const showImportModal = ref(false)
const importing = ref(false)
const importJson = ref('')

// 自定义颜色
const customColors = reactive({
  primary: '#343434',
  success: '#52c41a',
  warning: '#faad14',
  error: '#ff4d4f',
  info: '#1890ff',
  textPrimary: '#262626',
  background: '#ffffff'
})

// 显示设置
const displaySettings = reactive({
  borderRadius: 8,
  fontSize: 16,
  shadowIntensity: 50
})

// 计算属性
const themePresets = computed(() => themeStore.themePresets)
const currentPreset = computed(() => themeStore.currentThemePreset)
const themeMode = computed(() => themeStore.themeMode)
const lastModified = computed(() => new Date().toLocaleString())
const cssVariableCount = computed(() => Object.keys(document.documentElement.style).length)

// 获取预设预览样式
const getPresetPreviewStyle = (preset) => {
  return {
    '--preview-primary': preset.primaryColor
  }
}

// 获取分类类型
const getCategoryType = (category) => {
  const types = {
    'warm': 'warning',
    'cool': 'info',
    'neutral': 'default'
  }
  return types[category] || 'default'
}

// 应用预设
const applyPreset = async (presetKey) => {
  if (applyingPreset.value) return
  
  applyingPreset.value = presetKey
  try {
    await themeStore.applyThemePreset(presetKey)
    message.success('主题预设已应用')
  } catch (error) {
    console.error('应用主题预设失败:', error)
    message.error('应用主题预设失败')
  } finally {
    applyingPreset.value = null
  }
}

// 设置主题模式
const setThemeMode = (mode) => {
  themeStore.setThemeMode(mode)
  message.success(`已切换到${mode === 'light' ? '亮色' : mode === 'dark' ? '暗色' : '跟随系统'}模式`)
}

// 更新颜色
const updatePrimaryColor = (color) => {
  themeStore.setPrimaryColor(color)
}

const updateSemanticColor = (type, color) => {
  // 这里可以实现语义化颜色的更新
  console.log(`更新${type}颜色:`, color)
}

const updateNeutralColor = (type, color) => {
  // 这里可以实现中性色的更新
  console.log(`更新${type}颜色:`, color)
}

// 更新显示参数
const updateBorderRadius = (value) => {
  document.documentElement.style.setProperty('--border-radius-lg', `${value}px`)
}

const updateFontSize = (value) => {
  document.documentElement.style.setProperty('--font-size-base', `${value}px`)
}

const updateShadowIntensity = (value) => {
  const opacity = value / 100
  document.documentElement.style.setProperty('--shadow-opacity', opacity)
}

// 重置为默认
const resetToDefault = () => {
  themeStore.resetToDefault()
  message.success('已恢复默认主题设置')
}

// 导出主题
const exportTheme = () => {
  const themeData = {
    primaryColor: customColors.primary,
    themeMode: themeMode.value,
    displaySettings: { ...displaySettings },
    timestamp: new Date().toISOString()
  }
  
  const blob = new Blob([JSON.stringify(themeData, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = `theme-config-${Date.now()}.json`
  link.click()
  URL.revokeObjectURL(url)
  
  message.success('主题配置已导出')
}

// 导入主题
const importTheme = () => {
  showImportModal.value = true
  importJson.value = ''
}

const confirmImport = () => {
  if (!importJson.value.trim()) {
    message.warning('请输入主题配置JSON')
    return
  }
  
  importing.value = true
  try {
    const themeData = JSON.parse(importJson.value)
    // 应用导入的主题配置
    if (themeData.primaryColor) {
      customColors.primary = themeData.primaryColor
      themeStore.setPrimaryColor(themeData.primaryColor)
    }
    if (themeData.themeMode) {
      themeStore.setThemeMode(themeData.themeMode)
    }
    if (themeData.displaySettings) {
      Object.assign(displaySettings, themeData.displaySettings)
    }
    
    message.success('主题配置已导入')
    showImportModal.value = false
  } catch (error) {
    message.error('导入失败：JSON格式错误')
  } finally {
    importing.value = false
  }
}

// 生命周期
onMounted(() => {
  // 加载当前主题设置
  if (themeStore.primaryColor) {
    customColors.primary = themeStore.primaryColor
  }
})
</script>

<style scoped lang="scss">
.theme-management-page {
  padding: 24px;
  background: var(--background-color-light, #fafafa);
  min-height: 100vh;

  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    flex-wrap: wrap;
    gap: 16px;

    .header-left {
      .page-title {
        font-size: 28px;
        font-weight: 700;
        color: var(--text-color-primary, #262626);
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 12px;
      }

      .page-description {
        color: var(--text-color-secondary, #595959);
        font-size: 16px;
      }
    }

    .header-actions {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;

      .action-btn {
        display: flex;
        align-items: center;
        gap: 6px;
      }
    }
  }

  .page-content {
    background: var(--background-color-base, #ffffff);
    border-radius: 12px;
    padding: 24px;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  }

  .theme-tabs {
    :deep(.n-tabs-nav) {
      margin-bottom: 24px;
    }
  }

  .section-header {
    margin-bottom: 24px;

    .section-title {
      font-size: 20px;
      font-weight: 600;
      color: var(--text-color-primary, #262626);
      margin-bottom: 8px;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .section-desc {
      color: var(--text-color-secondary, #595959);
      font-size: 14px;
    }
  }

  .presets-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;

    .preset-card {
      background: var(--background-color-base, #ffffff);
      border: 2px solid var(--border-color-light, #e8e8e8);
      border-radius: 12px;
      overflow: hidden;
      cursor: pointer;
      transition: all 0.2s ease;

      &:hover {
        border-color: var(--primary-color-light, #737373);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        transform: translateY(-2px);
      }

      &.active {
        border-color: var(--primary-color, #343434);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
      }

      .preset-preview {
        height: 120px;
        background: #f5f5f5;
        position: relative;

        .preview-header {
          height: 24px;
          background: var(--preview-primary, #343434);
        }

        .preview-content {
          padding: 12px;

          .preview-button {
            width: 60px;
            height: 24px;
            background: var(--preview-primary, #343434);
            border-radius: 4px;
            margin-bottom: 8px;
          }

          .preview-text {
            height: 8px;
            background: #d9d9d9;
            border-radius: 2px;
            width: 80%;
          }
        }
      }

      .preset-info {
        padding: 16px;

        .preset-name {
          font-size: 16px;
          font-weight: 600;
          color: var(--text-color-primary, #262626);
          margin-bottom: 4px;
        }

        .preset-description {
          font-size: 13px;
          color: var(--text-color-secondary, #595959);
          margin-bottom: 8px;
        }

        .preset-tags {
          display: flex;
          gap: 8px;
        }
      }

      .preset-actions {
        padding: 0 16px 16px;

        .apply-btn {
          width: 100%;
        }
      }
    }
  }

  .color-settings {
    .color-group {
      margin-bottom: 32px;

      .group-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-color-primary, #262626);
        margin-bottom: 16px;
        padding-bottom: 8px;
        border-bottom: 1px solid var(--border-color-light, #e8e8e8);
      }

      .color-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
        gap: 20px;

        .color-item {
          label {
            display: block;
            font-size: 14px;
            font-weight: 500;
            color: var(--text-color-secondary, #595959);
            margin-bottom: 8px;
          }

          .color-picker-wrapper {
            display: flex;
            align-items: center;
            gap: 12px;

            :deep(.n-color-picker) {
              width: 60px;
              height: 36px;
            }

            .color-value {
              font-family: monospace;
              font-size: 14px;
              color: var(--text-color-primary, #262626);
            }
          }
        }
      }
    }
  }

  .display-settings {
    .setting-group {
      margin-bottom: 32px;

      .group-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-color-primary, #262626);
        margin-bottom: 16px;
        padding-bottom: 8px;
        border-bottom: 1px solid var(--border-color-light, #e8e8e8);
      }

      .mode-selector {
        display: flex;
        gap: 16px;
        flex-wrap: wrap;

        .mode-option {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 8px;
          padding: 20px 32px;
          border: 2px solid var(--border-color-light, #e8e8e8);
          border-radius: 12px;
          cursor: pointer;
          transition: all 0.2s ease;
          min-width: 120px;

          &:hover {
            border-color: var(--primary-color-light, #737373);
          }

          &.active {
            border-color: var(--primary-color, #343434);
            background: var(--primary-color-light, #f5f5f5);
          }

          span {
            font-size: 14px;
            font-weight: 500;
          }
        }
      }

      .parameter-list {
        .parameter-item {
          margin-bottom: 24px;

          .parameter-info {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 8px;

            label {
              font-size: 14px;
              font-weight: 500;
              color: var(--text-color-primary, #262626);
            }

            .parameter-value {
              font-size: 14px;
              color: var(--text-color-secondary, #595959);
              font-family: monospace;
            }
          }
        }
      }
    }
  }

  .preview-container {
    .preview-section {
      margin-bottom: 32px;

      .preview-title {
        font-size: 16px;
        font-weight: 600;
        color: var(--text-color-primary, #262626);
        margin-bottom: 16px;
        padding-bottom: 8px;
        border-bottom: 1px solid var(--border-color-light, #e8e8e8);
      }

      .preview-row {
        display: flex;
        flex-wrap: wrap;
        gap: 16px;
        align-items: flex-start;

        :deep(.n-alert) {
          flex: 1;
          min-width: 200px;
          max-width: 400px;
        }
      }
    }
  }

  .theme-info {
    .color-display {
      display: flex;
      align-items: center;
      gap: 8px;

      .color-dot {
        width: 20px;
        height: 20px;
        border-radius: 50%;
        border: 1px solid var(--border-color-light, #e8e8e8);
      }
    }
  }
}

@media (max-width: 768px) {
  .theme-management-page {
    padding: 16px;

    .page-header {
      flex-direction: column;
      
      .header-actions {
        width: 100%;
        
        .action-btn {
          flex: 1;
        }
      }
    }

    .presets-grid {
      grid-template-columns: 1fr;
    }

    .color-grid {
      grid-template-columns: 1fr !important;
    }

    .mode-selector {
      .mode-option {
        flex: 1;
        min-width: unset !important;
      }
    }
  }
}
</style>
