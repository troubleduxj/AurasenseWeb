/**
 * 页面设计器 - 组件搜索功能
 * 支持按名称、编码、分类搜索组件
 */

import { ref, computed } from 'vue';

export interface ComponentItem {
  component_code: string;
  component_name: string;
  category: 'basic' | 'chart' | 'business';
  icon?: string;
  description?: string;
  [key: string]: any;
}

export interface SearchOptions {
  searchFields: ('component_code' | 'component_name' | 'description')[];
  caseSensitive?: boolean;
  fuzzyMatch?: boolean;
}

export function useComponentSearch(
  components: () => ComponentItem[],
  options: Partial<SearchOptions> = {}
) {
  const searchKeyword = ref('');
  const selectedCategory = ref<string | null>(null);
  const expandedCategories = ref<string[]>(['basic', 'chart', 'business']);

  const defaultOptions: SearchOptions = {
    searchFields: ['component_code', 'component_name', 'description'],
    caseSensitive: false,
    fuzzyMatch: true,
    ...options,
  };

  // 过滤组件
  const filteredComponents = computed(() => {
    const allComponents = components();
    let result = allComponents;

    // 1. 按关键词搜索
    if (searchKeyword.value.trim()) {
      const keyword = defaultOptions.caseSensitive
        ? searchKeyword.value.trim()
        : searchKeyword.value.trim().toLowerCase();

      result = result.filter((comp) => {
        return defaultOptions.searchFields.some((field) => {
          const value = String(comp[field] || '');
          const searchValue = defaultOptions.caseSensitive
            ? value
            : value.toLowerCase();

          if (defaultOptions.fuzzyMatch) {
            return searchValue.includes(keyword);
          } else {
            return searchValue.startsWith(keyword);
          }
        });
      });
    }

    // 2. 按分类筛选
    if (selectedCategory.value) {
      result = result.filter(
        (comp) => comp.category === selectedCategory.value
      );
    }

    return result;
  });

  // 按分类分组的组件
  const groupedComponents = computed(() => {
    const groups: Record<string, ComponentItem[]> = {
      basic: [],
      chart: [],
      business: [],
    };

    filteredComponents.value.forEach((comp) => {
      const category = comp.category || 'basic';
      if (groups[category]) {
        groups[category].push(comp);
      }
    });

    return groups;
  });

  // 搜索状态
  const isSearching = computed(() => searchKeyword.value.trim() !== '');
  const hasResults = computed(() => filteredComponents.value.length > 0);
  const resultCount = computed(() => filteredComponents.value.length);
  const totalCount = computed(() => components().length);

  // 重置搜索
  const resetSearch = () => {
    searchKeyword.value = '';
    selectedCategory.value = null;
  };

  // 切换分类展开/收起
  const toggleCategory = (category: string) => {
    const index = expandedCategories.value.indexOf(category);
    if (index > -1) {
      expandedCategories.value.splice(index, 1);
    } else {
      expandedCategories.value.push(category);
    }
  };

  // 分类选项
  const categoryOptions = [
    { label: '全部', value: null },
    { label: '基础组件', value: 'basic' },
    { label: '图表组件', value: 'chart' },
    { label: '业务组件', value: 'business' },
  ];

  // 热门搜索
  const popularSearches = ['按钮', '图表', '设备', '监控', '文本'];

  // 搜索建议
  const suggestions = computed(() => {
    if (!searchKeyword.value.trim() || searchKeyword.value.length < 2) {
      return [];
    }

    const keyword = searchKeyword.value.toLowerCase();
    const suggestions = new Set<string>();

    components().forEach((comp) => {
      if (comp.component_name.toLowerCase().includes(keyword)) {
        suggestions.add(comp.component_name);
      }
      if (comp.component_code.toLowerCase().includes(keyword)) {
        suggestions.add(comp.component_code);
      }
    });

    return Array.from(suggestions).slice(0, 5);
  });

  return {
    // State
    searchKeyword,
    selectedCategory,
    expandedCategories,

    // Computed
    filteredComponents,
    groupedComponents,
    isSearching,
    hasResults,
    resultCount,
    totalCount,
    suggestions,

    // Options
    categoryOptions,
    popularSearches,

    // Actions
    resetSearch,
    toggleCategory,
  };
}

/**
 * 搜索高亮显示
 */
export function highlightText(text: string, keyword: string): string {
  if (!keyword.trim() || !text) return text;

  const regex = new RegExp(`(${keyword.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')})`, 'gi');
  return text.replace(regex, '<mark class="search-highlight">$1</mark>');
}
