# Changelog

All notable changes to the AurasenseWeb framework will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- P2-01: Distributed task queue and event bus backends (`RedisTaskQueue`, `RedisEventBus`) with configuration-driven switching.
- P2-02: Pluggable provider backends for cache, storage, notification, and webhook delivery.
- P2-03: Plugin runtime state management (`PlatformPluginState`), migration hooks (`migrate`/`rollback`), and admin API endpoints (`enable`/`disable`/`migrate`).
- P2-04: Release standardization documents — framework architecture overview, plugin development guide, and upgrade guide.
- Auto-CRUD generation for plugin-registered admin models.
- Frontend dynamic route registration driven by backend plugin metadata.
- `monitor_platform_core` public Python package entry.
- `@monitor-platform/ui` component library build output.

### Changed
- `TaskQueueBackend` and `EventBusBackend` abstract interfaces now use `async def` for all state-query methods to support both in-memory and Redis implementations.
- `system_plugins.py` API now includes `enabled` and `migration_version` in list responses.

### Fixed
- Scaffolding first-start chain: backend health check and frontend build now pass out-of-the-box.
- Permission code consistency between frontend routes and backend seed data.
- Frontend unit test execution with Vite 6 ESM compatibility.

## [0.1.0] - 2026-04-28

### Added
- Initial framework release with plugin-based architecture.
- Backend: FastAPI + SQLAlchemy 2.0 + asyncpg + Pydantic Settings.
- Frontend: Vue 3 + TypeScript + Vite + Pinia + vue-router.
- Core platform capabilities: event bus, task queue, cache, storage, notifications, webhooks, scheduler, workflow engine, audit log, API keys, data permissions, import/export.
- System management pages: user, role, menu, department, dictionary, config, session, audit-log, task, API key.
- CLI scaffolding tool `create-monitor-platform`.
- UI component library `@monitor-platform/ui`.

[Unreleased]: https://github.com/aurasenseweb/framework/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/aurasenseweb/framework/releases/tag/v0.1.0
