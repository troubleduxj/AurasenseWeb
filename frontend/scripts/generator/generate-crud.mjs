#!/usr/bin/env node
/**
 * CRUD Page CLI Generator
 *
 * Usage:
 *   node generate-crud.mjs --name Device --path monitor/devices --title "设备管理" \
 *     --fields "name:string,status:select,description:textarea"
 *
 * Options:
 *   --name        Entity name in PascalCase (e.g., Device)
 *   --path        Output path relative to src/views/ (e.g., monitor/devices)
 *   --title       Page title in Chinese
 *   --desc        Page description
 *   --api         API module path (e.g., monitor/devices)
 *   --perm        Permission prefix (e.g., monitor:device)
 *   --fields      Comma-separated field definitions
 *   --listFields  Fields to show in table (comma-separated, defaults to all)
 */

import { readFileSync, writeFileSync, mkdirSync } from "fs";
import { dirname, join } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));

// ---------------------------------------------------------------------------
// Argument parsing
// ---------------------------------------------------------------------------

function parseArgs() {
  const args = process.argv.slice(2);
  const options = {};

  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg.startsWith("--")) {
      const key = arg.slice(2);
      const value = args[++i];
      options[key] = value;
    }
  }

  return options;
}

// ---------------------------------------------------------------------------
// Field parsing
// ---------------------------------------------------------------------------

const TYPE_MAP = {
  string: { tsType: "string", formType: "text", default: '""' },
  text: { tsType: "string", formType: "text", default: '""' },
  email: { tsType: "string", formType: "email", default: '""' },
  password: { tsType: "string", formType: "password", default: '""' },
  number: { tsType: "number", formType: "number", default: "0" },
  textarea: { tsType: "string", formType: "textarea", default: '""' },
  select: { tsType: "string", formType: "select", default: '""' },
  boolean: { tsType: "boolean", formType: "checkbox", default: "false" },
  date: { tsType: "string", formType: "date", default: '""' },
  datetime: { tsType: "string", formType: "datetime-local", default: '""' },
};

function parseFields(fieldString) {
  if (!fieldString) return [];

  return fieldString.split(",").map((field) => {
    const [key, type = "string", label] = field.split(":");
    const meta = TYPE_MAP[type] || TYPE_MAP.string;

    return {
      key: key.trim(),
      type: type.trim(),
      label: (label || key).trim(),
      tsType: meta.tsType,
      formType: meta.formType,
      defaultValue: meta.default,
      required: !meta.tsType.includes("?"),
    };
  });
}

// ---------------------------------------------------------------------------
// Template rendering (simple replacement)
// ---------------------------------------------------------------------------

