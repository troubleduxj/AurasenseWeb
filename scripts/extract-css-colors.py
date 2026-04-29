#!/usr/bin/env python3
"""
提取 main.css 中的硬编码色值，生成 CSS 变量定义并替换引用。

策略：
1. 读取 main.css，找到所有包含 rgba()/rgb()/#hex 的声明。
2. 按选择器上下文分组，为每个色值生成语义化变量名。
3. 把变量追加到 legacy-tokens.css。
4. 在 main.css 中把硬编码色值替换为 var(--xxx)。
"""

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAIN_CSS = REPO / "frontend/src/styles/main.css"
TOKENS_CSS = REPO / "frontend/src/styles/legacy-tokens.css"

# 匹配色值: rgba(...)、rgb(...)、#xxx、#xxxxxx
COLOR_RE = re.compile(r"(rgba?\([^)]*\)|#[0-9a-fA-F]{3,8})")

# 保留的例外：已经在使用 CSS 变量或 color-mix 的值不需要替换
SKIP_DECLARATION_RE = re.compile(r"var\(|color-mix")

# 需要跳过的选择器前缀（这些规则已经由 themeEngine 管理）
SKIP_SELECTOR_PREFIXES = [
    ":root",
]


def normalize_hex(color: str) -> str:
    """统一 hex 格式为大写 6 位。"""
    color = color.strip()
    if color.startswith("#") and len(color) == 4:
        return "#" + "".join(c * 2 for c in color[1:]).upper()
    if color.startswith("#") and len(color) == 7:
        return color.upper()
    return color


def make_var_name(selector: str, prop: str, index: int) -> str:
    """
    根据选择器和属性生成语义化变量名。
    例如 .shell-sidebar + background -> --shell-sidebar-bg
    """
    # 清理选择器
    sel = selector.strip()
    sel = re.sub(r"[^a-zA-Z0-9_-]", "-", sel)
    sel = re.sub(r"-+", "-", sel)
    sel = sel.strip("-")

    # 清理属性
    prop = prop.strip().replace("-", "-")

    # 组合
    name = f"--{sel}-{prop}"
    if index > 0:
        name += f"-{index}"

    # 截断过长名称
    if len(name) > 80:
        name = name[:80]
    return name


def extract_color_declarations(css: str):
    """
    解析 CSS，返回 [(selector, property, color_value, start, end), ...]
    """
    results = []
    # 简单解析：按规则块拆分
    # 找到所有 { ... } 块
    pattern = re.compile(r"([^{}]+)\{([^}]*)\}")

    for match in pattern.finditer(css):
        selector = match.group(1).strip()
        declarations = match.group(2)

        # 跳过 :root 等已由 token 管理的规则
        if any(selector.startswith(p) for p in SKIP_SELECTOR_PREFIXES):
            continue

        # 解析每个声明
        for decl_match in re.finditer(r"([^:]+):([^;]+);", declarations):
            prop = decl_match.group(1).strip()
            value = decl_match.group(2).strip()

            # 跳过已经使用 var/color-mix 的声明
            if SKIP_DECLARATION_RE.search(value):
                continue

            # 查找色值
            colors = COLOR_RE.findall(value)
            if colors:
                decl_start = match.start(2) + decl_match.start()
                decl_end = match.start(2) + decl_match.end()
                results.append((selector, prop, colors, value, decl_start, decl_end))

    return results


def main():
    if not MAIN_CSS.exists():
        print(f"Error: {MAIN_CSS} not found", file=sys.stderr)
        sys.exit(1)

    css = MAIN_CSS.read_text(encoding="utf-8")
    tokens = TOKENS_CSS.read_text(encoding="utf-8")

    declarations = extract_color_declarations(css)

    if not declarations:
        print("No hardcoded colors found in main.css")
        return

    print(f"Found {len(declarations)} declarations with hardcoded colors")

    # 建立色值 -> 变量名映射
    color_to_var: dict[str, str] = {}
    var_definitions: list[str] = []

    for i, (selector, prop, colors, value, start, end) in enumerate(declarations):
        new_value = value
        for j, color in enumerate(colors):
            normalized = normalize_hex(color)
            if normalized not in color_to_var:
                var_name = make_var_name(selector, prop, j)
                # 确保唯一性
                base_name = var_name
                counter = 1
                while var_name in color_to_var.values():
                    var_name = f"{base_name}-{counter}"
                    counter += 1
                color_to_var[normalized] = var_name
                var_definitions.append(f"  {var_name}: {normalized};")
            else:
                var_name = color_to_var[normalized]

            new_value = new_value.replace(color, f"var({var_name})")

        # 替换 css 中的这个声明
        old_decl = css[start:end]
        new_decl = f"  {prop}: {new_value};"
        css = css[:start] + new_decl + css[end:]

        # 由于字符串长度变化，需要调整后续位置
        delta = len(new_decl) - len(old_decl)
        # 更新后续声明的位置
        new_declarations = []
        for dec in declarations[i + 1 :]:
            new_declarations.append(
                (dec[0], dec[1], dec[2], dec[3], dec[4] + delta, dec[5] + delta)
            )
        declarations = declarations[: i + 1] + new_declarations

    # 追加变量到 legacy-tokens.css 的 :root 块中
    if var_definitions:
        # 找到 :root { ... } 的结束位置（第一个 }）
        root_end = tokens.find("}", tokens.find(":root"))
        if root_end != -1:
            # 在 } 之前插入
            insert_text = (
                "\n  /* ── Component tokens (auto-extracted from main.css) ── */\n"
                + "\n".join(var_definitions)
                + "\n"
            )
            tokens = tokens[:root_end] + insert_text + tokens[root_end:]

    # 写回文件
    MAIN_CSS.write_text(css, encoding="utf-8")
    TOKENS_CSS.write_text(tokens, encoding="utf-8")

    print(f"Replaced {len(var_definitions)} unique colors with CSS variables")
    print("Files updated:")
    print(f"  - {MAIN_CSS}")
    print(f"  - {TOKENS_CSS}")


if __name__ == "__main__":
    main()
