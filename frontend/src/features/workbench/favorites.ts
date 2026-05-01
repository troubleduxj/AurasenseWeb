export interface WorkbenchFavoriteEntry {
  path: string;
  title: string;
  icon?: string | null;
  description?: string;
}

const STORAGE_PREFIX = "aurasense-workbench-favorites";
const MAX_FAVORITES = 10;
export const WORKBENCH_FAVORITES_UPDATED = "workbench-favorites-updated";

function resolveStorageKey(userIdentity: string): string {
  return `${STORAGE_PREFIX}:${userIdentity || "anonymous"}`;
}

function normalizeFavorites(value: unknown): WorkbenchFavoriteEntry[] {
  if (!Array.isArray(value)) {
    return [];
  }

  return value
    .filter((item): item is WorkbenchFavoriteEntry => {
      if (!item || typeof item !== "object") {
        return false;
      }

      const candidate = item as Partial<WorkbenchFavoriteEntry>;
      return typeof candidate.path === "string" && typeof candidate.title === "string";
    })
    .map((item) => ({
      path: item.path,
      title: item.title,
      icon: item.icon ?? null,
      description: item.description ?? "",
    }));
}

function emitFavoritesUpdated(userIdentity: string) {
  if (typeof window === "undefined") {
    return;
  }

  window.dispatchEvent(
    new CustomEvent(WORKBENCH_FAVORITES_UPDATED, {
      detail: {
        userIdentity,
      },
    }),
  );
}

export function loadWorkbenchFavorites(userIdentity: string): WorkbenchFavoriteEntry[] {
  if (typeof window === "undefined") {
    return [];
  }

  try {
    const raw = window.localStorage.getItem(resolveStorageKey(userIdentity));
    return raw ? normalizeFavorites(JSON.parse(raw)) : [];
  } catch {
    return [];
  }
}

export function saveWorkbenchFavorites(
  userIdentity: string,
  favorites: WorkbenchFavoriteEntry[],
): void {
  if (typeof window === "undefined") {
    return;
  }

  window.localStorage.setItem(
    resolveStorageKey(userIdentity),
    JSON.stringify(favorites.slice(0, MAX_FAVORITES)),
  );
  emitFavoritesUpdated(userIdentity);
}

export function addWorkbenchFavorite(
  userIdentity: string,
  favorite: WorkbenchFavoriteEntry,
): void {
  const current = loadWorkbenchFavorites(userIdentity).filter(item => item.path !== favorite.path);
  current.unshift(favorite);
  saveWorkbenchFavorites(userIdentity, current);
}

export function removeWorkbenchFavorite(userIdentity: string, path: string): void {
  const current = loadWorkbenchFavorites(userIdentity).filter(item => item.path !== path);
  saveWorkbenchFavorites(userIdentity, current);
}

export function isWorkbenchFavorite(userIdentity: string, path: string): boolean {
  return loadWorkbenchFavorites(userIdentity).some(item => item.path === path);
}
