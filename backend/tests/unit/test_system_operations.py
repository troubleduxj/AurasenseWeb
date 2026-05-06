import uuid
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.db import AsyncSessionLocal
from app.main import app
from app.models.system.admin_import_batch import AdminImportBatch
from app.platform.providers import get_storage
from app.services.system.operations import (
    acquire_admin_import_batch_for_execution,
    build_admin_import_batch_report,
    cancel_admin_import_batch,
    cleanup_expired_admin_import_batch_files,
    download_admin_import_batch_source,
    get_admin_import_batch,
    get_admin_import_batch_metrics,
    heartbeat_admin_import_batch,
    list_admin_import_batch_events,
    list_admin_import_batches,
    record_admin_import_batch,
    recover_stale_admin_import_batches,
    retry_admin_import_batch,
)


def test_list_system_config_and_audit_endpoints(auth_headers: dict[str, str]) -> None:
    with TestClient(app) as client:
        config_response = client.get("/api/v1/system/configs", headers=auth_headers)
        audit_response = client.get("/api/v1/system/audit-logs", headers=auth_headers)

    assert config_response.status_code == 200
    assert audit_response.status_code == 200
    assert any(item["key"] == "system.title" for item in config_response.json())
    audit_payload = audit_response.json()
    assert audit_payload["page"] == 1
    assert audit_payload["page_size"] == 20
    assert audit_payload["total"] >= 1
    assert len(audit_payload["items"]) >= 1


def test_get_public_branding_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/system/configs/public/branding")

    assert response.status_code == 200
    payload = response.json()
    assert payload["system_title"]
    assert "logo_text" in payload


def test_get_public_sso_endpoint() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/system/configs/public/sso")

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider"] == "oidc"
    assert payload["authorize_path"] == "/api/v1/auth/sso/authorize"
    assert payload["start_path"] == "/api/v1/auth/sso/start"


def test_create_and_update_system_config_endpoint(auth_headers: dict[str, str]) -> None:
    unique_key = f"qa.config.{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        create_response = client.post(
            "/api/v1/system/configs",
            headers=auth_headers,
            json={
                "key": unique_key,
                "name": "QA Config",
                "category": "quality",
                "value": "{\"enabled\":true}",
                "value_type": "json",
                "description": "Created during system config API test",
                "sort": 90,
                "enabled": True,
                "is_system": False,
                "is_secret": False,
            },
        )
        assert create_response.status_code == 201
        entry_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/system/configs/{entry_id}",
            headers=auth_headers,
            json={
                "value": "false",
                "value_type": "boolean",
                "enabled": False,
            },
        )
        audit_response = client.get(
            "/api/v1/system/audit-logs?module=system.config",
            headers=auth_headers,
        )

    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["value"] == "false"
    assert updated["value_type"] == "boolean"
    assert updated["enabled"] is False
    assert audit_response.status_code == 200
    assert any(item["target_name"] == unique_key for item in audit_response.json()["items"])


def test_update_secret_config_keeps_value_when_mask_placeholder_submitted(auth_headers: dict[str, str]) -> None:
    unique_key = f"qa.secret.{uuid.uuid4().hex[:8]}"

    with TestClient(app) as client:
        create_response = client.post(
            "/api/v1/system/configs",
            headers=auth_headers,
            json={
                "key": unique_key,
                "name": "QA Secret",
                "category": "quality",
                "value": "real-secret-value",
                "value_type": "string",
                "description": "Created during secret config API test",
                "sort": 91,
                "enabled": True,
                "is_system": False,
                "is_secret": True,
            },
        )
        assert create_response.status_code == 201
        entry_id = create_response.json()["id"]

        update_response = client.put(
            f"/api/v1/system/configs/{entry_id}",
            headers=auth_headers,
            json={
                "name": "QA Secret Updated",
                "value": "******",
                "value_type": "string",
                "is_secret": True,
            },
        )

    assert update_response.status_code == 200
    updated = update_response.json()
    assert updated["name"] == "QA Secret Updated"
    assert updated["value"] == "real-secret-value"
    assert updated["is_secret"] is True


