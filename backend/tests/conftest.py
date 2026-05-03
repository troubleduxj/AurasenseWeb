import os

# Relaxed rate limits for tests to avoid 429 collisions
os.environ.setdefault("RATE_LIMIT_AUTH", "100/minute")
os.environ.setdefault("RATE_LIMIT_DEFAULT", "1000/minute")
os.environ.setdefault("PLUGINS", "monitor")
os.environ.setdefault("DISABLE_SCHEDULER", "true")

# Reuse local development database credentials when present so tests
# run against the same PostgreSQL instance as the app in this workspace.
os.environ.setdefault("POSTGRES_HOST", "127.0.0.1")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("POSTGRES_USER", "dm_v3_app")
os.environ.setdefault("POSTGRES_PASSWORD", "DmV3_App_2026")
os.environ.setdefault("POSTGRES_DB", "device_monitor_v3_rebuild")

import uuid
from collections.abc import AsyncIterator

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import text

TEST_SCHEMA = f"pytest_{uuid.uuid4().hex[:8]}"
os.environ.setdefault("POSTGRES_SCHEMA", TEST_SCHEMA)

from app.core.db import AsyncSessionLocal, engine
from app.models import Base
from app.main import app
from app.services.monitor.seed import seed_monitoring_demo_data


async def _rebuild_test_schema() -> None:
    quoted_schema = TEST_SCHEMA.replace('"', '""')

    async with engine.begin() as connection:
        await connection.execute(
            text(f'DROP SCHEMA IF EXISTS "{quoted_schema}" CASCADE')
        )
        await connection.execute(text(f'CREATE SCHEMA "{quoted_schema}"'))
        await connection.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        await seed_monitoring_demo_data(session)


@pytest_asyncio.fixture(autouse=True)
async def prepare_test_database() -> AsyncIterator[None]:
    await _rebuild_test_schema()
    yield


@pytest_asyncio.fixture(scope="session", autouse=True)
async def cleanup_test_schema() -> AsyncIterator[None]:
    yield

    quoted_schema = TEST_SCHEMA.replace('"', '""')

    async with engine.begin() as connection:
        await connection.execute(
            text(f'DROP SCHEMA IF EXISTS "{quoted_schema}" CASCADE')
        )

    await engine.dispose()


@pytest.fixture
def auth_headers() -> dict[str, str]:
    with TestClient(app) as client:
        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "Admin123!"},
        )

    assert response.status_code == 200
    access_token = response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client
