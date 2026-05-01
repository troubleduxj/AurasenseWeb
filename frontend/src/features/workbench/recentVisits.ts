export interface WorkbenchRecentVisit {
  path: string;
  title: string;
  icon?: string | null;
  visitedAt: string;
}

const STORAGE_PREFIX = "aurasense-workbench-recent-visits";
const MAX_RECENT_VISITS = 8;
export const WORKBENCH_RECENT_VISITS_UPDATED = "workbench-recent-visits-updated";

function resolveStorageKey(userIdentity: string): string {
  return `${STORAGE_PREFIX}:${userIdentity || "anonymous"}`;
}

function normalizeVisits(value: unknown): WorkbenchRecentVisit[] {
  if (!Array.isArray(value)) {
    return [];
  }

  return value
    .filter((item): item is WorkbenchRecentVisit => {
      if (!item || typeof item !== "object") {
        return false;
      }

      const candidate = item as Partial<WorkbenchRecentVisit>;
      return typeof candidate.path === "string" && typeof candidate.title === "string";
    })
    .map((item) => ({
      path: item.path,
      title: item.title,
      icon: item.icon ?? null,
      visitedAt: item.visitedAt || new Date().toISOString(),
    }));
}

export function loadWorkbenchRecentVisits(userIdentity: string): WorkbenchRecentVisit[] {
  if (typeof window === "undefined") {
    return [];
  }

  try {
    const raw = window.localStorage.getItem(resolveStorageKey(userIdentity));
    return raw ? normalizeVisits(JSON.parse(raw)) : [];
  } catch {
    return [];
  }
}

export function recordWorkbenchRecentVisit(
  userIdentity: string,
  visit: Pick<WorkbenchRecentVisit, "path" | "title" | "icon">,
): void {
  if (typeof window === "undefined" || !visit.path || visit.path === "/login") {
    return;
  }

  const visits = loadWorkbenchRecentVisits(userIdentity).filter(item => item.path !== visit.path);
  visits.unshift({
    path: visit.path,
    title: visit.title,
    icon: visit.icon ?? null,
    visitedAt: new Date().toISOString(),
  });

  window.localStorage.setItem(
    resolveStorageKey(userIdentity),
    JSON.stringify(visits.slice(0, MAX_RECENT_VISITS)),
  );
  window.dispatchEvent(
    new CustomEvent(WORKBENCH_RECENT_VISITS_UPDATED, {
      detail: {
        userIdentity,
      },
    }),
  );
}