async def test_record_admin_import_batch_persists_summary() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async with AsyncSessionLocal() as session:
        entity = await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-123",
            resource="device-type",
            path="device-type",
            status="completed_with_errors",
            dry_run=False,
            total=2,
            valid=1,
            created=1,
            failed=1,
            errors=[
                {
                    "index": 1,
                    "message": "name: Field required",
                    "fields": [{"field": "name", "message": "Field required", "type": "missing"}],
                }
            ],
            message="Device type import completed with errors.",
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        stored = await session.scalar(select(AdminImportBatch).where(AdminImportBatch.id == entity.id))

    assert stored is not None
    assert stored.batch_id == batch_id
    assert stored.task_id == "task-123"
    assert stored.status == "completed_with_errors"
    assert stored.total == 2
    assert stored.processed == 2
    assert stored.progress == 100
    assert stored.can_cancel is False
    assert stored.can_retry is True
    assert stored.mode == "commit"
    assert stored.error_summary[0]["index"] == 1
    assert stored.execution_attempt == 0
    assert stored.max_attempts >= 1
    assert stored.report_snapshot["error_count"] == 1
    assert stored.report_snapshot["progress"] == 100


async def test_admin_import_batch_events_and_cancel_flow() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async with AsyncSessionLocal() as session:
        await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-cancel",
            resource="device-type",
            path="device-type",
            status="queued",
            dry_run=True,
            total=2,
            processed=0,
            progress=0,
            valid=0,
            created=0,
            failed=0,
            can_cancel=True,
            can_retry=False,
            errors=[],
            message="Queued import.",
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        cancelled = await cancel_admin_import_batch(session, batch_id)
        events = await list_admin_import_batch_events(session, batch_id)

    assert cancelled.status == "cancelled"
    assert cancelled.can_retry is True
    assert any(event.event_type == "created" for event in events)
    assert any(event.event_type == "cancelled" for event in events)


async def test_retry_admin_import_batch_creates_new_queued_batch() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async with AsyncSessionLocal() as session:
        await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-retry",
            resource="device-type",
            path="device-type",
            status="failed",
            dry_run=True,
            total=1,
            processed=1,
            progress=100,
            valid=0,
            created=0,
            failed=1,
            can_cancel=False,
            can_retry=True,
            errors=[{"index": 0, "message": "name: Field required", "fields": []}],
            source_type="uploaded_file",
            source_artifact_path="admin-imports/device-type/source.json",
            source_filename="source.json",
            source_size=2,
            source_hash="hash",
            message="Failed import.",
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        retry = await retry_admin_import_batch(session, batch_id)
        events = await list_admin_import_batch_events(session, retry.batch_id)

    assert retry.batch_id != batch_id
    assert retry.retry_of_batch_id == batch_id
    assert retry.status == "queued"
    assert retry.can_cancel is True
    assert any(event.event_type == "queued" for event in events)


async def test_list_and_get_admin_import_batches() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async with AsyncSessionLocal() as session:
        await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-list",
            resource="datasource",
            path="datasource",
            status="validated",
            dry_run=True,
            total=3,
            valid=3,
            created=0,
            failed=0,
            errors=[],
            message="Datasource import dry-run validated.",
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        listing = await list_admin_import_batches(
            session,
            resource="datasource",
            status="validated",
            dry_run=True,
            keyword=batch_id,
        )
        detail = await get_admin_import_batch(session, batch_id)

    assert listing.total >= 1
    assert any(item.batch_id == batch_id for item in listing.items)
    assert detail.batch_id == batch_id
    assert detail.resource == "datasource"
    assert detail.dry_run is True
    assert detail.processed == 3
    assert detail.progress == 100
    assert detail.can_retry is False


