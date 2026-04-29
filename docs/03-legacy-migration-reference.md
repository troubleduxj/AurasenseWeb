# Legacy Migration Reference

## Legacy Source

All legacy code is preserved in:

- `backup/legacy-system/`

## Good Candidates for Selective Reuse

- device domain modeling ideas
- alarm rule structure
- alarm detection logic
- TDengine connection and query experience
- realtime monitor page interaction ideas
- history chart interaction ideas
- datasource management requirements

## Do Not Reuse Directly

- compatibility layers
- duplicated store and routing logic
- backup or migrated files
- test scripts that mutate global module state
- unfinished AI-related placeholders
- unrelated industry-specific reporting modules

## Migration Checklist

For each module:

1. define scope
2. identify legacy references
3. list reusable logic only
4. redesign data model
5. redesign API
6. implement cleanly in new structure
7. verify against legacy behavior
