"""Framework boundary audit checks.

These tests keep lightweight platform/plugin/page boundaries executable so
future feature work does not silently drift back into ad-hoc patterns.
"""

from __future__ import annotations

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
FEATURE_ROOT = PROJECT_ROOT / "frontend" / "src" / "features"

FORBIDDEN_I18N_IMPORT_TOKENS = (
    "@/i18n/messages",
    "src/i18n/messages",
    "../i18n/messages",
    "..\\i18n\\messages",
)

HOME_BUSINESS_WIDGET_PATTERNS = (
    re.compile(r"\{[^{}]*surface:\s*['\"]home['\"][^{}]*area:\s*['\"]business['\"][^{}]*\}", re.S),
    re.compile(r"\{[^{}]*area:\s*['\"]business['\"][^{}]*surface:\s*['\"]home['\"][^{}]*\}", re.S),
)


def test_feature_modules_do_not_import_global_i18n_messages() -> None:
    """Feature modules should use local feature-locale files instead of global messages."""
    violations: list[str] = []

    for file_path in FEATURE_ROOT.rglob("*"):
        if file_path.suffix not in {".ts", ".vue", ".js", ".mjs"}:
            continue

        content = file_path.read_text(encoding="utf-8")
        if any(token in content for token in FORBIDDEN_I18N_IMPORT_TOKENS):
            violations.append(str(file_path.relative_to(PROJECT_ROOT)).replace("\\", "/"))

    assert not violations, (
        "Feature modules must not import or mutate global i18n message files directly. "
        "Use feature-local locales under frontend/src/features/**/locales instead. "
        f"Violations: {violations}"
    )


def test_home_surface_widgets_do_not_use_business_area() -> None:
    """Business dashboards should not re-enter the personal home surface."""
    violations: list[str] = []

    for file_path in FEATURE_ROOT.rglob("workbench.ts"):
        content = file_path.read_text(encoding="utf-8")
        if any(pattern.search(content) for pattern in HOME_BUSINESS_WIDGET_PATTERNS):
            violations.append(str(file_path.relative_to(PROJECT_ROOT)).replace("\\", "/"))

    assert not violations, (
        'Widgets registered on surface "home" must stay user-centric and avoid area "business". '
        "Move heavy business widgets to dashboard surfaces instead. "
        f"Violations: {violations}"
    )


def test_framework_boundary_review_checklist_doc_exists() -> None:
    """Boundary review checklist should exist for page and plugin review."""
    doc = PROJECT_ROOT / "docs" / "10-ui-standards" / "framework-boundary-review-checklist.md"
    assert doc.exists()

    content = doc.read_text(encoding="utf-8")
    assert "平台层检查" in content
    assert "插件层检查" in content
    assert "页面层检查" in content
