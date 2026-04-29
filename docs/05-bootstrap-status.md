# Bootstrap Status

## Completed

- legacy system moved to `backup/legacy-system/`
- clean root structure established
- backend skeleton created
- frontend skeleton created
- rebuild planning documents created
- monitoring core models drafted
- monitoring contract-first API stubs added
- initial V1 monitoring model and API docs added
- isolated PostgreSQL database created for rebuild
- alembic baseline migration applied to new database
- frontend monitoring API client and typed models added
- dashboard, device registry, and device type pages connected to V1 APIs
- monitoring list queries switched from sample data to PostgreSQL
- CRUD APIs added for device type, device, and monitoring field
- baseline seed script added for rebuild database
- backend authentication model and migration added
- bootstrap admin seed added for rebuild database
- backend role/menu/permission backbone and migration added
- frontend login page, auth store, and router guard added
- monitoring API requests now carry bearer token automatically
- frontend access store added for role, permission, and menu snapshot
- sidebar now prefers backend access menu tree
- system module placeholder routes added under `/system`
- system user, role, and menu pages now use live CRUD APIs with modal forms

## Backend bootstrap content

- `FastAPI` app entry
- centralized settings
- SQLAlchemy async engine and session
- repository and service split for monitor domain
- versioned API router
- health endpoint
- unit test sample
- alembic baseline and initial monitoring migration
- isolated local database configuration via `backend/.env`

## Frontend bootstrap content

- `Vue 3 + Vite + TypeScript` base
- router with monitoring domain routes
- application layout
- shared fetch API client
- monitoring typed models
- dashboard, device registry, and device type live pages
- real login page and auth redirect flow

## Suggested next implementation order

1. replace catalog sample service with repository and database-backed query layer
2. implement datasource management and alarm rule CRUD
3. add frontend create and edit flows for the new master-data APIs
4. start realtime monitoring and history query integration with TDengine
