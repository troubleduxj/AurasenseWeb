import { computed, ref, type Ref } from "vue";

import {
  buildTreeResourceRows,
  flattenTreeResourceRows,
  syncExpandedTreeResourceIds,
  toggleExpandedTreeResourceId,
  type TreeResourceItem,
  type TreeResourceRow,
} from "@/features/admin/treeResourceAdapters";

export interface UseTreeResourceStateOptions<TItem extends TreeResourceItem> {
  rows: Ref<TItem[]>;
  compare?: (left: TItem, right: TItem) => number;
  defaultExpandedIds?: (rows: TItem[]) => string[];
}

export function useTreeResourceState<TItem extends TreeResourceItem>(
  options: UseTreeResourceStateOptions<TItem>,
) {
  const expandedIds = ref<string[]>([]);

  const tree = computed<Array<TreeResourceRow<TItem>>>(() =>
    buildTreeResourceRows(options.rows.value, options.compare),
  );
  const treeRows = computed<Array<TreeResourceRow<TItem>>>(() =>
    flattenTreeResourceRows(tree.value, expandedIds.value),
  );

  function syncExpanded(rows = options.rows.value) {
    expandedIds.value = syncExpandedTreeResourceIds(
      rows,
      expandedIds.value,
      options.defaultExpandedIds?.(rows),
    );
  }

  function toggleExpanded(itemId: string) {
    expandedIds.value = toggleExpandedTreeResourceId(expandedIds.value, itemId);
  }

  return {
    expandedIds,
    tree,
    treeRows,
    syncExpanded,
    toggleExpanded,
  };
}
