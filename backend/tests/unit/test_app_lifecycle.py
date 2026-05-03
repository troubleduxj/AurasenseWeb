from fastapi.testclient import TestClient

from app.main import create_app, get_lifecycle_stage_statuses
from app.core.config import settings


def test_lifespan_runs_stages_in_order(monkeypatch) -> None:
    calls: list[str] = []

    async def fake_system_bootstrap() -> None:
        calls.append("system_bootstrap")

    async def fake_plugin_startup() -> None:
        calls.append("plugin_startup")

    async def fake_scheduler_startup() -> None:
        calls.append("scheduler_startup")

    async def fake_scheduler_shutdown() -> None:
        calls.append("scheduler_shutdown")

    async def fake_plugin_shutdown() -> None:
        calls.append("plugin_shutdown")

    monkeypatch.setattr("app.main._run_system_bootstrap", fake_system_bootstrap)
    monkeypatch.setattr("app.main._run_plugin_startup", fake_plugin_startup)
    monkeypatch.setattr("app.main._run_scheduler_startup", fake_scheduler_startup)
    monkeypatch.setattr("app.main._run_scheduler_shutdown", fake_scheduler_shutdown)
    monkeypatch.setattr("app.main._run_plugin_shutdown", fake_plugin_shutdown)

    with TestClient(create_app()) as client:
        response = client.get("/api/v1/health/live")
        assert response.status_code == 200

    assert calls == [
        "system_bootstrap",
        "plugin_startup",
        "scheduler_startup",
        "scheduler_shutdown",
        "plugin_shutdown",
    ]


def test_lifespan_skip_flags_short_circuit_optional_stages(monkeypatch) -> None:
    calls: list[str] = []
    original_plugin_startup = settings.disable_plugin_startup
    original_scheduler = settings.disable_scheduler

    async def fake_system_bootstrap() -> None:
        calls.append("system_bootstrap")

    async def fake_plugin_startup() -> None:
        calls.append("plugin_startup")

    async def fake_scheduler_startup() -> None:
        calls.append("scheduler_startup")

    async def fake_scheduler_shutdown() -> None:
        calls.append("scheduler_shutdown")

    async def fake_plugin_shutdown() -> None:
        calls.append("plugin_shutdown")

    monkeypatch.setattr("app.main._run_system_bootstrap", fake_system_bootstrap)
    monkeypatch.setattr("app.main._run_plugin_startup", fake_plugin_startup)
    monkeypatch.setattr("app.main._run_scheduler_startup", fake_scheduler_startup)
    monkeypatch.setattr("app.main._run_scheduler_shutdown", fake_scheduler_shutdown)
    monkeypatch.setattr("app.main._run_plugin_shutdown", fake_plugin_shutdown)

    settings.disable_plugin_startup = True
    settings.disable_scheduler = True

    try:
        with TestClient(create_app()) as client:
            response = client.get("/api/v1/health/live")
            assert response.status_code == 200
    finally:
        settings.disable_plugin_startup = original_plugin_startup
        settings.disable_scheduler = original_scheduler

    # Lifespan orchestration still runs, while the actual optional phases can be
    # independently disabled inside the stage implementations.
    assert calls == [
        "system_bootstrap",
        "plugin_startup",
        "scheduler_startup",
        "scheduler_shutdown",
        "plugin_shutdown",
    ]


def test_lifecycle_stage_statuses_reflect_current_settings() -> None:
    original_values = {
        "disable_system_bootstrap": settings.disable_system_bootstrap,
        "disable_plugin_sync": settings.disable_plugin_sync,
        "disable_plugin_migrations": settings.disable_plugin_migrations,
        "disable_plugin_seed": settings.disable_plugin_seed,
        "disable_plugin_startup": settings.disable_plugin_startup,
        "disable_scheduler": settings.disable_scheduler,
    }

    settings.disable_system_bootstrap = True
    settings.disable_plugin_sync = False
    settings.disable_plugin_migrations = True
    settings.disable_plugin_seed = False
    settings.disable_plugin_startup = True
    settings.disable_scheduler = True

    try:
        statuses = {item.name: item for item in get_lifecycle_stage_statuses()}
    finally:
        for key, value in original_values.items():
            setattr(settings, key, value)

    assert statuses["system_bootstrap"].enabled is False
    assert statuses["system_bootstrap"].skip_reason == "DISABLE_SYSTEM_BOOTSTRAP"
    assert statuses["plugin_sync"].enabled is True
    assert statuses["plugin_migrations"].enabled is False
    assert statuses["plugin_migrations"].skip_reason == "DISABLE_PLUGIN_MIGRATIONS"
    assert statuses["plugin_seed"].enabled is True
    assert statuses["plugin_startup"].enabled is False
    assert statuses["plugin_shutdown"].enabled is False
    assert statuses["scheduler_startup"].enabled is False
    assert statuses["scheduler_shutdown"].enabled is False
