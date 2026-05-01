export type PageHeaderMode = "default" | "compact" | "hidden";
export type ToolbarMode = "default" | "compact" | "hidden";
export type TableDensity = "comfortable" | "compact";
export type PaginationMode = "simple" | "full";
export type ContentDensity = "comfortable" | "compact";
export type SidebarMode = "grouped" | "flat";
export type ThemeMode = "light" | "dark" | "auto";
export type ThemeDensity = "compact" | "default" | "comfortable";

export interface ThemeBrandSettings {
  hue?: number;
  saturation?: number;
}

export interface ThemeSettings {
  mode?: ThemeMode;
  preset?: string;
  density?: ThemeDensity;
  brand?: ThemeBrandSettings;
  primary_hue?: number;
  allow_user_override?: boolean;
}

export interface BrandingSettings {
  system_title?: string;
  system_subtitle?: string;
  logo_text?: string;
  login_welcome?: string;
}

export interface LayoutSettings {
  sidebar_collapsed_default?: boolean;
  header_sticky?: boolean;
  content_density?: ContentDensity;
  page_padding?: "normal" | "compact";
}

export interface NavigationSettings {
  sidebar_mode?: SidebarMode;
  show_group_title?: boolean;
  show_item_icon?: boolean;
  remember_sidebar_state?: boolean;
}

export interface PageSettingItem {
  header_mode?: PageHeaderMode;
  show_summary_cards?: boolean;
  show_page_description?: boolean;
  toolbar_mode?: ToolbarMode;
}

export interface PageSettingsConfig {
  default?: PageSettingItem;
  pages?: Record<string, PageSettingItem>;
}

export interface TableSettingItem {
  page_size?: number;
  page_size_options?: number[];
  density?: TableDensity;
  pagination_mode?: PaginationMode;
  show_total?: boolean;
  show_page_size_selector?: boolean;
  show_quick_jumper?: boolean;
}

export interface TableSettingsConfig {
  default?: TableSettingItem;
  pages?: Record<string, TableSettingItem>;
}

export interface FilterSettingItem {
  initial_visible_count?: number;
  advanced_collapsed_default?: boolean;
  collapsible?: boolean;
  submit_button_icon_only?: boolean;
  reset_button_icon_only?: boolean;
}

export interface FilterSettingsConfig {
  default?: FilterSettingItem;
  pages?: Record<string, FilterSettingItem>;
}
