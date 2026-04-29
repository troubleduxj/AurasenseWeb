# V1 Menu Structure

## Monitoring Domain

```text
Monitoring
  Dashboard
  Device Registry
  Device Types
  Monitoring Fields
  Datasources
  Realtime Monitoring
  History Query
  Alarm Rules
  Alarm Records
  Alarm Monitoring
  Statistics
```

## System Domain

```text
System
  Login
  User
  Role
  Menu
  Permission
  Audit Log
  System Config
```

## Menu Principles

- keep monitoring menu independent from system management
- prioritize operational tasks over platform configuration
- avoid reproducing legacy deep nesting
- keep page names aligned with backend domain names
- leave AI and low-code related entries out of V1

## First Visible Delivery

The first frontend delivery should contain:

1. Dashboard
2. Device Registry
3. Device Types
4. Monitoring Fields
5. Alarm Rules

This gives the team a usable operating backbone before realtime and history details are fully completed.
