<script setup lang="ts">
/**
 * Theme Settings – 品牌色与主题配置
 *
 * 功能：
 * 1. 色相滑块实时预览主色变化
 * 2. 预设选择（Industrial Blue / Dark）
 * 3. 模式切换（Light / Dark / Auto）
 * 4. 保存到 localStorage（后端 theme.settings 对接预留）
 */

import { computed, ref, watch, onBeforeUnmount } from "vue";
import { useI18n } from "vue-i18n";
import {
  useTheme,
  generatePreviewCss,
  createCustomPreset,
  getPreset,
  applyPreview,
  removePreview,
  applyTheme,
  exportThemeConfig,
  importThemeConfig,
  type ThemePreset,
} from "@monitor-platform/ui";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";

const { t } = useI18n();
const theme = useTheme();
const platformSettingsStore = usePlatformSettingsStore();

// ── 本地编辑状态 ──
const editingHue = ref(215);
const editingSaturation = ref(0.85);
const editingMode = ref(theme.mode.value);
const editingPreset = ref(theme.preset.value);
const previewContainerRef = ref<HTMLDivElement | null>(null);

// 标记是否有未保存变更
const hasChanges = computed(() => {
  return (
    editingHue.value !== 215 ||
    editingSaturation.value !== 0.85 ||
    editingMode.value !== theme.mode.value ||
    editingPreset.value !== theme.preset.value
  );
});

// ── 实时预览 ──
const previewPreset = computed<ThemePreset>(() => {
  const base = getPreset(editingPreset.value) ?? getPreset("industrial-blue")!;
  return createCustomPreset(base, {
    baseHue: editingHue.value,
    saturationScale: editingSaturation.value,
    name: "preview",
  });
});

// 将预览 CSS 注入到预览容器
let previewStyleTag: HTMLStyleElement | null = null;

function updatePreview() {
  if (!previewContainerRef.value) return;

  const css = generatePreviewCss(previewPreset.value, ":root");

  if (!previewStyleTag) {
    previewStyleTag = document.createElement("style");
    previewContainerRef.value.appendChild(previewStyleTag);
  }
  previewStyleTag.textContent = css;
}

watch([editingHue, editingSaturation, editingPreset], updatePreview, {
  immediate: true,
});

// ── 全局实时预览（可选：应用到整个页面预览）──
let globalPreviewActive = false;

function startGlobalPreview() {
  globalPreviewActive = true;
  applyPreview(previewPreset.value);
}

function stopGlobalPreview() {
  if (globalPreviewActive) {
    removePreview();
    globalPreviewActive = false;
  }
}

// ── 保存 ──
const saveLoading = ref(false);
const saveError = ref("");

async function handleSave() {
  saveLoading.value = true;
  saveError.value = "";

  try {
    theme.setMode(editingMode.value);
    theme.setPreset(editingPreset.value);

    // 如果色相偏移较大，注册为自定义预设并应用
    const base = getPreset(editingPreset.value) ?? getPreset("industrial-blue")!;
    if (editingHue.value !== base.baseHue || editingSaturation.value !== base.saturationScale) {
      const custom = createCustomPreset(base, {
        baseHue: editingHue.value,
        saturationScale: editingSaturation.value,
        name: "custom",
      });
      applyTheme(custom);
    }

    await platformSettingsStore.saveThemeSettings({
      mode: editingMode.value,
      preset: editingPreset.value,
      primary_hue: editingHue.value,
      allow_user_override: true,
    });
  } catch {
    saveError.value = t("platform.theme.saveError");
  } finally {
    saveLoading.value = false;
  }
}

function handleReset() {
  editingHue.value = 215;
  editingSaturation.value = 0.85;
  editingMode.value = "auto";
  editingPreset.value = "industrial-blue";
}

// ── 导入/导出 ──
const importError = ref("");
const fileInputRef = ref<HTMLInputElement | null>(null);

