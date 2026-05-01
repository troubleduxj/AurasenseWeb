const APPLY_TEMPLATE_EVENT = "workbench:apply-template";
const TOGGLE_MANAGE_EVENT = "workbench:toggle-manage";

function dispatchWorkbenchEvent(eventName: string) {
  if (typeof window === "undefined") {
    return;
  }

  window.dispatchEvent(new CustomEvent(eventName));
}

export function dispatchApplyWorkbenchTemplate() {
  dispatchWorkbenchEvent(APPLY_TEMPLATE_EVENT);
}

export function dispatchToggleWorkbenchManage() {
  dispatchWorkbenchEvent(TOGGLE_MANAGE_EVENT);
}

export function onApplyWorkbenchTemplate(handler: () => void) {
  if (typeof window === "undefined") {
    return () => undefined;
  }

  const listener = () => handler();
  window.addEventListener(APPLY_TEMPLATE_EVENT, listener);
  return () => window.removeEventListener(APPLY_TEMPLATE_EVENT, listener);
}

export function onToggleWorkbenchManage(handler: () => void) {
  if (typeof window === "undefined") {
    return () => undefined;
  }

  const listener = () => handler();
  window.addEventListener(TOGGLE_MANAGE_EVENT, listener);
  return () => window.removeEventListener(TOGGLE_MANAGE_EVENT, listener);
}
