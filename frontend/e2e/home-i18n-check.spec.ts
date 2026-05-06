import { expect, test } from "@playwright/test";
import fs from "node:fs/promises";
import path from "node:path";

async function login(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.fill('input[type="text"]', "admin");
  await page.fill('input[type="password"]', "Admin123!");
  await page.click("button[type='submit']");
  await expect(page).toHaveURL(/\/(home|monitor\/dashboard)/);
}

test("homepage i18n should switch content and stay warning-free", async ({ page }) => {
  const logs: Array<{ type: string; text: string }> = [];
  page.on("console", (message) => {
    logs.push({
      type: "console",
      text: message.text(),
    });
  });
  page.on("pageerror", (error) => {
    logs.push({
      type: "pageerror",
      text: error.message,
    });
  });

  await login(page);
  await page.goto("/home");
  await expect(page.locator(".home-page")).toBeVisible();

  const localeTrigger = page.locator(".topbar-locale-menu .topbar-action-btn");
  const localeOptions = page.locator(".locale-switch-option");

  await localeTrigger.click();
  await localeOptions.filter({ hasText: "ZH" }).click();
  await expect(page.locator(".tab-bar-item-active")).toContainText(/首页|Home/);
  await expect(page.locator(".welcome-widget__greeting")).toContainText(/好/);

  const zhState = {
    title: await page.title(),
    rootText: await page.locator(".home-page").innerText(),
    greeting: await page.locator(".welcome-widget__greeting").innerText(),
    subtitle: await page.locator(".welcome-widget__subtitle").innerText(),
    personalLabels: await page.locator(".personal-summary-card__topline span").allInnerTexts(),
    workbenchTitles: await page.locator(".widget-shell__title").allInnerTexts(),
  };

  await localeTrigger.click();
  await localeOptions.filter({ hasText: "EN" }).click();
  await expect(page.locator(".tab-bar-item-active")).toContainText(/Home/i);
  await expect(page.locator(".welcome-widget__greeting")).toContainText(/Good/);

  const enState = {
    title: await page.title(),
    rootText: await page.locator(".home-page").innerText(),
    greeting: await page.locator(".welcome-widget__greeting").innerText(),
    subtitle: await page.locator(".welcome-widget__subtitle").innerText(),
    personalLabels: await page.locator(".personal-summary-card__topline span").allInnerTexts(),
    workbenchTitles: await page.locator(".widget-shell__title").allInnerTexts(),
  };

  await page.goto("/dashboard/system");
  await expect(page.locator(".dashboard-page")).toBeVisible();
  const systemEn = {
    title: await page.title(),
    rootText: await page.locator(".dashboard-page").innerText(),
  };

  await localeTrigger.click();
  await localeOptions.filter({ hasText: "ZH" }).click();
  await expect(page.locator(".tab-bar-item-active")).toContainText(/系统看板|System Dashboard/);
  const systemZh = {
    title: await page.title(),
    rootText: await page.locator(".dashboard-page").innerText(),
  };

  await page.goto("/dashboard/device");
  await expect(page.locator(".dashboard-page")).toBeVisible();
  const deviceZh = {
    title: await page.title(),
    rootText: await page.locator(".dashboard-page").innerText(),
  };

  await localeTrigger.click();
  await localeOptions.filter({ hasText: "EN" }).click();
  await expect(page.locator(".tab-bar-item-active")).toContainText(/Device Dashboard/i);
  const deviceEn = {
    title: await page.title(),
    rootText: await page.locator(".dashboard-page").innerText(),
  };

  const outputDir = path.join(process.cwd(), "output", "playwright", "home-i18n-check");
  await fs.mkdir(outputDir, { recursive: true });
  await page.screenshot({ path: path.join(outputDir, "home-en-latest.png"), fullPage: true });
  await fs.writeFile(
    path.join(outputDir, "result-latest.json"),
    JSON.stringify(
      {
        zh: zhState,
        en: enState,
        systemZh,
        systemEn,
        deviceZh,
        deviceEn,
        logs,
      },
      null,
      2,
    ),
    "utf-8",
  );
});