def test_import_batches_api_endpoints(auth_headers: dict[str, str]) -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async def seed_batch() -> None:
        async with AsyncSessionLocal() as session:
            await record_admin_import_batch(
                session,
                batch_id=batch_id,
                task_id="task-api",
                resource="device-type",
                path="device-type",
                status="completed",
                dry_run=False,
                total=1,
                valid=1,
                created=1,
                failed=0,
                errors=[],
                message="Device type import completed.",
            )
            await session.commit()

    import asyncio

    asyncio.run(seed_batch())

    with TestClient(app) as client:
        list_response = client.get(
            f"/api/v1/system/import-batches?resource=device-type&keyword={batch_id}",
            headers=auth_headers,
        )
        detail_response = client.get(
            f"/api/v1/system/import-batches/{batch_id}",
            headers=auth_headers,
        )

    assert list_response.status_code == 200, list_response.text
    list_payload = list_response.json()
    assert list_payload["total"] >= 1
    assert any(item["batch_id"] == batch_id for item in list_payload["items"])
    listed = next(item for item in list_payload["items"] if item["batch_id"] == batch_id)
    assert listed["processed"] == 1
    assert listed["progress"] == 100
    assert listed["can_cancel"] is False
    assert detail_response.status_code == 200, detail_response.text
    assert detail_response.json()["batch_id"] == batch_id
    assert detail_response.json()["can_retry"] is False


async def test_build_admin_import_batch_reports() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async with AsyncSessionLocal() as session:
        await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-report",
            resource="device-type",
            path="device-type",
            status="completed_with_errors",
            dry_run=False,
            total=2,
            valid=1,
            created=1,
            failed=1,
            errors=[
                {
                    "index": 1,
                    "message": "name: Field required",
                    "fields": [{"field": "name", "message": "Field required", "type": "missing"}],
                }
            ],
            message="Device type import completed with errors.",
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        json_report, json_media_type = await build_admin_import_batch_report(session, batch_id, format="json")
        csv_report, csv_media_type = await build_admin_import_batch_report(session, batch_id, format="csv")

    assert json_media_type.startswith("application/json")
    assert f'"batch_id": "{batch_id}"' in json_report
    assert '"report_snapshot"' in json_report
    assert '"progress": 100' in json_report
    assert csv_media_type.startswith("text/csv")
    assert "row_number,sheet_name,message,field_errors,batch_id,resource,status,processed,progress,can_cancel,can_retry" in csv_report
    assert "2,,name: Field required" in csv_report


async def test_admin_import_batch_lock_and_heartbeat_contract() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async with AsyncSessionLocal() as session:
        await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-lock",
            resource="device-type",
            path="device-type",
            status="queued",
            dry_run=True,
            total=1,
            processed=0,
            progress=0,
            valid=0,
            created=0,
            failed=0,
            can_cancel=True,
            can_retry=False,
            errors=[],
            source_type="uploaded_file",
            source_artifact_path="admin-imports/device-type/source.json",
            message="Queued import.",
        )
        first = await acquire_admin_import_batch_for_execution(session, batch_id, worker_id="worker-a")
        second = await acquire_admin_import_batch_for_execution(session, batch_id, worker_id="worker-b")
        await session.commit()

    assert first is not None
    assert first.status == "processing"
    assert first.locked_by == "worker-a"
    assert first.execution_attempt == 1
    assert second is None

    async with AsyncSessionLocal() as session:
        before = (await get_admin_import_batch(session, batch_id)).heartbeat_at
        await heartbeat_admin_import_batch(session, batch_id, worker_id="worker-a")
        await session.commit()
        after = (await get_admin_import_batch(session, batch_id)).heartbeat_at

    assert before is not None
    assert after is not None
    assert after >= before


