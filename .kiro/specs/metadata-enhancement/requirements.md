# Requirements Document

## Introduction

本功能规格旨在增强现有的元数据管理系统，使其能够作为设备实时监测和统计图表的灵活配置工具。基于已完成的分析文档，当前系统已具备数据视图管理、字段映射、查询引擎和组件绑定等基础能力，但在时间范围查询、图表配置、实时推送等方面存在不足。

本增强功能分为三个阶段：
- **第一阶段 (P0)**：基础查询增强 - 时间范围查询和时间维度聚合
- **第二阶段 (P1)**：图表配置模块 - ChartConfig 模型和 UI 组件注册表
- **第三阶段 (P2)**：实时能力 - WebSocket 实时推送和告警阈值集成

## Glossary

- **Data_View_Query_Engine**: 数据视图查询引擎，负责跨数据源（TDengine/PostgreSQL）的并行查询、结果合并和缓存管理
- **Time_Range_Query**: 时间范围查询功能，支持在数据视图查询中指定开始时间和结束时间
- **Time_Aggregation**: 时间维度聚合功能，支持按时间间隔（1m/5m/15m/1h/6h/1d等）对数据进行聚合统计
- **Chart_Config**: 图表配置模型，用于定义图表类型、轴配置、系列配置、阈值线等
- **UI_Component_Registry**: UI组件注册表，预置常用组件（数值卡片、仪表盘、折线图等）及其可绑定属性
- **WebSocket_Push_Service**: WebSocket实时推送服务，负责数据变更时向前端推送更新
- **Threshold_Line**: 阈值线配置，在图表中显示告警阈值参考线
- **TDengine**: 时序数据库，存储设备实时监测数据
- **PostgreSQL**: 关系型数据库，存储元数据和业务配置数据
- **Redis**: 缓存服务，用于查询结果缓存和WebSocket会话管理

## Requirements

### Requirement 1: Time Range Query Support

**User Story:** As a developer, I want to query data views with time range parameters, so that I can retrieve historical trend data for devices.

#### Acceptance Criteria

1. WHEN a query request includes start_time and end_time parameters, THE Data_View_Query_Engine SHALL filter TDengine data within the specified time range
2. WHEN a query request includes a time_range shortcut (e.g., "1h", "6h", "24h", "7d", "30d"), THE Data_View_Query_Engine SHALL convert it to corresponding start_time and end_time values
3. WHEN neither time_range nor start_time/end_time is provided, THE Data_View_Query_Engine SHALL return the latest data point (current behavior)
4. WHEN an invalid time range is provided (start_time > end_time), THE Data_View_Query_Engine SHALL return a validation error with a descriptive message
5. THE Data_View_Query_Engine SHALL support ISO 8601 format for start_time and end_time parameters

### Requirement 2: Time Dimension Aggregation

**User Story:** As a data analyst, I want to aggregate device data by time intervals, so that I can generate statistical charts showing trends over time.

#### Acceptance Criteria

1. WHEN a query request includes an interval parameter (1m/5m/15m/1h/6h/1d), THE Data_View_Query_Engine SHALL aggregate data using TDengine's INTERVAL clause
2. WHEN aggregating time series data, THE Data_View_Query_Engine SHALL return time buckets with _wstart as the timestamp field
3. WHEN a fill_method parameter is provided (null/previous/linear/zero), THE Data_View_Query_Engine SHALL apply the corresponding TDengine FILL strategy
4. WHEN no fill_method is specified, THE Data_View_Query_Engine SHALL default to null filling
5. WHEN time aggregation is enabled, THE Data_View_Query_Engine SHALL return an array of data points instead of a single object
6. THE Data_View_Query_Engine SHALL support combining time aggregation with existing aggregation functions (AVG, MAX, MIN, SUM, COUNT)

### Requirement 3: Chart Configuration Model

**User Story:** As a system administrator, I want to configure chart visualizations through metadata, so that I can customize device monitoring dashboards without code changes.

#### Acceptance Criteria

1. THE Chart_Config model SHALL store chart_code as a unique identifier
2. THE Chart_Config model SHALL support chart types: line, bar, pie, gauge, scatter, heatmap
3. THE Chart_Config model SHALL store x_axis_config as JSON containing type, field, and formatting options
4. THE Chart_Config model SHALL store y_axis_config as JSON containing type, name, min, max, and unit
5. THE Chart_Config model SHALL store series_config as JSON array defining data series with name, field, type, color, and style options
6. THE Chart_Config model SHALL store a reference to the associated data_view_code
7. WHEN a chart configuration is created, THE System SHALL validate that the referenced data_view_code exists
8. THE Chart_Config model SHALL support refresh_interval configuration (0 means no auto-refresh)

### Requirement 4: Threshold Line Configuration

