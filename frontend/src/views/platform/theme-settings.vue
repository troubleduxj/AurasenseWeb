<script setup lang="ts">
/**
 * Theme Settings – 品牌色与主题配置
 *
 * 功能：
 * 1. 色相滑块实时预览主色变化
 * 2. 预设选择（Industrial Blue / Contrast / Fresh）
 * 3. 模式切换（Light / Dark / Auto）
 * 4. 保存到后端 theme.settings（system_config_entries）
 * 5. 导入/导出主题配置 JSON
 */

import { computed, ref, watch, onBeforeUnmount, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import {
  useThemeContext,
  resolveThemePreset,
  resolveThemeTokens,
  exportThemeDraft,
  importThemeDraft,
  normalizePresetName,
  type ThemePreset,
} from "@monitor-platform/ui";
import { usePlatformSettingsStore } from "@/store/system/platformSettings";

const { t } = useI18n();
const theme = useThemeContext();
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
    preset: normalizePresetName(s.preset),
    hue: s.brand.hue ?? 215,
    saturation: s.brand.saturation ?? 0.85,
    allowUserOverride: s.allow_user_override ?? true,
  };
  syncEditingFromSaved();
}

onMounted(async () => {
  await platformSettingsStore.ensureLoaded();
  syncSavedFromStore();
});

// ── 实时预览 ──
function resolvePreviewPreset(
  presetName: string,
  hue: number,
  saturation: number,
  name = presetName,
): ThemePreset {
  return resolveThemePreset(presetName, {
    customHue: hue,
    customSaturation: saturation,
    resolvedName: name,
  });
}

function resolvePreviewTokens(options: {
  presetName: string;
  mode: "light" | "dark" | "auto";
  hue: number;
  saturation: number;
}) {
  return resolveThemeTokens(
    {
      preset: options.presetName,
      mode: options.mode,
      customHue: options.hue,
      customSaturation: options.saturation,
    },
    { systemIsDark: theme.isDark.value },
  );
}

function updatePreview() {
  if (!previewContainerRef.value) return;
  const tokens = resolvePreviewTokens({
    presetName: editingPreset.value,
    mode: editingMode.value,
    hue: editingHue.value,
    saturation: editingSaturation.value,
  });
  const el = previewContainerRef.value;
  for (const [key, value] of Object.entries(tokens)) {
    el.style.setProperty(key, value);
  }
}

watch([editingHue, editingSaturation, editingPreset, editingMode], updatePreview, {
  immediate: true,
});

// ── 全局实时预览 ──
const globalPreviewActive = ref(false);

function startGlobalPreview() {
  globalPreviewActive.value = true;
  theme.previewTheme({
    mode: editingMode.value,
    preset: editingPreset.value,
    customHue: editingHue.value,
    customSaturation: editingSaturation.value,
  });
}

