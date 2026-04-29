# 跨数据源元数据管理 - 实施任务清单

> **版本**: 1.1  
> **创建时间**: 2026-01-08  
> **更新时间**: 2026-01-08  

---

## 重要说明

本功能采用**渐进式扩展**策略：
- 新增"数据视图管理"模块，与现有模块并存
- 现有的"字段配置管理"、"数据模型管理"等保持不变
- 两套模块相互独立，适用于不同场景

---

## Phase 1: 数据模型设计与实现 (预计 3 天)

### Task 1.1: 创建数据库模型
- [x] 创建 `app/models/data_view.py` 模型文件
- [x] 定义 `DataView` 模型类（注意与现有 `DeviceDataModel` 区分）
- [x] 定义 `ViewFieldMapping` 模型类（注意与现有 `DeviceFieldMapping` 区分）
- [x] 在 `app/models/__init__.py` 中注册模型

### Task 1.2: 数据库迁移
- [x] 创建迁移脚本 `t_data_view` 表
- [x] 创建迁移脚本 `t_view_field_mapping` 表
- [x] 添加必要的索引
- [x] 执行迁移并验证

### Task 1.3: 模型测试
- [x] 编写模型单元测试
- [x] 测试 CRUD 操作
- [x] 测试关联关系

---

## Phase 2: 查询引擎核心功能 (预计 5 天)

### Task 2.1: 查询引擎基础架构
- [x] 创建 `app/services/data_view/` 目录
- [x] 实现 `DataViewQueryEngine` 基类
- [x] 实现视图定义解析逻辑

### Task 2.2: TDengine 查询适配器
- [x] 实现 `_query_tdengine()` 方法
- [x] 支持按表分组查询
- [x] 支持聚合查询
- [x] 处理查询异常

### Task 2.3: PostgreSQL 查询适配器
- [x] 实现 `_query_postgresql()` 方法
- [x] 支持动态条件替换
- [x] 支持聚合函数
- [x] 处理查询异常

### Task 2.4: 结果合并与计算
- [x] 实现多数据源结果合并
- [x] 实现计算字段引擎
- [x] 实现安全的表达式求值

### Task 2.5: 缓存机制
- [x] 实现内存缓存
- [x] 实现缓存过期检查
- [ ] 可选：集成 Redis 缓存

### Task 2.6: 查询引擎测试
- [x] 编写单元测试
- [ ] 编写集成测试
- [ ] 性能基准测试

---

## Phase 3: API 接口实现 (预计 2 天)

### Task 3.1: 数据视图管理 API
- [x] 创建 `app/api/v2/data_view/` 目录
- [x] 实现 `POST /data-views` 创建接口
- [x] 实现 `GET /data-views` 列表接口
- [x] 实现 `GET /data-views/{code}` 详情接口
- [x] 实现 `PUT /data-views/{code}` 更新接口
- [x] 实现 `DELETE /data-views/{code}` 删除接口

### Task 3.2: 数据查询 API
- [x] 实现 `GET /data-views/{code}/query` 查询接口
- [x] 实现 `POST /data-views/{code}/query` 查询接口（支持复杂参数）
- [x] 实现 `POST /data-views/{code}/batch-query` 批量查询接口
- [x] 支持查询参数传递
- [x] 实现错误处理和响应格式

### Task 3.3: API 测试
- [x] 编写 API 单元测试
- [ ] 编写 API 集成测试
- [ ] 更新 API 文档

---

## Phase 4: 前端视图配置界面 (预计 3 天)

### Task 4.1: 路由与菜单配置
- [x] 更新 `web/src/views/metadata/route.js`，添加数据视图路由
- [x] 菜单位置：元数据管理 > 数据视图管理
- [x] 确保与现有菜单项并存，不影响现有功能

### Task 4.2: 数据视图管理页面
- [x] 创建 `web/src/views/metadata/data-views/index.vue`
- [x] 实现视图列表展示
- [x] 实现新增/编辑对话框
- [x] 实现删除确认

### Task 4.3: 字段映射编辑器
- [x] 创建 `web/src/views/metadata/data-views/components/FieldMappingEditor.vue` 组件
- [x] 支持添加/删除字段映射
- [x] 支持数据源类型选择（tdengine/postgresql/computed）
- [x] 支持计算表达式编辑

### Task 4.4: 数据视图查询 Hook
- [x] 创建 `web/src/composables/useDataView.js` composable
- [x] 实现查询方法
- [x] 实现加载状态管理
- [x] 实现错误处理

### Task 4.5: 前端 API 模块
- [x] 创建 `web/src/api/v2/data-view.js`
- [x] 实现所有 API 调用方法
- [x] 更新 `web/src/api/v2/index.js` 导出

---

## Phase 5: 缓存与性能优化 (预计 2 天)

### Task 5.1: Redis 缓存集成
- [ ] 实现 Redis 缓存适配器
- [ ] 配置缓存策略
- [ ] 实现缓存失效机制

### Task 5.2: 查询优化
- [ ] 实现查询结果预取
- [ ] 优化并行查询策略
- [ ] 添加查询超时控制

### Task 5.3: 性能测试
- [ ] 编写性能测试用例
- [ ] 进行压力测试
- [ ] 优化瓶颈

---

## Phase 6: 计算字段引擎增强 (预计 3 天)

### Task 6.1: 表达式解析器
- [ ] 实现安全的表达式解析
- [ ] 支持常用数学函数
- [ ] 支持条件表达式

### Task 6.2: 聚合计算
- [ ] 实现子设备数据聚合
- [ ] 支持多种聚合类型
- [ ] 实现增量聚合

### Task 6.3: 计算字段测试
- [ ] 编写计算字段测试
- [ ] 测试边界情况
- [ ] 测试错误处理

---

## 验收标准

### 功能验收
- [ ] 元数据管理菜单下新增"数据视图管理"子菜单
- [ ] 现有菜单项（字段配置、数据模型等）保持不变
- [ ] 可以创建、编辑、删除数据视图
- [ ] 可以配置跨数据源字段映射
- [ ] 统一查询接口正常工作
- [ ] 计算字段正确执行
- [ ] 缓存机制正常工作

### 性能验收
- [ ] 单次查询响应时间 < 500ms
- [ ] 并发 100 请求无错误
- [ ] 缓存命中率 > 80%

### 兼容性验收
- [ ] 现有设备卡片功能正常
- [ ] 现有 DeviceDataModel 功能正常
- [ ] 现有 API 接口兼容
- [ ] 数据库迁移无数据丢失