async def test_recover_stale_admin_import_batches_and_metrics() -> None:
    stale_processing_id = f"batch-{uuid.uuid4().hex}"
    stale_cancelling_id = f"batch-{uuid.uuid4().hex}"
    old = datetime.now(timezone.utc) - timedelta(hours=2)

    async with AsyncSessionLocal() as session:
        processing = await record_admin_import_batch(
            session,
            batch_id=stale_processing_id,
            task_id="task-stale-processing",
            resource="device-type",
            path="device-type",
            status="processing",
            dry_run=True,
            total=1,
            processed=0,
            progress=0,
            valid=0,
            created=0,
            failed=0,
            can_cancel=True,
            can_retry=False,
            errors=[],
            source_type="uploaded_file",
            source_artifact_path="admin-imports/device-type/source.json",
            execution_attempt=1,
            max_attempts=1,
            locked_by="worker-stale",
            locked_at=old,
            heartbeat_at=old,
            started_at=old,
            message="Stale processing import.",
        )
        processing.created_at = old
        processing.updated_at = old
        cancelling = await record_admin_import_batch(
            session,
            batch_id=stale_cancelling_id,
            task_id="task-stale-cancelling",
            resource="datasource",
            path="datasource",
            status="cancelling",
            dry_run=True,
            total=1,
            processed=0,
            progress=0,
            valid=0,
            created=0,
            failed=0,
            can_cancel=False,
            can_retry=False,
            errors=[],
            source_type="uploaded_file",
            source_artifact_path="admin-imports/datasource/source.json",
            cancel_requested_at=old,
            message="Stale cancelling import.",
        )
        cancelling.created_at = old
        cancelling.updated_at = old
        await session.commit()

    async with AsyncSessionLocal() as session:
        recovered = await recover_stale_admin_import_batches(session)
        processing_detail = await get_admin_import_batch(session, stale_processing_id)
        cancelling_detail = await get_admin_import_batch(session, stale_cancelling_id)
        metrics = await get_admin_import_batch_metrics(session)

    assert recovered.scanned >= 2
    assert recovered.failed >= 1
    assert recovered.cancelled >= 1
    assert processing_detail.status == "failed"
    assert processing_detail.locked_by is None
    assert processing_detail.can_retry is True
    assert cancelling_detail.status == "cancelled"
    assert metrics.total >= 2
    assert any(item.batch_id == stale_processing_id for item in metrics.recent_failures)


def test_import_batch_report_download_endpoint(auth_headers: dict[str, str]) -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"

    async def seed_batch() -> None:
        async with AsyncSessionLocal() as session:
            await record_admin_import_batch(
                session,
                batch_id=batch_id,
                task_id="task-download",
                resource="datasource",
                path="datasource",
                status="failed",
                dry_run=True,
                total=1,
                valid=0,
                created=0,
                failed=1,
                errors=[{"index": 0, "message": "url: Invalid URL", "fields": []}],
                message="Datasource import dry-run failed.",
            )
            await session.commit()

    import asyncio

    asyncio.run(seed_batch())

    with TestClient(app) as client:
        response = client.get(
            f"/api/v1/system/import-batches/{batch_id}/report?format=csv",
            headers=auth_headers,
        )

    assert response.status_code == 200, response.text
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"] == f'attachment; filename="{batch_id}-import-report.csv"'
    assert "url: Invalid URL" in response.text


async def test_import_batch_source_download_and_cleanup() -> None:
    batch_id = f"batch-{uuid.uuid4().hex}"
    source_path = f"admin-imports/test/{batch_id}-source.json"
    report_path = f"admin-imports/test/{batch_id}-report.json"
    csv_path = f"admin-imports/test/{batch_id}-report.csv"
    storage = get_storage()

    from fastapi import UploadFile
    import io

    await storage.upload(UploadFile(filename="source.json", file=io.BytesIO(b'[{"name":"demo"}]')), filename=source_path)
    await storage.upload(UploadFile(filename="report.json", file=io.BytesIO(b'{"ok":true}')), filename=report_path)
    await storage.upload(UploadFile(filename="report.csv", file=io.BytesIO(b"row,message\n")), filename=csv_path)

    async with AsyncSessionLocal() as session:
        await record_admin_import_batch(
            session,
            batch_id=batch_id,
            task_id="task-source",
            resource="device-type",
            path="device-type",
            status="failed",
            dry_run=True,
            total=1,
            valid=0,
            created=0,
            failed=1,
            errors=[],
            source_type="uploaded_file",
            source_artifact_path=source_path,
            source_filename="source.json",
            source_size=17,
            source_hash="hash",
            report_artifact_path=report_path,
            csv_report_artifact_path=csv_path,
            expires_at=datetime.now(timezone.utc) - timedelta(days=1),
            message="Expired import artifacts.",
        )
        await session.commit()

    async with AsyncSessionLocal() as session:
        content, filename, media_type = await download_admin_import_batch_source(session, batch_id)
        removed = await cleanup_expired_admin_import_batch_files(session)

    assert content == b'[{"name":"demo"}]'
    assert filename == "source.json"
    assert media_type == "application/octet-stream"
    assert removed == 3
