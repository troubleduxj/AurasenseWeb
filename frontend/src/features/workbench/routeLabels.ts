import router from "@/router";
import { i18n } from "@/i18n";

function translateRouteKey(key: unknown): string {
  if (typeof key !== "string") {
    return "";
  }

  return String((i18n as any).global.t(key));
}

function uniqueParts(parts: string[]): string[] {
  return parts.filter((part, index) => part && parts.indexOf(part) === index);
}

export function resolveWorkbenchRouteLabels(
  path: string,
  fallbackTitle = "",
  fallbackDescription = "",
) {
  const resolved = router.resolve(path);
  const title =
    translateRouteKey(resolved.meta.titleKey) ||
    translateRouteKey(resolved.meta.pageGroupKey) ||
    fallbackTitle ||
    path;
  const section = translateRouteKey(resolved.meta.sectionTitleKey);
  const group = translateRouteKey(resolved.meta.pageGroupKey);
  const descriptionParts = uniqueParts([section, group, title].filter(Boolean));

  return {
    title,
    description: descriptionParts.length > 0
      ? descriptionParts.join(" / ")
      : fallbackDescription || path,
  };
}