function stopGlobalPreview() {
  if (globalPreviewActive.value) {
    theme.clearPreview();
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
    theme.setAllowUserOverride(editingAllowUserOverride.value);
    theme.commitTheme({
      mode: editingMode.value,
      preset: editingPreset.value,
      customHue: editingHue.value,
      customSaturation: editingSaturation.value,
    });

    await platformSettingsStore.saveThemeSettings({
      mode: editingMode.value,
      preset: editingPreset.value,
      brand: {
        hue: editingHue.value,
        saturation: editingSaturation.value,
      },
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
  const preset = resolvePreviewPreset(
    editingPreset.value,
    editingHue.value,
    editingSaturation.value,
    editingPreset.value,
  );
  const json = exportThemeDraft({
    preset: editingPreset.value,
    mode: editingMode.value,
    customHue: editingHue.value,
    customSaturation: editingSaturation.value,
  });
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
      const imported = importThemeDraft(text);
      editingPreset.value = normalizePresetName(imported.preset);
      editingHue.value = imported.customHue;
      editingSaturation.value = imported.customSaturation;
      if (imported.mode) {
        editingMode.value = imported.mode;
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
    const tokens = resolvePreviewTokens({
      presetName: editingPreset.value,
      mode: editingMode.value,
      hue: editingHue.value,
      saturation: editingSaturation.value,
    });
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

const PRESET_ORDER = ["industrial-blue", "enterprise-pro", "contrast", "fresh"] as const;

interface PresetPreviewTone {
  mode: "light" | "dark";
  primary: string;
  bgPage: string;
  bgSurface: string;
  bgSurfaceAlt: string;
  textPrimary: string;
  textMuted: string;
  border: string;
}

interface PresetPreviewInfo {
  name: string;
  label: string;
  light: PresetPreviewTone;
  dark: PresetPreviewTone;
}

function createPresetPreviewTone(presetName: string, mode: "light" | "dark"): PresetPreviewTone {
  const tokens = resolveThemeTokens({
    preset: presetName,
    mode,
  });

  return {
    mode,
    primary: tokens["--color-action-primary"] || "#2f6cae",
    bgPage: tokens["--color-bg-page"] || "#e6edf5",
    bgSurface: tokens["--color-bg-surface"] || "#ffffff",
    bgSurfaceAlt: tokens["--color-bg-surface-alt"] || "#f7f9fc",
    textPrimary: tokens["--color-text-primary"] || "#142535",
    textMuted: tokens["--color-text-muted"] || "#94a3b8",
    border: tokens["--color-border-default"] || "rgba(22, 44, 66, 0.12)",
  };
}

const presetPreviews = computed<PresetPreviewInfo[]>(() =>
  PRESET_ORDER.map((name) => ({
    name,
    label: t(`platform.theme.preset.${name}`),
    light: createPresetPreviewTone(name, "light"),
    dark: createPresetPreviewTone(name, "dark"),
  })),
);

const activePresetLabel = computed(() =>
  presetPreviews.value.find((item) => item.name === editingPreset.value)?.label ?? editingPreset.value,
);

const activeModeLabel = computed(() => t(`platform.theme.mode.${editingMode.value}`));

function selectPresetAndMode(presetName: string, mode: "light" | "dark") {
  editingPreset.value = normalizePresetName(presetName);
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
      class="theme-inline-alert"
    >
      <span>{{ importError }}</span>
    </div>
    <div
      v-if="saveError"
      class="theme-inline-alert"
    >
      <span>{{ saveError }}</span>
    </div>

    <div class="form-grid theme-settings-grid" style="gap: 24px;">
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
              <div class="preset-card-preview-grid">
                <button
                  class="preset-card-preview"
                  :class="{ 'preset-card-preview-active': editingPreset === preset.name && editingMode === 'light' }"
                  type="button"
                  :style="{
                    '--preset-accent': preset.light.primary,
                    '--preset-page': preset.light.bgPage,
                    '--preset-surface': preset.light.bgSurface,
                    '--preset-surface-alt': preset.light.bgSurfaceAlt,
                    '--preset-text': preset.light.textPrimary,
                    '--preset-text-muted': preset.light.textMuted,
                    '--preset-border': preset.light.border,
                  }"
                  @click.stop="selectPresetAndMode(preset.name, 'light')"
                >
                  <span class="preset-card-preview-label">{{ t("platform.theme.mode.light") }}</span>
                  <div class="preset-card-header">
                    <span class="preset-card-dot"></span>
                    <span class="preset-card-line"></span>
                  </div>
                  <div class="preset-card-body">
                    <span class="preset-card-block"></span>
                    <span class="preset-card-block preset-card-block-muted"></span>
                  </div>
                  <div class="preset-card-btn"></div>
                </button>
                <button
                  class="preset-card-preview"
                  :class="{ 'preset-card-preview-active': editingPreset === preset.name && editingMode === 'dark' }"
                  type="button"
                  :style="{
                    '--preset-accent': preset.dark.primary,
                    '--preset-page': preset.dark.bgPage,
                    '--preset-surface': preset.dark.bgSurface,
                    '--preset-surface-alt': preset.dark.bgSurfaceAlt,
                    '--preset-text': preset.dark.textPrimary,
                    '--preset-text-muted': preset.dark.textMuted,
                    '--preset-border': preset.dark.border,
                  }"
                  @click.stop="selectPresetAndMode(preset.name, 'dark')"
                >
                  <span class="preset-card-preview-label">{{ t("platform.theme.mode.dark") }}</span>
                  <div class="preset-card-header">
                    <span class="preset-card-dot"></span>
                    <span class="preset-card-line"></span>
                  </div>
                  <div class="preset-card-body">
                    <span class="preset-card-block"></span>
                    <span class="preset-card-block preset-card-block-muted"></span>
                  </div>
                  <div class="preset-card-btn"></div>
                </button>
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
      <div class="theme-preview-panel">
        <div class="schema-form-section-header" style="margin-bottom: 16px;">
          <h3>{{ t("platform.theme.previewLabel") }}</h3>
          <p>{{ t("platform.theme.previewHint") }}</p>
        </div>
        <div ref="previewContainerRef" class="theme-preview-box">
          <div class="theme-preview-shell">
            <aside class="theme-preview-sidebar">
              <div class="theme-preview-brand-panel">
                <div class="theme-preview-mark">ASW</div>
                <div>
                  <div class="theme-preview-title">AurasenseWeb</div>
                  <div class="theme-preview-subtitle">{{ activePresetLabel }}</div>
                </div>
              </div>

              <div class="theme-preview-nav-group">
                <div class="theme-preview-nav-group-label">Dashboard</div>
                <div class="theme-preview-nav-link theme-preview-nav-link-active">
                  <span class="theme-preview-nav-icon"></span>
                  <span>Home</span>
                  <span class="theme-preview-nav-count">3</span>
                </div>
                <div class="theme-preview-nav-link">
                  <span class="theme-preview-nav-icon"></span>
                  <span>Analytics</span>
                </div>
              </div>

              <div class="theme-preview-nav-group">
                <div class="theme-preview-nav-group-label">System</div>
                <div class="theme-preview-nav-link">
                  <span class="theme-preview-nav-icon"></span>
                  <span>Users</span>
                </div>
                <div class="theme-preview-nav-link">
                  <span class="theme-preview-nav-icon"></span>
                  <span>Menus</span>
                </div>
              </div>
            </aside>

            <div class="theme-preview-main">
              <div class="theme-preview-topbar">
                <div class="theme-preview-breadcrumb">
                  <span>Platform</span>
                  <span>/</span>
                  <strong>{{ activeModeLabel }}</strong>
                </div>
                <div class="theme-preview-topbar-actions">
                  <span class="theme-preview-topbar-pill">Realtime</span>
                  <span class="theme-preview-topbar-pill theme-preview-topbar-pill-muted">4 Alerts</span>
                </div>
              </div>

              <div class="theme-preview-tabbar">
                <span class="theme-preview-tab theme-preview-tab-active">Theme</span>
                <span class="theme-preview-tab">Workbench</span>
                <span class="theme-preview-tab">Monitor</span>
              </div>

              <div class="theme-preview-workbench">
                <div class="theme-preview-banner">
                  <div class="theme-preview-banner-copy">
                    <strong>System Notice</strong>
                    <span>This banner demonstrates status color tokens.</span>
                  </div>
                  <div class="theme-preview-banner-actions">
                    <span class="theme-preview-pill">Info</span>
                  </div>
                </div>

                <div class="theme-preview-stat-grid">
                  <div class="theme-preview-stat-card theme-preview-stat-card-accent">
                    <span class="theme-preview-stat-label">Active Sessions</span>
                    <strong>1,248</strong>
                    <span class="theme-preview-stat-note">Realtime workspace signal</span>
                  </div>
                  <div class="theme-preview-stat-card theme-preview-stat-card-success">
                    <span class="theme-preview-stat-label">Online Devices</span>
                    <strong>326</strong>
                    <span class="theme-preview-stat-note">Stable telemetry stream</span>
                  </div>
                  <div class="theme-preview-stat-card theme-preview-stat-card-warning">
                    <span class="theme-preview-stat-label">Pending Alerts</span>
                    <strong>12</strong>
                    <span class="theme-preview-stat-note">Need operator attention</span>
                  </div>
                </div>

                <div class="theme-preview-content-grid">
                  <div class="theme-preview-card">
                    <div class="theme-preview-card-title">Workbench Signals</div>
                    <div class="theme-preview-card-text">
                      This area reveals how cards, buttons, tags and surface hierarchy respond to the active theme.
                    </div>
                    <div class="theme-preview-actions">
                      <span class="theme-preview-pill">Primary</span>
                      <span class="theme-preview-pill theme-preview-pill-success">Success</span>
                      <span class="theme-preview-pill theme-preview-pill-warning">Warning</span>
                      <span class="theme-preview-pill theme-preview-pill-danger">Danger</span>
                    </div>

                    <div class="theme-preview-form">
                      <div class="theme-preview-input">Input field preview</div>
                      <div class="theme-preview-button-bar">
                        <div class="theme-preview-button theme-preview-button-secondary">Cancel</div>
                        <div class="theme-preview-button">Button Preview</div>
                      </div>
                    </div>
                  </div>

                  <div class="theme-preview-side-stack">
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

                <div class="theme-preview-modal">
                  <div class="theme-preview-modal-header">
                    <strong>Modal Title</strong>
                    <span class="theme-preview-modal-close">×</span>
                  </div>
                  <div class="theme-preview-modal-body">
                    This modal demonstrates surface, border and shadow tokens across different visual systems.
                  </div>
                  <div class="theme-preview-modal-footer">
                    <div class="theme-preview-button theme-preview-button-sm theme-preview-button-secondary">Cancel</div>
                    <div class="theme-preview-button theme-preview-button-sm">Confirm</div>
                  </div>
                </div>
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
  background: var(--color-action-primary);
  border: 2px solid white;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.2);
  margin-top: -6px;
}

.theme-preview-box {
  min-width: 0;
  min-height: 400px;
  max-height: min(700px, calc(100vh - 252px));
  padding: 14px;
  border: 1px solid var(--panel-border);
  border-radius: 20px;
  background: var(--color-bg-page, var(--panel-soft-bg));
  box-shadow: var(--panel-shadow);
  overflow: auto;
  scrollbar-gutter: stable both-edges;
}

.theme-preview-shell {
  display: grid;
  width: 100%;
  grid-template-columns: 164px minmax(0, 1fr);
  min-height: 0;
  border: 1px solid var(--color-border-default);
  border-radius: 16px;
  overflow: hidden;
  background: var(--color-bg-page);
}

.theme-preview-sidebar {
  display: grid;
  align-content: start;
  gap: 12px;
  padding: 12px 10px;
  background: var(--sidebar-bg, var(--layout-sidebar-bg, #0f2234));
  color: var(--sidebar-foreground, var(--color-text-inverse));
  border-right: 1px solid var(--sidebar-border, rgba(255, 255, 255, 0.08));
  box-shadow: var(--sidebar-box-shadow, none);
}

.theme-preview-brand-panel {
  display: grid;
  grid-template-columns: 38px minmax(0, 1fr);
  gap: 8px;
  align-items: center;
  padding: 8px;
  border-radius: var(--brand-panel-radius, 14px);
  background: var(--brand-panel-bg, rgba(255, 255, 255, 0.05));
  border: 1px solid var(--brand-panel-border, transparent);
  box-shadow: var(--brand-panel-shadow, none);
}

.theme-preview-mark {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 11px;
  background: var(--brand-mark-bg, var(--color-action-primary));
  color: var(--color-on-brand, white);
  font-size: 13px;
  font-weight: 800;
  border: 1px solid var(--brand-mark-border, transparent);
  box-shadow: var(--brand-mark-shadow, none);
}

.theme-preview-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--brand-title-color, var(--color-text-primary));
}

.theme-preview-subtitle {
  font-size: 10px;
  color: var(--brand-subtitle-color, var(--color-text-secondary));
}

.theme-preview-nav-group {
  display: grid;
  gap: 6px;
}

.theme-preview-nav-group-label {
  padding: 0 6px;
  color: var(--nav-group-text-muted, var(--color-text-muted));
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.theme-preview-nav-link {
  display: grid;
  grid-template-columns: 20px minmax(0, 1fr) auto;
  align-items: center;
  gap: 7px;
  min-height: 32px;
  padding: 0 7px;
  border-radius: var(--nav-link-radius, 10px);
  border: 1px solid var(--nav-link-border, transparent);
  background: transparent;
  color: var(--nav-link-color, currentColor);
  font-size: 11px;
  font-weight: 600;
}

.theme-preview-nav-link-active {
  background: var(--nav-link-active-bg, var(--color-action-primary-soft));
  border-color: var(--nav-link-active-border, transparent);
  color: var(--nav-link-active-color, var(--nav-link-color, currentColor));
  box-shadow: var(--nav-link-active-shadow, none);
}

.theme-preview-nav-icon {
  width: 14px;
  height: 14px;
  border-radius: var(--nav-link-icon-radius, 6px);
  background: var(--nav-link-icon-bg, rgba(255, 255, 255, 0.08));
  box-shadow: var(--nav-link-icon-shadow, none);
}

.theme-preview-nav-link-active .theme-preview-nav-icon {
  background: var(--nav-link-active-icon-bg, var(--nav-link-icon-bg, rgba(255, 255, 255, 0.08)));
  box-shadow: var(--nav-link-active-icon-shadow, none);
}

.theme-preview-nav-count {
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--nav-count-bg, rgba(255, 255, 255, 0.08));
  color: var(--nav-count-color, currentColor);
  font-size: 10px;
}

.theme-preview-main {
  display: grid;
  grid-template-rows: auto auto 1fr;
  min-width: 0;
  background: var(--color-bg-page);
}

.theme-preview-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 48px;
  padding: 8px 12px;
  background: var(--layout-topbar-bg, var(--color-bg-surface));
  border-bottom: 1px solid var(--layout-topbar-border, var(--color-border-default));
  box-shadow: var(--layout-topbar-shadow, none);
}

.theme-preview-breadcrumb {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--breadcrumb-color, var(--color-text-secondary));
  font-size: 12px;
}

