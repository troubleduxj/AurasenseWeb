<script setup lang="ts">
/**
 * Theme Settings – 品牌色与主题配置
 *
 * 功能：
 * 1. 色相滑块实时预览主色变化
 * 2. 预设选择（Industrial Blue / Dark / Contrast / Fresh）
 * 3. 模式切换（Light / Dark / Auto）
 * 4. 保存到后端 theme.settings（system_config_entries）
 * 5. 导入/导出主题配置 JSON
 */

import { computed, ref, watch, onBeforeUnmount, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import {
  useTheme,
  generateTokens,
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

// ── 从后端/本地存储同步的「基准状态」──
const savedState = ref({
  mode: "auto" as "light" | "dark" | "auto",
  preset: "industrial-blue" as string,
  hue: 215,
  saturation: 0.85,
  allowUserOverride: true,
});

// ── 本地编辑状态 ──
const editingHue = ref(savedState.value.hue);
const editingSaturation = ref(savedState.value.saturation);
const editingMode = ref(savedState.value.mode);
const editingPreset = ref(savedState.value.preset);
const editingAllowUserOverride = ref(savedState.value.allowUserOverride);
const previewContainerRef = ref<HTMLDivElement | null>(null);

// 标记是否有未保存变更（与 savedState 比较）
const hasChanges = computed(() => {
  return (
    editingHue.value !== savedState.value.hue ||
    editingSaturation.value !== savedState.value.saturation ||
    editingMode.value !== savedState.value.mode ||
    editingPreset.value !== savedState.value.preset ||
    editingAllowUserOverride.value !== savedState.value.allowUserOverride
  );
});

function syncEditingFromSaved() {
  const s = savedState.value;
  editingHue.value = s.hue;
  editingSaturation.value = s.saturation;
  editingMode.value = s.mode;
  editingPreset.value = s.preset;
  editingAllowUserOverride.value = s.allowUserOverride;
}

function syncSavedFromStore() {
  const s = platformSettingsStore.theme;
  savedState.value = {
    mode: s.mode,
    preset: s.preset,
    hue: s.primary_hue ?? 215,
    saturation: 0.85,
    allowUserOverride: s.allow_user_override ?? true,
  };
  syncEditingFromSaved();
}

onMounted(async () => {
  await platformSettingsStore.ensureLoaded();
  syncSavedFromStore();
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

function updatePreview() {
  if (!previewContainerRef.value) return;
  const tokens = generateTokens(previewPreset.value);
  const el = previewContainerRef.value;
  for (const [key, value] of Object.entries(tokens)) {
    el.style.setProperty(key, value);
  }
}

watch([editingHue, editingSaturation, editingPreset], updatePreview, {
  immediate: true,
});

// ── 全局实时预览 ──
const globalPreviewActive = ref(false);

function startGlobalPreview() {
  globalPreviewActive.value = true;
  applyPreview(previewPreset.value);
}

function stopGlobalPreview() {
  if (globalPreviewActive.value) {
    removePreview();
    globalPreviewActive.value = false;
  }
}

function toggleGlobalPreview(ev: Event) {
  const checked = (ev.target as HTMLInputElement).checked;
  if (checked) startGlobalPreview();
  else stopGlobalPreview();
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

    const base = getPreset(editingPreset.value) ?? getPreset("industrial-blue")!;
    if (
      editingHue.value !== base.baseHue ||
      editingSaturation.value !== base.saturationScale
    ) {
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
      allow_user_override: editingAllowUserOverride.value,
    });

    // 保存成功后重置基准状态，使 hasChanges 变为 false
    savedState.value = {
      mode: editingMode.value,
      preset: editingPreset.value,
      hue: editingHue.value,
      saturation: editingSaturation.value,
      allowUserOverride: editingAllowUserOverride.value,
    };
  } catch {
    saveError.value = t("platform.theme.saveError");
  } finally {
    saveLoading.value = false;
  }
}

function handleReset() {
  syncEditingFromSaved();
  stopGlobalPreview();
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
    } catch {
      importError.value = t("platform.theme.importError");
    }
  };
  reader.readAsText(file);
  target.value = "";
}

onBeforeUnmount(() => {
  stopGlobalPreview();
  if (previewContainerRef.value) {
    const tokens = generateTokens(previewPreset.value);
    for (const key of Object.keys(tokens)) {
      previewContainerRef.value.style.removeProperty(key);
    }
  }
});

