import fs from "node:fs";
import path from "node:path";
import process from "node:process";

const viteChunkPath = path.resolve(
  process.cwd(),
  "node_modules",
  "vite",
  "dist",
  "node",
  "chunks",
  "dep-Dq2t6Dq0.js",
);

function replaceOnce(source, searchValue, replaceValue, label) {
  if (source.includes(replaceValue)) {
    return source;
  }

  if (!source.includes(searchValue)) {
    throw new Error(`Unable to locate patch target: ${label}`);
  }

  return source.replace(searchValue, replaceValue);
}

if (!fs.existsSync(viteChunkPath)) {
  console.log("[vite-compat] Vite chunk not found, skipping patch.");
  process.exit(0);
}

let source = fs.readFileSync(viteChunkPath, "utf8");

source = replaceOnce(
  source,
  "import esbuild, { transform as transform$1, formatMessages, build as build$3 } from 'esbuild';",
  "import esbuild, { transform as transform$1, formatMessages, build as build$3 } from 'esbuild';\nimport ts from 'typescript';",
  "typescript import",
);

source = replaceOnce(
  source,
  `const defaultEsbuildSupported = {
  "dynamic-import": true,
  "import-meta": true
};
async function transformWithEsbuild(code, filename, options, inMap, config, watcher) {`,
  `const defaultEsbuildSupported = {
  "dynamic-import": true,
  "import-meta": true
};
const tsFallbackLoaders = /* @__PURE__ */ new Set(["js", "jsx", "ts", "tsx"]);
function isEsbuildPermissionError(error) {
  return error?.code === "EPERM" || typeof error?.message === "string" && error.message.includes("EPERM");
}
function toTsScriptTarget(target) {
  if (typeof target === "number") {
    return target;
  }
  switch ((target || "").toString().toLowerCase()) {
    case "es3":
      return ts.ScriptTarget.ES3;
    case "es5":
      return ts.ScriptTarget.ES5;
    case "es6":
    case "es2015":
      return ts.ScriptTarget.ES2015;
    case "es2016":
      return ts.ScriptTarget.ES2016;
    case "es2017":
      return ts.ScriptTarget.ES2017;
    case "es2018":
      return ts.ScriptTarget.ES2018;
    case "es2019":
      return ts.ScriptTarget.ES2019;
    case "es2020":
      return ts.ScriptTarget.ES2020;
    case "es2021":
      return ts.ScriptTarget.ES2021;
    case "es2022":
      return ts.ScriptTarget.ES2022;
    case "es2023":
      return ts.ScriptTarget.ES2023;
    case "es2024":
      return ts.ScriptTarget.ES2024;
    case "esnext":
      return ts.ScriptTarget.ESNext;
    default:
      return ts.ScriptTarget.ES2020;
  }
}
function toTsJsxMode(loader, jsxOption) {
  if (loader !== "jsx" && loader !== "tsx") {
    return void 0;
  }
  switch ((jsxOption || "").toString().toLowerCase()) {
    case "preserve":
      return ts.JsxEmit.Preserve;
    case "react-jsx":
    case "automatic":
      return ts.JsxEmit.ReactJSX;
    case "react-jsxdev":
      return ts.JsxEmit.ReactJSXDev;
    case "react-native":
      return ts.JsxEmit.ReactNative;
    default:
      return ts.JsxEmit.React;
  }
}
function stripSourceMapComment(code) {
  return code.replace(/\\/\\/# sourceMappingURL=.*?(?:\\r?\\n|$)/g, "").replace(/\\/\\*# sourceMappingURL=.*?\\*\\//gs, "");
}
function transformWithTypeScriptFallback(code, filename, loader, options, inMap) {
  const compilerOptions = {
    allowJs: true,
    isolatedModules: true,
    sourceMap: options.sourcemap !== false,
    inlineSources: true,
    module: ts.ModuleKind.ESNext,
    target: toTsScriptTarget(options.tsconfigRaw?.compilerOptions?.target ?? options.target),
    useDefineForClassFields: options.tsconfigRaw?.compilerOptions?.useDefineForClassFields ?? false,
    experimentalDecorators: options.tsconfigRaw?.compilerOptions?.experimentalDecorators,
    importsNotUsedAsValues: options.tsconfigRaw?.compilerOptions?.importsNotUsedAsValues,
    preserveValueImports: options.tsconfigRaw?.compilerOptions?.preserveValueImports,
    verbatimModuleSyntax: options.tsconfigRaw?.compilerOptions?.verbatimModuleSyntax,
    jsx: toTsJsxMode(loader, options.jsx ?? options.tsconfigRaw?.compilerOptions?.jsx),
    jsxFactory: options.jsxFactory ?? options.tsconfigRaw?.compilerOptions?.jsxFactory,
    jsxFragmentFactory: options.jsxFragment ?? options.tsconfigRaw?.compilerOptions?.jsxFragmentFactory,
    jsxImportSource: options.jsxImportSource ?? options.tsconfigRaw?.compilerOptions?.jsxImportSource
  };
  const transpiled = ts.transpileModule(code, {
    fileName: filename,
    reportDiagnostics: true,
    compilerOptions
  });
  const diagnostics = transpiled.diagnostics?.filter((diagnostic) => diagnostic.category === ts.DiagnosticCategory.Error) ?? [];
  if (diagnostics.length) {
    const host = {
      getCanonicalFileName: (fileName) => fileName,
      getCurrentDirectory: () => process.cwd(),
      getNewLine: () => "\\n"
    };
    throw new Error(ts.formatDiagnosticsWithColorAndContext(diagnostics, host));
  }
  let map;
  if (inMap && compilerOptions.sourceMap && transpiled.sourceMapText) {
    const nextMap = JSON.parse(transpiled.sourceMapText);
    nextMap.sourcesContent = [];
    map = combineSourcemaps(filename, [
      nextMap,
      inMap
    ]);
  } else if (compilerOptions.sourceMap && transpiled.sourceMapText) {
    map = JSON.parse(transpiled.sourceMapText);
  } else {
    map = { mappings: "" };
  }
  return {
    code: stripSourceMapComment(transpiled.outputText),
    map,
    warnings: []
  };
}
async function transformWithEsbuild(code, filename, options, inMap, config, watcher) {`,
  "typescript fallback block",
);