.theme-preview-breadcrumb strong {
  color: var(--breadcrumb-current-color, var(--color-text-primary));
}

.theme-preview-topbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.theme-preview-topbar-pill {
  padding: 5px 9px;
  border-radius: 999px;
  background: var(--topbar-pill-bg, var(--color-bg-surface));
  border: 1px solid var(--topbar-pill-border, var(--color-border-default));
  box-shadow: var(--topbar-pill-shadow, none);
  color: var(--color-text-primary);
  font-size: 11px;
  font-weight: 600;
}

.theme-preview-topbar-pill-muted {
  color: var(--color-text-secondary);
}

.theme-preview-tabbar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  min-height: 34px;
  background: var(--tab-bar-bg, var(--color-bg-surface-alt));
  border-bottom: 1px solid var(--color-border-default);
  overflow-x: auto;
}

.theme-preview-tab {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 26px;
  padding: 0 9px;
  border-radius: var(--tab-item-radius, 9px);
  color: var(--color-text-secondary);
  font-size: 11px;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

.theme-preview-tab-active {
  background: var(--tab-item-active-bg, var(--color-bg-surface));
  color: var(--color-text-primary);
  box-shadow: var(--tab-item-active-shadow, none);
}

.theme-preview-workbench {
  display: grid;
  align-content: start;
  gap: 10px;
  padding: 12px;
}

.theme-preview-stat-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}