function renderTemplate(template, variables) {
  let result = template;

  // Simple variable replacement: {{variable}}
  result = result.replace(/\{\{(\w+)\}\}/g, (match, key) => {
    return variables[key] !== undefined ? String(variables[key]) : match;
  });

  // Each blocks: {{#each items}}...{{/each}}
  result = result.replace(
    /\{\{#each\s+(\w+)\}\}([\s\S]*?)\{\{\/each\}\}/g,
    (match, arrayName, blockContent) => {
      const array = variables[arrayName];
      if (!Array.isArray(array)) return "";

      return array
        .map((item) => {
          let itemResult = blockContent;
          // Replace item properties: {{property}}
          itemResult = itemResult.replace(/\{\{(\w+)\}\}/g, (m, k) => {
            return item[k] !== undefined ? String(item[k]) : m;
          });
          // Conditional: {{#if condition}}...{{/if}}
          itemResult = itemResult.replace(
            /\{\{#if\s+(\w+)\}\}([\s\S]*?)\{\{\/if\}\}/g,
            (m, cond, content) => (item[cond] ? content : "")
          );
          return itemResult;
        })
        .join("");
    }
  );

  // Conditional blocks: {{#if condition}}...{{/if}}
  result = result.replace(
    /\{\{#if\s+(\w+)\}\}([\s\S]*?)\{\{\/if\}\}/g,
    (match, condition, content) => {
      return variables[condition] ? content : "";
    }
  );

  return result;
}

// ---------------------------------------------------------------------------
// Code generation helpers
// ---------------------------------------------------------------------------

function toPascalCase(str) {
  return str.replace(/(^|_|-)(\w)/g, (_, __, char) => char.toUpperCase());
}

function toCamelCase(str) {
  const pascal = toPascalCase(str);
  return pascal.charAt(0).toLowerCase() + pascal.slice(1);
}

function generateApiStubs(name, fields, apiModule) {
  const entityName = toPascalCase(name);
  const interfaceFields = fields
    .map((f) => `  ${f.key}: ${f.tsType};`)
    .join("\n");

  const createFields = fields
    .filter((f) => f.key !== "id")
    .map((f) => `  ${f.key}: ${f.tsType};`)
    .join("\n");

  return `// Auto-generated API stubs for ${entityName}
// Replace with actual implementations

export interface ${entityName} {
  id: string;
${interfaceFields}
}

export interface ${entityName}Create {
${createFields}
}

export interface ${entityName}Update {
${createFields}
}

export async function fetch${entityName}List(): Promise<${entityName}[]> {
  // TODO: Replace with actual API call
  const response = await fetch(\`/api/v1/${apiModule}\`);
  if (!response.ok) throw new Error("Failed to fetch list");
  return response.json();
}

export async function create${entityName}(data: ${entityName}Create): Promise<${entityName}> {
  const response = await fetch(\`/api/v1/${apiModule}\`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!response.ok) throw new Error("Failed to create");
  return response.json();
}

export async function update${entityName}(id: string, data: ${entityName}Update): Promise<${entityName}> {
  const response = await fetch(\`/api/v1/${apiModule}/\${id}\`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!response.ok) throw new Error("Failed to update");
  return response.json();
}

export async function delete${entityName}(id: string): Promise<void> {
  const response = await fetch(\`/api/v1/${apiModule}/\${id}\`, {
    method: "DELETE",
  });
  if (!response.ok) throw new Error("Failed to delete");
}
`;
}

// ---------------------------------------------------------------------------
// Main generation logic
// ---------------------------------------------------------------------------

function generate() {
  const args = parseArgs();

  // Required arguments
  const name = args.name || args.n;
  if (!name) {
    console.error("Error: --name is required (e.g., Device)");
    process.exit(1);
  }

  const pagePath = args.path || args.p || toCamelCase(name);
  const title = args.title || args.t || `${name}管理`;
  const description = args.desc || args.d || `${title}页面。`;
  const apiModule = args.api || pagePath;
  const permPrefix = args.perm || args.permission || `${pagePath.replace("/", ":")}`;
  const fields = parseFields(args.fields || args.f || "name:string");
  const listFields = args.listFields
    ? args.listFields.split(",").map((f) => f.trim())
    : fields.map((f) => f.key);

  const entityName = toPascalCase(name);
  const entityLabel = title.replace("管理", "");

  // Prepare template variables
  const tableColumns = listFields.map((fieldKey) => {
    const field = fields.find((f) => f.key === fieldKey) || {
      key: fieldKey,
      label: fieldKey,
      type: "string",
      tsType: "string",
    };

    let kind = "text";
    let value = `row.${fieldKey}`;

    if (field.type === "boolean") {
      kind = "status";
      value = `row.${fieldKey} ? "启用" : "停用"`;
    } else if (field.type === "select") {
      kind = "tag";
    }

    return {
      key: fieldKey,
      label: field.label,
      kind,
      value,
    };
  });

  const formFields = fields
    .filter((f) => f.key !== "id")
    .map((f) => ({
      key: f.key,
      label: f.label,
      tsType: f.tsType,
      formType: f.formType,
      defaultValue: f.defaultValue,
      required: f.required,
      placeholder: `${f.label}`,
    }));

  const variables = {
    pageTitle: title,
    pageDescription: description,
    entityName,
    entityLabel,
    apiModule,
    permissionPrefix: permPrefix,
    fields,
    tableColumns,
    formFields,
  };

  // Read and render template
  const templatePath = join(__dirname, "templates", "crud-page.vue.hbs");
  const template = readFileSync(templatePath, "utf-8");
  const rendered = renderTemplate(template, variables);

  // Write output
  const outputDir = join(process.cwd(), "src", "views", ...pagePath.split("/"));
  mkdirSync(outputDir, { recursive: true });

  const outputFile = join(outputDir, "index.vue");
  writeFileSync(outputFile, rendered, "utf-8");

  // Generate API stubs
  const apiDir = join(process.cwd(), "src", "api", ...apiModule.split("/"));
  mkdirSync(apiDir, { recursive: true });

  const apiFile = join(apiDir, "index.ts");
  const apiContent = generateApiStubs(name, fields, apiModule);
  writeFileSync(apiFile, apiContent, "utf-8");

  console.log(`✅ Generated CRUD page: ${outputFile}`);
  console.log(`✅ Generated API stubs: ${apiFile}`);
  console.log(`\n📋 Summary:`);
  console.log(`   Entity:     ${entityName}`);
  console.log(`   Path:       src/views/${pagePath}/index.vue`);
  console.log(`   API:        src/api/${apiModule}/index.ts`);
  console.log(`   Fields:     ${fields.map((f) => f.key).join(", ")}`);
  console.log(`   Permissions: ${permPrefix}:{view,create,update,delete}`);
  console.log(`\n📝 Next steps:`);
  console.log(`   1. Replace API stub implementations with real calls`);
  console.log(`   2. Add route entry in router configuration`);
  console.log(`   3. Add menu entry in backend seed data`);
}

// ---------------------------------------------------------------------------
// Run
// ---------------------------------------------------------------------------

generate();
