/**
 * 页面设计器 - 剪贴板管理
 * 支持组件的复制、剪切、粘贴操作
 * 支持跨页面复制粘贴（通过 localStorage）
 */

import { ref, computed } from 'vue';

// 剪贴板数据结构
export interface ClipboardData {
  type: 'component' | 'row' | 'multiple';
  timestamp: number;
  data: ComponentClipboardData | RowClipboardData | MultipleClipboardData;
}

export interface ComponentClipboardData {
  component: string;
  props: Record<string, any>;
  span?: number;
}

export interface RowClipboardData {
  cols: Array<{
    span: number;
    component: string | null;
    props: Record<string, any>;
  }>;
}

export interface MultipleClipboardData {
  items: ComponentClipboardData[];
}

// 本地存储键名
const CLIPBOARD_STORAGE_KEY = 'page_designer_clipboard';

// 全局剪贴板状态
const clipboardData = ref<ClipboardData | null>(null);

/**
 * 剪贴板管理 composable
 */
export function useClipboard() {
  // 从 localStorage 恢复剪贴板数据
  const restoreFromStorage = () => {
    try {
      const stored = localStorage.getItem(CLIPBOARD_STORAGE_KEY);
      if (stored) {
        const data = JSON.parse(stored) as ClipboardData;
        // 检查数据是否过期（24小时）
        if (Date.now() - data.timestamp < 24 * 60 * 60 * 1000) {
          clipboardData.value = data;
        } else {
          localStorage.removeItem(CLIPBOARD_STORAGE_KEY);
        }
      }
    } catch (e) {
      console.warn('Failed to restore clipboard data:', e);
    }
  };

  // 保存到 localStorage
  const saveToStorage = (data: ClipboardData) => {
    try {
      localStorage.setItem(CLIPBOARD_STORAGE_KEY, JSON.stringify(data));
    } catch (e) {
      console.warn('Failed to save clipboard data:', e);
    }
  };

  // 初始化时恢复数据
  restoreFromStorage();

  /**
   * 复制单个组件
   */
  const copyComponent = (component: string, props: Record<string, any>, span?: number): boolean => {
    if (!component) return false;

    const data: ClipboardData = {
      type: 'component',
      timestamp: Date.now(),
      data: {
        component,
        props: JSON.parse(JSON.stringify(props || {})),
        span
      }
    };

    clipboardData.value = data;
    saveToStorage(data);
    return true;
  };

  /**
   * 复制整行
   */
  const copyRow = (cols: Array<{ span: number; component: string | null; props: Record<string, any> }>): boolean => {
    if (!cols || cols.length === 0) return false;

    const data: ClipboardData = {
      type: 'row',
      timestamp: Date.now(),
      data: {
        cols: cols.map(col => ({
          span: col.span,
          component: col.component,
          props: JSON.parse(JSON.stringify(col.props || {}))
        }))
      }
    };

    clipboardData.value = data;
    saveToStorage(data);
    return true;
  };

  /**
   * 复制多个组件
   */
  const copyMultiple = (items: Array<{ component: string; props: Record<string, any>; span?: number }>): boolean => {
    if (!items || items.length === 0) return false;

    const data: ClipboardData = {
      type: 'multiple',
      timestamp: Date.now(),
      data: {
        items: items.map(item => ({
          component: item.component,
          props: JSON.parse(JSON.stringify(item.props || {})),
          span: item.span
        }))
      }
    };

    clipboardData.value = data;
    saveToStorage(data);
    return true;
  };

  /**
   * 获取剪贴板中的组件数据
   */
  const getComponentData = (): ComponentClipboardData | null => {
    if (!clipboardData.value || clipboardData.value.type !== 'component') {
      return null;
    }
    return clipboardData.value.data as ComponentClipboardData;
  };

  /**
   * 获取剪贴板中的行数据
   */
  const getRowData = (): RowClipboardData | null => {
    if (!clipboardData.value || clipboardData.value.type !== 'row') {
      return null;
    }
    return clipboardData.value.data as RowClipboardData;
  };

  /**
   * 获取剪贴板中的多组件数据
   */
  const getMultipleData = (): MultipleClipboardData | null => {
    if (!clipboardData.value || clipboardData.value.type !== 'multiple') {
      return null;
    }
    return clipboardData.value.data as MultipleClipboardData;
  };

  /**
   * 清空剪贴板
   */
  const clear = () => {
    clipboardData.value = null;
    localStorage.removeItem(CLIPBOARD_STORAGE_KEY);
  };

  /**
   * 检查剪贴板是否有数据
   */
  const hasData = computed(() => clipboardData.value !== null);

  /**
   * 获取剪贴板数据类型
   */
  const dataType = computed(() => clipboardData.value?.type || null);

  /**
   * 序列化组件数据（用于导出）
   */
  const serialize = (): string | null => {
    if (!clipboardData.value) return null;
    return JSON.stringify(clipboardData.value);
  };

  /**
   * 反序列化组件数据（用于导入）
   */
  const deserialize = (jsonString: string): boolean => {
    try {
      const data = JSON.parse(jsonString) as ClipboardData;
      if (data.type && data.data) {
        clipboardData.value = {
          ...data,
          timestamp: Date.now()
        };
        saveToStorage(clipboardData.value);
        return true;
      }
      return false;
    } catch (e) {
      console.warn('Failed to deserialize clipboard data:', e);
      return false;
    }
  };

  return {
    // 状态
    clipboardData,
    hasData,
    dataType,
    
    // 复制操作
    copyComponent,
    copyRow,
    copyMultiple,
    
    // 获取数据
    getComponentData,
    getRowData,
    getMultipleData,
    
    // 其他操作
    clear,
    serialize,
    deserialize,
    restoreFromStorage
  };
}

// 导出单例实例，用于跨组件共享
export const clipboard = useClipboard();
