export interface TreeResourceItem {
  id: string;
  parent_id?: string | null;
  sort?: number;
  name?: string;
}

export type TreeResourceRow<TItem extends TreeResourceItem> = TItem & {
  depth: number;
  children: Array<TreeResourceRow<TItem>>;
};

export function buildTreeResourceRows<TItem extends TreeResourceItem>(
  rows: TItem[],
  compare?: (left: TItem, right: TItem) => number,
): Array<TreeResourceRow<TItem>> {
  const byId = new Set(rows.map((item) => item.id));
  const byParent = new Map<string | null, TItem[]>();

  rows.forEach((item) => {
    const parentKey = item.parent_id && byId.has(item.parent_id) ? item.parent_id : null;
    const bucket = byParent.get(parentKey) ?? [];
    bucket.push(item);
    byParent.set(parentKey, bucket);
  });

  const sortRows = (items: TItem[]): TItem[] => {
    if (!compare) {
      return [...items];
    }

    return [...items].sort(compare);
  };

  const build = (parentId: string | null, depth: number): Array<TreeResourceRow<TItem>> =>
    sortRows(byParent.get(parentId) ?? []).map((item) => ({
      ...item,
      depth,
      children: build(item.id, depth + 1),
    }));

  return build(null, 0);
}

export function flattenTreeResourceRows<TItem extends TreeResourceItem>(
  tree: Array<TreeResourceRow<TItem>>,
  expandedIds: string[],
): Array<TreeResourceRow<TItem>> {
  const expanded = new Set(expandedIds);
  const result: Array<TreeResourceRow<TItem>> = [];

  const visit = (nodes: Array<TreeResourceRow<TItem>>) => {
    nodes.forEach((node) => {
      result.push(node);
      if (node.children.length > 0 && expanded.has(node.id)) {
        visit(node.children);
      }
    });
  };

  visit(tree);
  return result;
}

export function collectExpandableTreeResourceIds<TItem extends TreeResourceItem>(rows: TItem[]): string[] {
  const parentIds = new Set(
    rows.map((item) => item.parent_id).filter((parentId): parentId is string => Boolean(parentId)),
  );

  return rows.filter((item) => parentIds.has(item.id)).map((item) => item.id);
}

export function syncExpandedTreeResourceIds<TItem extends TreeResourceItem>(
  rows: TItem[],
  expandedIds: string[],
  defaultExpandedIds?: string[],
): string[] {
  const availableIds = new Set(rows.map((item) => item.id));
  const nextExpanded = expandedIds.filter((id) => availableIds.has(id));

  if (nextExpanded.length > 0) {
    return nextExpanded;
  }

  if (defaultExpandedIds) {
    return defaultExpandedIds.filter((id) => availableIds.has(id));
  }

  return collectExpandableTreeResourceIds(rows);
}

export function hasExpandedTreeResourceId(expandedIds: string[], itemId: string): boolean {
  return expandedIds.includes(itemId);
}

export function toggleExpandedTreeResourceId(expandedIds: string[], itemId: string): string[] {
  if (hasExpandedTreeResourceId(expandedIds, itemId)) {
    return expandedIds.filter((id) => id !== itemId);
  }

  return [...expandedIds, itemId];
}
