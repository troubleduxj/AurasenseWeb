/**
 * 页面设计器 - 自动保存草稿功能
 * 自动保存到 localStorage，防止数据丢失
 */

import { ref, watch, onMounted, onUnmounted } from 'vue';

const AUTO_SAVE_KEY = 'page_designer_auto_save';
const AUTO_SAVE_INTERVAL = 5000; // 5秒自动保存
const MAX_DRAFT_COUNT = 10; // 最多保存10个草稿

export interface DraftData {
  pageCode: string;
  pageName: string;
  layout: any;
  savedAt: string;
  hasUnsavedChanges: boolean;
}

export function useAutoSave(pageCode: () => string | undefined) {
  const isAutoSaving = ref(false);
  const lastAutoSaveTime = ref<Date | null>(null);
  const hasDraft = ref(false);
  const currentDraft = ref<DraftData | null>(null);

  // 获取草稿key
  const getDraftKey = (code: string) => {
    return `${AUTO_SAVE_KEY}_${code}`;
  };

  // 保存草稿
  const saveDraft = (pageName: string, layout: any) => {
    const code = pageCode();
    if (!code) return;

    try {
      const draft: DraftData = {
        pageCode: code,
        pageName,
        layout: JSON.parse(JSON.stringify(layout)),
        savedAt: new Date().toISOString(),
        hasUnsavedChanges: true,
      };

      // 保存当前页面的草稿
      localStorage.setItem(getDraftKey(code), JSON.stringify(draft));

      // 更新最近草稿列表
      updateRecentDrafts(code);

      lastAutoSaveTime.value = new Date();
      currentDraft.value = draft;
      hasDraft.value = true;
    } catch (error) {
      console.error('自动保存失败:', error);
    }
  };

  // 更新最近草稿列表
  const updateRecentDrafts = (code: string) => {
    try {
      const recentKey = `${AUTO_SAVE_KEY}_recent`;
      const recent = JSON.parse(localStorage.getItem(recentKey) || '[]');

      // 移除已存在的
      const filtered = recent.filter((item: string) => item !== code);

      // 添加到开头
      filtered.unshift(code);

      // 限制数量
      const trimmed = filtered.slice(0, MAX_DRAFT_COUNT);

      localStorage.setItem(recentKey, JSON.stringify(trimmed));
    } catch (error) {
      console.error('更新草稿列表失败:', error);
    }
  };

  // 加载草稿
  const loadDraft = (): DraftData | null => {
    const code = pageCode();
    if (!code) return null;

    try {
      const draftStr = localStorage.getItem(getDraftKey(code));
      if (draftStr) {
        const draft = JSON.parse(draftStr) as DraftData;
        currentDraft.value = draft;
        hasDraft.value = true;
        return draft;
      }
    } catch (error) {
      console.error('加载草稿失败:', error);
    }
    return null;
  };

  // 删除草稿
  const deleteDraft = () => {
    const code = pageCode();
    if (!code) return;

    try {
      localStorage.removeItem(getDraftKey(code));
      hasDraft.value = false;
      currentDraft.value = null;
    } catch (error) {
      console.error('删除草稿失败:', error);
    }
  };

  // 清除所有草稿
  const clearAllDrafts = () => {
    try {
      const recent = JSON.parse(localStorage.getItem(`${AUTO_SAVE_KEY}_recent`) || '[]');
      recent.forEach((code: string) => {
        localStorage.removeItem(getDraftKey(code));
      });
      localStorage.removeItem(`${AUTO_SAVE_KEY}_recent`);
      hasDraft.value = false;
      currentDraft.value = null;
    } catch (error) {
      console.error('清除草稿失败:', error);
    }
  };

  // 获取所有草稿
  const getAllDrafts = (): DraftData[] => {
    const drafts: DraftData[] = [];
    try {
      const recent = JSON.parse(localStorage.getItem(`${AUTO_SAVE_KEY}_recent`) || '[]');
      recent.forEach((code: string) => {
        const draftStr = localStorage.getItem(getDraftKey(code));
        if (draftStr) {
          drafts.push(JSON.parse(draftStr));
        }
      });
    } catch (error) {
      console.error('获取草稿列表失败:', error);
    }
    return drafts;
  };

  // 获取草稿时间描述
  const getDraftTimeDescription = (date: string) => {
    const savedDate = new Date(date);
    const now = new Date();
    const diff = now.getTime() - savedDate.getTime();

    if (diff < 60000) {
      return '刚刚';
    } else if (diff < 3600000) {
      const minutes = Math.floor(diff / 60000);
      return `${minutes} 分钟前`;
    } else if (diff < 86400000) {
      const hours = Math.floor(diff / 3600000);
      return `${hours} 小时前`;
    } else {
      const days = Math.floor(diff / 86400000);
      return `${days} 天前`;
    }
  };

  // 自动保存定时器
  let autoSaveTimer: ReturnType<typeof setInterval> | null = null;

  // 启动自动保存
  const startAutoSave = (pageName: () => string, layout: () => any) => {
    if (autoSaveTimer) {
      clearInterval(autoSaveTimer);
    }

    autoSaveTimer = setInterval(() => {
      isAutoSaving.value = true;
      saveDraft(pageName(), layout());
      setTimeout(() => {
        isAutoSaving.value = false;
      }, 500);
    }, AUTO_SAVE_INTERVAL);
  };

  // 停止自动保存
  const stopAutoSave = () => {
    if (autoSaveTimer) {
      clearInterval(autoSaveTimer);
      autoSaveTimer = null;
    }
  };

  // 初始化时检查是否有草稿
  onMounted(() => {
    loadDraft();
  });

  // 组件卸载时停止自动保存
  onUnmounted(() => {
    stopAutoSave();
  });

  return {
    isAutoSaving,
    lastAutoSaveTime,
    hasDraft,
    currentDraft,
    saveDraft,
    loadDraft,
    deleteDraft,
    clearAllDrafts,
    getAllDrafts,
    getDraftTimeDescription,
    startAutoSave,
    stopAutoSave,
  };
}
