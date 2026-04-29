import { promises as fs } from "node:fs";
import path from "node:path";

/**
 * Recursively copy template directory to target, replacing placeholders
 * in file names and contents.
 */
export async function generateProject({ targetDir, templatesRoot, config }) {
  const replacements = {
    "{{PROJECT_NAME}}": config.projectName,
    "{{DATABASE}}": config.database,
    "{{DOCKER}}": String(config.includeDocker),
  };

  await fs.mkdir(targetDir, { recursive: true });

  await copyRecursive(
    path.join(templatesRoot, "shared"),
    targetDir,
    replacements,
    config
  );

  await copyRecursive(
    path.join(templatesRoot, "backend"),
    path.join(targetDir, "backend"),
    replacements,
    config
  );

  await copyRecursive(
    path.join(templatesRoot, "frontend"),
    path.join(targetDir, "frontend"),
    replacements,
    config
  );

  if (config.includeExamplePlugin) {
    await copyRecursive(
      path.join(templatesRoot, "sample-plugin"),
      path.join(targetDir, "backend/app/plugins/sample"),
      replacements,
      config
    );
  }

  if (!config.includeDocker) {
    // Remove docker-compose.yml if user opted out
    try {
      await fs.rm(path.join(targetDir, "docker-compose.yml"));
    } catch {
      /* ignore */
    }
  }
}

async function copyRecursive(src, dest, replacements, config) {
  const entries = await fs.readdir(src, { withFileTypes: true });

  for (const entry of entries) {
    const srcPath = path.join(src, entry.name);
    const resolvedName = replacePlaceholders(entry.name, replacements);
    const destPath = path.join(dest, resolvedName);

    if (entry.isDirectory()) {
      await fs.mkdir(destPath, { recursive: true });
      await copyRecursive(srcPath, destPath, replacements, config);
    } else {
      const content = await fs.readFile(srcPath, "utf-8");
      const resolvedContent = replacePlaceholders(content, replacements);
      await fs.mkdir(dest, { recursive: true });
      await fs.writeFile(destPath, resolvedContent, "utf-8");
    }
  }
}

function replacePlaceholders(str, replacements) {
  let result = str;
  for (const [key, value] of Object.entries(replacements)) {
    result = result.split(key).join(value);
  }
  return result;
}
