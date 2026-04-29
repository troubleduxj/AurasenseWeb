# System Management Migration Plan

## Objective

Rebuild the FastApiAdmin-style system management foundation on top of the new `backend/ + frontend/` architecture without copying the legacy module wholesale.

The target is to provide a stable admin foundation for the monitoring platform:

- authentication and session flow
- user, role, and menu management
- permission and route control
- department, dictionary, and system parameter management
- audit log and basic system operation visibility

## Current Status

### Already available

- monitoring-domain frontend and backend are running
- isolated PostgreSQL instance is in use
- backend authentication foundation is online:
  - `system_users` table
  - bootstrap admin seed
  - login / current-user / logout API
  - protected monitoring APIs
- backend permission backbone baseline is online:
  - `system_roles`, `system_menus`, `system_user_roles`, `system_role_menus`
  - bootstrap admin role and seeded menu tree
  - current-user access snapshot API
- frontend authentication baseline is online:
  - real login page
  - Pinia auth store
  - token storage and request injection
  - router guard and login redirect
- frontend access-state baseline is online:
  - system access API client
  - Pinia access store for roles / permissions / menus
  - sidebar already prefers backend menu tree
  - system placeholder routes are mounted under `/system`
  - user / role / menu pages now use live list and modal create-edit flows

### Not yet implemented

- refresh token lifecycle
- permission APIs beyond current-user snapshot
- department CRUD
- dictionary and system parameter management
- remaining system management pages beyond user / role / menu
- audit log query module

## Migration Principle

Do not mechanically copy the legacy project.

Use the legacy system only as a capability reference:

1. identify business capability
2. redesign schema for the rebuilt database
3. redesign API contract for FastAPI + SQLAlchemy
4. rebuild frontend pages on the new Vue 3 framework
5. verify against required capability coverage

## Recommended Delivery Order

## Phase 1: Authentication Foundation

### Scope

- login
- logout
- access token
- refresh token if needed
- current user info
- password hashing and verification
- route guard baseline

### Backend deliverables

- `system` domain user authentication model and schema
- login API
- current user API
- token issue / verify utilities
- auth dependency for protected routes

### Frontend deliverables

- replace login placeholder with real login page
- auth API client
- token storage strategy
- router guard
- login redirect and logout flow

### Acceptance

- user can log in and enter monitoring system
- protected routes redirect to login when unauthorized
- page refresh keeps logged-in state
- logout fully clears session state

### Current implementation note

Phase 1 is now partially completed:

- backend auth model, token utility, and bootstrap admin are implemented
- monitoring APIs already require authentication
- frontend login page, route guard, and shell logout entry are implemented
- remaining technical cleanup in Phase 1 is replacing startup `on_event` with lifespan

## Phase 2: Permission Backbone

### Scope

- user
- role
- menu
- permission mapping
- frontend menu rendering based on permission result

### Backend deliverables

- tables and ORM models for:
  - user
  - role
  - menu
  - user_role
  - role_menu
- APIs for:
  - user CRUD
  - role CRUD
  - menu CRUD
  - role-menu assignment
  - user role assignment
  - current user menu tree
  - current user permission list

### Frontend deliverables

- system pages:
  - user management
  - role management
  - menu management
- permission-aware sidebar rendering
- permission store
- button-level permission directive or helper

### Acceptance

- different roles see different menus
- role changes affect accessible pages
- user / role / menu pages complete basic CRUD
- unauthorized page access is blocked

### Current implementation note

Phase 2 is now started with a backend-first backbone:

- admin role and menu tree are seeded into the rebuild database
- `/api/v1/system/access` returns current roles, permissions, and menu tree
- frontend already has an access store ready for dynamic sidebar integration
- user / role / menu modules already support live list and create-edit operations
- remaining work is department / dictionary / config / audit modules and refining route-level permission interception

## Phase 3: Organization and Configuration

### Scope

- department management
- dictionary management
- system parameter management

### Backend deliverables

- tables and ORM models for:
  - department
  - dictionary type
  - dictionary data
  - system parameter
- APIs for:
  - department CRUD and tree query
  - dict type CRUD
  - dict data CRUD
  - parameter CRUD

### Frontend deliverables

- system pages:
  - department management
  - dictionary management
  - parameter management
- shared tree selector / dict selector components
- dictionary loading helper for monitoring forms

### Acceptance

- department tree can be maintained
- dictionary data can be reused in frontend forms
- configurable parameters can be managed in one place

## Phase 4: Audit and Operations

### Scope

- audit log
- login log
- operation log
- optional API registry visibility

### Backend deliverables

- audit log table design
- operation logging middleware / decorator
- query APIs for logs

### Frontend deliverables

- audit log query page
- filter by operator / module / time / action

### Acceptance

- important create / update / delete actions are traceable
- admin can query and inspect operation history

## Suggested Data Model Priority

Implement these first:

1. `sys_user`
2. `sys_role`
3. `sys_menu`
4. `sys_user_role`
5. `sys_role_menu`

Implement these second:

1. `sys_dept`
2. `sys_dict_type`
3. `sys_dict_data`
4. `sys_config`

Implement these third:

1. `sys_audit_log`
2. `sys_login_log`

## Suggested Frontend Route Structure

```text
/login
/system
  /user
  /role
  /menu
  /dept
  /dict
  /config
  /audit-log
/monitor
  ...
```

System routes should remain independent from monitoring routes, but both should share:

- one auth store
- one permission store
- one application shell

## Shared Component Recommendations

To reduce repeated work, create these shared components before expanding system pages:

- `SystemTablePageShell`
- `SystemFormModal`
- `SystemQueryBar`
- `SystemTreePanel`
- `PermissionTag`

## Technical Strategy Recommendation

### Backend

- keep current FastAPI + SQLAlchemy + PostgreSQL stack
- add `system` domain under current layered structure:
  - `models/system`
  - `schemas/system`
  - `repositories/system`
  - `services/system`
  - `api/v1/system_*`

### Frontend

- keep current Vue 3 + Vite + TypeScript stack
- add `features/system`
- separate system metadata from monitor metadata
- keep `AppLayout` reusable, but let sidebar render from permission-aware route metadata

## Risk Notes

### Risk 1

Directly copying legacy tables and APIs will bring historical complexity into the rebuild.

### Risk 2

If authentication and permissions are added too late, later monitoring pages may need rework.

### Risk 3

If dictionaries and parameters are omitted, monitoring forms may later hardcode too much business metadata.

## Recommended Immediate Next Step

Start with Phase 1 and Phase 2 only.

That means the first concrete implementation package should be:

1. real login page
2. auth backend
3. user / role / menu data model
4. current-user menu and permission API
5. permission-aware frontend routing

This gives the rebuild a usable admin foundation without delaying the monitoring domain too long.

## Definition of Done for System V1

System V1 can be considered complete when:

- login and logout are usable
- user / role / menu management are usable
- menu permissions drive frontend route visibility
- department / dictionary / parameter modules are usable
- audit log is queryable
- monitoring pages are protected by the new auth layer
