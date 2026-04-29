import { computed } from "vue";

import { usePageSettings } from "@/composables/usePageSettings";

export function useSummaryCardVisibility(pageKey: string) {
  const pageSettings = usePageSettings(pageKey);

  return computed(() => pageSettings.value.show_summary_cards);
}
