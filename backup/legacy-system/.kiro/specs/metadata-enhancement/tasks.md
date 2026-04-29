# Implementation Plan: Metadata Enhancement

## Overview

本实施计划将元数据管理系统增强功能分为三个阶段实现：
- **第一阶段 (P0)**：基础查询增强 - 时间范围查询和时间维度聚合
- **第二阶段 (P1)**：图表配置模块 - ChartConfig 模型和 UI 组件注册表
- **第三阶段 (P2)**：实时能力 - WebSocket 实时推送

## Tasks

### Phase 1: 基础查询增强 (P0)

- [ ] 1. 实现时间查询参数模型
  - [x] 1.1 创建 TimeQueryParams Pydantic 模型
    - 在 `app/schemas/time_query.py` 中定义时间查询参数
    - 支持 time_range 快捷方式 (1m/5m/15m/1h/6h/24h/7d/30d)
    - 支持 start_time 和 end_time 精确时间范围
    - 支持 interval 聚合间隔 (1m/5m/15m/1h/6h/1d)
    - 支持 fill_method 填充策略 (null/previous/linear/zero)
    - 实现 resolve_time_range() 方法将快捷方式转换为具体时间
    - 实现时间范围验证 (start_time < end_time)
    - _Requirements: 1.1, 1.2, 1.4, 1.5_
  
  - [ ]* 1.2 编写时间参数模型属性测试
    - **Property 1: Time Range Query Filtering**
    - **Property 2: Time Range Shortcut Conversion**
    - **Validates: Requirements 1.1, 1.2, 1.4, 1.5**

- [ ] 2. 增强数据视图查询引擎
  - [x] 2.1 扩展 DataViewQueryEngine.query() 方法
    - 在 `app/services/data_view/query_engine.py` 中添加时间参数支持
    - 添加 time_range, start_time, end_time, interval, fill_method 参数
    - 实现时间参数解析和验证逻辑
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_
  
  - [x] 2.2 实现 TDengine 时间序列查询方法
    - 创建 _query_tdengine_time_series() 方法
    - 生成带 INTERVAL 子句的 TDengine SQL
    - 支持 FILL 策略 (NULL/PREV/LINEAR/VALUE)
    - 返回时间桶数组格式 [{time, field1, field2, ...}]
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6_
  
  - [ ]* 2.3 编写时间聚合属性测试
    - **Property 3: Time Aggregation Response Format**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.5, 2.6**

- [ ] 3. 更新数据视图查询 API
  - [x] 3.1 扩展 GET /data-views/{view_code}/query 端点
    - 在 `app/api/v2/data_view/query.py` 中添加时间查询参数
    - 添加 time_range, start_time, end_time, interval 查询参数
    - 保持向后兼容 - 无时间参数时返回单对象格式
    - _Requirements: 10.2, 10.3, 10.4_
  
  - [x] 3.2 扩展 POST /data-views/{view_code}/query 端点
    - 更新 DataViewQueryParams schema 支持时间参数
    - 在请求体中接受 time_range, start_time, end_time, interval
    - _Requirements: 10.1, 10.3, 10.4_
  
  - [x] 3.3 更新 API schemas
    - 在 `app/api/v2/data_view/schemas.py` 中更新请求/响应模型
    - 添加 TimeSeriesResponse 模型
    - _Requirements: 10.1, 10.2, 10.3_
  
  - [ ]* 3.4 编写数据视图时间参数属性测试
    - **Property 11: Data View Time Parameter Backward Compatibility**
    - **Validates: Requirements 10.1, 10.2, 10.3, 10.4**

- [x] 4. Checkpoint - 第一阶段验证
  - 确保所有测试通过，如有问题请询问用户

### Phase 2: 图表配置模块 (P1)

- [ ] 5. 创建图表配置模型
  - [x] 5.1 创建 ChartConfig 数据库模型
    - 在 `app/models/chart_config.py` 中定义 ChartConfig 模型
    - 包含 chart_code, chart_name, chart_type, data_view_code
    - 包含 x_axis_config, y_axis_config, series_config (JSON)
    - 包含 threshold_lines, legend_config, tooltip_config (JSON)
    - 包含 default_time_range, default_interval, refresh_interval
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.8, 4.1_
  
  - [x] 5.2 创建数据库迁移脚本
    - 生成 t_chart_config 表迁移
    - 添加索引 (chart_code, data_view_code, chart_type, is_active)
    - _Requirements: 3.1_
  
  - [ ]* 5.3 编写图表配置模型属性测试
    - **Property 4: Chart Config Uniqueness and Validation**
    - **Property 5: Chart Config JSON Serialization Round-Trip**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 4.1, 4.2, 4.4**

- [ ] 6. 实现图表配置 API
  - [x] 6.1 创建图表配置 schemas
    - 在 `app/api/v2/chart_config/schemas.py` 中定义请求/响应模型
    - ChartConfigCreate, ChartConfigUpdate, ChartConfigResponse
    - 包含 JSON 字段验证
    - _Requirements: 7.6_
  
  - [x] 6.2 实现图表配置 CRUD API
    - 在 `app/api/v2/chart_config/views.py` 中实现端点
    - GET /chart-configs - 列表查询（分页）
    - GET /chart-configs/{chart_code} - 获取详情
    - POST /chart-configs - 创建配置
    - PUT /chart-configs/{chart_code} - 更新配置
    - DELETE /chart-configs/{chart_code} - 删除配置
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_
  
  - [x] 6.3 实现图表数据查询 API
    - GET /chart-configs/{chart_code}/data - 获取图表数据
    - 接受 device_code, time_range, start_time, end_time, interval 参数
    - 返回数据点和图表配置
    - 包含 threshold_lines 配置
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_
  
  - [ ]* 6.4 编写图表数据 API 属性测试
    - **Property 9: Chart Data API Response Format**
    - **Validates: Requirements 7.6, 8.2, 8.3, 8.4, 8.5**

