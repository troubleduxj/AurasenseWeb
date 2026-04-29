# Architecture Plan

## Top-Level Structure

```text
backend/
frontend/
docs/
backup/legacy-system/
```

## Backend Plan

```text
backend/
  app/
    api/
      v1/
    core/
    models/
      system/
      monitor/
    schemas/
      system/
      monitor/
    services/
      system/
      monitor/
    repositories/
      system/
      monitor/
    tasks/
    utils/
    main.py
  migrations/
  tests/
    unit/
    integration/
    api/
```

## Frontend Plan

```text
frontend/
  src/
    api/
      system/
      monitor/
    router/
      modules/
    store/
      system/
      monitor/
    layouts/
    components/
      common/
      chart/
      device/
      alarm/
    views/
      system/
      monitor/
    composables/
    utils/
    styles/
    main.ts
```

## Domain Split

### Platform Domain

- auth
- user
- role
- menu
- permission
- audit
- system config
- file

### Monitoring Domain

- device
- device type
- device field
- datasource
- realtime data
- history data
- alarm rule
- alarm record
- dashboard
- statistics

## Storage Boundary

### PostgreSQL

- users, roles, menus, permissions
- audit logs
- devices
- device types
- device fields
- datasource configuration
- alarm rules
- alarm records
- dashboard configuration

### TDengine

- realtime monitoring values
- historical time-series data
- aggregated monitoring source data
