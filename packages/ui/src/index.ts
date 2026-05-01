/**
 * @monitor-platform/ui – Schema-driven component library
 *
 * Re-exports the platform's core UI primitives, schema types,
 * and theme system so that third-party plugins can consume them
 * without copying source.
 */

// ── Theme System ──
export { default as ThemeProvider } from "./theme/ThemeProvider.vue";
export { useTheme } from "./theme/useTheme";
export { useThemeContext, themeContextKey } from "./theme/useThemeContext";
export {
  resolveThemePreset,
  resolveThemeTokens,
  exportThemeDraft,
  importThemeDraft,
} from "./theme/themeTools";
export {
  applyTheme,
  generatePreviewCss,
  applyPreview,
  removePreview,
  uninstallTheme,
  generateTokens,
  createCustomPreset,
  generateColorTokensOnly,
  exportThemeConfig,
  importThemeConfig,
} from "./theme/themeEngine";
export {
  generatePalette,
  paletteToCssVars,
  inspectHex,
} from "./theme/tokens/colors";
export {
  defaultSpacingTokens,
  compactSpacingTokens,
  spacingTokensToCssVars,
} from "./theme/tokens/spacing";
export {
  defaultComponentTokens,
  componentTokensToCssVars,
  type ComponentTokens,
} from "./theme/tokens/components";
export {
  mix,
  primaryMix,
  dangerMix,
  successMix,
  textMix,
  borderMix,
  generateMixTokens,
} from "./theme/tokens/colorMix";
export {
  registerPreset,
  getPreset,
  listPresets,
  listPresetNames,
  hasPreset,
  initDefaultPresets,
  normalizePresetName,
} from "./theme/presets";
export { industrialBluePreset } from "./theme/presets/industrial-blue";

// Theme types
export type {
  ThemePresetName,
  ThemeMode,
  ThemePreset,
  ThemeTokens,
  UserThemePreference,
  ThemeEngineConfig,
  SemanticMapping,
  LayoutTokens,
  DensityMode,
} from "./theme/types";
export type { ColorScale, Palette, PaletteOptions } from "./theme/tokens/colors";
export type { SpacingTokens } from "./theme/tokens/spacing";
export type { UseThemeReturn } from "./theme/useTheme";

// Base primitives
export { default as BaseBanner } from "./components/BaseBanner.vue";
export { default as BaseButton } from "./components/BaseButton.vue";
export { default as BaseCard } from "./components/BaseCard.vue";
export { default as BaseCheckbox } from "./components/BaseCheckbox.vue";
export { default as BaseDetailList } from "./components/BaseDetailList.vue";
export { default as BaseEmptyState } from "./components/BaseEmptyState.vue";
export { default as BaseFieldShell } from "./components/BaseFieldShell.vue";
export { default as BaseInput } from "./components/BaseInput.vue";
export { default as BaseMetricCard } from "./components/BaseMetricCard.vue";
export { default as BaseModalHeader } from "./components/BaseModalHeader.vue";
export { default as BasePagination } from "./components/BasePagination.vue";
export { default as BasePanel } from "./components/BasePanel.vue";
export { default as BaseSectionHeader } from "./components/BaseSectionHeader.vue";
export { default as BaseSelect } from "./components/BaseSelect.vue";
export { default as BaseStatusPill } from "./components/BaseStatusPill.vue";
export { default as BaseTableShell } from "./components/BaseTableShell.vue";
export { default as BaseTimelineCard } from "./components/BaseTimelineCard.vue";
export { default as BaseToolbar } from "./components/BaseToolbar.vue";

// Schema types
export type {
  SchemaFormField,
  SchemaFormSection,
  SchemaFormCondition,
  SchemaFormConditionRule,
  SchemaFormFieldType,
  SchemaFormOption,
} from "./types/formSchema";
export type {
  SchemaFilterField,
  SchemaFilterOption,
} from "./types/filterSchema";
export type {
  SchemaTableColumn,
  SchemaAction,
  SchemaCatalogCardSchema,
  SchemaCatalogBadge,
  SchemaCatalogMetaField,
  SchemaColumnAlign,
  SchemaActionButtonType,
} from "./types/displaySchema";
export type {
  SchemaDetailField,
  SchemaDetailSection,
  SchemaDetailSummaryItem,
  SchemaDetailTimelineAction,
  SchemaDetailTimelineItem,
  SchemaDetailValue,
} from "./types/detailSchema";

// Schema templates (factory functions)
export {
  textField,
  selectField,
  numberField,
  textareaField,
  dateField,
  checkboxField,
  statusColumn,
  textColumn,
  actionsColumn,
} from "./types/schemaTemplates";

// Utility: install all components as a Vue plugin
import type { App } from "vue";
import BaseBanner from "./components/BaseBanner.vue";
import BaseButton from "./components/BaseButton.vue";
import BaseCard from "./components/BaseCard.vue";
import BaseCheckbox from "./components/BaseCheckbox.vue";
import BaseDetailList from "./components/BaseDetailList.vue";
import BaseEmptyState from "./components/BaseEmptyState.vue";
import BaseFieldShell from "./components/BaseFieldShell.vue";
import BaseInput from "./components/BaseInput.vue";
import BaseMetricCard from "./components/BaseMetricCard.vue";
import BaseModalHeader from "./components/BaseModalHeader.vue";
import BasePagination from "./components/BasePagination.vue";
import BasePanel from "./components/BasePanel.vue";
import BaseSectionHeader from "./components/BaseSectionHeader.vue";
import BaseSelect from "./components/BaseSelect.vue";
import BaseStatusPill from "./components/BaseStatusPill.vue";
import BaseTableShell from "./components/BaseTableShell.vue";
import BaseTimelineCard from "./components/BaseTimelineCard.vue";
import BaseToolbar from "./components/BaseToolbar.vue";

const components: Record<string, any> = {
  BaseBanner,
  BaseButton,
  BaseCard,
  BaseCheckbox,
  BaseDetailList,
  BaseEmptyState,
  BaseFieldShell,
  BaseInput,
  BaseMetricCard,
  BaseModalHeader,
  BasePagination,
  BasePanel,
  BaseSectionHeader,
  BaseSelect,
  BaseStatusPill,
  BaseTableShell,
  BaseTimelineCard,
  BaseToolbar,
};

export default {
  install(app: App) {
    for (const [name, comp] of Object.entries(components)) {
      app.component(name, comp);
    }
  },
};
