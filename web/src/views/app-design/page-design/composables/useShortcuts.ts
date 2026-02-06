/**
 * 页面设计器 - 快捷键管理
 * 支持: 
 * - Ctrl+S 保存
 * - Ctrl+Z 撤销
 * - Ctrl+Y/Ctrl+Shift+Z 重做
 * - Ctrl+C 复制
 * - Ctrl+X 剪切
 * - Ctrl+V 粘贴
 * - Ctrl+D 复制组件
 * - Ctrl+A 全选
 * - Delete/Backspace 删除
 * - Escape 取消选择
 * - 方向键 导航
 * - Shift+方向键 调整大小
 */

import { onMounted, onUnmounted, ref } from 'vue';

export interface ShortcutHandler {
  key: string;
  ctrl?: boolean;
  meta?: boolean;
  shift?: boolean;
  alt?: boolean;
  handler: () => void;
  description: string;
  category?: 'edit' | 'navigation' | 'selection' | 'view';
}

export interface ShortcutHandlers {
  onSave?: () => void;
  onUndo?: () => void;
  onRedo?: () => void;
  onDelete?: () => void;
  onEscape?: () => void;
  onCopy?: () => void;
  onCut?: () => void;
  onPaste?: () => void;
  onDuplicate?: () => void;
  onSelectAll?: () => void;
  onDeselectAll?: () => void;
  onNavigateUp?: () => void;
  onNavigateDown?: () => void;
  onNavigateLeft?: () => void;
  onNavigateRight?: () => void;
  onResizeUp?: () => void;
  onResizeDown?: () => void;
  onResizeLeft?: () => void;
  onResizeRight?: () => void;
  onMoveUp?: () => void;
  onMoveDown?: () => void;
  onToggleLeftPanel?: () => void;
  onToggleRightPanel?: () => void;
  onZoomIn?: () => void;
  onZoomOut?: () => void;
  onResetZoom?: () => void;
  onSearch?: () => void;
}

