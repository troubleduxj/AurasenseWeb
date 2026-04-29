"""Bulk refactor: remove redundant try/except blocks from API endpoints.

The global exception handler (app/core/handlers.py) now catches legacy
System*Error / Monitor*Error and translates them to HTTP responses.
Therefore per-endpoint ``try/except`` + ``raise HTTPException`` is redundant.

Files with IntegrityError handling (requiring session rollback) are skipped
here and must be handled separately.
"""

from __future__ import annotations

import re
from pathlib import Path

# Files that ONLY have simple try/except XError → raise HTTPException patterns.
# IntegrityError handling is NOT included here.
SIMPLE_FILES = [
    "alarm_records.py",
    "system_roles.py",
    "system_menus.py",
    "system_sessions.py",
    "system_configs.py",
    "system_dictionaries.py",
    "system_departments.py",
    "device_types.py",
    "datasources.py",
    "devices.py",
    "device_fields.py",
    "alarm_rules.py",
]

API_DIR = Path(__file__).parent.parent / "backend" / "app" / "api" / "v1"


def strip_try_except(content: str) -> str:
    """Remove try:/except XError: raise HTTPException(...) patterns.

    Handles both single-block and multiple except clauses.
    Preserves the inner try-body (the actual service call).
    """
    # Pattern matches:
    #     try:
    #         return await some_call(...)
    #     except XError as error:
    #         raise HTTPException(...)
    #     except YError as error:
    #         raise HTTPException(...)
    #
    # And replaces with just:
    #         return await some_call(...)
    #
    # We handle indentation by capturing the leading whitespace of try.

    pattern = re.compile(
        r"^(?P<indent>[ \t]*)try:[ \t]*\n"
        r"(?P<body>(?:\1[ \t]+.*\n)+)"
        r"(?P<indent2>[ \t]*)except\s+\w+Error\s+as\s+\w+\s*:\s*\n"
        r"(?:\3[ \t]+raise\s+HTTPException\([^)]*\)\s*(?:from\s+\w+\s*)?\n)"
        r"(?:\3except\s+\w+Error\s+as\s+\w+\s*:\s*\n"
        r"(?:\3[ \t]+raise\s+HTTPException\([^)]*\)\s*(?:from\s+\w+\s*)?\n))*",
        re.MULTILINE,
    )

    def replacer(match: re.Match[str]) -> str:
        indent = match.group("indent")
        body = match.group("body")
        # Remove one level of indentation from the body (it was inside try:)
        dedented_body = "\n".join(
            line[len(indent) + 4 :] if line.startswith(indent + "    ") else line
            for line in body.rstrip("\n").split("\n")
        )
        return indent + dedented_body + "\n"

    return pattern.sub(replacer, content)


def remove_http_exception_import(content: str) -> str:
    """Remove HTTPException from fastapi imports if no longer used."""
    if "HTTPException" not in content:
        return content

    # Check if HTTPException is used anywhere besides the import line
    uses = list(re.finditer(r"\bHTTPException\b", content))
    import_uses = [
        m
        for m in uses
        if m.start() < content.find("\n", content.find("from fastapi")) + 1
    ]
    if len(uses) == len(import_uses):
        # Remove from import
        content = re.sub(
            r"from fastapi import (.*?)HTTPException(?:, )?",
            lambda m: (
                f'from fastapi import {m.group(1).rstrip(", ")}'
                if m.group(1).strip()
                else ""
            ),
            content,
        )
        content = re.sub(r"from fastapi import\s*\n", "", content)
        # Clean up trailing commas
        content = re.sub(r",\s*\)", ")", content)
    return content


def remove_legacy_exception_imports(content: str) -> str:
    """Remove SystemConflictError / SystemNotFoundError / Monitor*Error imports
    if they are no longer referenced.
    """
    for exc_name in [
        "SystemConflictError",
        "SystemNotFoundError",
        "MonitorConflictError",
        "MonitorNotFoundError",
    ]:
        if exc_name not in content:
            continue
        # Count references excluding the import line
        lines = content.split("\n")
        import_lines = [
            i for i, line in enumerate(lines) if exc_name in line and "import" in line
        ]
        total_refs = content.count(exc_name)
        if total_refs <= len(import_lines):
            # Remove from import line
            for idx in import_lines:
                line = lines[idx]
                # Handle: from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
                new_line = re.sub(rf",?\s*{exc_name}\b", "", line)
                new_line = re.sub(r"import\s*,\s*", "import ", new_line)
                new_line = new_line.rstrip()
                lines[idx] = new_line
            content = "\n".join(lines)
    return content


def main() -> None:
    for filename in SIMPLE_FILES:
        filepath = API_DIR / filename
        if not filepath.exists():
            print(f"SKIP (not found): {filepath}")
            continue

        original = filepath.read_text(encoding="utf-8")
        modified = strip_try_except(original)

        if modified == original:
            print(f"NO CHANGES: {filepath.name}")
            continue

        modified = remove_http_exception_import(modified)
        modified = remove_legacy_exception_imports(modified)
        # Clean up blank lines
        modified = re.sub(r"\n{3,}", "\n\n", modified)

        filepath.write_text(modified, encoding="utf-8")
        print(f"REFACTORED: {filepath.name}")


if __name__ == "__main__":
    main()
