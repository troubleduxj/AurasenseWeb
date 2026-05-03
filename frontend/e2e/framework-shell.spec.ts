import { test, expect } from "@playwright/test";

async function login(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.fill('input[type="text"]', "admin");
  await page.fill('input[type="password"]', "Admin123!");
  await page.click("button[type='submit']");
  await expect(page).toHaveURL(/\/(home|monitor\/dashboard)/);
}

test.describe("Framework Shell Smoke", () => {
  test("should keep shell features working across theme, locale, tabs and workflow modal", async ({ page }) => {
    await login(page);

    await expect(page.locator(".shell-sidebar")).toBeVisible();
    await expect(page.locator(".workspace-topbar")).toBeVisible();
    await expect(page.locator(".tab-bar")).toBeVisible();
    await expect(page.locator(".topbar-breadcrumb")).toBeVisible();
    await expect(page.locator(".home-page")).toBeVisible();
    await expect(page.locator(".personal-summary-grid")).toBeVisible();
    await expect(page.locator(".home-workbench-grid")).toBeVisible();

    await page.goto("/dashboard/system");
    await expect(page).toHaveURL(/\/dashboard\/system/);
    await expect(page.locator(".dashboard-page")).toBeVisible();
    await expect(page.locator(".topbar-breadcrumb")).toContainText(/Dashboard/i);
    await expect(page.locator(".tab-bar-item-active")).toContainText(/System Dashboard|系统看板/i);

    await page.goto("/dashboard/device");
    await expect(page).toHaveURL(/\/dashboard\/device/);
    await expect(page.locator(".dashboard-page")).toBeVisible();
    await expect(page.locator(".topbar-breadcrumb")).toContainText(/Dashboard/i);
    await expect(page.locator(".tab-bar-item-active")).toContainText(/Device Dashboard|设备看板/i);

    await page.goto("/home");
    await expect(page).toHaveURL(/\/home/);
    await expect(page.locator(".home-page")).toBeVisible();
    await expect(page.locator(".tab-bar-item-active")).toContainText(/Home|首页/i);

    await page.goto("/platform/theme");
    await expect(page).toHaveURL(/\/platform\/theme/);
    await expect(page.locator(".page-title")).toBeVisible();
    await expect(page.locator(".tab-bar-item-active")).toContainText(/主题|Theme/i);

    await page.locator(".topbar-locale-menu .topbar-action-btn").click();
    await expect(page.locator(".locale-switch-panel")).toBeVisible();
    await page.locator(".locale-switch-option").filter({ hasText: "EN" }).click();
    await expect(page.locator(".page-title")).toContainText(/Theme/i);
    await expect(page.locator(".tab-bar-item-active")).toContainText(/Theme/i);

    const themeSaveButton = page.locator(".module-actions .base-button-primary");
    await expect(themeSaveButton).toBeDisabled();

    const compactChip = page.locator(".density-chip").filter({ hasText: /Compact/i });
    const defaultChip = page.locator(".density-chip").filter({ hasText: /Default/i });
    const comfortableChip = page.locator(".density-chip").filter({ hasText: /Comfortable/i });

    if (await compactChip.evaluate((node) => node.classList.contains("density-chip-active"))) {
      await defaultChip.click();
    } else if (await defaultChip.evaluate((node) => node.classList.contains("density-chip-active"))) {
      await comfortableChip.click();
    } else {
      await compactChip.click();
    }

    await expect(themeSaveButton).toBeEnabled();
    await themeSaveButton.click();
    await expect(themeSaveButton).toBeDisabled();

    await page.locator(".topbar-sidebar-toggle").click();
    await expect(page.locator(".shell-sidebar")).toHaveClass(/shell-sidebar-collapsed/);
    await expect(page.locator(".nav-collapsed-entry").first()).toBeVisible();
    await page.locator(".topbar-sidebar-toggle").click();
    await expect(page.locator(".shell-sidebar")).not.toHaveClass(/shell-sidebar-collapsed/);

    await page.locator(".notification-bell__trigger").click();
    await expect(page.locator(".notification-bell__dropdown")).toBeVisible();

    await page.goto("/system/workflow");
    await expect(page).toHaveURL(/\/system\/workflow/);
    await expect(page.locator(".topbar-breadcrumb")).toContainText(/System/i);
    await expect(page.locator(".tab-bar-item-active")).toContainText(/Workflow/i);

    await page.getByRole("button", { name: /New Definition|Create Definition/i }).click();
    await expect(page.locator(".modal-backdrop .modal-panel")).toBeVisible();
    await expect(page.locator(".modal-backdrop h2")).toContainText(/New Definition|Create Definition/i);
    await page.locator(".modal-backdrop .base-modal-header-actions .base-button").click();
    await expect(page.locator(".modal-backdrop")).toHaveCount(0);

    const tabsBeforeClose = page.locator(".tab-bar-item");
    await expect(tabsBeforeClose).toHaveCount(5);
    await page.locator(".tab-bar-item")
      .filter({ hasText: /Theme/i })
      .locator(".tab-bar-item-close")
      .click();
    await expect(page.locator(".tab-bar-item")).toHaveCount(4);
    await expect(
      page.locator(".tab-bar-item").filter({ hasText: /Theme|主题/i }),
    ).toHaveCount(0);
    await expect(page.locator(".tab-bar-item-active")).toContainText(/Workflow/i);

    await page.locator(".topbar-locale-menu .topbar-action-btn").click();
    await expect(page.locator(".locale-switch-panel")).toBeVisible();
    await page.locator(".locale-switch-option").filter({ hasText: "ZH" }).click();
    await expect(page.locator(".tab-bar-item-active")).toContainText(/工作流/);
  });
});