export function useShortcuts(handlers: ShortcutHandlers) {
  const isEnabled = ref(true);
  
  const shortcuts: ShortcutHandler[] = [
    { key: 's', ctrl: true, handler: () => handlers.onSave?.(), description: '保存', category: 'edit' },
    { key: 'z', ctrl: true, handler: () => handlers.onUndo?.(), description: '撤销', category: 'edit' },
    { key: 'y', ctrl: true, handler: () => handlers.onRedo?.(), description: '重做', category: 'edit' },
    { key: 'z', ctrl: true, shift: true, handler: () => handlers.onRedo?.(), description: '重做', category: 'edit' },
    { key: 'c', ctrl: true, handler: () => handlers.onCopy?.(), description: '复制', category: 'edit' },
    { key: 'x', ctrl: true, handler: () => handlers.onCut?.(), description: '剪切', category: 'edit' },
    { key: 'v', ctrl: true, handler: () => handlers.onPaste?.(), description: '粘贴', category: 'edit' },
    { key: 'd', ctrl: true, handler: () => handlers.onDuplicate?.(), description: '复制组件', category: 'edit' },
    { key: 'a', ctrl: true, handler: () => handlers.onSelectAll?.(), description: '全选', category: 'selection' },
    { key: 'Escape', handler: () => handlers.onEscape?.(), description: '取消选择', category: 'selection' },
    { key: 'Delete', handler: () => handlers.onDelete?.(), description: '删除', category: 'edit' },
    { key: 'Backspace', handler: () => handlers.onDelete?.(), description: '删除', category: 'edit' },
    { key: 'ArrowUp', handler: () => handlers.onNavigateUp?.(), description: '向上导航', category: 'navigation' },
    { key: 'ArrowDown', handler: () => handlers.onNavigateDown?.(), description: '向下导航', category: 'navigation' },
    { key: 'ArrowLeft', handler: () => handlers.onNavigateLeft?.(), description: '向左导航', category: 'navigation' },
    { key: 'ArrowRight', handler: () => handlers.onNavigateRight?.(), description: '向右导航', category: 'navigation' },
    { key: 'ArrowUp', shift: true, handler: () => handlers.onResizeUp?.(), description: '减小高度', category: 'edit' },
    { key: 'ArrowDown', shift: true, handler: () => handlers.onResizeDown?.(), description: '增加高度', category: 'edit' },
    { key: 'ArrowLeft', shift: true, handler: () => handlers.onResizeLeft?.(), description: '减小宽度', category: 'edit' },
    { key: 'ArrowRight', shift: true, handler: () => handlers.onResizeRight?.(), description: '增加宽度', category: 'edit' },
    { key: 'ArrowUp', alt: true, handler: () => handlers.onMoveUp?.(), description: '上移组件', category: 'edit' },
    { key: 'ArrowDown', alt: true, handler: () => handlers.onMoveDown?.(), description: '下移组件', category: 'edit' },
    { key: '[', ctrl: true, handler: () => handlers.onToggleLeftPanel?.(), description: '切换左侧面板', category: 'view' },
    { key: ']', ctrl: true, handler: () => handlers.onToggleRightPanel?.(), description: '切换右侧面板', category: 'view' },
    { key: '=', ctrl: true, handler: () => handlers.onZoomIn?.(), description: '放大', category: 'view' },
    { key: '-', ctrl: true, handler: () => handlers.onZoomOut?.(), description: '缩小', category: 'view' },
    { key: '0', ctrl: true, handler: () => handlers.onResetZoom?.(), description: '重置缩放', category: 'view' },
    { key: 'k', ctrl: true, handler: () => { handlers.onSearch?.(); focusSearch(); }, description: '搜索组件', category: 'navigation' },
    { key: 'f', ctrl: true, handler: () => { handlers.onSearch?.(); focusSearch(); }, description: '搜索组件', category: 'navigation' },
  ];

  const focusSearch = () => {
    const searchInput = document.querySelector('.component-search-input input') as HTMLInputElement;
    searchInput?.focus();
  };

  const handleKeydown = (e: KeyboardEvent) => {
    if (!isEnabled.value) return;
    
    const target = e.target as HTMLElement;
    const isInput = target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || 
                    target.tagName === 'SELECT' || target.isContentEditable;
    const alwaysActiveKeys = ['Escape', 'k', 'f'];
    const isAlwaysActive = alwaysActiveKeys.includes(e.key.toLowerCase()) && e.ctrlKey;
    
    if (isInput && e.key !== 'Escape' && !isAlwaysActive) return;

    const shortcut = shortcuts.find((s) => {
      const keyMatch = s.key.toLowerCase() === e.key.toLowerCase();
      const ctrlMatch = !!s.ctrl === (e.ctrlKey || e.metaKey);
      const shiftMatch = !!s.shift === e.shiftKey;
      const altMatch = !!s.alt === e.altKey;
      return keyMatch && ctrlMatch && shiftMatch && altMatch;
    });

    if (shortcut) {
      e.preventDefault();
      e.stopPropagation();
      shortcut.handler();
    }
  };

  onMounted(() => { window.addEventListener('keydown', handleKeydown, true); });
  onUnmounted(() => { window.removeEventListener('keydown', handleKeydown, true); });

  const setEnabled = (enabled: boolean) => { isEnabled.value = enabled; };

  const getShortcutTips = () => shortcuts.map((s) => {
    const modifiers = [];
    if (s.ctrl) modifiers.push('Ctrl');
    if (s.shift) modifiers.push('Shift');
    if (s.alt) modifiers.push('Alt');
    const keyDisplay = s.key.length === 1 ? s.key.toUpperCase() : s.key;
    const combo = modifiers.length > 0 ? `${modifiers.join('+')}+${keyDisplay}` : keyDisplay;
    return { combo, description: s.description, category: s.category };
  });

  return { shortcuts, isEnabled, setEnabled, getShortcutTips };
}

export function getShortcutTips(): string[] {
  return [
    'Ctrl+S: 保存', 'Ctrl+Z: 撤销', 'Ctrl+Y: 重做',
    'Ctrl+C: 复制', 'Ctrl+X: 剪切', 'Ctrl+V: 粘贴', 'Ctrl+D: 复制组件',
    'Delete: 删除', 'Ctrl+A: 全选', 'Escape: 取消选择',
    '↑↓←→: 导航', 'Shift+↑↓←→: 调整大小', 'Alt+↑↓: 移动组件',
    'Ctrl+K: 搜索组件',
  ];
}
