#!/usr/bin/env python3
"""
从严重损坏的 main.css 中重建有效 CSS。

损坏模式：
1. 多行声明被合并到选择器行（如 .shell-sidebar + background 内容）
2. 属性名被截断（如 flex-; direction: column）
3. 空值声明（background:;）
4. 属性值被截断（var(--xxx) 不完整）

重建策略：
1. 解析每一行，识别真正的选择器 vs 被合并的声明
2. 合并被拆分的属性（flex- + direction → flex-direction）
3. 丢弃空值和截断声明
4. 输出干净的 CSS
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
INPUT = REPO / "frontend/src/styles/main.css"
OUTPUT = REPO / "frontend/src/styles/main.css"

# 有效的 CSS 属性（扩展列表）
VALID_PROPS = {
    "align-content",
    "align-items",
    "align-self",
    "appearance",
    "backdrop-filter",
    "background",
    "background-blend-mode",
    "background-clip",
    "background-color",
    "background-image",
    "background-origin",
    "background-position",
    "background-repeat",
    "background-size",
    "border",
    "border-bottom",
    "border-bottom-color",
    "border-bottom-left-radius",
    "border-bottom-right-radius",
    "border-bottom-style",
    "border-bottom-width",
    "border-collapse",
    "border-color",
    "border-left",
    "border-left-color",
    "border-left-style",
    "border-left-width",
    "border-radius",
    "border-right",
    "border-right-color",
    "border-right-style",
    "border-right-width",
    "border-spacing",
    "border-style",
    "border-top",
    "border-top-color",
    "border-top-left-radius",
    "border-top-right-radius",
    "border-top-style",
    "border-top-width",
    "border-width",
    "bottom",
    "box-shadow",
    "box-sizing",
    "caption-side",
    "clear",
    "clip",
    "clip-path",
    "color",
    "content",
    "counter-increment",
    "counter-reset",
    "cursor",
    "direction",
    "display",
    "empty-cells",
    "fill",
    "flex",
    "flex-basis",
    "flex-direction",
    "flex-flow",
    "flex-grow",
    "flex-shrink",
    "flex-wrap",
    "float",
    "font",
    "font-family",
    "font-size",
    "font-style",
    "font-variant",
    "font-weight",
    "gap",
    "grid",
    "grid-area",
    "grid-auto-columns",
    "grid-auto-flow",
    "grid-auto-rows",
    "grid-column",
    "grid-column-end",
    "grid-column-start",
    "grid-row",
    "grid-row-end",
    "grid-row-start",
    "grid-template",
    "grid-template-areas",
    "grid-template-columns",
    "grid-template-rows",
    "height",
    "hyphens",
    "isolation",
    "justify-content",
    "justify-items",
    "justify-self",
    "left",
    "letter-spacing",
    "line-height",
    "list-style",
    "list-style-image",
    "list-style-position",
    "list-style-type",
    "margin",
    "margin-bottom",
    "margin-left",
    "margin-right",
    "margin-top",
    "mask",
    "mask-clip",
    "mask-image",
    "mask-origin",
    "mask-position",
    "mask-repeat",
    "mask-size",
    "max-height",
    "max-width",
    "min-height",
    "min-width",
    "mix-blend-mode",
    "object-fit",
    "object-position",
    "opacity",
    "order",
    "orphans",
    "outline",
    "outline-color",
    "outline-offset",
    "outline-style",
    "outline-width",
    "overflow",
    "overflow-x",
    "overflow-y",
    "padding",
    "padding-bottom",
    "padding-left",
    "padding-right",
    "padding-top",
    "page-break-after",
    "page-break-before",
    "page-break-inside",
    "place-content",
    "place-items",
    "place-self",
    "pointer-events",
    "position",
    "quotes",
    "resize",
    "right",
    "scrollbar-width",
    "stroke",
    "stroke-linecap",
    "stroke-linejoin",
    "stroke-width",
    "tab-size",
    "table-layout",
    "text-align",
    "text-decoration",
    "text-indent",
    "text-overflow",
    "text-shadow",
    "text-transform",
    "top",
    "touch-action",
    "transform",
    "transform-origin",
    "transition",
    "transition-delay",
    "transition-duration",
    "transition-property",
    "transition-timing-function",
    "unicode-bidi",
    "user-select",
    "vertical-align",
    "visibility",
    "white-space",
    "widows",
    "width",
    "will-change",
    "word-break",
    "word-wrap",
    "writing-mode",
    "z-index",
    "-webkit-appearance",
    "-webkit-backdrop-filter",
    "-ms-overflow-style",
}


def is_selector_line(line: str) -> bool:
    """检查一行是否是选择器行（以 { 结尾）。"""
    stripped = line.strip()
    if not stripped.endswith("{"):
        return False
    # 去掉 { 后检查是否像选择器
    body = stripped[:-1].strip()
    if not body:
        return False
    # 如果包含冒号且不是伪类，可能是声明
    if ": " in body and not any(
        p in body
        for p in [
            ":hover",
            ":active",
            ":focus",
            ":visited",
            ":before",
            ":after",
            ":first",
            ":last",
            ":nth",
            ":not(",
            ":is(",
            ":where(",
            ":has(",
            ":root",
            "::",
        ]
    ):
        return False
    # 如果包含明显的属性模式，不是选择器
    prop_pattern = r"^([\w-]+)\s*:"
    if re.match(prop_pattern, body):
        return False
    return True


def split_merged_selector(line: str) -> tuple[str, list[str]]:
    """
    拆分被合并到选择器行的声明。
    例如：
      ".shell-sidebar background: var(--x), var(--y); {"
    返回：
      (".shell-sidebar", ["background: var(--x), var(--y);"])
    """
    stripped = line.strip()[:-1].strip()  # 去掉 {

    # 尝试找到第一个属性名的位置
    found_props = []
    for prop in VALID_PROPS:
        pattern = r"\b" + re.escape(prop) + r"\s*:"
        for m in re.finditer(pattern, stripped):
            found_props.append((m.start(), prop, m.end()))

    if not found_props:
        return stripped, []

    found_props.sort()

    # 选择器是第一个属性名之前的部分
    first_prop_start = found_props[0][0]
    selector = stripped[:first_prop_start].strip()

    declarations = []
    for i, (start, prop, end) in enumerate(found_props):
        part_start = start
        part_end = found_props[i + 1][0] if i + 1 < len(found_props) else len(stripped)
        decl = stripped[part_start:part_end].strip()
        if decl:
            declarations.append(decl)

    return selector, declarations


def merge_split_properties(lines: list[str]) -> list[str]:
    """
    合并被拆分的属性（如 "flex-;" + "direction: column" → "flex-direction: column"）。
    """
    result = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # 检查是否是截断的属性名（以 - 结尾且没有值）
        if re.match(r"^[\w-]+-$", line.rstrip(";").strip()):
            prop_prefix = line.rstrip(";").strip()
            # 查看下一行
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                # 如果下一行是 "属性名: 值" 的形式，且属性名以当前前缀开头
                next_match = re.match(r"^([\w-]+)\s*:\s*(.+)$", next_line.rstrip(";"))
                if next_match:
                    next_prop = next_match.group(1)
                    if next_prop.startswith(
                        prop_prefix.rstrip("-") + "-"
                    ) or next_prop == prop_prefix.rstrip("-"):
                        merged = f"{next_prop}: {next_match.group(2)}"
                        result.append(merged)
                        i += 2
                        continue

        result.append(line)
        i += 1

    return result


def clean_declaration(decl: str) -> str | None:
    """清理单个声明，返回有效声明或 None。"""
    decl = decl.strip()
    if not decl:
        return None

    # 确保以分号结尾
    if not decl.endswith(";"):
        decl += ";"

    # 去掉分号后检查
    body = decl[:-1].strip()

    # 空值声明
    if re.match(r"^[\w-]+\s*:\s*$", body):
        return None

    # 截断的 var()
    if "var(--" in body and not body.count("var(--") <= body.count(")"):
        # 尝试修复
        if body.endswith("var(--"):
            return None

    # 提取属性名
    prop_match = re.match(r"^([\w-]+)\s*:", body)
    if not prop_match:
        return None
    prop = prop_match.group(1)
    if prop not in VALID_PROPS:
        return None

    return decl


def reconstruct_css(content: str) -> str:
    lines = content.split("\n")
    result = []

    current_selector = None
    current_decls = []
    pending_lines = []

    for line in lines:
        stripped = line.strip()

        # 保留空行和注释
        if not stripped or stripped.startswith("/*") or stripped.startswith("*"):
            if current_selector:
                result.append(f"{current_selector} {{")
                for decl in current_decls:
                    if decl:
                        result.append(f"  {decl}")
                result.append("}")
                result.append("")
                current_selector = None
                current_decls = []
            result.append(line)
            continue

        # import
        if stripped.startswith("@import"):
            result.append(line)
            continue

        # 结束块
        if stripped == "}":
            if current_selector:
                result.append(f"{current_selector} {{")
                for decl in current_decls:
                    if decl:
                        result.append(f"  {decl}")
                result.append("}")
                result.append("")
                current_selector = None
                current_decls = []
            continue

        # 检查是否是选择器行
        if is_selector_line(line):
            # 先结束当前块
            if current_selector:
                result.append(f"{current_selector} {{")
                for decl in current_decls:
                    if decl:
                        result.append(f"  {decl}")
                result.append("}")
                result.append("")

            selector, extra_decls = split_merged_selector(line)
            current_selector = selector
            current_decls = [
                clean_declaration(d) for d in extra_decls if clean_declaration(d)
            ]
            continue

        # 声明行
        if current_selector is not None:
            # 尝试合并被拆分的属性
            pending_lines.append(line)
            continue

        # 其他情况（孤立的选择器续行等）
        if (
            not stripped.endswith("{")
            and not stripped.endswith("}")
            and ":" not in stripped
        ):
            # 可能是选择器的一部分
            if current_selector is None:
                current_selector = stripped
            else:
                current_selector += " " + stripped
            continue

    # 处理未结束的块
    if current_selector:
        result.append(f"{current_selector} {{")
        for decl in current_decls:
            if decl:
                result.append(f"  {decl}")
        result.append("}")

    # 合并被拆分的属性
    merged = merge_split_properties(result)

    return "\n".join(merged)


def main():
    if not INPUT.exists():
        print(f"Error: {INPUT} not found")
        return

    content = INPUT.read_text(encoding="utf-8")
    reconstructed = reconstruct_css(content)
    OUTPUT.write_text(reconstructed, encoding="utf-8")
    print("CSS reconstructed successfully")


if __name__ == "__main__":
    main()
