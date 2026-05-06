import { expect, test } from "@playwright/test";

async function authenticate(page: import("@playwright/test").Page): Promise<string> {
  const response = await page.request.post("/api/v1/auth/login", {
    data: {
      username: "admin",
      password: "Admin123!",
    },
  });
  expect(response.ok()).toBeTruthy();
  const body = (await response.json()) as { access_token: string };
  await page.goto("/");
  await page.evaluate((token) => {
    window.localStorage.setItem("monitor_access_token", token);
  }, body.access_token);
  return body.access_token;
}

test.describe("Admin Resource Quality Gates", () => {
  test("should expose a healthy OpenAPI schema and admin resource diagnostics", async ({ request }) => {
    const openapiResponse = await request.get("/openapi.json");
    expect(openapiResponse.ok()).toBeTruthy();
    const openapi = await openapiResponse.json();
    expect(openapi.openapi).toMatch(/^3\./);
    expect(openapi.paths).toHaveProperty("/api/v1/auto/registry");
    expect(openapi.paths).toHaveProperty("/api/v1/auto/device-type");
    expect(openapi.paths).toHaveProperty("/api/v1/auto/device-type/import-jobs");
    expect(openapi.paths).toHaveProperty("/api/v1/system/import-batches");
    expect(openapi.paths).toHaveProperty("/api/v1/system/import-batches/metrics");
    expect(openapi.paths).toHaveProperty("/api/v1/system/import-batches/recover-stale");
    expect(openapi.paths).toHaveProperty("/api/v1/system/import-batches/{batch_id}/events");
    expect(openapi.paths).toHaveProperty("/api/v1/system/import-batches/{batch_id}/cancel");
    expect(openapi.paths).toHaveProperty("/api/v1/system/import-batches/{batch_id}/retry");

    const healthResponse = await request.get("/api/v1/health/admin-resources");
    expect(healthResponse.ok()).toBeTruthy();
    const health = await healthResponse.json();
    expect(health.status).toBe("healthy");
    expect(health.plugins.names).toEqual(expect.arrayContaining(["monitor", "system"]));
    expect(health.admin_resources.missing_required_models).toEqual([]);
    expect(health.openapi.ok).toBe(true);
  });

  test("should render the embedded API docs page without API definition failure", async ({ page }) => {
    await authenticate(page);

    await page.goto("/platform/api-docs");
    await expect(page).toHaveURL(/\/platform\/api-docs/);
    await expect(page.locator(".page-title")).toContainText(/API 文档|API Docs/i);
    await expect(page.locator(".api-docs-frame")).toBeVisible();
    await expect(page.locator("body")).not.toContainText("Failed to load API definition");
  });

  test("should render import batch operations center", async ({ page }) => {
    const token = await authenticate(page);

    const response = await page.request.get("/api/v1/system/import-batches?page=1&page_size=10", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
    expect(response.ok()).toBeTruthy();
    const payload = await response.json();
    expect(payload).toHaveProperty("items");
    expect(payload).toHaveProperty("total");

    const metricsResponse = await page.request.get("/api/v1/system/import-batches/metrics", {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });
    expect(metricsResponse.ok()).toBeTruthy();
    const metrics = await metricsResponse.json();
    expect(metrics).toHaveProperty("failure_rate");
    expect(metrics).toHaveProperty("recent_failures");

    await page.goto("/system/import-batches");
    await expect(page).toHaveURL(/\/system\/import-batches/);
    await expect(page.locator(".page-title")).toContainText(/导入批次|Import Batches/i);
    await expect(page.getByRole("columnheader", { name: "批次号" })).toBeVisible();
    await expect(page.getByText("失败率")).toBeVisible();
  });
});
