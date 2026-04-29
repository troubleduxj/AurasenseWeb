<template>
  <n-button
    v-if="showButton"
    v-bind="buttonProps"
    :disabled="buttonDisabled"
    :loading="loading"
    @click="handleClick"
  >
    <template v-if="icon" #icon>
      <component :is="icon" />
    </template>
    <slot />
  </n-button>
</template>

<script setup>
import { computed } from "vue";
import { NButton } from "naive-ui";
import { usePermission } from "@/composables/usePermission";
import { usePermissionButtonMode } from "@/composables/usePermissionButtonMode";

// 直接定义权限模式，避免循环导入
const PermissionMode = {
  ALL: "all",
  ANY: "any",
  EXACT: "exact",
};

/**
 * 权限按钮组件
 * 根据用户权限自动控制按钮的显示、禁用状态
 */

const props = defineProps({
  // 权限相关
  permission: {
    type: [String, Array],
    default: null,
  },
  permissionMode: {
    type: String,
    default: "any",
    validator: (value) => ["all", "any", "exact"].includes(value),
  },

  // 显示控制（如果不指定，则使用系统配置）
  hideWhenNoPermission: {
    type: Boolean,
    default: undefined, // undefined表示使用系统配置
  },
  disableWhenNoPermission: {
    type: Boolean,
    default: undefined, // undefined表示使用系统配置
  },
  showTooltipWhenNoPermission: {
    type: Boolean,
    default: true,
  },

  // 按钮属性
  type: {
    type: String,
    default: "default",
  },
  size: {
    type: String,
    default: "medium",
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  loading: {
    type: Boolean,
    default: false,
  },
  icon: {
    type: [String, Object],
    default: null,
  },

  // 其他属性
  ghost: {
    type: Boolean,
    default: false,
  },
  dashed: {
    type: Boolean,
    default: false,
  },
  round: {
    type: Boolean,
    default: false,
  },
  circle: {
    type: Boolean,
    default: false,
  },
  block: {
    type: Boolean,
    default: false,
  },

  // 确认相关
  needConfirm: {
    type: Boolean,
    default: false,
  },
  confirmTitle: {
    type: String,
    default: "确认操作",
  },
  confirmContent: {
    type: String,
    default: "确定要执行此操作吗？",
  },

  // 权限不足时的提示
  noPermissionText: {
    type: String,
    default: "权限不足，无法执行此操作",
  },
});

const emit = defineEmits(["click", "confirm", "cancel"]);

const { hasPermission } = usePermission();

// 使用权限按钮显示模式配置
const {
  hideWhenNoPermission: globalHideMode,
  disableWhenNoPermission: globalDisableMode,
  loadConfig,
} = usePermissionButtonMode();

loadConfig();

// 权限检查 - 添加缓存和错误处理
const hasAuth = computed(() => {
  try {
    if (!props.permission) {
      return true;
    }

    return hasPermission(props.permission, props.permissionMode);
  } catch (error) {
    console.error("PermissionButton: Error checking permission:", error);
    return false;
  }
});

// 按钮显示控制（优先使用props，否则使用全局配置）
const showButton = computed(() => {
  if (!hasAuth.value) {
    // 如果props明确指定了hideWhenNoPermission，使用props的值
    if (props.hideWhenNoPermission !== undefined) {
      return !props.hideWhenNoPermission;
    }
    // 否则使用全局配置
    return !globalHideMode.value;
  }
  return true;
});

// 按钮禁用控制（优先使用props，否则使用全局配置）
const buttonDisabled = computed(() => {
  if (props.disabled) {
    return true;
  }
  if (!hasAuth.value) {
    // 如果props明确指定了disableWhenNoPermission，使用props的值
    if (props.disableWhenNoPermission !== undefined) {
      return props.disableWhenNoPermission;
    }
    // 否则使用全局配置
    return globalDisableMode.value;
  }
  return false;
});

// 按钮属性
const buttonProps = computed(() => ({
  type: props.type,
  size: props.size,
  ghost: props.ghost,
  dashed: props.dashed,
  round: props.round,
  circle: props.circle,
  block: props.block,
  title:
    !hasAuth.value && props.showTooltipWhenNoPermission
      ? props.noPermissionText
      : undefined,
}));

// 点击处理
const handleClick = (event) => {
  if (!hasAuth.value) {
    if (props.showTooltipWhenNoPermission) {
      // 显示权限不足提示
      window.$message?.warning(props.noPermissionText);
    }
    return;
  }

  if (props.needConfirm) {
    // 显示确认对话框
    showConfirmDialog();
  } else {
    emit("click", event);
  }
};

// 确认对话框
const showConfirmDialog = () => {
  window.$dialog?.warning({
    title: props.confirmTitle,
    content: props.confirmContent,
    positiveText: "确定",
    negativeText: "取消",
    onPositiveClick: () => {
      emit("confirm");
    },
    onNegativeClick: () => {
      emit("cancel");
    },
  });
};
</script>

<style scoped>
/* 权限不足时的样式 */
.n-button[disabled] {
  cursor: not-allowed;
}
</style>