.theme-preview-stat-card {
  display: grid;
  gap: 5px;
  padding: 12px;
  border-radius: var(--workbench-widget-radius, var(--card-radius));
  border: 1px solid var(--workbench-widget-border, var(--card-border));
  background: var(--workbench-widget-bg, var(--card-bg));
  box-shadow: var(--workbench-widget-shadow, var(--card-shadow));
}

.theme-preview-stat-card strong {
  color: var(--color-text-primary);
  font-size: 18px;
  line-height: 1;
}

.theme-preview-stat-label {
  color: var(--color-text-secondary);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.theme-preview-stat-note {
  color: var(--color-text-muted);
  font-size: 10px;
}

.theme-preview-stat-card-accent {
  background: var(--surface-accent-bg, var(--workbench-widget-bg, var(--card-bg)));
}

.theme-preview-stat-card-success {
  background: linear-gradient(180deg, color-mix(in srgb, var(--color-status-success-soft) 88%, var(--color-bg-surface)) 0%, var(--workbench-widget-bg, var(--card-bg)) 100%);
}

.theme-preview-stat-card-warning {
  background: linear-gradient(180deg, color-mix(in srgb, var(--color-status-warning-soft) 88%, var(--color-bg-surface)) 0%, var(--workbench-widget-bg, var(--card-bg)) 100%);
}

.theme-preview-content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 10px;
}

