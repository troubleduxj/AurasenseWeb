import { defineStore } from "pinia";

import { fetchSystemConfigs } from "@/api/system/operations";

interface SummaryCardsVisibilityConfig {
  default?: boolean;
  pages?: Record<string, boolean>;
}

interface UiPreferencesState {
  summaryCardsVisibility: SummaryCardsVisibilityConfig;
  summaryCardsLoaded: boolean;
  summaryCardsLoading: boolean;
}

const defaultSummaryCardsVisibility: SummaryCardsVisibilityConfig = {
  default: true,
  pages: {},
};

export const useUiPreferencesStore = defineStore("uiPreferences", {
  state: (): UiPreferencesState => ({
    summaryCardsVisibility: defaultSummaryCardsVisibility,
    summaryCardsLoaded: false,
    summaryCardsLoading: false,
  }),

  getters: {
    isSummaryCardsVisible:
      (state) =>
      (pageKey: string): boolean => {
        const pageValue = state.summaryCardsVisibility.pages?.[pageKey];
        if (typeof pageValue === "boolean") {
          return pageValue;
        }

        return state.summaryCardsVisibility.default ?? true;
      },
  },

  actions: {
    async ensureSummaryCardsLoaded() {
      if (this.summaryCardsLoaded || this.summaryCardsLoading) {
        return;
      }

      await this.loadSummaryCardsVisibility();
    },

    async loadSummaryCardsVisibility() {
      this.summaryCardsLoading = true;

      try {
        const entries = await fetchSystemConfigs({
          category: "ui",
          keyword: "summary_cards_visibility",
        });
        const target = entries.find((item) => item.key === "ui.summary_cards_visibility");

        if (!target?.enabled || !target.value.trim()) {
          this.summaryCardsVisibility = defaultSummaryCardsVisibility;
          this.summaryCardsLoaded = true;
          return;
        }

        const parsed = JSON.parse(target.value) as SummaryCardsVisibilityConfig;
        this.summaryCardsVisibility = {
          default: parsed.default ?? true,
          pages: parsed.pages ?? {},
        };
        this.summaryCardsLoaded = true;
      } catch {
        this.summaryCardsVisibility = defaultSummaryCardsVisibility;
        this.summaryCardsLoaded = true;
      } finally {
        this.summaryCardsLoading = false;
      }
    },
  },
});
