# Rebuild Overview

## Why Rebuild

The legacy system accumulated too many mixed goals and historical patches:

- monitoring and intelligent detection goals were mixed together
- multiple generations of code and compatibility layers coexisted
- test stability and engineering consistency degraded
- the codebase became hard to reason about and risky to evolve

Therefore, the project is now rebuilt on a clean structure while keeping the legacy system as a reference snapshot.

## Rebuild Boundary

The current rebuild targets a **device monitoring system**, not an AI detection platform.

Included in V1:

- authentication and authorization
- device type management
- device registry
- monitoring field management
- datasource management
- realtime monitoring
- history query
- alarm rule management
- alarm record management
- dashboard and statistics
- audit and health check

Excluded from V1:

- AI detection
- workflow engine
- low-code metadata platform
- mobile app
- unrelated industry-specific modules

## Legacy Snapshot

The legacy system is preserved at:

- `backup/legacy-system/`

Usage rules:

- use it as a reference library
- extract business knowledge and mature logic selectively
- do not copy the old structure into the new project
