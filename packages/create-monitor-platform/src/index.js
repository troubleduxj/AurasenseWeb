#!/usr/bin/env node
import { fileURLToPath } from "node:url";
import path from "node:path";
import chalk from "chalk";
import ora from "ora";

import { runPrompts } from "./prompts.js";
import { generateProject } from "./generator.js";
import { generatePlugin } from "./plugin-generator.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const TEMPLATES_ROOT = path.resolve(__dirname, "../templates");

export async function main() {
  const args = process.argv.slice(2);

  // Sub-command: plugin:create <name>
  if (args[0] === "plugin:create") {
    const pluginName = args[1];
    if (!pluginName) {
      console.error(chalk.red("Usage: create-monitor-platform plugin:create <plugin-name>"));
      process.exit(1);
    }
    await runPluginCreate(pluginName);
    return;
  }

  // Default: create new project
  const defaultName = args[0];

  console.log(chalk.bold.cyan("\n  create-monitor-platform\n"));

  const answers = await runPrompts(defaultName);
  const targetDir = path.resolve(process.cwd(), answers.projectName);

  const spinner = ora("Scaffolding project...").start();

  try {
    await generateProject({
      targetDir,
      templatesRoot: TEMPLATES_ROOT,
      config: answers,
    });
    spinner.succeed("Project scaffolded.");
  } catch (err) {
    spinner.fail("Scaffolding failed.");
    throw err;
  }

  console.log(chalk.green(`\n  Done! Run the following to start:\n`));
  console.log(chalk.gray(`  cd ${answers.projectName}`));
  if (answers.includeDocker) {
    console.log(chalk.gray(`  docker compose up --build`));
  } else {
    console.log(chalk.gray(`  # backend`));
    console.log(chalk.gray(`  cd backend`));
    console.log(chalk.gray(`  python -m pip install -e ".[dev]"`));
    console.log(chalk.gray(`  python -m uvicorn app.main:create_app --factory --reload`));
    console.log(chalk.gray(`  # frontend`));
    console.log(chalk.gray(`  cd ../frontend`));
    console.log(chalk.gray(`  npm install`));
    console.log(chalk.gray(`  npm run dev`));
  }
  console.log();
}

async function runPluginCreate(pluginName) {
  console.log(chalk.bold.cyan(`\n  create-monitor-platform plugin:create ${pluginName}\n`));

  const spinner = ora(`Generating plugin "${pluginName}"...`).start();
  let result;

  try {
    result = await generatePlugin({
      pluginName,
      cwd: process.cwd(),
    });
    spinner.succeed(`Plugin "${pluginName}" generated.`);
  } catch (err) {
    spinner.fail("Plugin generation failed.");
    throw err;
  }

  console.log(chalk.green(`\n  Done! Next steps:\n`));
  console.log(chalk.gray(`  1. Verify backend/.env contains PLUGINS=...,${result.snakeName}`));
  console.log(chalk.gray(`  2. Restart backend so the new plugin metadata is discovered.`));
  console.log(chalk.gray(`  3. Restart frontend so the new feature component map and locale files are loaded.`));
  console.log(
    chalk.gray(
      `  4. Run backend/.venv/Scripts/python -m pytest tests/unit/test_${result.snakeName}_plugin.py`,
    ),
  );
  console.log(
    chalk.gray(
      `  5. Run backend/.venv/Scripts/python -m pytest tests/integration/test_${result.snakeName}_api_smoke.py`,
    ),
  );
  console.log(
    chalk.gray(
      `  6. Run backend/.venv/Scripts/python -m pytest tests/integration/test_${result.snakeName}_workflow_example.py`,
    ),
  );
  console.log(
    chalk.gray(
      `  7. Run npm run test:unit -- src/features/${result.kebabName}/__tests__/navigation.spec.ts`,
    ),
  );
  console.log(
    chalk.gray(
      `  8. Run npm run test:unit -- src/features/${result.kebabName}/__tests__/workflow-example.spec.ts`,
    ),
  );
  console.log(
    chalk.gray(
      `  9. Open frontend/src/features/${result.kebabName}/README.md and follow the module upgrade checklist.`,
    ),
  );
  console.log(chalk.gray(`  10. Grant permission ${result.permissionView} to a role, then visit ${result.listPath}`));
  console.log();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