source = replaceOnce(
  source,
  `  } catch (e) {
    debug$i?.(\`esbuild error with options used: \`, resolvedOptions);`,
  `  } catch (e) {
    if (tsFallbackLoaders.has(loader) && isEsbuildPermissionError(e)) {
      return transformWithTypeScriptFallback(code, filename, loader, resolvedOptions, inMap);
    }
    debug$i?.(\`esbuild error with options used: \`, resolvedOptions);`,
  "esbuild EPERM fallback",
);

source = replaceOnce(
  source,
  `  }
  exec("net use", (error, stdout) => {
      if (error) {
        safeRealpathSync = fs__default.realpathSync.native;
        return;
      }
      const lines = stdout.split("\\n");
      for (const line of lines) {
        const m = parseNetUseRE.exec(line);
        if (m) windowsNetworkMap.set(m[2], m[1]);
      }
      if (windowsNetworkMap.size === 0) {
        safeRealpathSync = fs__default.realpathSync.native;
      } else {
        safeRealpathSync = windowsMappedRealpathSync;
      }
    });
}`,
  `  }
  try {
    exec("net use", (error, stdout) => {
      if (error) {
        safeRealpathSync = fs__default.realpathSync.native;
        return;
      }
      const lines = stdout.split("\\n");
      for (const line of lines) {
        const m = parseNetUseRE.exec(line);
        if (m) windowsNetworkMap.set(m[2], m[1]);
      }
      if (windowsNetworkMap.size === 0) {
        safeRealpathSync = fs__default.realpathSync.native;
      } else {
        safeRealpathSync = windowsMappedRealpathSync;
      }
    });
  } catch {
    safeRealpathSync = fs__default.realpathSync.native;
  }
}`,
  "net use EPERM guard",
);

fs.writeFileSync(viteChunkPath, source, "utf8");
console.log("[vite-compat] Compatibility patch applied.");