**User Story:** As an operations engineer, I want to display alarm threshold lines on charts, so that I can visually identify when values exceed acceptable ranges.

#### Acceptance Criteria

1. THE Chart_Config model SHALL store threshold_lines as JSON array containing threshold definitions
2. WHEN threshold_lines are configured, THE System SHALL include name, value, color, and lineStyle for each threshold
3. WHEN rendering chart data, THE API SHALL return threshold_lines configuration along with data points
4. THE System SHALL support multiple threshold lines per chart (e.g., warning and critical levels)

### Requirement 5: UI Component Registry

**User Story:** As a frontend developer, I want a registry of available UI components with their bindable properties, so that I can dynamically render appropriate visualizations.

#### Acceptance Criteria

1. THE UI_Component_Registry SHALL store component_code as a unique identifier
2. THE UI_Component_Registry SHALL store component_type categorization (card/chart/table/gauge/indicator)
3. THE UI_Component_Registry SHALL store bindable_props as JSON array listing properties that can be bound to data view fields
4. THE UI_Component_Registry SHALL store default_config as JSON containing default property values
5. THE System SHALL provide pre-seeded components: value_card, gauge, line_chart, bar_chart, pie_chart, status_indicator, data_table, progress_bar
6. WHEN a component is queried, THE API SHALL return the component definition with all bindable properties

### Requirement 6: WebSocket Real-time Push

**User Story:** As a monitoring operator, I want to receive real-time data updates without polling, so that I can monitor device status with minimal latency.

#### Acceptance Criteria

1. WHEN a client connects to the WebSocket endpoint, THE WebSocket_Push_Service SHALL accept subscription requests for specific view_code and device_code combinations
2. WHEN data changes for a subscribed view/device, THE WebSocket_Push_Service SHALL push the updated data to all subscribed clients
3. WHEN a client disconnects, THE WebSocket_Push_Service SHALL clean up the subscription and release resources
4. THE WebSocket_Push_Service SHALL support multiple subscriptions per client connection
5. WHEN a subscription request contains an invalid view_code, THE WebSocket_Push_Service SHALL return an error message
6. THE WebSocket_Push_Service SHALL use Redis for managing subscription state across multiple server instances

### Requirement 7: Chart Configuration API

**User Story:** As a system integrator, I want CRUD APIs for chart configurations, so that I can programmatically manage chart definitions.

#### Acceptance Criteria

1. THE API SHALL provide GET /chart-configs endpoint to list all chart configurations with pagination
2. THE API SHALL provide GET /chart-configs/{chart_code} endpoint to retrieve a specific chart configuration
3. THE API SHALL provide POST /chart-configs endpoint to create a new chart configuration
4. THE API SHALL provide PUT /chart-configs/{chart_code} endpoint to update an existing chart configuration
5. THE API SHALL provide DELETE /chart-configs/{chart_code} endpoint to delete a chart configuration
6. WHEN creating or updating a chart configuration, THE API SHALL validate the JSON structure of axis and series configs

### Requirement 8: Chart Data Query API

**User Story:** As a frontend application, I want to query chart data with all necessary rendering information, so that I can display charts with a single API call.

#### Acceptance Criteria

1. THE API SHALL provide GET /chart-configs/{chart_code}/data endpoint to retrieve chart data
2. WHEN querying chart data, THE API SHALL return both the data points and the chart configuration
3. THE API SHALL accept device_code, time_range, start_time, end_time, and interval as query parameters
4. WHEN time aggregation is requested, THE API SHALL return data formatted for time series visualization
5. THE API SHALL include threshold_lines in the response when configured

### Requirement 9: UI Component API

**User Story:** As a frontend developer, I want APIs to query available UI components, so that I can build dynamic component selection interfaces.

#### Acceptance Criteria

1. THE API SHALL provide GET /ui-components endpoint to list all registered UI components
2. THE API SHALL provide GET /ui-components/{component_code} endpoint to retrieve component details
3. THE API SHALL support filtering components by component_type
4. WHEN listing components, THE API SHALL return component_code, component_name, component_type, and bindable_props

### Requirement 10: Data View Time Query Enhancement

**User Story:** As an API consumer, I want enhanced query endpoints that support time-based parameters, so that I can retrieve historical and aggregated data.

#### Acceptance Criteria

1. THE existing POST /data-views/{view_code}/query endpoint SHALL accept time_range, start_time, end_time, and interval in the request body
2. THE existing GET /data-views/{view_code}/query endpoint SHALL accept time_range, start_time, end_time, and interval as query parameters
3. WHEN time parameters are provided, THE response SHALL include a time_series array instead of a single data object
4. THE API SHALL maintain backward compatibility - queries without time parameters SHALL return current behavior
