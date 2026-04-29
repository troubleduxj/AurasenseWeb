#!/usr/bin/env python3
"""
重建损坏的 main.css。

策略：
1. 逐字符解析 CSS，识别选择器、声明块、注释
2. 修复被错误合并的多声明行
3. 输出格式正确的 CSS
"""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MAIN_CSS = REPO / "frontend/src/styles/main.css"


def rebuild_css(content: str) -> str:
    lines = content.split("\n")
    result = []
    in_block = False
    current_selectors = []
    current_declarations = []

    for line in lines:
        stripped = line.strip()

        # 空行
        if not stripped:
            if in_block and current_declarations:
                # 结束当前块
                result.append(" ".join(current_selectors) + " {")
                for decl in current_declarations:
                    result.append("  " + decl + ";")
                result.append("}")
                result.append("")
                current_selectors = []
                current_declarations = []
                in_block = False
            continue

        # 注释行
        if stripped.startswith("/*") or stripped.startswith("*"):
            result.append(line)
            continue

        # import
        if stripped.startswith("@import"):
            result.append(line)
            continue

        # 选择器行
        if stripped.endswith("{"):
            if in_block and current_declarations:
                # 结束当前块
                result.append(" ".join(current_selectors) + " {")
                for decl in current_declarations:
                    result.append("  " + decl + ";")
                result.append("}")
                result.append("")
            current_selectors = [stripped[:-1].strip()]
            current_declarations = []
            in_block = True
            continue

        # 多选择器续行
        if (
            in_block
            and not stripped.endswith("{")
            and not stripped.endswith("}")
            and ":" not in stripped
        ):
            current_selectors.append(stripped)
            continue

        # 结束块
        if stripped == "}":
            if in_block:
                result.append(" ".join(current_selectors) + " {")
                for decl in current_declarations:
                    result.append("  " + decl + ";")
                result.append("}")
                result.append("")
                current_selectors = []
                current_declarations = []
                in_block = False
            continue

        # 声明行
        if in_block:
            # 尝试拆分被合并的声明
            decls = split_declarations(stripped)
            current_declarations.extend(decls)
            continue

        # 其他情况（不应该出现）
        result.append(line)

    # 处理未结束的块
    if in_block and current_declarations:
        result.append(" ".join(current_selectors) + " {")
        for decl in current_declarations:
            result.append("  " + decl + ";")
        result.append("}")

    return "\n".join(result)


# 常见 CSS 属性列表
PROPERTIES = {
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
    "stroke",
    "stroke-width",
    "stroke-linecap",
    "stroke-linejoin",
    "fill",
    "min-width",
    "min-height",
    "place-items",
    "place-content",
}


def split_declarations(text: str) -> list[str]:
    """拆分被合并的多声明。"""
    text = text.strip()
    if text.endswith(";"):
        text = text[:-1]

    # 检查是否包含多个属性名
    found_props = []
    for prop in PROPERTIES:
        pattern = r"\b" + re.escape(prop) + r"\s*:"
        for m in re.finditer(pattern, text):
            found_props.append((m.start(), prop))

    if len(found_props) <= 1:
        return [text]

    # 按位置排序
    found_props.sort()

    result = []
    for i, (pos, prop) in enumerate(found_props):
        start = pos
        end = found_props[i + 1][0] if i + 1 < len(found_props) else len(text)
        decl = text[start:end].strip()
        if decl:
            result.append(decl)

    return result


def main():
    if not MAIN_CSS.exists():
        print(f"Error: {MAIN_CSS} not found")
        return

    content = MAIN_CSS.read_text(encoding="utf-8")
    rebuilt = rebuild_css(content)
    MAIN_CSS.write_text(rebuilt, encoding="utf-8")
    print("CSS rebuilt successfully")


if __name__ == "__main__":
    main()