.theme-preview-side-stack {
  display: grid;
  align-content: start;
  gap: 10px;
}

.theme-preview-card {
  padding: 12px;
  border-radius: var(--card-radius);
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  box-shadow: var(--card-shadow);
}

.theme-preview-card-title {
  font-size: 13px;
  font-weight: 700;
  color: var(--color-text-primary);
  margin-bottom: 8px;
}

.theme-preview-card-text {
  font-size: 12px;
  color: var(--color-text-secondary);
  margin-bottom: 8px;
}

.theme-preview-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.theme-preview-pill {
  display: inline-flex;
  padding: 3px 8px;
  border-radius: 999px;
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  background: var(--color-action-primary-soft);
  color: var(--color-action-primary);
}

.theme-preview-pill-success {
  background: var(--color-status-success-soft);
  color: var(--color-status-success);
}

.theme-preview-pill-warning {
  background: var(--color-status-warning-soft);
  color: var(--color-status-warning);
}

.theme-preview-pill-danger {
  background: var(--color-status-danger-soft);
  color: var(--color-status-danger);
}

.theme-preview-form {
  display: grid;
  gap: 7px;
  margin-top: 10px;
}

.theme-preview-input {
  padding: 9px 11px;
  border: 1px solid var(--input-border, var(--color-border-emphasis));
  border-radius: 12px;
  background: var(--input-bg);
  color: var(--color-text-primary);
  font-size: 12px;
}