function handleExport() {
  const base = getPreset(editingPreset.value) ?? getPreset("industrial-blue")!;
  const preset = createCustomPreset(base, {
    baseHue: editingHue.value,
    saturationScale: editingSaturation.value,
    name: editingPreset.value,
  });
  const json = exportThemeConfig(preset, editingMode.value);
  const blob = new Blob([json], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `theme-${preset.name}-${Date.now()}.json`;
  a.click();
  URL.revokeObjectURL(url);
}

function triggerImport() {
  importError.value = "";
  fileInputRef.value?.click();
}

function handleFileChange(event: Event) {
  const target = event.target as HTMLInputElement;
  const file = target.files?.[0];
  if (!file) return;

  const reader = new FileReader();
  reader.onload = () => {
    try {
      const text = String(reader.result);
      const { preset, mode } = importThemeConfig(text);
      editingPreset.value = preset.name;
      editingHue.value = preset.baseHue;
      editingSaturation.value = preset.saturationScale;
      if (mode) {
        editingMode.value = mode as "light" | "dark" | "auto";
      }
      importError.value = "";
    } catch (err) {
      importError.value = t("platform.theme.importError");
    }
  };
  reader.readAsText(file);
  target.value = "";
}

onBeforeUnmount(() => {
  stopGlobalPreview();
  if (previewStyleTag) {
    previewStyleTag.remove();
    previewStyleTag = null;
  }
});

// ── 色相环颜色 ──
function hueToHex(hue: number): string {
  // 简化的 HSL -> Hex，仅用于滑块 thumb 颜色
  const s = 0.7;
  const l = 0.5;
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs(((hue / 60) % 2) - 1));
  const m = l - c / 2;
  let r = 0, g = 0, b = 0;

  if (hue < 60) { r = c; g = x; }
  else if (hue < 120) { r = x; g = c; }
  else if (hue < 180) { g = c; b = x; }
  else if (hue < 240) { g = x; b = c; }
  else if (hue < 300) { r = x; b = c; }
  else { r = c; b = x; }

  const toHex = (v: number) =>
    Math.round((v + m) * 255)
      .toString(16)
      .padStart(2, "0");
  return `#${toHex(r)}${toHex(g)}${toHex(b)}`.toUpperCase();
}

const thumbColor = computed(() => hueToHex(editingHue.value));
</script>

