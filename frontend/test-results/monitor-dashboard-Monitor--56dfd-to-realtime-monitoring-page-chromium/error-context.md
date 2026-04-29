# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: monitor-dashboard.spec.ts >> Monitor Dashboard >> should navigate to realtime monitoring page
- Location: e2e\monitor-dashboard.spec.ts:22:3

# Error details

```
Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3100/login
Call log:
  - navigating to "http://localhost:3100/login", waiting until "load"

```

# Test source

```ts
  1  | import { test, expect } from "@playwright/test";
  2  | 
  3  | test.describe("Monitor Dashboard", () => {
  4  |   test.beforeEach(async ({ page }) => {
  5  |     // 登录
> 6  |     await page.goto("/login");
     |                ^ Error: page.goto: net::ERR_CONNECTION_REFUSED at http://localhost:3100/login
  7  |     await page.fill('input[type="text"]', "admin");
  8  |     await page.fill('input[type="password"]', "Admin123!");
  9  |     await page.click("button[type='submit']");
  10 |     await expect(page).toHaveURL(/\/monitor\/dashboard/);
  11 |   });
  12 | 
  13 |   test("should display dashboard page", async ({ page }) => {
  14 |     // 验证侧边栏导航存在
  15 |     await expect(page.locator(".shell-sidebar")).toBeVisible();
  16 |     // 验证顶部栏存在
  17 |     await expect(page.locator(".topbar")).toBeVisible();
  18 |     // 验证品牌标识存在
  19 |     await expect(page.locator(".brand-mark")).toBeVisible();
  20 |   });
  21 | 
  22 |   test("should navigate to realtime monitoring page", async ({ page }) => {
  23 |     // 点击实时监测菜单（通过导航链接）
  24 |     await page.click(".nav-link:has-text('实时监测')");
  25 |     await expect(page).toHaveURL(/\/monitor\/realtime/);
  26 |     // 验证页面加载
  27 |     await expect(page.locator("body")).toContainText("实时");
  28 |   });
  29 | 
  30 |   test("should navigate to device management page", async ({ page }) => {
  31 |     // 点击设备管理菜单（展开子菜单）
  32 |     await page.click(".nav-link:has-text('设备管理')");
  33 |     await expect(page).toHaveURL(/\/monitor\/devices/);
  34 |   });
  35 | 
  36 |   test("should navigate to alarm records page", async ({ page }) => {
  37 |     // 点击告警管理菜单
  38 |     await page.click(".nav-link:has-text('告警管理')");
  39 |     await expect(page).toHaveURL(/\/monitor\/alarm/);
  40 |   });
  41 | 
  42 |   test("should toggle sidebar collapse", async ({ page }) => {
  43 |     // 点击品牌标记（也是折叠按钮）
  44 |     await page.click(".brand-toggle");
  45 |     // 验证侧边栏折叠状态
  46 |     await expect(page.locator(".shell-sidebar-collapsed")).toBeVisible();
  47 |     // 再次点击展开
  48 |     await page.click(".brand-toggle");
  49 |     await expect(page.locator(".shell-sidebar:not(.shell-sidebar-collapsed)")).toBeVisible();
  50 |   });
  51 | });
  52 | 
```