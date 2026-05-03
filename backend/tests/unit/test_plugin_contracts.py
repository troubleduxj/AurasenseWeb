"""Plugin contract tests for framework-level extension consistency."""

from __future__ import annotations

from app.platform.plugin_registry import registry
from tests.helpers.plugin_contracts import assert_plugin_contract


def test_loaded_plugins_follow_framework_contracts() -> None:
    """All loaded plugins should satisfy the minimum framework contract."""
    assert registry.plugins, "Expected at least one plugin to be loaded for contract validation"

    for plugin in registry.plugins:
        assert_plugin_contract(plugin)
