/**
 * 页面设计器 - 自定义模板管理
 * 
 * 提供自定义模板的本地存储管理功能
 * 
 * @module page-design/composables/useCustomTemplates
 */

import { ref, computed, watch } from 'vue';
import type { 
  ComponentTemplate, 
  TemplateCreateInput, 
  TemplateUpdateInput,
  TemplateStorage,
  LayoutConfig 
} from '../types/template';

// 存储键名
const STORAGE_KEY = 'page_designer_custom_templates';
const STORAGE_VERSION = '1.0.0';

/**
 * 生成唯一ID
 */
const generateId = (): string => {
  return `custom_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
};

/**
 * 自定义模板管理 Composable
 */
export function useCustomTemplates() {
  // 自定义模板列表
  const templates = ref<ComponentTemplate[]>([]);
  
  // 加载状态
  const loading = ref(false);
  
  // 错误信息
  const error = ref<string | null>(null);

  /**
   * 从本地存储加载模板
   */
  const loadTemplates = (): void => {
    loading.value = true;
    error.value = null;
    
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored) {
        const data: TemplateStorage = JSON.parse(stored);
        
        // 版本检查和迁移（如果需要）
        if (data.version !== STORAGE_VERSION) {
          console.warn('Template storage version mismatch, migrating...');
          // 这里可以添加迁移逻辑
        }
        
        templates.value = data.templates || [];
      } else {
        templates.value = [];
      }
    } catch (e) {
      console.error('Failed to load custom templates:', e);
      error.value = '加载自定义模板失败';
      templates.value = [];
    } finally {
      loading.value = false;
    }
  };

  /**
   * 保存模板到本地存储
   */
  const saveToStorage = (): void => {
    try {
      const data: TemplateStorage = {
        templates: templates.value,
        version: STORAGE_VERSION,
        lastUpdated: new Date().toISOString(),
      };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (e) {
      console.error('Failed to save custom templates:', e);
      error.value = '保存模板失败';
    }
  };

  /**
   * 创建新的自定义模板
   */
  const createTemplate = (input: TemplateCreateInput): ComponentTemplate => {
    const now = new Date().toISOString();
    
    const newTemplate: ComponentTemplate = {
      id: generateId(),
      name: input.name,
      category: 'custom',
      description: input.description,
      thumbnail: input.thumbnail || '',
      config: JSON.parse(JSON.stringify(input.config)), // 深拷贝
      tags: input.tags || [],
      createdAt: now,
      updatedAt: now,
      isPreset: false,
      version: '1.0.0',
    };
    
    templates.value.unshift(newTemplate);
    saveToStorage();
    
    return newTemplate;
  };

  /**
   * 从当前布局保存为模板
   */
  const saveLayoutAsTemplate = (
    layout: LayoutConfig,
    name: string,
    description: string = '',
    tags: string[] = []
  ): ComponentTemplate => {
    return createTemplate({
      name,
      category: 'custom',
      description,
      config: layout,
      tags,
    });
  };

  /**
   * 更新模板
   */
  const updateTemplate = (id: string, input: TemplateUpdateInput): ComponentTemplate | null => {
    const index = templates.value.findIndex(t => t.id === id);
    if (index === -1) {
      error.value = '模板不存在';
      return null;
    }
    
    const template = templates.value[index];
    
    // 更新字段
    if (input.name !== undefined) template.name = input.name;
    if (input.description !== undefined) template.description = input.description;
    if (input.config !== undefined) template.config = JSON.parse(JSON.stringify(input.config));
    if (input.tags !== undefined) template.tags = input.tags;
    if (input.thumbnail !== undefined) template.thumbnail = input.thumbnail;
    
    template.updatedAt = new Date().toISOString();
    
    saveToStorage();
    
    return template;
  };

  /**
   * 删除模板
   */
  const deleteTemplate = (id: string): boolean => {
    const index = templates.value.findIndex(t => t.id === id);
    if (index === -1) {
      error.value = '模板不存在';
      return false;
    }
    
    templates.value.splice(index, 1);
    saveToStorage();
    
    return true;
  };

  /**
   * 根据ID获取模板
   */
  const getTemplateById = (id: string): ComponentTemplate | undefined => {
    return templates.value.find(t => t.id === id);
  };

  /**
   * 复制模板
   */
  const duplicateTemplate = (id: string): ComponentTemplate | null => {
    const original = getTemplateById(id);
    if (!original) {
      error.value = '模板不存在';
      return null;
    }
    
    return createTemplate({
      name: `${original.name} (副本)`,
      category: 'custom',
      description: original.description,
      config: original.config,
      tags: [...original.tags],
      thumbnail: original.thumbnail,
    });
  };

  /**
   * 导出模板为JSON
   */
  const exportTemplate = (id: string): string | null => {
    const template = getTemplateById(id);
    if (!template) {
      error.value = '模板不存在';
      return null;
    }
    
    return JSON.stringify(template, null, 2);
  };

  /**
   * 导出所有自定义模板
   */
  const exportAllTemplates = (): string => {
    return JSON.stringify({
      templates: templates.value,
      exportedAt: new Date().toISOString(),
      version: STORAGE_VERSION,
    }, null, 2);
  };

  /**
   * 导入模板
   */
  const importTemplate = (jsonString: string): ComponentTemplate | null => {
    try {
      const data = JSON.parse(jsonString);
      
      // 验证必要字段
      if (!data.name || !data.config) {
        error.value = '模板格式无效';
        return null;
      }
      
      return createTemplate({
        name: data.name,
        category: 'custom',
        description: data.description || '',
        config: data.config,
        tags: data.tags || [],
        thumbnail: data.thumbnail || '',
      });
    } catch (e) {
      console.error('Failed to import template:', e);
      error.value = '导入模板失败，请检查JSON格式';
      return null;
    }
  };

  /**
   * 导入多个模板
   */
  const importTemplates = (jsonString: string): number => {
    try {
      const data = JSON.parse(jsonString);
      const templatesData = data.templates || [data];
      
      let importedCount = 0;
      for (const t of templatesData) {
        if (t.name && t.config) {
          createTemplate({
            name: t.name,
            category: 'custom',
            description: t.description || '',
            config: t.config,
            tags: t.tags || [],
            thumbnail: t.thumbnail || '',
          });
          importedCount++;
        }
      }
      
      return importedCount;
    } catch (e) {
      console.error('Failed to import templates:', e);
      error.value = '导入模板失败';
      return 0;
    }
  };

  /**
   * 清空所有自定义模板
   */
  const clearAllTemplates = (): void => {
    templates.value = [];
    saveToStorage();
  };

  /**
   * 模板数量
   */
  const templateCount = computed(() => templates.value.length);

  /**
   * 是否有自定义模板
   */
  const hasTemplates = computed(() => templates.value.length > 0);

  // 初始化时加载模板
  loadTemplates();

  return {
    // 状态
    templates,
    loading,
    error,
    templateCount,
    hasTemplates,
    
    // 方法
    loadTemplates,
    createTemplate,
    saveLayoutAsTemplate,
    updateTemplate,
    deleteTemplate,
    getTemplateById,
    duplicateTemplate,
    exportTemplate,
    exportAllTemplates,
    importTemplate,
    importTemplates,
    clearAllTemplates,
  };
}

export default useCustomTemplates;
