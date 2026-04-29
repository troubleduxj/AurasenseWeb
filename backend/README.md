# Backend

Clean backend skeleton for the rebuilt device monitoring system.

## Planned stack

- FastAPI
- SQLAlchemy 2.x
- Alembic
- PostgreSQL
- TDengine integration in monitoring services

## Current scope

- app bootstrap
- settings
- logging
- database session
- API router
- health endpoint
- monitoring core models
- monitoring catalog API contract stubs
- alembic baseline migration
- isolated PostgreSQL database configuration
- repository and service split for monitoring core
- CRUD APIs for device type, device, and device field
- baseline seed script for the rebuild database

## Quick start

1. Create virtual environment
2. Install dependencies from `pyproject.toml`
3. Copy `.env.example` to `.env`
4. Run `uvicorn app.main:app --reload`

## Database bootstrap

1. Review `scripts/bootstrap_database.ps1`
2. Run `powershell -ExecutionPolicy Bypass -File .\scripts\bootstrap_database.ps1`
3. Run `python -m alembic upgrade head`
4. Run `python scripts\seed_monitoring_baseline.py`

## V1 monitoring endpoints

- `GET /api/v1/device-types`
- `POST /api/v1/device-types`
- `PUT /api/v1/device-types/{device_type_id}`
- `GET /api/v1/devices`
- `POST /api/v1/devices`
- `PUT /api/v1/devices/{device_id}`
- `GET /api/v1/device-fields`
- `POST /api/v1/device-fields`
- `PUT /api/v1/device-fields/{field_id}`
- `GET /api/v1/datasources`
- `GET /api/v1/alarm-rules`
- `GET /api/v1/alarm-records`

The monitoring list endpoints now read from PostgreSQL, and the three master-data modules above already support create and update operations.