- [ ] 7. 创建 UI 组件注册表
  - [x] 7.1 创建 UIComponent 数据库模型
    - 在 `app/models/ui_component.py` 中定义 UIComponent 模型
    - 包含 component_code, component_name, component_type
    - 包含 default_config, bindable_props (JSON)
    - 包含 is_builtin 标记内置组件
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  
  - [x] 7.2 创建数据库迁移和初始化脚本
    - 生成 t_ui_component 表迁移
    - 创建初始化脚本预置 8 个内置组件
    - value_card, gauge, line_chart, bar_chart, pie_chart, status_indicator, data_table, progress_bar
    - _Requirements: 5.5_
  
  - [ ]* 7.3 编写 UI 组件模型属性测试
    - **Property 6: UI Component Uniqueness and Validation**
    - **Property 7: UI Component JSON Serialization Round-Trip**
    - **Validates: Requirements 5.1, 5.2, 5.3, 5.4**

- [ ] 8. 实现 UI 组件 API
  - [x] 8.1 创建 UI 组件 schemas
    - 在 `app/api/v2/ui_component/schemas.py` 中定义请求/响应模型
    - UIComponentResponse, UIComponentListResponse
    - _Requirements: 9.4_
  
  - [x] 8.2 实现 UI 组件查询 API
    - 在 `app/api/v2/ui_component/views.py` 中实现端点
    - GET /ui-components - 列表查询（支持 component_type 过滤）
    - GET /ui-components/{component_code} - 获取详情
    - _Requirements: 9.1, 9.2, 9.3_
  
  - [ ]* 8.3 编写组件查询属性测试
    - **Property 10: Component Query Filtering**
    - **Validates: Requirements 9.3, 9.4**

- [ ] 9. 注册新 API 路由
  - [x] 9.1 更新 API 路由注册
    - 在 `app/api/v2/__init__.py` 中注册 chart_config 和 ui_component 路由
    - _Requirements: 7.1, 9.1_

- [x] 10. Checkpoint - 第二阶段验证
  - 确保所有测试通过，如有问题请询问用户

### Phase 3: 实时能力 (P2)

- [x] 11. 实现 WebSocket 推送服务
  - [x] 11.1 创建 WebSocketPushService 类
    - 在 `app/services/data_view/realtime_push.py` 中实现
    - 实现连接管理 (connect, disconnect)
    - 实现订阅管理 (subscribe, unsubscribe)
    - 实现消息推送 (push_update)
    - 实现消息处理 (handle_message)
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_
  
  - [x] 11.2 集成 Redis 分布式状态管理
    - 使用 Redis SET 存储订阅关系
    - 支持多服务器实例间的订阅同步
    - _Requirements: 6.6_
  
  - [ ]* 11.3 编写 WebSocket 订阅管理属性测试
    - **Property 8: WebSocket Subscription Management**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

- [x] 12. 实现 WebSocket API 端点
  - [x] 12.1 创建 WebSocket 端点
    - 在 `app/api/v2/data_view/websocket.py` 中实现
    - WebSocket /data-views/ws 端点
    - 处理 subscribe, unsubscribe, ping 消息
    - _Requirements: 6.1, 6.5_
  
  - [x] 12.2 注册 WebSocket 路由
    - 在 `app/api/v2/data_view/__init__.py` 中注册 WebSocket 路由
    - _Requirements: 6.1_

- [x] 13. 实现阈值线集成
  - [x] 13.1 增强图表数据响应
    - 在图表数据查询中包含 threshold_lines
    - 支持从告警规则自动获取阈值（可选）
    - _Requirements: 4.3_

- [x] 14. Checkpoint - 第三阶段验证
  - 确保所有测试通过，如有问题请询问用户

### Phase 4: 前端集成

- [x] 15. 更新前端 API 客户端
  - [x] 15.1 扩展数据视图 API
    - 在 `web/src/api/v2/data-view.js` 中添加时间查询参数支持
    - 更新 query 和 queryPost 方法
    - _Requirements: 10.1, 10.2_
  
  - [x] 15.2 创建图表配置 API
    - 创建 `web/src/api/v2/chart-config.js`
    - 实现 CRUD 和数据查询方法
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 8.1_
  
  - [x] 15.3 创建 UI 组件 API
    - 创建 `web/src/api/v2/ui-component.js`
    - 实现列表和详情查询方法
    - _Requirements: 9.1, 9.2_
  
  - [x] 15.4 创建 WebSocket 客户端
    - 创建 `web/src/utils/websocket-client.js`
    - 实现连接、订阅、消息处理
    - _Requirements: 6.1, 6.2_

- [x] 16. Final Checkpoint - 完整功能验证
  - 确保所有测试通过，如有问题请询问用户

## Notes

- 任务标记 `*` 为可选测试任务，可跳过以加快 MVP 开发
- 每个任务引用具体需求以确保可追溯性
- Checkpoint 任务确保增量验证
- 属性测试验证通用正确性属性
- 单元测试验证具体示例和边界情况
