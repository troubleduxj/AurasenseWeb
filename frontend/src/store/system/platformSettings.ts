import { defineStore } from "pinia";

import {
  fetchSystemConfigs,
  updateSystemConfig,
  type SystemConfigEntry,
  type SystemConfigUpdatePayload,
} from "@/api/system/operations";
import { normalizePresetName } from "@monitor-platform/ui";
import type {
  BrandingSettings,
  FilterSettingItem,
  FilterSettingsConfig,
  LayoutSettings,
  NavigationSettings,
  PageSettingItem,
  PageSettingsConfig,
  PaginationMode,
  TableSettingItem,
  TableSettingsConfig,
  ToolbarMode,
  PageHeaderMode,
  ThemeSettings,
  ThemeMode,
  ThemeBrandSettings,
  ThemeDensity,
} from "@/types/platformSettings";

interface PlatformSettingsState {
  branding: BrandingSettings;
  filter: Required<FilterSettingsConfig>;
  layout: Required<LayoutSettings>;
  navigation: Required<NavigationSettings>;
  page: Required<PageSettingsConfig>;
  table: Required<TableSettingsConfig>;
  theme: Required<ThemeSettings>;
  loaded: boolean;
  loading: boolean;
}

const defaultPageItem: Required<PageSettingItem> = {
  header_mode: "default",
  show_summary_cards: true,
  show_page_description: true,
  toolbar_mode: "default",
};

const defaultTableItem: Required<TableSettingItem> = {
  page_size: 10,
  page_size_options: [10, 20, 50, 100],
  density: "compact",
  pagination_mode: "full",
  show_total: true,
  show_page_size_selector: true,
  show_quick_jumper: false,
};

const defaultFilterItem: Required<FilterSettingItem> = {
  initial_visible_count: 4,
  advanced_collapsed_default: true,
  collapsible: true,
  submit_button_icon_only: true,
  reset_button_icon_only: true,
};

const defaultLayoutSettings: Required<LayoutSettings> = {
  sidebar_collapsed_default: false,
  header_sticky: true,
  content_density: "compact",
  page_padding: "normal",
};

const defaultNavigationSettings: Required<NavigationSettings> = {
  sidebar_mode: "grouped",
  show_group_title: true,
  show_item_icon: true,
  remember_sidebar_state: true,
};

const defaultThemeSettings: Required<ThemeSettings> = {
  mode: "auto",
  preset: "industrial-blue",
  density: "default",
  brand: {
    hue: 215,
    saturation: 0.85,
  },
  primary_hue: 215,
  allow_user_override: true,
};

function createDefaultPageSettings(): Required<PageSettingsConfig> {
  return {
    default: { ...defaultPageItem },
    pages: {},
  };
}

function createDefaultTableSettings(): Required<TableSettingsConfig> {
  return {
    default: { ...defaultTableItem },
    pages: {},
  };
}

function createDefaultFilterSettings(): Required<FilterSettingsConfig> {
  return {
    default: { ...defaultFilterItem },
    pages: {},
  };
}

function createDefaultLayoutSettings(): Required<LayoutSettings> {
  return { ...defaultLayoutSettings };
}

function createDefaultNavigationSettings(): Required<NavigationSettings> {
  return { ...defaultNavigationSettings };
}

function createDefaultThemeSettings(): Required<ThemeSettings> {
  return { ...defaultThemeSettings };
}

function parseJsonValue<T>(value: string, fallback: T): T {
  try {
    return JSON.parse(value) as T;
  } catch {
    return fallback;
  }
}

function isObjectRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function normalizeHeaderMode(value: unknown): PageHeaderMode | undefined {
  return value === "default" || value === "compact" || value === "hidden" ? value : undefined;
}

function normalizeToolbarMode(value: unknown): ToolbarMode | undefined {
  return value === "default" || value === "compact" || value === "hidden" ? value : undefined;
}

function normalizePaginationMode(value: unknown): PaginationMode | undefined {
  return value === "simple" || value === "full" ? value : undefined;
}

function normalizeBoolean(value: unknown): boolean | undefined {
  return typeof value === "boolean" ? value : undefined;
}

function normalizePositiveInteger(value: unknown): number | undefined {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    return undefined;
  }

  const normalized = Math.floor(value);
  return normalized > 0 ? normalized : undefined;
}

