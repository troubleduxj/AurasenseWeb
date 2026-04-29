#!/usr/bin/env python3
"""
修复被 extract-css-colors.py 破坏的 main.css。

策略：
1. 读取当前 main.css
2. 逐行扫描，识别被错误合并的多声明行
3. 拆分为独立声明
4. 修复因字符串替换导致的截断问题
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAIN_CSS = REPO / "frontend/src/styles/main.css"


def is_standalone_declaration(line: str) -> bool:
    """检查一行是否是完整的 CSS 声明。"""
    stripped = line.strip()
    if not stripped:
        return True
    if (
        stripped.startswith("/*")
        or stripped.startswith("*")
        or stripped.startswith("/")
    ):
        return True
    if stripped in ("{", "}"):
        return True
    if stripped.startswith(".") and stripped.endswith("{"):
        return True
    if stripped.startswith("@"):
        return True
    # 完整声明以 ; 或 } 结尾
    return stripped.endswith(";") or stripped.endswith("}")


def split_merged_declarations(line: str) -> list[str]:
    """
    尝试拆分被合并的多声明行。
    例如：
      background: var(--x) border-right: var(--y) box-shadow: var(--z);
    拆分为：
      ["background: var(--x);", "border-right: var(--y);", "box-shadow: var(--z);"]
    """
    stripped = line.strip()
    if is_standalone_declaration(line):
        return [line]

    # 常见 CSS 属性列表（按优先级排序）
    properties = [
        "content",
        "display",
        "position",
        "top",
        "left",
        "right",
        "bottom",
        "z-index",
        "width",
        "min-width",
        "max-width",
        "height",
        "min-height",
        "max-height",
        "padding",
        "padding-top",
        "padding-right",
        "padding-bottom",
        "padding-left",
        "padding-inline",
        "padding-block",
        "margin",
        "margin-top",
        "margin-right",
        "margin-bottom",
        "margin-left",
        "gap",
        "grid-template",
        "grid-template-columns",
        "grid-template-rows",
        "grid-template-areas",
        "grid-column",
        "grid-row",
        "grid-area",
        "flex",
        "flex-direction",
        "flex-wrap",
        "flex-grow",
        "flex-shrink",
        "flex-basis",
        "justify-content",
        "justify-items",
        "justify-self",
        "align-items",
        "align-content",
        "align-self",
        "place-items",
        "order",
        "overflow",
        "overflow-x",
        "overflow-y",
        "text-overflow",
        "white-space",
        "word-break",
        "word-wrap",
        "text-align",
        "text-transform",
        "text-decoration",
        "text-indent",
        "letter-spacing",
        "line-height",
        "font",
        "font-family",
        "font-size",
        "font-weight",
        "font-style",
        "font-variant",
        "color",
        "background",
        "background-color",
        "background-image",
        "background-size",
        "background-position",
        "background-repeat",
        "background-attachment",
        "background-clip",
        "background-origin",
        "background-blend-mode",
        "border",
        "border-top",
        "border-right",
        "border-bottom",
        "border-left",
        "border-color",
        "border-width",
        "border-style",
        "border-radius",
        "border-top-left-radius",
        "border-top-right-radius",
        "border-bottom-left-radius",
        "border-bottom-right-radius",
        "border-collapse",
        "border-spacing",
        "outline",
        "outline-color",
        "outline-width",
        "outline-style",
        "outline-offset",
        "box-shadow",
        "text-shadow",
        "backdrop-filter",
        "filter",
        "opacity",
        "visibility",
        "transform",
        "transform-origin",
        "transition",
        "transition-property",
        "transition-duration",
        "transition-timing-function",
        "transition-delay",
        "animation",
        "animation-name",
        "animation-duration",
        "animation-timing-function",
        "animation-delay",
        "animation-iteration-count",
        "animation-direction",
        "animation-fill-mode",
        "animation-play-state",
        "cursor",
        "pointer-events",
        "user-select",
        "resize",
        "vertical-align",
        "list-style",
        "list-style-type",
        "list-style-position",
        "list-style-image",
        "clip",
        "clip-path",
        "appearance",
        "-webkit-appearance",
        "-webkit-backdrop-filter",
        "scrollbar-width",
        "-ms-overflow-style",
        "box-sizing",
        "clear",
        "float",
        "object-fit",
        "object-position",
        "quotes",
        "counter-reset",
        "counter-increment",
        "tab-size",
        "hyphens",
        "direction",
        "unicode-bidi",
        "writing-mode",
        "empty-cells",
        "caption-side",
        "table-layout",
        "page-break-before",
        "page-break-after",
        "page-break-inside",
        "orphans",
        "widows",
        "touch-action",
        "will-change",
        "contain",
        "mix-blend-mode",
        "isolation",
        "mask",
        "mask-image",
        "mask-size",
        "mask-position",
        "mask-repeat",
        "mask-clip",
        "mask-origin",
    ]

    # 构建正则：匹配 "属性名:" 但不匹配 "var(--属性名"
    prop_pattern = "|".join(re.escape(p) for p in properties)
    regex = re.compile(rf"\b({prop_pattern})\s*:")

    matches = list(regex.finditer(stripped))
    if len(matches) <= 1:
        return [line]

    parts = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(stripped)
        part = stripped[start:end].strip()
        if part and not part.endswith(";"):
            part += ";"
        parts.append("  " + part)

    return parts


def fix_css(content: str) -> str:
    lines = content.split("\n")
    fixed = []

    for line in lines:
        if is_standalone_declaration(line):
            fixed.append(line)
        else:
            parts = split_merged_declarations(line)
            fixed.extend(parts)

    return "\n".join(fixed)


def main():
    if not MAIN_CSS.exists():
        print(f"Error: {MAIN_CSS} not found")
        return

    content = MAIN_CSS.read_text(encoding="utf-8")
    fixed = fix_css(content)

    MAIN_CSS.write_text(fixed, encoding="utf-8")
    print("Fixed CSS written successfully")


if __name__ == "__main__":
    main()
