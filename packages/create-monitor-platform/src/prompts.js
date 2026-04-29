import inquirer from "inquirer";

export async function runPrompts(defaultName) {
  const answers = await inquirer.prompt([
    {
      type: "input",
      name: "projectName",
      message: "Project name:",
      default: defaultName || "my-aurasenseweb-app",
      validate: (val) => val.trim().length > 0 || "Project name is required",
    },
    {
      type: "list",
      name: "database",
      message: "Database:",
      choices: [
        { name: "PostgreSQL", value: "postgresql" },
        { name: "SQLite (dev only)", value: "sqlite" },
      ],
      default: "postgresql",
    },
    {
      type: "confirm",
      name: "includeDocker",
      message: "Include Docker + docker-compose?",
      default: true,
    },
    {
      type: "confirm",
      name: "includeExamplePlugin",
      message: "Include a sample business plugin?",
      default: true,
    },
  ]);

  return answers;
}
