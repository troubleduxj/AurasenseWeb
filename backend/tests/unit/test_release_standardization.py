"""Tests for P2-04 release standardization.

Validates that key documentation and scaffolding artifacts exist
and contain expected sections.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class TestDocumentationArtifacts:
    def test_root_readme_exists(self) -> None:
        readme = PROJECT_ROOT / "README.md"
        assert readme.exists()
        content = readme.read_text(encoding="utf-8")
        assert "# AurasenseWeb" in content
        assert "CACHE_PROVIDER" in content
        assert "TASK_QUEUE_PROVIDER" in content

    def test_changelog_exists(self) -> None:
        changelog = PROJECT_ROOT / "CHANGELOG.md"
        assert changelog.exists()
        content = changelog.read_text(encoding="utf-8")
        assert "## [Unreleased]" in content
        assert "P2-01" in content
        assert "P2-02" in content
        assert "P2-03" in content
        assert "P2-04" in content

    def test_framework_architecture_doc_exists(self) -> None:
        doc = PROJECT_ROOT / "docs" / "framework-architecture.md"
        assert doc.exists()
        content = doc.read_text(encoding="utf-8")
        assert "Platform Core" in content
        assert "PluginRegistry" in content
        assert "providers.py" in content

    def test_plugin_development_guide_exists(self) -> None:
        doc = PROJECT_ROOT / "docs" / "plugin-development-guide.md"
        assert doc.exists()
        content = doc.read_text(encoding="utf-8")
        assert "Plugin" in content
        assert "register_routes" in content
        assert "migrate" in content

    def test_upgrade_guide_exists(self) -> None:
        doc = PROJECT_ROOT / "docs" / "upgrade-guide.md"
        assert doc.exists()
        content = doc.read_text(encoding="utf-8")
        assert "SemVer" in content
        assert "alembic" in content.lower()

    def test_scaffolding_readme_exists(self) -> None:
        readme = PROJECT_ROOT / "packages" / "create-monitor-platform" / "README.md"
        assert readme.exists()
        content = readme.read_text(encoding="utf-8")
        assert "create-monitor-platform" in content
        assert "plugin:create" in content


class TestScaffoldingArtifacts:
    def test_scaffolding_package_json_valid(self) -> None:
        pkg_file = (
            PROJECT_ROOT / "packages" / "create-monitor-platform" / "package.json"
        )
        assert pkg_file.exists()
        pkg = json.loads(pkg_file.read_text(encoding="utf-8"))
        assert pkg.get("name") == "create-monitor-platform"
        assert "bin" in pkg

    def test_scaffolding_templates_exist(self) -> None:
        templates = PROJECT_ROOT / "packages" / "create-monitor-platform" / "templates"
        assert (templates / "backend" / "app" / "main.py").exists()
        assert (templates / "frontend" / "src" / "App.vue").exists()
        assert (templates / "shared" / "docker-compose.yml").exists()

    def test_ui_package_exists(self) -> None:
        ui_pkg = PROJECT_ROOT / "packages" / "ui" / "package.json"
        assert ui_pkg.exists()
        pkg = json.loads(ui_pkg.read_text(encoding="utf-8"))
        assert "@monitor-platform/ui" in pkg.get("name", "")

    def test_backend_core_package_exists(self) -> None:
        core_init = PROJECT_ROOT / "backend" / "monitor_platform_core" / "__init__.py"
        assert core_init.exists()
        content = core_init.read_text(encoding="utf-8")
        assert "create_app" in content
        assert "Plugin" in content
