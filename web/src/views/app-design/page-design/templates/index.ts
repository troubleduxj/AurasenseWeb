/**
 * 页面设计器 - 模板库导出
 * 
 * @module page-design/templates
 */

// 导出预设模板
export {
  presetTemplates,
  statsRowTemplate,
  filterSectionTemplate,
  cardGridTemplate,
  tableWithPaginationTemplate,
  welcomeSectionTemplate,
  twoColumnStatsTemplate,
  threeColumnStatsTemplate,
  simpleFilterTemplate,
  sixGridModuleTemplate,
  getTemplatesByCategory,
  getTemplateById,
  searchTemplates,
  templateCategories,
} from './presets';

// 导出类型
export type {
  ComponentTemplate,
  TemplateCategory,
  LayoutConfig,
  LayoutRow,
  LayoutColumn,
  ComponentProps,
  FilterField,
  TemplateFilterParams,
  TemplateDragData,
} from '../types/template';
