import { test, expect } from "@playwright/test";

test.describe("Monitor Dashboard", () => {
  test.beforeEach(async ({ page }) => {
    // 登录
    await page.goto("/login");
    await page.fill('input[type="text"]', "admin");
    await page.fill('input[type="password"]', "Admin123!");
    await page.click("button[type='submit']");
    await expect(page).toHaveURL(/\/monitor\/dashboard/);
  });

  test("should display dashboard page", async ({ page }) => {
    // 验证侧边栏导航存在
    await expect(page.locator(".shell-sidebar")).toBeVisible();
    // 验证顶部栏存在
    await expect(page.locator(".topbar")).toBeVisible();
    // 验证品牌标识存在
    await expect(page.locator(".brand-mark")).toBeVisible();
  });

  test("should navigate to realtime monitoring page", async ({ page }) => {
    // 点击实时监测菜单（通过导航链接）
    await page.click(".nav-link:has-text('实时监测')");
    await expect(page).toHaveURL(/\/monitor\/realtime/);
    // 验证页面加载
    await expect(page.locator("body")).toContainText("实时");
  });

  test("should navigate to device management page", async ({ page }) => {
    // 点击设备管理菜单（展开子菜单）
    await page.click(".nav-link:has-text('设备管理')");
    await expect(page).toHaveURL(/\/monitor\/devices/);
  });

  test("should navigate to alarm records page", async ({ page }) => {
    // 点击告警管理菜单
    await page.click(".nav-link:has-text('告警管理')");
    await expect(page).toHaveURL(/\/monitor\/alarm/);
  });

  test("should toggle sidebar collapse", async ({ page }) => {
    // 点击品牌标记（也是折叠按钮）
    await page.click(".brand-toggle");
    // 验证侧边栏折叠状态
    await expect(page.locator(".shell-sidebar-collapsed")).toBeVisible();
    // 再次点击展开
    await page.click(".brand-toggle");
    await expect(page.locator(".shell-sidebar:not(.shell-sidebar-collapsed)")).toBeVisible();
  });
});