<template>
  <div class="page-card">
    <div class="page-header-simple" style="margin-bottom: 24px;">
      <div class="page-header-simple-copy">
        <div class="page-eyebrow">{{ t("platform.theme.eyebrow") }}</div>
        <h1 class="page-title">{{ t("platform.theme.title") }}</h1>
        <p class="page-description">{{ t("platform.theme.description") }}</p>
      </div>
      <div class="module-actions">
        <button
          class="base-button base-button-secondary base-button-sm"
          type="button"
          @click="handleExport"
        >
          {{ t("platform.theme.export") }}
        </button>
        <button
          class="base-button base-button-secondary base-button-sm"
          type="button"
          @click="triggerImport"
        >
          {{ t("platform.theme.import") }}
        </button>
        <input
          ref="fileInputRef"
          type="file"
          accept="application/json,.json"
          style="display: none"
          @change="handleFileChange"
        />
        <button
          class="base-button base-button-secondary base-button-sm"
          type="button"
          :disabled="!hasChanges"
          @click="handleReset"
        >
          {{ t("common.reset") }}
        </button>
        <button
          class="base-button base-button-primary base-button-sm"
          type="button"
          :disabled="!hasChanges || saveLoading"
          @click="handleSave"
        >
          {{ saveLoading ? t("common.saving") : t("common.save") }}
        </button>
      </div>
    </div>

    <div v-if="importError" class="theme-import-error" style="margin: 0 0 12px; padding: 8px 12px; border-radius: 6px; background: var(--color-bg-danger-soft, #fef2f2); color: var(--color-text-danger, #991b1b); font-size: 13px;">
      <span>{{ importError }}</span>
    </div>
    <div v-if="saveError" class="theme-import-error" style="margin: 0 0 12px; padding: 8px 12px; border-radius: 6px; background: var(--color-bg-danger-soft, #fef2f2); color: var(--color-text-danger, #991b1b); font-size: 13px;">
      <span>{{ saveError }}</span>
    </div>

    <div class="form-grid" style="gap: 24px;">
      <!-- 左侧：配置面板 -->
      <div class="editor-shell" style="gap: 20px;">
        <!-- 预设选择 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="schema-form-section-header">
            <h3>{{ t("platform.theme.presetLabel") }}</h3>
            <p>{{ t("platform.theme.presetHint") }}</p>
          </div>
          <div class="module-actions">
            <button
              v-for="p in ['industrial-blue', 'dark', 'contrast', 'fresh']"
              :key="p"
              class="base-button base-button-sm"
              :class="{
                'base-button-primary': editingPreset === p,
                'base-button-ghost': editingPreset !== p,
              }"
              type="button"
              @click="editingPreset = p"
            >
              {{ t(`platform.theme.preset.${p}`) }}
            </button>
          </div>
        </section>

        <!-- 模式选择 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="schema-form-section-header">
            <h3>{{ t("platform.theme.modeLabel") }}</h3>
            <p>{{ t("platform.theme.modeHint") }}</p>
          </div>
          <div class="module-actions">
            <button
              v-for="m in ['light', 'dark', 'auto']"
              :key="m"
              class="base-button base-button-sm"
              :class="{
                'base-button-primary': editingMode === m,
                'base-button-ghost': editingMode !== m,
              }"
              type="button"
              @click="editingMode = m as 'light' | 'dark' | 'auto'"
            >
              {{ t(`platform.theme.mode.${m}`) }}
            </button>
          </div>
        </section>

        <!-- 色相滑块 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="schema-form-section-header">
            <h3>{{ t("platform.theme.hueLabel") }}</h3>
            <p>{{ t("platform.theme.hueHint") }}</p>
          </div>
          <div class="form-field">
            <label class="form-label">
              {{ t("platform.theme.hueValue", { value: editingHue }) }}
            </label>
            <input
              v-model.number="editingHue"
              type="range"
              min="180"
              max="260"
              class="hue-slider"
              :style="{ '--thumb-color': thumbColor }"
            />
            <div class="hue-gradient-bar"></div>
          </div>
        </section>

        <!-- 饱和度滑块 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="schema-form-section-header">
            <h3>{{ t("platform.theme.saturationLabel") }}</h3>
            <p>{{ t("platform.theme.saturationHint") }}</p>
          </div>
          <div class="form-field">
            <label class="form-label">
              {{ t("platform.theme.saturationValue", { value: Math.round(editingSaturation * 100) }) }}
            </label>
            <input
              v-model.number="editingSaturation"
              type="range"
              min="0.5"
              max="1"
              step="0.05"
              class="saturation-slider"
            />
          </div>
        </section>

        <!-- 全局预览开关 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="form-checkbox">
            <input
              id="global-preview"
              type="checkbox"
              :checked="globalPreviewActive"
              @change="globalPreviewActive ? stopGlobalPreview() : startGlobalPreview()"
            />
            <div class="base-checkbox-copy">
              <strong>{{ t("platform.theme.globalPreviewLabel") }}</strong>
              <span class="base-checkbox-description">
                {{ t("platform.theme.globalPreviewHint") }}
              </span>
            </div>
          </div>
        </section>
      </div>

      <!-- 右侧：实时预览 -->
      <div>
        <div class="schema-form-section-header" style="margin-bottom: 16px;">
          <h3>{{ t("platform.theme.previewLabel") }}</h3>
          <p>{{ t("platform.theme.previewHint") }}</p>
        </div>
        <div ref="previewContainerRef" class="theme-preview-box">
          <div class="theme-preview-inner">
            <div class="theme-preview-brand">
              <div class="theme-preview-mark">ASW</div>
              <div>
                <div class="theme-preview-title">AurasenseWeb</div>
                <div class="theme-preview-subtitle">Preview</div>
              </div>
            </div>
            <div class="theme-preview-card">
              <div class="theme-preview-card-title">Card Title</div>
              <div class="theme-preview-card-text">
                This is a preview of how cards will look with the selected theme.
              </div>
              <div class="theme-preview-actions">
                <span class="theme-preview-pill">Primary</span>
                <span class="theme-preview-pill theme-preview-pill-success">Success</span>
                <span class="theme-preview-pill theme-preview-pill-warning">Warning</span>
                <span class="theme-preview-pill theme-preview-pill-danger">Danger</span>
              </div>
            </div>
            <div class="theme-preview-form">
              <div class="theme-preview-input">Input field preview</div>
              <div class="theme-preview-button">Button Preview</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.hue-slider,
