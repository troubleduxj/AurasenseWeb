import { promises as fs } from "node:fs";
import os from "node:os";
import path from "node:path";

import { generatePlugin } from "./plugin-generator.js";

async function main() {
  const workspaceRoot = path.resolve(process.cwd(), "..", "..");
  const fixtureRoot = await fs.mkdtemp(
    path.join(os.tmpdir(), "create-monitor-platform-plugin-"),
  );

  try {
    await createFixtureProject(fixtureRoot);

    const result = await generatePlugin({
      pluginName: "asset-ledger",
      cwd: fixtureRoot,
    });

    const expectedFiles = [
      path.join(fixtureRoot, "backend", "app", "plugins", "asset_ledger", "__init__.py"),
      path.join(fixtureRoot, "backend", "app", "plugins", "asset_ledger", "router.py"),
      path.join(fixtureRoot, "backend", "tests", "unit", "test_asset_ledger_plugin.py"),
      path.join(
        fixtureRoot,
        "backend",
        "tests",
        "integration",
        "test_asset_ledger_api_smoke.py",
      ),
      path.join(
        fixtureRoot,
        "backend",
        "tests",
        "integration",
        "test_asset_ledger_workflow_example.py",
      ),
      path.join(fixtureRoot, "frontend", "src", "features", "asset-ledger", "navigation.ts"),
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "workflow-example.ts",
      ),
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "__tests__",
        "navigation.spec.ts",
      ),
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "__tests__",
        "workflow-example.spec.ts",
      ),
      path.join(fixtureRoot, "frontend", "src", "features", "asset-ledger", "locales", "zh-CN.ts"),
      path.join(fixtureRoot, "frontend", "src", "features", "asset-ledger", "locales", "en-US.ts"),
      path.join(fixtureRoot, "frontend", "src", "features", "asset-ledger", "README.md"),
      path.join(fixtureRoot, "frontend", "src", "api", "asset-ledger", "index.ts"),
      path.join(fixtureRoot, "frontend", "src", "views", "asset-ledger", "index.vue"),
    ];

    for (const filePath of expectedFiles) {
      await assertFileExists(filePath);
    }

    const envContent = await fs.readFile(
      path.join(fixtureRoot, "backend", ".env"),
      "utf-8",
    );
    if (!envContent.includes("PLUGINS=monitor,asset_ledger")) {
      throw new Error(`Expected backend/.env to include asset_ledger, got:\n${envContent}`);
    }

    const navigationContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "navigation.ts",
      ),
      "utf-8",
    );
    if (!navigationContent.includes("pluginRouteConfig")) {
      throw new Error("Generated navigation.ts is missing pluginRouteConfig");
    }
    if (!navigationContent.includes("componentMap")) {
      throw new Error("Generated navigation.ts is missing componentMap");
    }

    const backendPluginContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "backend",
        "app",
        "plugins",
        "asset_ledger",
        "__init__.py",
      ),
      "utf-8",
    );
    if (!backendPluginContent.includes("register_pages")) {
      throw new Error("Generated backend plugin is missing register_pages()");
    }

    const backendTestContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "backend",
        "tests",
        "unit",
        "test_asset_ledger_plugin.py",
      ),
      "utf-8",
    );
    if (!backendTestContent.includes("register_pages")) {
      throw new Error("Generated backend plugin test is missing register_pages contract assertion");
    }
    if (!backendTestContent.includes("assert_plugin_contract")) {
      throw new Error("Generated backend plugin test is missing shared assert_plugin_contract helper");
    }

    const backendApiSmokeContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "backend",
        "tests",
        "integration",
        "test_asset_ledger_api_smoke.py",
      ),
      "utf-8",
    );
    if (!backendApiSmokeContent.includes("/api/v1/asset-ledger/list")) {
      throw new Error("Generated backend API smoke test is missing list endpoint coverage");
    }
    if (!backendApiSmokeContent.includes("client.post(")) {
      throw new Error("Generated backend API smoke test is missing create endpoint coverage");
    }
    if (!backendApiSmokeContent.includes("client.put(")) {
      throw new Error("Generated backend API smoke test is missing update endpoint coverage");
    }

    const frontendTestContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "__tests__",
        "navigation.spec.ts",
      ),
      "utf-8",
    );
    if (!frontendTestContent.includes("pluginRouteConfig")) {
      throw new Error("Generated frontend navigation test is missing pluginRouteConfig assertion");
    }

    const workflowHelperContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "workflow-example.ts",
      ),
      "utf-8",
    );
    if (!workflowHelperContent.includes("buildAssetLedgerWorkflowDefinition")) {
      throw new Error("Generated workflow helper is missing buildAssetLedgerWorkflowDefinition");
    }

    const frontendApiContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "api",
        "asset-ledger",
        "index.ts",
      ),
      "utf-8",
    );
    if (!frontendApiContent.includes("createAssetLedgerItem")) {
      throw new Error("Generated frontend API is missing createAssetLedgerItem");
    }
    if (!frontendApiContent.includes("updateAssetLedgerItem")) {
      throw new Error("Generated frontend API is missing updateAssetLedgerItem");
    }

    const frontendViewContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "views",
        "asset-ledger",
        "index.vue",
      ),
      "utf-8",
    );
    if (!frontendViewContent.includes("createAssetLedgerItem")) {
      throw new Error("Generated frontend view is missing createAssetLedgerItem wiring");
    }
    if (!frontendViewContent.includes("updateAssetLedgerItem")) {
      throw new Error("Generated frontend view is missing updateAssetLedgerItem wiring");
    }
    if (!frontendViewContent.includes("submitError")) {
      throw new Error("Generated frontend view is missing submitError handling");
    }

    const featureReadmeContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "README.md",
      ),
      "utf-8",
    );
    if (!featureReadmeContent.includes("test_asset_ledger_api_smoke.py")) {
      throw new Error("Generated feature README is missing backend API smoke guidance");
    }
    if (!featureReadmeContent.includes("router.py")) {
      throw new Error("Generated feature README is missing backend router upgrade guidance");
    }

    const backendWorkflowTestContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "backend",
        "tests",
        "integration",
        "test_asset_ledger_workflow_example.py",
      ),
      "utf-8",
    );
    if (!backendWorkflowTestContent.includes("/api/v1/system/workflows/instances")) {
      throw new Error("Generated backend workflow example test is missing instance API coverage");
    }

    const frontendWorkflowTestContent = await fs.readFile(
      path.join(
        fixtureRoot,
        "frontend",
        "src",
        "features",
        "asset-ledger",
        "__tests__",
        "workflow-example.spec.ts",
      ),
      "utf-8",
    );
    if (!frontendWorkflowTestContent.includes("buildAssetLedgerWorkflowInstance")) {
      throw new Error("Generated frontend workflow example test is missing workflow instance assertion");
    }

    process.stdout.write(
      `plugin-generator smoke passed for ${result.snakeName} in ${fixtureRoot}`,
    );
  } finally {
    await fs.rm(fixtureRoot, { recursive: true, force: true });
  }
}

async function createFixtureProject(targetDir) {
  const files = {
    [path.join(targetDir, "backend", ".env")]: "APP_ENV=dev\nPLUGINS=monitor\n",
    [path.join(targetDir, "backend", ".env.example")]: "APP_ENV=dev\nPLUGINS=monitor\n",
    [path.join(targetDir, "backend", "app", "plugins", ".gitkeep")]: "",
    [path.join(targetDir, "frontend", "src", "features", ".gitkeep")]: "",
    [path.join(targetDir, "frontend", "src", "views", ".gitkeep")]: "",
  };

  for (const [filePath, content] of Object.entries(files)) {
    await fs.mkdir(path.dirname(filePath), { recursive: true });
    await fs.writeFile(filePath, content, "utf-8");
  }
}

async function assertFileExists(filePath) {
  try {
    const stat = await fs.stat(filePath);
    if (!stat.isFile()) {
      throw new Error(`${filePath} is not a file`);
    }
  } catch (error) {
    throw new Error(`Expected file to exist: ${filePath}\n${error}`);
  }
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
