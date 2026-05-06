const SHELL_FLASH_MESSAGE_KEY = "aurasenseweb-shell-flash-message";

export function setShellFlashMessage(message: string): void {
  window.sessionStorage.setItem(SHELL_FLASH_MESSAGE_KEY, message);
}

export function consumeShellFlashMessage(): string {
  const message = window.sessionStorage.getItem(SHELL_FLASH_MESSAGE_KEY) ?? "";
  if (message) {
    window.sessionStorage.removeItem(SHELL_FLASH_MESSAGE_KEY);
  }
  return message;
}
