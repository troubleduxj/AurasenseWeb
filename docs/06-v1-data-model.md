# V1 Data Model

## Scope

This version defines the minimum persistent model for the rebuilt device monitoring system:

- datasource
- device type
- device field
- device
- alarm rule
- alarm record

## Core Relationships

```text
Datasource 1 --- n Device
DeviceType  1 --- n Device
DeviceType  1 --- n DeviceField
Device      1 --- n AlarmRecord
DeviceField 1 --- n AlarmRule
AlarmRule   1 --- n AlarmRecord
```

## Table Draft

### `monitor_datasource`

- `id`
- `code`
- `name`
- `type`
- `enabled`
- `connection_config`
- `polling_config`
- `description`
- `created_at`
- `updated_at`

### `monitor_device_type`

- `id`
- `code`
- `name`
- `category`
- `enabled`
- `sort`
- `metadata_config`
- `description`
- `created_at`
- `updated_at`

### `monitor_device_field`

- `id`
- `device_type_id`
- `code`
- `name`
- `data_type`
- `unit`
- `source_path`
- `collect_mode`
- `required`
- `alarm_enabled`
- `sort`
- `field_config`
- `description`
- `created_at`
- `updated_at`

Constraint:

- unique `(device_type_id, code)`

### `monitor_device`

- `id`
- `code`
- `name`
- `serial_number`
- `model`
- `location`
- `device_type_id`
- `datasource_id`
- `status`
- `enabled`
- `install_date`
- `last_online_at`
- `metadata_config`
- `description`
- `created_at`
- `updated_at`

### `monitor_alarm_rule`

- `id`
- `code`
- `name`
- `device_type_id`
- `device_id`
- `field_id`
- `level`
- `comparator`
- `threshold_value`
- `recovery_value`
- `duration_seconds`
- `enabled`
- `message_template`
- `rule_config`
- `created_at`
- `updated_at`

### `monitor_alarm_record`

- `id`
- `rule_id`
- `device_id`
- `field_id`
- `level`
- `status`
- `current_value`
- `message`
- `threshold_snapshot`
- `first_triggered_at`
- `last_triggered_at`
- `acknowledged_at`
- `resolved_at`
- `detail`
- `created_at`
- `updated_at`

## Design Principles

- keep master data in PostgreSQL
- keep realtime and history telemetry in TDengine
- let rules and records stay in PostgreSQL for manageability and auditability
- avoid bringing legacy low-code metadata tables into V1
- allow device type driven expansion without redesigning the core schema

## Delayed To V2

- dynamic formula engine
- visual page designer metadata
- multi-tenant datasource orchestration
- rule versioning and approval workflow
- complex event correlation
