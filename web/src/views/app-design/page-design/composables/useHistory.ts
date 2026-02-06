import { ref, computed, watch, Ref } from 'vue';

export interface HistoryRecord {
  id: string;
  type: 'add' | 'remove' | 'edit' | 'move' | 'copy' | 'paste' | 'reorder' | 'style' | 'config' | 'layout';
  description: string;
  details?: string;
  timestamp: number;
  snapshot: any;
}

export interface UseHistoryOptions {
  maxHistory?: number;
  debounceMs?: number;
}

export function useHistory<T>(
  state: Ref<T>,
  options: UseHistoryOptions = {}
) {
  const { maxHistory = 50, debounceMs = 300 } = options;

  // 历史记录栈
  const history = ref<HistoryRecord[]>([]);
  
  // 当前索引（指向当前状态在历史中的位置）
  const currentIndex = ref(-1);
  
  // 是否正在执行撤销/重做操作
  const isUndoRedo = ref(false);
  
  // 防抖定时器
  let debounceTimer: ReturnType<typeof setTimeout> | null = null;

  // 是否可以撤销
  const canUndo = computed(() => currentIndex.value > 0);

  // 是否可以重做
  const canRedo = computed(() => currentIndex.value < history.value.length - 1);

  // 生成唯一ID
  const generateId = () => {
    return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  };

  // 深拷贝状态
  const cloneState = (state: T): T => {
    return JSON.parse(JSON.stringify(state));
  };

  // 添加历史记录
  const pushHistory = (
    type: HistoryRecord['type'],
    description: string,
    details?: string
  ) => {
    if (isUndoRedo.value) return;

    // 如果当前不在最新位置，删除后面的历史
    if (currentIndex.value < history.value.length - 1) {
      history.value = history.value.slice(0, currentIndex.value + 1);
    }

    const record: HistoryRecord = {
      id: generateId(),
      type,
      description,
      details,
      timestamp: Date.now(),
      snapshot: cloneState(state.value),
    };

    history.value.push(record);

    // 限制历史记录数量
    if (history.value.length > maxHistory) {
      history.value = history.value.slice(-maxHistory);
    }

    currentIndex.value = history.value.length - 1;
  };

  // 防抖添加历史记录
  const pushHistoryDebounced = (
    type: HistoryRecord['type'],
    description: string,
    details?: string
  ) => {
    if (debounceTimer) {
      clearTimeout(debounceTimer);
    }

    debounceTimer = setTimeout(() => {
      pushHistory(type, description, details);
      debounceTimer = null;
    }, debounceMs);
  };

  // 撤销
  const undo = (): boolean => {
    if (!canUndo.value) return false;

    isUndoRedo.value = true;
    currentIndex.value--;
    
    const record = history.value[currentIndex.value];
    if (record) {
      state.value = cloneState(record.snapshot);
    }

    isUndoRedo.value = false;
    return true;
  };

  // 重做
  const redo = (): boolean => {
    if (!canRedo.value) return false;

    isUndoRedo.value = true;
    currentIndex.value++;
    
    const record = history.value[currentIndex.value];
    if (record) {
      state.value = cloneState(record.snapshot);
    }

    isUndoRedo.value = false;
    return true;
  };

  // 跳转到指定历史
  const jumpTo = (index: number): boolean => {
    if (index < 0 || index >= history.value.length) return false;
    if (index === currentIndex.value) return false;

    isUndoRedo.value = true;
    currentIndex.value = index;
    
    const record = history.value[index];
    if (record) {
      state.value = cloneState(record.snapshot);
    }

    isUndoRedo.value = false;
    return true;
  };

  // 清空历史
  const clearHistory = () => {
    // 保留当前状态作为初始状态
    const currentSnapshot = cloneState(state.value);
    history.value = [{
      id: generateId(),
      type: 'layout',
      description: '初始状态',
      timestamp: Date.now(),
      snapshot: currentSnapshot,
    }];
    currentIndex.value = 0;
  };

  // 初始化（保存初始状态）
  const initialize = (initialDescription = '初始状态') => {
    history.value = [{
      id: generateId(),
      type: 'layout',
      description: initialDescription,
      timestamp: Date.now(),
      snapshot: cloneState(state.value),
    }];
    currentIndex.value = 0;
  };

  // 获取当前记录
  const getCurrentRecord = (): HistoryRecord | null => {
    return history.value[currentIndex.value] || null;
  };

  // 获取历史记录列表
  const getHistoryList = (): HistoryRecord[] => {
    return history.value;
  };

  return {
    // 状态
    history,
    currentIndex,
    canUndo,
    canRedo,
    isUndoRedo,

    // 方法
    pushHistory,
    pushHistoryDebounced,
    undo,
    redo,
    jumpTo,
    clearHistory,
    initialize,
    getCurrentRecord,
    getHistoryList,
  };
}

export type UseHistoryReturn = ReturnType<typeof useHistory>;
