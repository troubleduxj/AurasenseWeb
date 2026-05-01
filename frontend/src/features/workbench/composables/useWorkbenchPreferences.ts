import { computed, ref, watch } from "vue";

import { useAuthStore } from "@/store/auth";
import { useAccessStore } from "@/store/access";
import { resolveWorkbenchTemplate, type ResolvedWorkbenchTemplate } from "../templates";
import type { WorkbenchWidgetArea } from "../types";

export interface WorkbenchPreferences {
  hiddenWidgetKeys: string[];
  widgetOrder: Partial<Record<WorkbenchWidgetArea, string[]>>;
  templateKey: string | null;
  templateAppliedAt: string | null;
}

const STORAGE_PREFIX = "aurasense-workbench-preferences";

function createDefaultPreferences(): WorkbenchPreferences {
  return {
    hiddenWidgetKeys: [],
    widgetOrder: {},
    templateKey: null,
    templateAppliedAt: null,
  };
}

function normalizePreferences(value: unknown): WorkbenchPreferences {
  if (!value || typeof value !== "object") {
    return createDefaultPreferences();
  }

  const candidate = value as Partial<WorkbenchPreferences>;
  const hiddenWidgetKeys = Array.isArray(candidate.hiddenWidgetKeys)
    ? Array.from(new Set(candidate.hiddenWidgetKeys.filter((item): item is string => typeof item === "string")))
    : [];

  const widgetOrder: WorkbenchPreferences["widgetOrder"] = {};

  if (candidate.widgetOrder && typeof candidate.widgetOrder === "object") {
    for (const [area, keys] of Object.entries(candidate.widgetOrder)) {
      if (!Array.isArray(keys)) {
        continue;
      }

      widgetOrder[area as WorkbenchWidgetArea] = Array.from(
        new Set(keys.filter((item): item is string => typeof item === "string")),
      );
    }
  }

  return {
    hiddenWidgetKeys,
    widgetOrder,
    templateKey: typeof candidate.templateKey === "string" ? candidate.templateKey : null,
    templateAppliedAt:
      typeof candidate.templateAppliedAt === "string" ? candidate.templateAppliedAt : null,
  };
}

function loadPreferences(storageKey: string): WorkbenchPreferences {
  if (typeof window === "undefined") {
    return createDefaultPreferences();
  }

  try {
    const raw = window.localStorage.getItem(storageKey);
    return raw ? normalizePreferences(JSON.parse(raw)) : createDefaultPreferences();
  } catch {
    return createDefaultPreferences();
  }
}

function savePreferences(storageKey: string, preferences: WorkbenchPreferences): void {
  if (typeof window === "undefined") {
    return;
  }

  window.localStorage.setItem(storageKey, JSON.stringify(preferences));
}

export function useWorkbenchPreferences() {
  const authStore = useAuthStore();
  const accessStore = useAccessStore();

  const storageKey = computed(() => {
    const userIdentity =
      authStore.currentUser?.id || authStore.currentUser?.username || "anonymous";
    return `${STORAGE_PREFIX}:${userIdentity}`;
  });
  const recommendedTemplate = computed<ResolvedWorkbenchTemplate>(() =>
    resolveWorkbenchTemplate(authStore.currentUser, accessStore.roles),
  );

  const preferences = ref<WorkbenchPreferences>(createDefaultPreferences());

  watch(
    storageKey,
    (value) => {
      preferences.value = loadPreferences(value);
    },
    { immediate: true },
  );

  watch(
    recommendedTemplate,
    (template) => {
      if (!authStore.initialized || !accessStore.loaded) {
        return;
      }

      const current = preferences.value;
      const isEmpty =
        current.hiddenWidgetKeys.length === 0 &&
        Object.keys(current.widgetOrder).length === 0 &&
        current.templateKey == null;

      if (!isEmpty) {
        return;
      }

      preferences.value = normalizePreferences({
        ...template.preferences,
        templateKey: template.key,
        templateAppliedAt: new Date().toISOString(),
      });
    },
    { immediate: true },
  );

  watch(
    preferences,
    (value) => {
      savePreferences(storageKey.value, value);
    },
    { deep: true },
  );

  function updatePreferences(updater: (current: WorkbenchPreferences) => WorkbenchPreferences) {
    preferences.value = normalizePreferences(updater(preferences.value));
  }

  function setWidgetHidden(widgetKey: string, hidden: boolean) {
    updatePreferences((current) => {
      const hiddenKeys = new Set(current.hiddenWidgetKeys);
      if (hidden) {
        hiddenKeys.add(widgetKey);
      } else {
        hiddenKeys.delete(widgetKey);
      }

      return {
        ...current,
        hiddenWidgetKeys: Array.from(hiddenKeys),
      };
    });
  }

  function setWidgetOrder(area: WorkbenchWidgetArea, widgetKeys: string[]) {
    updatePreferences((current) => ({
      ...current,
      widgetOrder: {
        ...current.widgetOrder,
        [area]: Array.from(new Set(widgetKeys)),
      },
    }));
  }

  function applyTemplate(template: ResolvedWorkbenchTemplate) {
    preferences.value = normalizePreferences({
      ...template.preferences,
      templateKey: template.key,
      templateAppliedAt: new Date().toISOString(),
    });
  }

  function resetPreferences() {
    applyTemplate(recommendedTemplate.value);
  }

  return {
    preferences,
    hiddenWidgetKeySet: computed(() => new Set(preferences.value.hiddenWidgetKeys)),
    recommendedTemplate,
    setWidgetHidden,
    setWidgetOrder,
    applyTemplate,
    resetPreferences,
  };
}
