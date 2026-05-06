import { computed, ref, type Ref } from "vue";

export interface UseMasterDetailResourceStateOptions<TMaster> {
  masters: Ref<TMaster[]>;
  getMasterId?: (item: TMaster) => string;
  selectFirstByDefault?: boolean;
}

export function useMasterDetailResourceState<TMaster extends { id: string }>(
  options: UseMasterDetailResourceStateOptions<TMaster>,
) {
  const selectedMasterId = ref("");
  const detailOpen = ref(false);
  const selectFirstByDefault = options.selectFirstByDefault ?? true;
  const getMasterId = options.getMasterId ?? ((item: TMaster) => item.id);

  const selectedMaster = computed(
    () => options.masters.value.find((item) => getMasterId(item) === selectedMasterId.value) ?? null,
  );

  function selectMaster(masterId: string): boolean {
    if (selectedMasterId.value === masterId) {
      return false;
    }

    selectedMasterId.value = masterId;
    return true;
  }

  function ensureSelectedMaster(masters = options.masters.value) {
    if (masters.length === 0) {
      selectedMasterId.value = "";
      return;
    }

    const currentStillExists = masters.some((item) => getMasterId(item) === selectedMasterId.value);
    if (currentStillExists) {
      return;
    }

    selectedMasterId.value = selectFirstByDefault ? getMasterId(masters[0]) : "";
  }

  function openDetail(master: TMaster | string) {
    selectMaster(typeof master === "string" ? master : getMasterId(master));
    detailOpen.value = true;
  }

  function closeDetail() {
    detailOpen.value = false;
  }

  return {
    selectedMasterId,
    selectedMaster,
    detailOpen,
    selectMaster,
    ensureSelectedMaster,
    openDetail,
    closeDetail,
  };
}
