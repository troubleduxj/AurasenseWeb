# @monitor-platform/ui

Schema-driven UI component library for the Monitor Platform.

## Usage

```typescript
import MonitorPlatformUI from "@monitor-platform/ui";
import "@monitor-platform/ui/styles";

app.use(MonitorPlatformUI);
```

Or import individual components:

```typescript
import { BaseButton, BaseCard, SchemaForm } from "@monitor-platform/ui";
```

## Components

### Base Primitives
- `BaseBanner`, `BaseButton`, `BaseCard`, `BaseCheckbox`, `BaseDetailList`
- `BaseEmptyState`, `BaseFieldShell`, `BaseInput`, `BaseMetricCard`
- `BaseModalHeader`, `BasePagination`, `BasePanel`, `BaseSectionHeader`
- `BaseSelect`, `BaseStatusPill`, `BaseTableShell`, `BaseTimelineCard`, `BaseToolbar`

### Schema Types
- `SchemaFormField`, `SchemaFormSection`
- `SchemaFilterField`, `SchemaFilterOption`
- `SchemaTableColumn`, `SchemaAction`
- `SchemaDetailField`, `SchemaDetailSection`

### Schema Templates
- `textField`, `selectField`, `numberField`, `textareaField`, `dateField`, `checkboxField`
- `textColumn`, `statusColumn`, `actionsColumn`

## Build

```bash
npm run build
```

Outputs to `dist/` with ES modules + TypeScript declarations.