.theme-preview-button-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.theme-preview-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 7px 12px;
  border-radius: 9px;
  font-size: 12px;
  font-weight: 700;
  background: var(--button-primary-bg);
  color: var(--button-primary-text);
  box-shadow: var(--button-primary-shadow);
  text-align: center;
}

.theme-preview-button-secondary {
  background: var(--button-secondary-bg);
  color: var(--button-secondary-text, var(--color-action-primary-strong));
  border: 1px solid var(--button-secondary-border);
  box-shadow: none;
}

.theme-preview-button-sm {
  padding: 5px 10px;
  font-size: 11px;
}

/* ── Banner ── */
.theme-preview-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: var(--banner-padding);
  border: 1px solid var(--banner-info-border);
  border-radius: var(--banner-radius);
  background: var(--banner-info-bg);
  box-shadow: var(--banner-soft-ring);
}

.theme-preview-banner-copy strong {
  display: block;
  color: var(--color-text-primary);
  font-size: 13px;
  font-weight: 700;
  margin-bottom: 2px;
}

.theme-preview-banner-copy span {
  color: var(--banner-info-text);
  font-size: 12px;
  opacity: 0.86;
}

.theme-preview-banner-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-shrink: 0;
}

/* ── Table ── */
.theme-preview-table-wrap {
  border: 1px solid var(--panel-border);
  border-radius: var(--panel-radius);
  overflow: hidden;
  background: var(--panel-bg);
  box-shadow: var(--panel-soft-shadow);
}

.theme-preview-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.theme-preview-table thead th {
  padding: var(--table-cell-padding);
  border-bottom: 1px solid var(--table-header-border);
  background: var(--table-header-bg);
  color: var(--table-header-text);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  text-align: left;
}

.theme-preview-table tbody td {
  padding: var(--table-cell-padding);
  border-bottom: 1px solid var(--table-row-border);
  color: var(--color-text-primary);
}

.theme-preview-table tbody tr:last-child td {
  border-bottom: none;
}

.theme-preview-table tbody tr:hover {
  background: var(--table-row-hover-bg);
}

/* ── Modal ── */
.theme-preview-modal {
  display: grid;
  gap: 10px;
  padding: 12px;
  border: 1px solid var(--modal-border);
  border-radius: var(--modal-radius);
  background: var(--modal-bg);
  box-shadow: var(--modal-shadow);
}

.theme-settings-grid {
  align-items: start;
  grid-template-columns: minmax(0, 1fr) minmax(0, 0.9fr);
}

.theme-preview-panel {
  min-width: 0;
}

.theme-preview-box::-webkit-scrollbar,
.theme-preview-tabbar::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