function normalizePageItem(value: unknown): PageSettingItem {
  if (!isObjectRecord(value)) {
    return {};
  }

  const result: PageSettingItem = {};
  const headerMode = normalizeHeaderMode(value.header_mode);
  if (headerMode !== undefined) result.header_mode = headerMode;
  const showSummaryCards = normalizeBoolean(value.show_summary_cards);
  if (showSummaryCards !== undefined) result.show_summary_cards = showSummaryCards;
  const showPageDescription = normalizeBoolean(value.show_page_description);
  if (showPageDescription !== undefined) result.show_page_description = showPageDescription;
  const toolbarMode = normalizeToolbarMode(value.toolbar_mode);
  if (toolbarMode !== undefined) result.toolbar_mode = toolbarMode;

  return result;
}

function normalizeTableItem(value: unknown): TableSettingItem {
  if (!isObjectRecord(value)) {
    return {};
  }

  const pageSizeOptions = Array.isArray(value.page_size_options)
    ? value.page_size_options.map(normalizePositiveInteger).filter((item): item is number => typeof item === "number")
    : undefined;

  const result: TableSettingItem = {};
  const pageSize = normalizePositiveInteger(value.page_size);
  if (pageSize !== undefined) result.page_size = pageSize;
  if (pageSizeOptions?.length) result.page_size_options = Array.from(new Set(pageSizeOptions));
  if (value.density === "comfortable" || value.density === "compact") result.density = value.density;
  const paginationMode = normalizePaginationMode(value.pagination_mode);
  if (paginationMode !== undefined) result.pagination_mode = paginationMode;
  const showTotal = normalizeBoolean(value.show_total);
  if (showTotal !== undefined) result.show_total = showTotal;
  const showPageSizeSelector = normalizeBoolean(value.show_page_size_selector);
  if (showPageSizeSelector !== undefined) result.show_page_size_selector = showPageSizeSelector;
  const showQuickJumper = normalizeBoolean(value.show_quick_jumper);
  if (showQuickJumper !== undefined) result.show_quick_jumper = showQuickJumper;

  return result;
}

function normalizeFilterItem(value: unknown): FilterSettingItem {
  if (!isObjectRecord(value)) {
    return {};
  }

  const result: FilterSettingItem = {};
  const initialVisibleCount = normalizePositiveInteger(value.initial_visible_count);
  if (initialVisibleCount !== undefined) result.initial_visible_count = initialVisibleCount;
  const advancedCollapsedDefault = normalizeBoolean(value.advanced_collapsed_default);
  if (advancedCollapsedDefault !== undefined) result.advanced_collapsed_default = advancedCollapsedDefault;
  const collapsible = normalizeBoolean(value.collapsible);
  if (collapsible !== undefined) result.collapsible = collapsible;
  const submitButtonIconOnly = normalizeBoolean(value.submit_button_icon_only);
  if (submitButtonIconOnly !== undefined) result.submit_button_icon_only = submitButtonIconOnly;
  const resetButtonIconOnly = normalizeBoolean(value.reset_button_icon_only);
  if (resetButtonIconOnly !== undefined) result.reset_button_icon_only = resetButtonIconOnly;

  return result;
}

function normalizeLayoutSettings(value: unknown): Required<LayoutSettings> {
  if (!isObjectRecord(value)) {
    return createDefaultLayoutSettings();
  }

  return {
    sidebar_collapsed_default: normalizeBoolean(value.sidebar_collapsed_default) ?? defaultLayoutSettings.sidebar_collapsed_default,
    header_sticky: normalizeBoolean(value.header_sticky) ?? defaultLayoutSettings.header_sticky,
    content_density:
      value.content_density === "comfortable" || value.content_density === "compact"
        ? value.content_density
        : defaultLayoutSettings.content_density,
    page_padding:
      value.page_padding === "normal" || value.page_padding === "compact"
        ? value.page_padding
        : defaultLayoutSettings.page_padding,
  };
}

function normalizeNavigationSettings(value: unknown): Required<NavigationSettings> {
  if (!isObjectRecord(value)) {
    return createDefaultNavigationSettings();
  }

  return {
    sidebar_mode:
      value.sidebar_mode === "grouped" || value.sidebar_mode === "flat"
        ? value.sidebar_mode
        : defaultNavigationSettings.sidebar_mode,
    show_group_title: normalizeBoolean(value.show_group_title) ?? defaultNavigationSettings.show_group_title,
    show_item_icon: normalizeBoolean(value.show_item_icon) ?? defaultNavigationSettings.show_item_icon,
    remember_sidebar_state:
      normalizeBoolean(value.remember_sidebar_state) ?? defaultNavigationSettings.remember_sidebar_state,
  };
}