// ── 色相环颜色 ──
function hueToHex(hue: number): string {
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

const PRESET_ORDER = ["industrial-blue", "dark", "contrast", "fresh"] as const;

interface PresetPreviewInfo {
  name: string;
  label: string;
  primary: string;
  bgPage: string;
  bgSurface: string;
  textPrimary: string;
  isDark: boolean;
}

const presetPreviews = computed<PresetPreviewInfo[]>(() => {
  return PRESET_ORDER.map((name) => {
    const preset = getPreset(name);
    const tokens = preset ? generateTokens(preset) : {};
    const isDarkPreset = preset?.isDark ?? false;
    return {
      name,
      label: t(`platform.theme.preset.${name}`),
      primary: tokens["--color-action-primary"] || (isDarkPreset ? "#60a5fa" : "#2f6cae"),
      bgPage: tokens["--color-bg-page"] || (isDarkPreset ? "#0f172a" : "#e6edf5"),
      bgSurface: tokens["--color-bg-surface"] || (isDarkPreset ? "#1e293b" : "#ffffff"),
      textPrimary: tokens["--color-text-primary"] || (isDarkPreset ? "#f1f5f9" : "#142535"),
      isDark: isDarkPreset,
    };
  });
});

function selectPresetAndMode(presetName: string, mode: "light" | "dark") {
  editingPreset.value = presetName;
  editingMode.value = mode;
}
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

    <div
      v-if="importError"
      class="theme-import-error"
      style="margin: 0 0 12px; padding: 8px 12px; border-radius: 6px; background: var(--color-bg-danger-soft, #fef2f2); color: var(--color-text-danger, #991b1b); font-size: 13px;"
    >
      <span>{{ importError }}</span>
    </div>
    <div
      v-if="saveError"
      class="theme-import-error"
      style="margin: 0 0 12px; padding: 8px 12px; border-radius: 6px; background: var(--color-bg-danger-soft, #fef2f2); color: var(--color-text-danger, #991b1b); font-size: 13px;"
    >
      <span>{{ saveError }}</span>
    </div>

    <div class="form-grid" style="gap: 24px;">
      <!-- 左侧：配置面板 -->
      <div class="editor-shell" style="gap: 20px;">
        <!-- 主题预设卡片（含明暗模式切换） -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="schema-form-section-header">
            <h3>{{ t("platform.theme.presetLabel") }}</h3>
            <p>{{ t("platform.theme.presetHint") }}</p>
          </div>
          <div class="preset-card-grid">
            <div
              v-for="preset in presetPreviews"
              :key="preset.name"
              class="preset-card"
              :class="{ 'preset-card-active': editingPreset === preset.name }"
              @click="editingPreset = preset.name"
            >
              <div
                class="preset-card-preview"
                :style="{
                  background: preset.bgPage,
                  borderColor: preset.primary,
                }"
              >
                <div class="preset-card-header" :style="{ background: preset.bgSurface }">
                  <span class="preset-card-dot" :style="{ background: preset.primary }"></span>
                  <span class="preset-card-line" :style="{ background: preset.primary }"></span>
                </div>
                <div class="preset-card-body">
                  <span class="preset-card-block" :style="{ background: preset.bgSurface }"></span>
                  <span class="preset-card-block" :style="{ background: preset.bgSurface }"></span>
                </div>
                <div class="preset-card-btn" :style="{ background: preset.primary }"></div>
              </div>
              <div class="preset-card-footer">
                <span class="preset-card-name">{{ preset.label }}</span>
                <div class="preset-card-modes">
                  <button
                    class="preset-mode-dot preset-mode-light"
                    :class="{ 'preset-mode-active': editingPreset === preset.name && editingMode === 'light' }"
                    type="button"
                    :title="t('platform.theme.mode.light')"
                    @click.stop="selectPresetAndMode(preset.name, 'light')"
                  ></button>
                  <button
                    class="preset-mode-dot preset-mode-dark"
                    :class="{ 'preset-mode-active': editingPreset === preset.name && editingMode === 'dark' }"
                    type="button"
                    :title="t('platform.theme.mode.dark')"
                    @click.stop="selectPresetAndMode(preset.name, 'dark')"
                  ></button>
                </div>
              </div>
            </div>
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

        <!-- 允许用户覆盖 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="form-checkbox">
            <input
              id="allow-user-override"
              v-model="editingAllowUserOverride"
              type="checkbox"
            />
            <div class="base-checkbox-copy">
              <strong>{{ t("platform.theme.allowUserOverrideLabel") }}</strong>
              <span class="base-checkbox-description">
                {{ t("platform.theme.allowUserOverrideHint") }}
              </span>
            </div>
          </div>
        </section>

        <!-- 全局预览开关 -->
        <section class="schema-form-section" style="padding: 0; border: none;">
          <div class="form-checkbox">
            <input
              id="global-preview"
              type="checkbox"
              :checked="globalPreviewActive"
              @change="toggleGlobalPreview"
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
            <!-- 1. 品牌区 -->
            <div class="theme-preview-brand">
              <div class="theme-preview-mark">ASW</div>
              <div>
                <div class="theme-preview-title">AurasenseWeb</div>
                <div class="theme-preview-subtitle">Preview</div>
              </div>
            </div>

            <!-- 2. 状态 Banner -->
            <div class="theme-preview-banner">
              <div class="theme-preview-banner-copy">
                <strong>System Notice</strong>
                <span>This banner demonstrates status color tokens.</span>
              </div>
              <div class="theme-preview-banner-actions">
                <span class="theme-preview-pill">Info</span>
              </div>
            </div>

            <!-- 3. 卡片 -->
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

            <!-- 4. 表单 -->
            <div class="theme-preview-form">
              <div class="theme-preview-input">Input field preview</div>
              <div class="theme-preview-button-bar">
                <div class="theme-preview-button theme-preview-button-secondary">Cancel</div>
                <div class="theme-preview-button">Button Preview</div>
              </div>
            </div>

            <!-- 5. 数据表格 -->
            <div class="theme-preview-table-wrap">
              <table class="theme-preview-table">
                <thead>
                  <tr>
                    <th>Device</th>
                    <th>Status</th>
                    <th>Value</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td>Sensor-A1</td>
                    <td><span class="theme-preview-pill theme-preview-pill-success">Online</span></td>
                    <td>42.0</td>
                  </tr>
                  <tr>
                    <td>Sensor-B2</td>
                    <td><span class="theme-preview-pill theme-preview-pill-warning">Warning</span></td>
                    <td>38.5</td>
                  </tr>
                  <tr>
                    <td>Sensor-C3</td>
                    <td><span class="theme-preview-pill theme-preview-pill-danger">Offline</span></td>
                    <td>—</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- 6. 模态框 -->
            <div class="theme-preview-modal">
              <div class="theme-preview-modal-header">
                <strong>Modal Title</strong>
                <span class="theme-preview-modal-close">×</span>
              </div>
              <div class="theme-preview-modal-body">
                This modal demonstrates surface, border and shadow tokens.
              </div>
              <div class="theme-preview-modal-footer">
                <div class="theme-preview-button theme-preview-button-sm theme-preview-button-secondary">Cancel</div>
                <div class="theme-preview-button theme-preview-button-sm">Confirm</div>
              </div>
            </div>

            <!-- 7. Toast 通知 -->
            <div class="theme-preview-toast-group">
              <div class="theme-preview-toast theme-preview-toast-success">
                <span class="theme-preview-toast-dot"></span>
                <span>Operation completed successfully</span>
              </div>
              <div class="theme-preview-toast theme-preview-toast-warning">
                <span class="theme-preview-toast-dot"></span>
                <span>Please check device connectivity</span>
              </div>
              <div class="theme-preview-toast theme-preview-toast-danger">
                <span class="theme-preview-toast-dot"></span>
                <span>Connection timeout</span>
              </div>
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