.theme-preview-box::-webkit-scrollbar-thumb,
.theme-preview-tabbar::-webkit-scrollbar-thumb {
  border-radius: 999px;
  background: color-mix(in srgb, var(--color-action-primary) 28%, transparent);
}

.theme-preview-box::-webkit-scrollbar-track,
.theme-preview-tabbar::-webkit-scrollbar-track {
  background: transparent;
}

@media (max-width: 1280px) {
  .theme-settings-grid {
    grid-template-columns: 1fr;
  }

  .theme-preview-box {
    max-height: none;
  }

  .theme-preview-shell {
    grid-template-columns: 1fr;
  }

  .theme-preview-sidebar {
    border-right: none;
    border-bottom: 1px solid var(--sidebar-border, rgba(255, 255, 255, 0.08));
  }

  .theme-preview-stat-grid,
  .theme-preview-content-grid {
    grid-template-columns: 1fr;
  }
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
  border-top: 1px solid var(--modal-footer-border);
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
  padding: var(--toast-padding);
  border-radius: var(--toast-radius);
  font-size: 13px;
  font-weight: 600;
  border: 1px solid var(--toast-border);
  background: var(--toast-bg);
  box-shadow: var(--toast-shadow);
}

.theme-preview-toast-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  flex-shrink: 0;
}

.theme-preview-toast-success {
  color: var(--banner-success-text);
  background: var(--banner-success-bg);
  border-color: var(--banner-success-border);
}

.theme-preview-toast-warning {
  color: var(--banner-warning-text);
  background: var(--banner-warning-bg);
  border-color: var(--banner-warning-border);
}

.theme-preview-toast-danger {
  color: var(--banner-danger-text);
  background: var(--banner-danger-bg);
  border-color: var(--banner-danger-border);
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
  background: var(--color-bg-surface);
  transition: border-color 150ms ease, box-shadow 150ms ease;
}

.preset-card:hover {
  box-shadow: var(--shadow-soft);
}

.preset-card-active {
  border-color: var(--color-action-primary);
  box-shadow: 0 0 0 3px var(--tag-active-ring);
}

.preset-card-preview-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}

.preset-card-preview {
  position: relative;
  height: 88px;
  border-radius: 8px;
  border: 1px solid var(--preset-border);
  overflow: hidden;
  display: grid;
  gap: 6px;
  padding: 8px;
  background: var(--preset-page);
  color: var(--preset-text);
  text-align: left;
  cursor: pointer;
  transition: transform 120ms ease, box-shadow 120ms ease, border-color 120ms ease;
}

.preset-card-preview:hover {
  transform: translateY(-1px);
  box-shadow: var(--shadow-soft);
}

.preset-card-preview-active {
  border-color: var(--preset-accent);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--preset-accent) 22%, transparent);
}

.preset-card-preview-label {
  font-size: 10px;
  font-weight: 700;
  line-height: 1;
  color: var(--preset-text-muted);
  letter-spacing: 0.04em;
  text-transform: uppercase;
}

.preset-card-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 6px;
  border-radius: 4px;
  background: var(--preset-surface);
}

.preset-card-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
  background: var(--preset-accent);
}

.preset-card-line {
  height: 4px;
  border-radius: 2px;
  flex: 1;
  opacity: 0.6;
  background: var(--preset-accent);
}

.preset-card-body {
  display: grid;
  gap: 4px;
}

.preset-card-block {
  height: 10px;
  border-radius: 3px;
  background: var(--preset-surface);
}

.preset-card-block-muted {
  background: var(--preset-surface-alt);
}

.preset-card-btn {
  position: absolute;
  bottom: 8px;
  right: 8px;
  width: 20px;
  height: 10px;
  border-radius: 5px;
  background: var(--preset-accent);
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
  color: var(--color-text-primary);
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
  border: 2px solid var(--color-border-default);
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
  border-color: var(--color-action-primary);
  box-shadow: 0 0 0 2px var(--tag-active-ring);
}

.theme-inline-alert {
  margin: 0 0 12px;
  padding: 8px 12px;
  border: 1px solid color-mix(in srgb, var(--color-status-danger) 22%, transparent);
  border-radius: 10px;
  background: var(--color-bg-danger-soft);
  color: var(--color-text-danger);
  font-size: 13px;
}
</style>