function normalizeThemeSettings(value: unknown): Required<ThemeSettings> {
  if (!isObjectRecord(value)) {
    return createDefaultThemeSettings();
  }

  const mode = value.mode === "light" || value.mode === "dark" || value.mode === "auto"
    ? value.mode
    : defaultThemeSettings.mode;

  const preset = typeof value.preset === "string" && value.preset.trim()
    ? normalizePresetName(value.preset.trim())
    : defaultThemeSettings.preset;

  const density = value.density === "compact" || value.density === "default" || value.density === "comfortable"
    ? value.density
    : defaultThemeSettings.density;

  const legacyPrimaryHue = normalizePositiveInteger(value.primary_hue);
  const brandValue = isObjectRecord(value.brand) ? value.brand : null;
  const defaultHue = defaultThemeSettings.brand.hue ?? defaultThemeSettings.primary_hue;
  const hue = normalizePositiveInteger(brandValue?.hue) ?? legacyPrimaryHue ?? defaultHue;
  const saturationRaw = brandValue?.saturation;
  const saturation = typeof saturationRaw === "number" && saturationRaw >= 0 && saturationRaw <= 1
    ? saturationRaw
    : defaultThemeSettings.brand.saturation;

  const allowUserOverride = normalizeBoolean(value.allow_user_override) ?? defaultThemeSettings.allow_user_override;

  return {
    mode,
    preset,
    density,
    brand: {
      hue,
      saturation,
    },
    primary_hue: hue,
    allow_user_override: allowUserOverride,
  };
}

function normalizePageSettings(value: unknown): Required<PageSettingsConfig> {
  if (!isObjectRecord(value)) {
    return createDefaultPageSettings();
  }

  const pages = isObjectRecord(value.pages)
    ? Object.fromEntries(Object.entries(value.pages).map(([key, item]) => [key, normalizePageItem(item)]))
    : {};

  return {
    default: {
      ...defaultPageItem,
      ...normalizePageItem(value.default),
    },
    pages,
  };
}

function normalizeTableSettings(value: unknown): Required<TableSettingsConfig> {
  if (!isObjectRecord(value)) {
    return createDefaultTableSettings();
  }

  const pages = isObjectRecord(value.pages)
    ? Object.fromEntries(Object.entries(value.pages).map(([key, item]) => [key, normalizeTableItem(item)]))
    : {};

  return {
    default: {
      ...defaultTableItem,
      ...normalizeTableItem(value.default),
    },
    pages,
  };
}

function normalizeFilterSettings(value: unknown): Required<FilterSettingsConfig> {
  if (!isObjectRecord(value)) {
    return createDefaultFilterSettings();
  }

  const pages = isObjectRecord(value.pages)
    ? Object.fromEntries(Object.entries(value.pages).map(([key, item]) => [key, normalizeFilterItem(item)]))
    : {};

  return {
    default: {
      ...defaultFilterItem,
      ...normalizeFilterItem(value.default),
    },
    pages,
  };
}

function findEnabledEntry(entries: SystemConfigEntry[], key: string): SystemConfigEntry | undefined {
  return entries.find((item) => item.key === key && item.enabled);
}

function extractBranding(entries: SystemConfigEntry[]): BrandingSettings {
  const brandingEntry = findEnabledEntry(entries, "branding.settings");
  const brandingConfig = brandingEntry ? parseJsonValue<BrandingSettings>(brandingEntry.value, {}) : {};
  const legacyTitle = findEnabledEntry(entries, "system.title")?.value.trim();

  return {
    ...brandingConfig,
    system_title: brandingConfig.system_title?.trim() || legacyTitle || "",
  };
}

function extractPageSettings(entries: SystemConfigEntry[]): Required<PageSettingsConfig> {
  const pageEntry = findEnabledEntry(entries, "page.settings");
  const nextSettings = normalizePageSettings(pageEntry ? parseJsonValue<PageSettingsConfig>(pageEntry.value, {}) : {});
  const legacyEntry = findEnabledEntry(entries, "ui.summary_cards_visibility");

  if (!legacyEntry?.value.trim()) {
    return nextSettings;
  }

  const legacyConfig = parseJsonValue<{ default?: boolean; pages?: Record<string, boolean> }>(legacyEntry.value, {});
  if (typeof legacyConfig.default === "boolean") {
    nextSettings.default.show_summary_cards = legacyConfig.default;
  }

  if (legacyConfig.pages) {
    Object.entries(legacyConfig.pages).forEach(([pageKey, visible]) => {
      if (typeof visible !== "boolean") {
        return;
      }

      nextSettings.pages[pageKey] = {
        ...nextSettings.pages[pageKey],
        show_summary_cards: visible,
      };
    });
  }

  return nextSettings;
}

