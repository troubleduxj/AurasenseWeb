<template>
  <n-dropdown
    trigger="manual"
    placement="bottom-start"
    :show="visible"
    :x="position.x"
    :y="position.y"
    :options="menuOptions"
    @select="handleSelect"
    @clickoutside="handleClickOutside"
  />
</template>

<script setup>
import { ref, computed, h } from 'vue';
import { NDropdown, NIcon } from 'naive-ui';
import {
  Copy as CopyIcon,
  Clipboard as PasteIcon,
  Duplicate as DuplicateIcon,
  ArrowUp as ArrowUpIcon,
  ArrowDown as ArrowDownIcon,
  LockClosed as LockIcon,
  LockOpen as UnlockIcon,
  Eye as EyeIcon,
  EyeOff as EyeOffIcon,
  Trash as DeleteIcon,
  Cut as CutIcon,
  Layers as LayersIcon,
  ColorPalette as StyleIcon,
} from '@vicons/ionicons5';

const props = defineProps({
  // 当前选中的组件
  component: {
    type: Object,
    default: null
  },
  // 是否可以粘贴
  canPaste: {
    type: Boolean,
    default: false
  },
  // 是否可以上移
  canMoveUp: {
    type: Boolean,
    default: true
  },
  // 是否可以下移
  canMoveDown: {
    type: Boolean,
    default: true
  },
  // 是否是第一个组件
  isFirst: {
    type: Boolean,
    default: false
  },
  // 是否是最后一个组件
  isLast: {
    type: Boolean,
    default: false
  }
});

const emit = defineEmits([
  'copy',
  'cut',
  'paste',
  'delete',
  'duplicate',
  'move-up',
  'move-down',
  'lock',
  'unlock',
  'hide',
  'show',
  'bring-to-front',
  'send-to-back',
  'edit-style',
  'close'
]);

// 状态
const visible = ref(false);
const position = ref({ x: 0, y: 0 });

// 渲染图标
const renderIcon = (icon) => {
  return () => h(NIcon, { size: 16 }, { default: () => h(icon) });
};

// 菜单选项
const menuOptions = computed(() => {
  const isLocked = props.component?.locked;
  const isHidden = props.component?.hidden;
  const hasComponent = !!props.component?.component;

  return [
    {
      label: '复制',
      key: 'copy',
      icon: renderIcon(CopyIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      },
      extra: 'Ctrl+C'
    },
    {
      label: '剪切',
      key: 'cut',
      icon: renderIcon(CutIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      },
      extra: 'Ctrl+X'
    },
    {
      label: '粘贴',
      key: 'paste',
      icon: renderIcon(PasteIcon),
      disabled: !props.canPaste,
      props: {
        class: 'context-menu-item'
      },
      extra: 'Ctrl+V'
    },
    {
      label: '复制组件',
      key: 'duplicate',
      icon: renderIcon(DuplicateIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      },
      extra: 'Ctrl+D'
    },
    {
      type: 'divider',
      key: 'd1'
    },
    {
      label: '上移',
      key: 'move-up',
      icon: renderIcon(ArrowUpIcon),
      disabled: !hasComponent || props.isFirst || !props.canMoveUp,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      label: '下移',
      key: 'move-down',
      icon: renderIcon(ArrowDownIcon),
      disabled: !hasComponent || props.isLast || !props.canMoveDown,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      type: 'divider',
      key: 'd2'
    },
    {
      label: '置于顶层',
      key: 'bring-to-front',
      icon: renderIcon(LayersIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      label: '置于底层',
      key: 'send-to-back',
      icon: renderIcon(LayersIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      type: 'divider',
      key: 'd3'
    },
    {
      label: isLocked ? '解锁' : '锁定',
      key: isLocked ? 'unlock' : 'lock',
      icon: renderIcon(isLocked ? UnlockIcon : LockIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      label: isHidden ? '显示' : '隐藏',
      key: isHidden ? 'show' : 'hide',
      icon: renderIcon(isHidden ? EyeIcon : EyeOffIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      type: 'divider',
      key: 'd4'
    },
    {
      label: '编辑样式',
      key: 'edit-style',
      icon: renderIcon(StyleIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item'
      }
    },
    {
      type: 'divider',
      key: 'd5'
    },
    {
      label: '删除',
      key: 'delete',
      icon: renderIcon(DeleteIcon),
      disabled: !hasComponent,
      props: {
        class: 'context-menu-item context-menu-item--danger',
        style: { color: '#e03e3e' }
      },
      extra: 'Delete'
    }
  ];
});

// 显示菜单
const show = (x, y, component = null) => {
  position.value = { x, y };
  visible.value = true;
};

// 隐藏菜单
const hide = () => {
  visible.value = false;
};

// 处理菜单选择
const handleSelect = (key) => {
  emit(key);
  hide();
};

// 处理点击外部
const handleClickOutside = () => {
  hide();
  emit('close');
};

// 暴露方法
defineExpose({
  show,
  hide,
  visible
});
</script>

<style scoped>
:deep(.context-menu-item) {
  font-size: 13px;
}

:deep(.context-menu-item--danger) {
  color: #e03e3e !important;
}

:deep(.n-dropdown-option-body__suffix) {
  font-size: 11px;
  color: #999;
  margin-left: 24px;
}
</style>