.theme-preview-button-bar {
  display: flex;
  gap: 8px;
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

.theme-preview-button-secondary {
  background: var(--button-secondary-bg, rgba(47, 108, 174, 0.08));
  color: var(--button-secondary-text, var(--color-action-primary-strong));
  border: 1px solid var(--button-secondary-border, rgba(47, 108, 174, 0.18));
  box-shadow: none;
}

.theme-preview-button-sm {
  padding: 6px 12px;
  font-size: 12px;
}

/* ── Banner ── */
.theme-preview-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 14px 18px;
  border: 1px solid var(--color-border, rgba(22, 44, 66, 0.12));
  border-radius: 16px;
  background: var(--color-bg-surface, #ffffff);
  box-shadow: var(--shadow-soft, 0 10px 30px rgba(10, 32, 52, 0.05));
}

.theme-preview-banner-copy strong {
  display: block;
  color: var(--color-text-primary, #142535);
  font-size: 14px;
  font-weight: 700;
  margin-bottom: 2px;
}

.theme-preview-banner-copy span {
  color: var(--color-text-secondary, #607286);
  font-size: 13px;
}

.theme-preview-banner-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-shrink: 0;
}

/* ── Table ── */
.theme-preview-table-wrap {
  border: 1px solid var(--color-border, rgba(22, 44, 66, 0.12));
  border-radius: 16px;
  overflow: hidden;
  background: var(--color-bg-surface, #ffffff);
}

.theme-preview-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.theme-preview-table thead th {
  padding: 10px 12px;
  border-bottom: 1px solid var(--color-border);
  color: var(--color-text-muted);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  text-align: left;
}

.theme-preview-table tbody td {
  padding: 10px 12px;
  border-bottom: 1px solid var(--color-border);
  color: var(--color-text-primary);
}

.theme-preview-table tbody tr:last-child td {
  border-bottom: none;
}

.theme-preview-table tbody tr:hover {
  background: var(--color-bg-surface-alt);
}

/* ── Modal ── */
.theme-preview-modal {
  display: grid;
  gap: 14px;
  padding: 20px;
  border: 1px solid var(--color-border);
  border-radius: var(--modal-border-radius, 20px);
  background: var(--color-bg-surface, #ffffff);
  box-shadow: var(--shadow-panel, 0 18px 50px rgba(10, 32, 52, 0.08));
}

.theme-preview-modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.theme-preview-modal-header strong {
  color: var(--color-text-primary);
  font-size: 16px;
  font-weight: 700;
}

.theme-preview-modal-close {
  color: var(--color-text-muted);
  font-size: 20px;
  cursor: pointer;
}

.theme-preview-modal-body {
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.5;
}

.theme-preview-modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  padding-top: 10px;
  border-top: 1px solid var(--color-border);
}

/* ── Toast ── */
.theme-preview-toast-group {
  display: grid;
  gap: 8px;
}

.theme-preview-toast {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 14px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
  border: 1px solid var(--color-border);
  background: var(--color-bg-surface);
}

.theme-preview-toast-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}

.theme-preview-toast-success {
  color: var(--color-success);
  background: var(--color-success-soft);
  border-color: rgba(28, 124, 77, 0.16);
}

.theme-preview-toast-warning {
  color: var(--color-warning);
  background: var(--color-warning-soft);
  border-color: rgba(178, 116, 7, 0.14);
}

.theme-preview-toast-danger {
  color: var(--color-danger);
  background: var(--color-danger-soft);
  border-color: rgba(191, 74, 49, 0.12);
}

/* ── Preset Cards ── */
.preset-card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 16px;
}

.preset-card {
  display: grid;
  gap: 10px;
  cursor: pointer;
  border-radius: 12px;
  padding: 8px;
  border: 2px solid transparent;
  background: var(--color-bg-surface, #ffffff);
  transition: border-color 150ms ease, box-shadow 150ms ease;
}

.preset-card:hover {
  box-shadow: 0 4px 12px rgba(0, 21, 41, 0.06);
}

.preset-card-active {
  border-color: var(--color-action-primary, #646cff);
  box-shadow: 0 0 0 3px rgba(100, 108, 255, 0.12);
}

.preset-card-preview {
  position: relative;
  height: 80px;
  border-radius: 8px;
  border: 1px solid var(--color-border-default, #e2e8f0);
  overflow: hidden;
  display: grid;
  gap: 6px;
  padding: 8px;
}

.preset-card-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 6px;
  border-radius: 4px;
}

.preset-card-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}

.preset-card-line {
  height: 4px;
  border-radius: 2px;
  flex: 1;
  opacity: 0.6;
}

.preset-card-body {
  display: grid;
  gap: 4px;
}

.preset-card-block {
  height: 10px;
  border-radius: 3px;
  opacity: 0.5;
}

.preset-card-btn {
  position: absolute;
  bottom: 8px;
  right: 8px;
  width: 20px;
  height: 10px;
  border-radius: 5px;
}

.preset-card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}

.preset-card-name {
  font-size: 12px;
  font-weight: 600;
  color: var(--color-text-primary, #1e293b);
}

.preset-card-modes {
  display: flex;
  align-items: center;
  gap: 6px;
}

.preset-mode-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  border: 2px solid var(--color-border-default, #e2e8f0);
  padding: 0;
  cursor: pointer;
  transition: transform 120ms ease, border-color 120ms ease, box-shadow 120ms ease;
}

.preset-mode-dot:hover {
  transform: scale(1.15);
}

.preset-mode-light {
  background: #ffffff;
}

.preset-mode-dark {
  background: #0f172a;
  border-color: #334155;
}

.preset-mode-active {
  border-color: var(--color-action-primary, #646cff);
  box-shadow: 0 0 0 2px rgba(100, 108, 255, 0.25);
}
</style>

