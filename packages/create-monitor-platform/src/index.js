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

  try {
    await generatePlugin({
      pluginName,
      cwd: process.cwd(),
    });
    spinner.succeed(`Plugin "${pluginName}" generated.`);
  } catch (err) {
    spinner.fail("Plugin generation failed.");
    throw err;
  }

  console.log(chalk.green(`\n  Done! Next steps:\n`));
  console.log(chalk.gray(`  1. Backend plugin is already registered via entry-point discovery.`));
  console.log(chalk.gray(`  2. Frontend routes have been auto-registered in init.ts.`));
  console.log(chalk.gray(`  3. Restart backend & frontend dev servers`));
  console.log();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
