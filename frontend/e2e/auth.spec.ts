import { test, expect } from "@playwright/test";

test.describe("Authentication Flow", () => {
  const validCredentials = {
    username: "admin",
    password: "Admin123!",
  };

  const invalidCredentials = {
    username: "admin",
    password: "wrongpassword",
  };

  test("should display login page", async ({ page }) => {
    await page.goto("/login");
    await expect(page.locator("h2")).toContainText("登录");
    await expect(page.locator('input[type="text"]')).toBeVisible();
    await expect(page.locator('input[type="password"]')).toBeVisible();
    await expect(page.locator("button[type='submit']")).toBeVisible();
  });

  test("should login with valid credentials", async ({ page }) => {
    await page.goto("/login");
    await page.fill('input[type="text"]', validCredentials.username);
    await page.fill('input[type="password"]', validCredentials.password);
    await page.click("button[type='submit']");
    // 登录成功后应重定向到 dashboard
    await expect(page).toHaveURL(/\/monitor\/dashboard/);
    // 验证页面上有仪表板相关元素
    await expect(page.locator("body")).toContainText("监控");
  });

  test("should show error with invalid credentials", async ({ page }) => {
    await page.goto("/login");
    await page.fill('input[type="text"]', invalidCredentials.username);
    await page.fill('input[type="password"]', invalidCredentials.password);
    await page.click("button[type='submit']");
    // 应显示错误信息
    await expect(page.locator(".state-banner-error")).toBeVisible();
    await expect(page.locator(".state-banner-error")).toContainText("用户名或密码错误");
    // 页面应保持在登录页
    await expect(page).toHaveURL(/\/login/);
  });

  test("should redirect to login when accessing protected route without auth", async ({ page }) => {
    await page.goto("/monitor/dashboard");
    // 未认证用户应被重定向到登录页
    await expect(page).toHaveURL(/\/login/);
  });

  test("should redirect to original page after login", async ({ page }) => {
    // 先访问受保护页面（带 redirect 参数）
    await page.goto("/monitor/realtime");
    // 应重定向到登录页并带有 redirect 参数
    await expect(page).toHaveURL(/\/login\?redirect=%2Fmonitor%2Frealtime/);
    // 登录
    await page.fill('input[type="text"]', validCredentials.username);
    await page.fill('input[type="password"]', validCredentials.password);
    await page.click("button[type='submit']");
    // 应重定向回原始页面
    await expect(page).toHaveURL(/\/monitor\/realtime/);
  });

  test("should logout successfully", async ({ page }) => {
    // 先登录
    await page.goto("/login");
    await page.fill('input[type="text"]', validCredentials.username);
    await page.fill('input[type="password"]', validCredentials.password);
    await page.click("button[type='submit']");
    await expect(page).toHaveURL(/\/monitor\/dashboard/);

    // 点击用户菜单打开下拉
    await page.click(".topbar-user-menu");
    // 点击登出按钮
    await page.click(".topbar-user-action-danger");

    // 应重定向到登录页
    await expect(page).toHaveURL(/\/login/);

    // 再次访问受保护页面应需要重新登录
    await page.goto("/monitor/dashboard");
    await expect(page).toHaveURL(/\/login/);
  });
});
