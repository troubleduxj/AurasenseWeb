import { existsSync } from "node:fs";
import path from "node:path";
import process from "node:process";
import { spawn } from "node:child_process";

const repoRoot = path.resolve(new URL("..", import.meta.url).pathname);
const backendDir = path.join(repoRoot, "backend");
const frontendDir = path.join(repoRoot, "frontend");
const scaffoldDir = path.join(repoRoot, "packages", "create-monitor-platform");

const args = new Set(process.argv.slice(2));

const options = {
  skipBackend: args.has("--skip-backend"),
  skipFrontendBuild: args.has("--skip-frontend-build"),
  skipFrontendSmoke: args.has("--skip-frontend-smoke"),
  skipScaffold: args.has("--skip-scaffold"),
  includeDocs: args.has("--include-docs"),
};

function resolvePythonCommand() {
  const windowsVenv = path.join(backendDir, ".venv", "Scripts", "python.exe");
  const unixVenv = path.join(backendDir, ".venv", "bin", "python");

  if (existsSync(windowsVenv)) {
    return windowsVenv;
  }

  if (existsSync(unixVenv)) {
    return unixVenv;
  }

  return process.platform === "win32" ? "python" : "python3";
}

function resolveNpmCommand() {
  return process.platform === "win32" ? "npm.cmd" : "npm";
}

function runStep({ label, command, args: commandArgs, cwd, env }) {
  return new Promise((resolve, reject) => {
    process.stdout.write(`\n==> ${label}\n`);
    process.stdout.write(`cwd: ${cwd}\n`);
    process.stdout.write(`cmd: ${command} ${commandArgs.join(" ")}\n`);

    const child = spawn(command, commandArgs, {
      cwd,
      env: {
        ...process.env,
        ...env,
      },
      stdio: "inherit",
      shell: false,
    });

    child.on("exit", (code) => {
      if (code === 0) {
        resolve();
        return;
      }
      reject(new Error(`${label} failed with exit code ${code ?? "unknown"}`));
    });

    child.on("error", reject);
  });
}

async function main() {
  const pythonCommand = resolvePythonCommand();
  const npmCommand = resolveNpmCommand();

  if (options.includeDocs) {
    await runStep({
      label: "Framework docs validation",
      command: pythonCommand,
      args: ["scripts/check-framework-docs.py"],
      cwd: repoRoot,
    });
  }

  if (!options.skipBackend) {
    await runStep({
      label: "Backend framework regression",
      command: pythonCommand,
      args: [
        "-m",
        "pytest",
        "tests/unit/test_app_lifecycle.py",
        "tests/unit/test_framework_boundaries.py",
        "tests/unit/test_plugin_contracts.py",
        "tests/integration/test_platform_framework_flow.py",
        "tests/integration/test_system_workflows_api.py",
        "tests/unit/test_workflow_engine.py",
      ],
      cwd: backendDir,
    });
  }

  if (!options.skipFrontendBuild) {
    await runStep({
      label: "Frontend build",
      command: npmCommand,
      args: ["run", "build"],
      cwd: frontendDir,
    });
  }

  if (!options.skipFrontendSmoke) {
    await runStep({
      label: "Frontend framework smoke",
      command: npmCommand,
      args: ["run", "test:e2e:smoke"],
      cwd: frontendDir,
    });
  }

  if (!options.skipScaffold) {
    await runStep({
      label: "Scaffold generator regression",
      command: npmCommand,
      args: ["run", "test:plugin-generator"],
      cwd: scaffoldDir,
    });
  }

  process.stdout.write("\nFramework regression suite completed successfully.\n");
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