.saturation-slider {
  width: 100%;
  height: 8px;
  border-radius: 999px;
  -webkit-appearance: none;
  appearance: none;
  background: transparent;
  cursor: pointer;
}

.hue-slider::-webkit-slider-runnable-track {
  height: 8px;
  border-radius: 999px;
  background: linear-gradient(90deg, #3b82f6, #8b5cf6, #ef4444, #f59e0b, #22c55e, #3b82f6);
}

.hue-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--thumb-color, #2f6cae);
  border: 2px solid white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
  margin-top: -6px;
}

.saturation-slider::-webkit-slider-runnable-track {
  height: 8px;
  border-radius: 999px;
  background: linear-gradient(90deg, #94a3b8, #2f6cae);
}

.saturation-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--color-action-primary, #2f6cae);
  border: 2px solid white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
  margin-top: -6px;
}

.theme-preview-box {
  min-height: 400px;
  padding: 24px;
  border: 1px solid var(--color-border, rgba(22, 44, 66, 0.12));
  border-radius: 20px;
  background: var(--color-bg-page, #e6edf5);
  box-shadow: var(--shadow-panel, 0 18px 50px rgba(10, 32, 52, 0.08));
}

.theme-preview-inner {
  display: grid;
  gap: 16px;
}

.theme-preview-brand {
  display: flex;
  gap: 12px;
  align-items: center;
}

.theme-preview-mark {
  display: grid;
  place-items: center;
  width: 48px;
  height: 48px;
  border-radius: 14px;
  background: var(--color-action-primary, #2f6cae);
  color: white;
  font-size: 14px;
  font-weight: 800;
}

.theme-preview-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--color-text-primary, #142535);
}

.theme-preview-subtitle {
  font-size: 12px;
  color: var(--color-text-secondary, #607286);
}

.theme-preview-card {
  padding: 16px;
  border-radius: 16px;
  background: var(--color-bg-surface, #ffffff);
  border: 1px solid var(--color-border-default, rgba(22, 44, 66, 0.12));
  box-shadow: var(--shadow-soft, 0 10px 30px rgba(10, 32, 52, 0.05));
}

.theme-preview-card-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--color-text-primary, #142535);
  margin-bottom: 8px;
}

.theme-preview-card-text {
  font-size: 13px;
  color: var(--color-text-secondary, #607286);
  margin-bottom: 12px;
}

.theme-preview-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.theme-preview-pill {
  display: inline-flex;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  background: var(--color-action-primary-soft, rgba(61, 122, 190, 0.14));
  color: var(--color-action-primary, #2f6cae);
}

.theme-preview-pill-success {
  background: var(--color-status-success-soft, #e5f5ec);
  color: var(--color-status-success, #1c7c4d);
}

.theme-preview-pill-warning {
  background: var(--color-status-warning-soft, #fff3dc);
  color: var(--color-status-warning, #b27407);
}

.theme-preview-pill-danger {
  background: var(--color-status-danger-soft, #fdebe6);
  color: var(--color-status-danger, #bf4a31);
}

.theme-preview-form {
  display: grid;
  gap: 10px;
}

.theme-preview-input {
  padding: 10px 12px;
  border: 1px solid var(--input-border, var(--color-border-emphasis));
  border-radius: 14px;
  background: var(--input-bg, #fbfcfe);
  color: var(--color-text-primary, #142535);
  font-size: 13px;
}

.theme-preview-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 8px 14px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 700;
  background: var(--button-primary-bg, linear-gradient(180deg, #2f6cae 0%, #235684 100%));
  color: var(--button-primary-text, #ffffff);
  box-shadow: var(--button-primary-shadow, 0 12px 24px rgba(35, 86, 132, 0.22));
  text-align: center;
}
</style>
