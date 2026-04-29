"""Device monitoring plugin for the monitor platform.

This package re-exports the monitor plugin implementation originally defined
in ``app.plugins.monitor``.  When ``monitor-platform-core`` is installed,
the plugin instance is fully functional.
"""

from __future__ import annotations

# Re-export from the core platform plugin module (transitionary dependency).
# In a fully decoupled future these classes will live entirely inside this
# package and only depend on ``monitor_platform_core`` public APIs.
from app.plugins.monitor import MonitorPlugin, plugin  # noqa: F401

__all__ = ["MonitorPlugin", "plugin"]
