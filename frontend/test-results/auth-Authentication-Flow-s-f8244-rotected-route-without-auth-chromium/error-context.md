# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: auth.spec.ts >> Authentication Flow >> should redirect to login when accessing protected route without auth
- Location: e2e\auth.spec.ts:45:3

# Error details

```
Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3100/monitor/dashboard
Call log:
  - navigating to "http://localhost:3100/monitor/dashboard", waiting until "load"

```

# Test source

```ts
  1  | import { test, expect } from "@playwright/test";
  2  | 
  3  | test.describe("Authentication Flow", () => {
  4  |   const validCredentials = {
  5  |     username: "admin",
  6  |     password: "Admin123!",
  7  |   };
  8  | 
  9  |   const invalidCredentials = {
  10 |     username: "admin",
  11 |     password: "wrongpassword",
  12 |   };
  13 | 
  14 |   test("should display login page", async ({ page }) => {
  15 |     await page.goto("/login");
  16 |     await expect(page.locator("h2")).toContainText("登录");
  17 |     await expect(page.locator('input[type="text"]')).toBeVisible();
  18 |     await expect(page.locator('input[type="password"]')).toBeVisible();
  19 |     await expect(page.locator("button[type='submit']")).toBeVisible();
  20 |   });
  21 | 
  22 |   test("should login with valid credentials", async ({ page }) => {
  23 |     await page.goto("/login");
  24 |     await page.fill('input[type="text"]', validCredentials.username);
  25 |     await page.fill('input[type="password"]', validCredentials.password);
  26 |     await page.click("button[type='submit']");
  27 |     // 登录成功后应重定向到 dashboard
  28 |     await expect(page).toHaveURL(/\/monitor\/dashboard/);
  29 |     // 验证页面上有仪表板相关元素
  30 |     await expect(page.locator("body")).toContainText("监控");
  31 |   });
  32 | 
  33 |   test("should show error with invalid credentials", async ({ page }) => {
  34 |     await page.goto("/login");
  35 |     await page.fill('input[type="text"]', invalidCredentials.username);
  36 |     await page.fill('input[type="password"]', invalidCredentials.password);
  37 |     await page.click("button[type='submit']");
  38 |     // 应显示错误信息
  39 |     await expect(page.locator(".state-banner-error")).toBeVisible();
  40 |     await expect(page.locator(".state-banner-error")).toContainText("用户名或密码错误");
  41 |     // 页面应保持在登录页
  42 |     await expect(page).toHaveURL(/\/login/);
  43 |   });
  44 | 
  45 |   test("should redirect to login when accessing protected route without auth", async ({ page }) => {
> 46 |     await page.goto("/monitor/dashboard");
     |                ^ Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3100/monitor/dashboard
  47 |     // 未认证用户应被重定向到登录页
  48 |     await expect(page).toHaveURL(/\/login/);
  49 |   });
  50 | 
  51 |   test("should redirect to original page after login", async ({ page }) => {
  52 |     // 先访问受保护页面（带 redirect 参数）
  53 |     await page.goto("/monitor/realtime");
  54 |     // 应重定向到登录页并带有 redirect 参数
  55 |     await expect(page).toHaveURL(/\/login\?redirect=%2Fmonitor%2Frealtime/);
  56 |     // 登录
  57 |     await page.fill('input[type="text"]', validCredentials.username);
  58 |     await page.fill('input[type="password"]', validCredentials.password);
  59 |     await page.click("button[type='submit']");
  60 |     // 应重定向回原始页面
  61 |     await expect(page).toHaveURL(/\/monitor\/realtime/);
  62 |   });
  63 | 
  64 |   test("should logout successfully", async ({ page }) => {
  65 |     // 先登录
  66 |     await page.goto("/login");
  67 |     await page.fill('input[type="text"]', validCredentials.username);
  68 |     await page.fill('input[type="password"]', validCredentials.password);
  69 |     await page.click("button[type='submit']");
  70 |     await expect(page).toHaveURL(/\/monitor\/dashboard/);
  71 | 
  72 |     // 点击用户菜单打开下拉
  73 |     await page.click(".topbar-user-menu");
  74 |     // 点击登出按钮
  75 |     await page.click(".topbar-user-action-danger");
  76 | 
  77 |     // 应重定向到登录页
  78 |     await expect(page).toHaveURL(/\/login/);
  79 | 
  80 |     // 再次访问受保护页面应需要重新登录
  81 |     await page.goto("/monitor/dashboard");
  82 |     await expect(page).toHaveURL(/\/login/);
  83 |   });
  84 | });
  85 | 
```