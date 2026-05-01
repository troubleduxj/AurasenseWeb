interface WorkbenchCacheEntry<T> {
  expiresAt: number;
  data: T;
}

const cacheStore = new Map<string, WorkbenchCacheEntry<unknown>>();

export async function getWorkbenchCachedData<T>(
  key: string,
  ttlMs: number,
  loader: () => Promise<T>,
): Promise<T> {
  const now = Date.now();
  const cached = cacheStore.get(key) as WorkbenchCacheEntry<T> | undefined;

  if (cached && cached.expiresAt > now) {
    return cached.data;
  }

  const data = await loader();
  cacheStore.set(key, {
    data,
    expiresAt: now + ttlMs,
  });
  return data;
}

export function clearWorkbenchCachedData(key?: string): void {
  if (key) {
    cacheStore.delete(key);
    return;
  }

  cacheStore.clear();
}
