# V1 API Plan

## Goal

Expose stable monitoring-domain contracts first, then swap the current sample-data implementation with repository and database-backed services.

## Base Prefix

- `/api/v1`

## Implemented Contract Stubs

### Health

- `GET /health`

### Device Type

- `GET /device-types`
- `GET /device-types/{device_type_id}`
- `POST /device-types`
- `PUT /device-types/{device_type_id}`

### Device

- `GET /devices`
- `GET /devices/{device_id}`
- `POST /devices`
- `PUT /devices/{device_id}`

### Device Field

- `GET /device-fields`
- `GET /device-fields/{field_id}`
- `POST /device-fields`
- `PUT /device-fields/{field_id}`

### Datasource

- `GET /datasources`
- `GET /datasources/{datasource_id}`

### Alarm Rule

- `GET /alarm-rules`
- `GET /alarm-rules/{rule_id}`

### Alarm Record

- `GET /alarm-records`
- `GET /alarm-records/{record_id}`

## Next CRUD Expansion

### Phase 1

- `POST /datasources`
- `PUT /datasources/{datasource_id}`
- `POST /alarm-rules`
- `PUT /alarm-rules/{rule_id}`
- `POST /alarm-records/{record_id}/acknowledge`
- `POST /alarm-records/{record_id}/resolve`

## Response Strategy

- use Pydantic schema classes as contract source
- return flat V1 payloads first
- postpone nested aggregation until frontend pages stabilize
- keep enum values frontend-friendly and explicit

## Migration Rule

- frontend may consume the current PostgreSQL-backed list APIs immediately
- backend may replace repository internals later without changing route shape
- any legacy route that does not match the new domain model should not be copied directly