function extractTableSettings(entries: SystemConfigEntry[]): Required<TableSettingsConfig> {
  const tableEntry = findEnabledEntry(entries, "table.settings");
  return normalizeTableSettings(tableEntry ? parseJsonValue<TableSettingsConfig>(tableEntry.value, {}) : {});
}

function extractFilterSettings(entries: SystemConfigEntry[]): Required<FilterSettingsConfig> {
  const filterEntry = findEnabledEntry(entries, "filter.settings");
  return normalizeFilterSettings(filterEntry ? parseJsonValue<FilterSettingsConfig>(filterEntry.value, {}) : {});
}

function extractLayoutSettings(entries: SystemConfigEntry[]): Required<LayoutSettings> {
  const layoutEntry = findEnabledEntry(entries, "layout.settings");
  return normalizeLayoutSettings(layoutEntry ? parseJsonValue<LayoutSettings>(layoutEntry.value, {}) : {});
}

function extractNavigationSettings(entries: SystemConfigEntry[]): Required<NavigationSettings> {
  const navigationEntry = findEnabledEntry(entries, "navigation.settings");
  return normalizeNavigationSettings(
    navigationEntry ? parseJsonValue<NavigationSettings>(navigationEntry.value, {}) : {},
  );
}

function extractThemeSettings(entries: SystemConfigEntry[]): Required<ThemeSettings> {
  const themeEntry = findEnabledEntry(entries, "theme.settings");
  return normalizeThemeSettings(
    themeEntry ? parseJsonValue<ThemeSettings>(themeEntry.value, {}) : {},
  );
}

function findThemeEntryId(entries: SystemConfigEntry[]): string | undefined {
  return findEnabledEntry(entries, "theme.settings")?.id;
}

export const usePlatformSettingsStore = defineStore("platformSettings", {
  state: (): PlatformSettingsState => ({
    branding: {},
    filter: createDefaultFilterSettings(),
    layout: createDefaultLayoutSettings(),
    navigation: createDefaultNavigationSettings(),
    page: createDefaultPageSettings(),
    table: createDefaultTableSettings(),
    theme: createDefaultThemeSettings(),
    loaded: false,
    loading: false,
  }),

  getters: {
    systemTitle: (state) => state.branding.system_title?.trim() || "",
    systemSubtitle: (state) => state.branding.system_subtitle?.trim() || "",
  logoText: (state) => state.branding.logo_text?.trim() || "ASW",
  },

  actions: {
    resolvePageSettings(pageKey: string): Required<PageSettingItem> {
      return {
        ...defaultPageItem,
        ...this.page.default,
        ...(pageKey ? this.page.pages[pageKey] ?? {} : {}),
      };
    },

    resolveFilterSettings(pageKey: string): Required<FilterSettingItem> {
      return {
        ...defaultFilterItem,
        ...this.filter.default,
        ...(pageKey ? this.filter.pages[pageKey] ?? {} : {}),
      };
    },

    resolveTableSettings(pageKey: string): Required<TableSettingItem> {
      return {
        ...defaultTableItem,
        ...this.table.default,
        ...(pageKey ? this.table.pages[pageKey] ?? {} : {}),
      };
    },

    async ensureLoaded() {
      if (this.loaded || this.loading) {
        return;
      }

      await this.loadSettings();
    },

    async loadSettings() {
      this.loading = true;

      try {
        const entries = await fetchSystemConfigs();
        this.branding = extractBranding(entries);
        this.filter = extractFilterSettings(entries);
        this.layout = extractLayoutSettings(entries);
        this.navigation = extractNavigationSettings(entries);
        this.page = extractPageSettings(entries);
        this.table = extractTableSettings(entries);
        this.theme = extractThemeSettings(entries);
        this.loaded = true;
      } catch {
        this.branding = {};
        this.filter = createDefaultFilterSettings();
        this.layout = createDefaultLayoutSettings();
        this.navigation = createDefaultNavigationSettings();
        this.page = createDefaultPageSettings();
        this.table = createDefaultTableSettings();
        this.theme = createDefaultThemeSettings();
        this.loaded = true;
      } finally {
        this.loading = false;
      }
    },

    async saveThemeSettings(payload: {
      mode: ThemeMode;
      preset: string;
      density: ThemeDensity;
      brand: ThemeBrandSettings;
      allow_user_override?: boolean;
    }) {
      const entries = await fetchSystemConfigs();
      const entryId = findThemeEntryId(entries);
      if (!entryId) {
        throw new Error("theme.settings config entry not found");
      }

      const updatePayload: SystemConfigUpdatePayload = {
        value: JSON.stringify(payload),
      };

      await updateSystemConfig(entryId, updatePayload);

      // 更新本地状态
      this.theme = normalizeThemeSettings(payload);
    },
  },
});
