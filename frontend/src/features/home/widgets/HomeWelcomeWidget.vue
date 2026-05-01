<template>
  <section class="welcome-widget">
    <div class="welcome-widget__hero">
      <div class="welcome-widget__identity">
        <BaseAvatar :seed="displayName" :size="64" fallback="initials" />
        <div class="welcome-widget__copy">
          <p class="welcome-widget__eyebrow">Workbench</p>
          <h2 class="welcome-widget__greeting">{{ greeting }}，{{ displayName }}</h2>
          <p class="welcome-widget__subtitle">{{ t("home.welcome.subtitle") }}</p>
          <div class="welcome-widget__meta">
            <span class="welcome-widget__meta-pill">{{ roleLabel }}</span>
            <span class="welcome-widget__meta-text">工作台已按当前权限装载可用卡片与快捷入口</span>
          </div>
        </div>
      </div>

      <div v-if="visibleActions.length > 0" class="welcome-widget__actions">
        <button
          v-for="action in visibleActions"
          :key="action.key"
          type="button"
          class="base-button base-button-ghost welcome-widget__action"
          @click="action.onClick"
        >
          <Icon :icon="action.icon" width="16" height="16" />
          <span>{{ action.label }}</span>
        </button>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import { computed } from "vue";
import { useI18n } from "vue-i18n";
import { Icon } from "@iconify/vue";

import BaseAvatar from "@/components/common/BaseAvatar.vue";
import { useAuthStore } from "@/store/auth";
import { useAccessStore } from "@/store/access";
import { hasPermission } from "@/features/system/access";
import {
  dispatchApplyWorkbenchTemplate,
  dispatchToggleWorkbenchManage,
} from "@/features/workbench/actions";

const { t } = useI18n();
const authStore = useAuthStore();
const accessStore = useAccessStore();

const displayName = computed(() => authStore.displayName || t("common.userFallback", "用户"));
const roleLabel = computed(() => {
  if (authStore.currentUser?.is_superuser) {
    return "Super Admin";
  }

  return accessStore.roles[0]?.name || accessStore.roles[0]?.code || "Operator";
});

const greeting = computed(() => {
  const hour = new Date().getHours();
  if (hour < 12) return t("home.greeting.morning");
  if (hour < 18) return t("home.greeting.afternoon");
  return t("home.greeting.evening");
});

const visibleActions = computed(() => {
  const actions = [];

  if (hasPermission("home:dashboard:view")) {
    actions.push({
      key: "apply-layout",
      label: "套用推荐布局",
      icon: "carbon:template",
      onClick: dispatchApplyWorkbenchTemplate,
    });
  }

  if (hasPermission("home:dashboard:view")) {
    actions.push({
      key: "manage-layout",
      label: "布局管理",
      icon: "carbon:settings-adjust",
      onClick: dispatchToggleWorkbenchManage,
    });
  }

  return actions;
});
</script>

<style scoped>
.welcome-widget {
  display: grid;
  gap: 14px;
  padding: 22px 26px;
  border: 1px solid var(--workbench-widget-border, var(--color-border-default));
  border-radius: var(--workbench-widget-radius, 22px);
  background:
    radial-gradient(circle at 88% 18%, color-mix(in srgb, var(--workbench-highlight-bg, rgba(47, 108, 174, 0.14)) 86%, transparent) 0%, transparent 24%),
    linear-gradient(135deg, color-mix(in srgb, var(--workbench-widget-bg, #fff) 96%, white) 0%, var(--workbench-panel-bg, #f7f9fc) 100%);
  box-shadow: var(--workbench-widget-shadow, var(--panel-shadow));
}

.welcome-widget__hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.welcome-widget__identity {
  display: flex;
  align-items: center;
  gap: 16px;
  min-width: 0;
}

.welcome-widget__copy {
  display: grid;
  gap: 8px;
}

.welcome-widget__eyebrow {
  margin: 0;
  color: var(--workbench-accent-color, var(--color-action-primary));
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.welcome-widget__greeting {
  margin: 0;
  color: var(--color-text-primary);
  font-size: clamp(30px, 3.2vw, 44px);
  font-weight: 800;
  line-height: 1.02;
  letter-spacing: -0.02em;
}

.welcome-widget__subtitle {
  margin: 0;
  max-width: 820px;
  color: var(--color-text-secondary);
  font-size: 14px;
  line-height: 1.6;
}

.welcome-widget__meta {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.welcome-widget__meta-pill {
  display: inline-flex;
  align-items: center;
  min-height: 28px;
  padding: 0 12px;
  border: 1px solid color-mix(in srgb, var(--workbench-widget-border, #d8e0ea) 88%, transparent);
  border-radius: 999px;
  background: color-mix(in srgb, var(--workbench-highlight-bg, rgba(47, 108, 174, 0.1)) 70%, white);
  color: var(--color-text-primary);
  font-size: 12px;
  font-weight: 700;
}

.welcome-widget__meta-text {
  color: var(--color-text-muted);
  font-size: 12px;
  font-weight: 500;
}

.welcome-widget__actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  flex-wrap: wrap;
  flex-shrink: 0;
  align-self: flex-start;
}

.welcome-widget__action {
  min-height: 44px;
  padding-inline: 18px;
  border-radius: 15px;
  font-weight: 700;
}

.welcome-widget__action:first-child {
  border-color: transparent;
  background: var(--button-primary-bg);
  color: var(--button-primary-text);
  box-shadow: var(--button-primary-shadow);
}

.welcome-widget__action:first-child:hover {
  border-color: transparent;
  transform: translateY(-1px);
}

.welcome-widget__action:last-child {
  background: color-mix(in srgb, var(--workbench-widget-bg, #fff) 82%, transparent);
}

@media (max-width: 960px) {
  .welcome-widget__hero {
    flex-direction: column;
    align-items: flex-start;
  }

  .welcome-widget__actions {
    justify-content: flex-start;
  }
}

@media (max-width: 640px) {
  .welcome-widget {
    padding: 20px;
  }

  .welcome-widget__identity {
    align-items: flex-start;
  }

  .welcome-widget__greeting {
    font-size: 30px;
  }

  .welcome-widget__actions {
    width: 100%;
  }
}
</style>
