# Design Document: Metadata Enhancement

## Overview

本设计文档描述了元数据管理系统增强功能的技术实现方案。该增强功能将现有的数据视图系统扩展为一个完整的设备实时监测和统计图表配置工具。

### 设计目标

1. **时间维度查询**：扩展查询引擎支持时间范围和时间聚合
2. **图表配置化**：通过元数据配置驱动图表渲染，无需代码修改
3. **实时推送**：WebSocket 实现数据变更实时推送
4. **向后兼容**：保持现有 API 行为不变

### 技术栈

- **后端**: Python FastAPI + Tortoise ORM
- **前端**: Vue 3 + Naive UI + ECharts
- **数据库**: PostgreSQL (元数据) + TDengine (时序数据)
- **缓存/消息**: Redis

## Architecture

### 系统架构图

```mermaid
graph TB
    subgraph Frontend["前端层"]
        Dashboard["监控大屏"]
        DeviceDetail["设备详情"]
        ChartConfig["图表配置"]
    end
    
    subgraph API["API 网关层"]
        REST["REST API"]
        WS["WebSocket"]
    end
    
    subgraph Services["服务层"]
        QueryEngine["DataViewQueryEngine"]
        ChartService["ChartConfigService"]
        WSService["WebSocketPushService"]
        CacheService["CacheService"]
    end
    
    subgraph Data["数据层"]
        PG["PostgreSQL<br/>元数据/配置"]
        TD["TDengine<br/>时序数据"]
        RD["Redis<br/>缓存/会话"]
    end
    
    Dashboard --> REST
    Dashboard --> WS
    DeviceDetail --> REST
    ChartConfig --> REST
    
    REST --> QueryEngine
    REST --> ChartService
    WS --> WSService
    
    QueryEngine --> CacheService
    QueryEngine --> PG
    QueryEngine --> TD
    ChartService --> PG
    WSService --> RD
    CacheService --> RD
```

### 数据流设计

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant QueryEngine
    participant TDengine
    participant PostgreSQL
    participant Cache
    
    Client->>API: GET /data-views/{view_code}/query?time_range=24h&interval=1h
    API->>QueryEngine: query(view_code, device_code, time_params)
    QueryEngine->>Cache: check cache
    alt Cache Hit
        Cache-->>QueryEngine: cached data
    else Cache Miss
        QueryEngine->>TDengine: SELECT ... INTERVAL(1h) WHERE ts >= ...
        TDengine-->>QueryEngine: time series data
        QueryEngine->>PostgreSQL: SELECT ... (if needed)
        PostgreSQL-->>QueryEngine: business data
        QueryEngine->>Cache: store result
    end
    QueryEngine-->>API: merged result
    API-->>Client: response with time_series array
```

## Components and Interfaces

### 1. 时间查询参数模型

```python
# app/schemas/time_query.py

from pydantic import BaseModel, Field, validator
from typing import Optional, Literal
from datetime import datetime

class TimeQueryParams(BaseModel):
    """时间查询参数"""
    
    # 时间范围快捷方式
    time_range: Optional[Literal["1m", "5m", "15m", "1h", "6h", "24h", "7d", "30d"]] = None
    
    # 精确时间范围
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    
    # 时间聚合间隔
    interval: Optional[Literal["1m", "5m", "15m", "1h", "6h", "1d"]] = None
    
    # 填充策略
    fill_method: Optional[Literal["null", "previous", "linear", "zero"]] = Field(
        default="null",
        description="数据填充策略"
    )
    
    @validator('end_time')
    def validate_time_range(cls, v, values):
        if v and values.get('start_time') and v < values['start_time']:
            raise ValueError('end_time must be greater than start_time')
        return v
    
    def resolve_time_range(self) -> tuple[datetime, datetime]:
        """解析时间范围为具体的开始和结束时间"""
        if self.start_time and self.end_time:
            return self.start_time, self.end_time
        
        if self.time_range:
            from datetime import timedelta
            end = datetime.now()
            range_map = {
                "1m": timedelta(minutes=1),
                "5m": timedelta(minutes=5),
                "15m": timedelta(minutes=15),
                "1h": timedelta(hours=1),
                "6h": timedelta(hours=6),
                "24h": timedelta(hours=24),
                "7d": timedelta(days=7),
                "30d": timedelta(days=30),
            }
            start = end - range_map[self.time_range]
            return start, end
        
        return None, None
```

### 2. 增强的查询引擎接口

```python
# app/services/data_view/query_engine.py (扩展)

class DataViewQueryEngine:
    """增强的数据视图查询引擎"""
    
    async def query(
        self,
        view_code: str,
        device_code: str,
        params: Optional[Dict[str, Any]] = None,
        use_cache: Optional[bool] = None,
        timeout: float = 30.0,
        # 新增时间参数
        time_range: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        interval: Optional[str] = None,
        fill_method: Optional[str] = "null"
    ) -> Dict[str, Any]:
        """
        统一查询接口（增强版）
        
        新增返回格式（当指定时间参数时）:
        {
            "time_series": [
                {"time": "2026-02-10T00:00:00", "temperature": 25.5, "humidity": 60},
                {"time": "2026-02-10T01:00:00", "temperature": 26.0, "humidity": 58},
                ...
            ],
            "from_cache": false,
            "execution_time_ms": 120,
            "view_info": {...}
        }
        """
        pass
    
    async def _query_tdengine_time_series(
        self,
        connector: TDengineConnector,
        db_name: str,
        table: str,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any],
        start_time: datetime,
        end_time: datetime,
        interval: str,
        fill_method: str
    ) -> List[Dict[str, Any]]:
        """查询 TDengine 时间序列数据"""
        pass
```

### 3. 图表配置模型

```python
# app/models/chart_config.py

from tortoise import fields
from .base import BaseModel, TimestampMixin

class ChartConfig(TimestampMixin, BaseModel):
    """图表配置表"""
    
    # 基础信息
    chart_code = fields.CharField(max_length=50, unique=True, index=True, description="图表编码")
    chart_name = fields.CharField(max_length=100, description="图表名称")
    description = fields.TextField(null=True, description="图表描述")
    
    # 图表类型
    chart_type = fields.CharField(
        max_length=20,
        description="图表类型: line/bar/pie/gauge/scatter/heatmap"
    )
    
    # 关联数据视图
    data_view_code = fields.CharField(max_length=50, index=True, description="关联数据视图编码")
    
    # 轴配置
    x_axis_config = fields.JSONField(
        null=True,
        description="X轴配置: {type, field, name, formatter}"
    )
    y_axis_config = fields.JSONField(
        null=True,
        description="Y轴配置: {type, name, min, max, unit}"
    )
    
    # 系列配置
    series_config = fields.JSONField(
        null=True,
        description="系列配置: [{name, field, type, color, smooth, lineStyle}]"
    )
    
    # 图例和提示框
    legend_config = fields.JSONField(null=True, description="图例配置")
    tooltip_config = fields.JSONField(null=True, description="提示框配置")
    
    # 阈值线
    threshold_lines = fields.JSONField(
        null=True,
        description="阈值线配置: [{name, value, color, lineStyle}]"
    )
    
    # 数据配置
    default_time_range = fields.CharField(max_length=20, null=True, description="默认时间范围")
    default_interval = fields.CharField(max_length=20, null=True, description="默认聚合间隔")
    refresh_interval = fields.IntField(default=0, description="刷新间隔(秒)，0表示不自动刷新")
    
    # 状态
    is_active = fields.BooleanField(default=True, index=True, description="是否激活")
    
    # 审计
    created_by = fields.IntField(null=True, description="创建人ID")
    updated_by = fields.IntField(null=True, description="更新人ID")
    
    class Meta:
        table = "t_chart_config"
        table_description = "图表配置表"
        indexes = [
            ("chart_code",),
            ("data_view_code",),
            ("chart_type",),
            ("is_active",),
        ]
        app = "models"
```

### 4. UI组件注册表模型

```python
# app/models/ui_component.py

from tortoise import fields
from .base import BaseModel, TimestampMixin

class UIComponent(TimestampMixin, BaseModel):
    """UI组件注册表"""
    
    # 基础信息
    component_code = fields.CharField(max_length=50, unique=True, index=True, description="组件编码")
    component_name = fields.CharField(max_length=100, description="组件名称")
    description = fields.TextField(null=True, description="组件描述")
    
    # 组件分类
    component_type = fields.CharField(
        max_length=20,
        description="组件类型: card/chart/table/gauge/indicator"
    )
    
    # 组件配置
    default_config = fields.JSONField(
        null=True,
        description="默认配置"
    )
    bindable_props = fields.JSONField(
        null=True,
        description="可绑定属性: [{prop_name, prop_type, description, required}]"
    )
    
    # 元信息
    preview_image = fields.CharField(max_length=255, null=True, description="预览图URL")
    
    # 状态
    is_active = fields.BooleanField(default=True, index=True, description="是否激活")
    is_builtin = fields.BooleanField(default=False, description="是否内置组件")
    
    class Meta:
        table = "t_ui_component"
        table_description = "UI组件注册表"
        indexes = [
            ("component_code",),
            ("component_type",),
            ("is_active",),
        ]
        app = "models"
```

### 5. WebSocket 推送服务

```python
# app/services/data_view/realtime_push.py

from typing import Dict, Set, Optional
from fastapi import WebSocket
import json
import asyncio
from app.core.redis_client import redis_client
from app.log import logger

class WebSocketPushService:
    """WebSocket 实时推送服务"""
    
    def __init__(self):
        # 本地连接管理
        self._connections: Dict[str, WebSocket] = {}  # connection_id -> websocket
        self._subscriptions: Dict[str, Set[str]] = {}  # subscription_key -> connection_ids
    
    def _make_subscription_key(self, view_code: str, device_code: str) -> str:
        """生成订阅键"""
        return f"ws:sub:{view_code}:{device_code}"
    
    async def connect(self, websocket: WebSocket, connection_id: str) -> None:
        """处理新连接"""
        await websocket.accept()
        self._connections[connection_id] = websocket
        logger.info(f"[WebSocket] 新连接: {connection_id}")
    
    async def disconnect(self, connection_id: str) -> None:
        """处理断开连接"""
        # 清理所有订阅
        for sub_key, conn_ids in list(self._subscriptions.items()):
            if connection_id in conn_ids:
                conn_ids.discard(connection_id)
                if not conn_ids:
                    del self._subscriptions[sub_key]
        
        # 移除连接
        self._connections.pop(connection_id, None)
        logger.info(f"[WebSocket] 断开连接: {connection_id}")
    
    async def subscribe(
        self,
        connection_id: str,
        view_code: str,
        device_code: str
    ) -> bool:
        """订阅数据更新"""
        sub_key = self._make_subscription_key(view_code, device_code)
        
        if sub_key not in self._subscriptions:
            self._subscriptions[sub_key] = set()
        
        self._subscriptions[sub_key].add(connection_id)
        
        # 存储到 Redis（支持多实例）
        await redis_client.sadd(sub_key, connection_id)
        
        logger.info(f"[WebSocket] 订阅: {connection_id} -> {view_code}/{device_code}")
        return True
    
    async def unsubscribe(
        self,
        connection_id: str,
        view_code: str,
        device_code: str
    ) -> bool:
        """取消订阅"""
        sub_key = self._make_subscription_key(view_code, device_code)
        
        if sub_key in self._subscriptions:
            self._subscriptions[sub_key].discard(connection_id)
            if not self._subscriptions[sub_key]:
                del self._subscriptions[sub_key]
        
        await redis_client.srem(sub_key, connection_id)
        
        logger.info(f"[WebSocket] 取消订阅: {connection_id} -> {view_code}/{device_code}")
        return True
    
    async def push_update(
        self,
        view_code: str,
        device_code: str,
        data: Dict
    ) -> int:
        """推送数据更新"""
        sub_key = self._make_subscription_key(view_code, device_code)
        pushed_count = 0
        
        conn_ids = self._subscriptions.get(sub_key, set())
        
        message = json.dumps({
            "type": "data_update",
            "view_code": view_code,
            "device_code": device_code,
            "data": data,
            "timestamp": datetime.now().isoformat()
        })
        
        for conn_id in list(conn_ids):
            websocket = self._connections.get(conn_id)
            if websocket:
                try:
                    await websocket.send_text(message)
                    pushed_count += 1
                except Exception as e:
                    logger.error(f"[WebSocket] 推送失败: {conn_id}, {e}")
                    await self.disconnect(conn_id)
        
        return pushed_count
    
    async def handle_message(
        self,
        connection_id: str,
        message: str
    ) -> Optional[Dict]:
        """处理客户端消息"""
        try:
            data = json.loads(message)
            action = data.get("action")
            
            if action == "subscribe":
                view_code = data.get("view_code")
                device_code = data.get("device_code")
                if view_code and device_code:
                    await self.subscribe(connection_id, view_code, device_code)
                    return {"status": "subscribed", "view_code": view_code, "device_code": device_code}
                else:
                    return {"status": "error", "message": "Missing view_code or device_code"}
            
            elif action == "unsubscribe":
                view_code = data.get("view_code")
                device_code = data.get("device_code")
                if view_code and device_code:
                    await self.unsubscribe(connection_id, view_code, device_code)
                    return {"status": "unsubscribed", "view_code": view_code, "device_code": device_code}
            
            elif action == "ping":
                return {"status": "pong"}
            
            return {"status": "unknown_action"}
            
        except json.JSONDecodeError:
            return {"status": "error", "message": "Invalid JSON"}


# 全局实例
websocket_push_service = WebSocketPushService()
```

### 6. API 路由设计

#### 图表配置 API

```python
# app/api/v2/chart_config.py

router = APIRouter(prefix="/chart-configs", tags=["图表配置"])

@router.get("", summary="获取图表配置列表")
async def list_chart_configs(
    chart_type: Optional[str] = Query(None),
    data_view_code: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100)
): pass

@router.get("/{chart_code}", summary="获取图表配置详情")
async def get_chart_config(chart_code: str): pass

@router.post("", summary="创建图表配置")
async def create_chart_config(data: ChartConfigCreate): pass

@router.put("/{chart_code}", summary="更新图表配置")
async def update_chart_config(chart_code: str, data: ChartConfigUpdate): pass

@router.delete("/{chart_code}", summary="删除图表配置")
async def delete_chart_config(chart_code: str): pass

@router.get("/{chart_code}/data", summary="获取图表数据")
async def get_chart_data(
    chart_code: str,
    device_code: str = Query(...),
    time_range: Optional[str] = Query(None),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    interval: Optional[str] = Query(None)
): pass
```

#### WebSocket 端点

```python
# app/api/v2/data_view/websocket.py

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 实时数据推送端点"""
    connection_id = str(uuid.uuid4())
    
    await websocket_push_service.connect(websocket, connection_id)
    
    try:
        while True:
            message = await websocket.receive_text()
            response = await websocket_push_service.handle_message(connection_id, message)
            if response:
                await websocket.send_json(response)
    except WebSocketDisconnect:
        await websocket_push_service.disconnect(connection_id)
```

## Data Models

### 数据库表结构

#### t_chart_config 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| chart_code | VARCHAR(50) | UNIQUE, NOT NULL | 图表编码 |
| chart_name | VARCHAR(100) | NOT NULL | 图表名称 |
| description | TEXT | NULL | 图表描述 |
| chart_type | VARCHAR(20) | NOT NULL | 图表类型 |
| data_view_code | VARCHAR(50) | NOT NULL, INDEX | 关联数据视图 |
| x_axis_config | JSON | NULL | X轴配置 |
| y_axis_config | JSON | NULL | Y轴配置 |
| series_config | JSON | NULL | 系列配置 |
| legend_config | JSON | NULL | 图例配置 |
| tooltip_config | JSON | NULL | 提示框配置 |
| threshold_lines | JSON | NULL | 阈值线配置 |
| default_time_range | VARCHAR(20) | NULL | 默认时间范围 |
| default_interval | VARCHAR(20) | NULL | 默认聚合间隔 |
| refresh_interval | INT | DEFAULT 0 | 刷新间隔(秒) |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| created_by | INT | NULL | 创建人ID |
| updated_by | INT | NULL | 更新人ID |
| created_at | TIMESTAMP | NOT NULL | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL | 更新时间 |

#### t_ui_component 表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | BIGINT | PK, AUTO_INCREMENT | 主键 |
| component_code | VARCHAR(50) | UNIQUE, NOT NULL | 组件编码 |
| component_name | VARCHAR(100) | NOT NULL | 组件名称 |
| description | TEXT | NULL | 组件描述 |
| component_type | VARCHAR(20) | NOT NULL | 组件类型 |
| default_config | JSON | NULL | 默认配置 |
| bindable_props | JSON | NULL | 可绑定属性 |
| preview_image | VARCHAR(255) | NULL | 预览图URL |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| is_builtin | BOOLEAN | DEFAULT FALSE | 是否内置 |
| created_at | TIMESTAMP | NOT NULL | 创建时间 |
| updated_at | TIMESTAMP | NOT NULL | 更新时间 |

### 预置 UI 组件数据

```json
[
  {
    "component_code": "value_card",
    "component_name": "数值卡片",
    "component_type": "card",
    "bindable_props": [
      {"prop_name": "value", "prop_type": "number", "required": true},
      {"prop_name": "unit", "prop_type": "string", "required": false},
      {"prop_name": "icon", "prop_type": "string", "required": false},
      {"prop_name": "color", "prop_type": "string", "required": false},
      {"prop_name": "trend", "prop_type": "string", "required": false}
    ]
  },
  {
    "component_code": "gauge",
    "component_name": "仪表盘",
    "component_type": "gauge",
    "bindable_props": [
      {"prop_name": "value", "prop_type": "number", "required": true},
      {"prop_name": "min", "prop_type": "number", "required": false},
      {"prop_name": "max", "prop_type": "number", "required": false},
      {"prop_name": "unit", "prop_type": "string", "required": false},
      {"prop_name": "thresholds", "prop_type": "array", "required": false}
    ]
  },
  {
    "component_code": "line_chart",
    "component_name": "折线图",
    "component_type": "chart",
    "bindable_props": [
      {"prop_name": "data", "prop_type": "array", "required": true},
      {"prop_name": "xField", "prop_type": "string", "required": true},
      {"prop_name": "yField", "prop_type": "string", "required": true},
      {"prop_name": "seriesField", "prop_type": "string", "required": false}
    ]
  },
  {
    "component_code": "bar_chart",
    "component_name": "柱状图",
    "component_type": "chart",
    "bindable_props": [
      {"prop_name": "data", "prop_type": "array", "required": true},
      {"prop_name": "xField", "prop_type": "string", "required": true},
      {"prop_name": "yField", "prop_type": "string", "required": true},
      {"prop_name": "groupField", "prop_type": "string", "required": false}
    ]
  },
  {
    "component_code": "pie_chart",
    "component_name": "饼图",
    "component_type": "chart",
    "bindable_props": [
      {"prop_name": "data", "prop_type": "array", "required": true},
      {"prop_name": "angleField", "prop_type": "string", "required": true},
      {"prop_name": "colorField", "prop_type": "string", "required": true}
    ]
  },
  {
    "component_code": "status_indicator",
    "component_name": "状态指示器",
    "component_type": "indicator",
    "bindable_props": [
      {"prop_name": "status", "prop_type": "string", "required": true},
      {"prop_name": "label", "prop_type": "string", "required": false},
      {"prop_name": "color", "prop_type": "string", "required": false}
    ]
  },
  {
    "component_code": "data_table",
    "component_name": "数据表格",
    "component_type": "table",
    "bindable_props": [
      {"prop_name": "columns", "prop_type": "array", "required": true},
      {"prop_name": "data", "prop_type": "array", "required": true},
      {"prop_name": "pagination", "prop_type": "object", "required": false}
    ]
  },
  {
    "component_code": "progress_bar",
    "component_name": "进度条",
    "component_type": "indicator",
    "bindable_props": [
      {"prop_name": "value", "prop_type": "number", "required": true},
      {"prop_name": "max", "prop_type": "number", "required": false},
      {"prop_name": "color", "prop_type": "string", "required": false},
      {"prop_name": "label", "prop_type": "string", "required": false}
    ]
  }
]
```

### 图表配置示例

```json
{
  "chart_code": "welding_temp_trend",
  "chart_name": "焊接温度趋势图",
  "chart_type": "line",
  "data_view_code": "welding_station_view",
  "x_axis_config": {
    "type": "time",
    "field": "time"
  },
  "y_axis_config": {
    "type": "value",
    "name": "温度 (°C)",
    "min": 0,
    "max": 100
  },
  "series_config": [
    {
      "name": "实际温度",
      "field": "temperature",
      "type": "line",
      "smooth": true,
      "color": "#5470c6"
    },
    {
      "name": "设定温度",
      "field": "target_temperature",
      "type": "line",
      "lineStyle": {"type": "dashed"},
      "color": "#91cc75"
    }
  ],
  "threshold_lines": [
    {
      "name": "高温告警",
      "value": 80,
      "color": "#ee6666",
      "lineStyle": {"type": "dashed"}
    },
    {
      "name": "低温告警",
      "value": 20,
      "color": "#fac858",
      "lineStyle": {"type": "dashed"}
    }
  ],
  "default_time_range": "24h",
  "default_interval": "1h",
  "refresh_interval": 30
}
```



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis, the following correctness properties have been identified:

### Property 1: Time Range Query Filtering

*For any* query with valid start_time and end_time parameters, all returned data points SHALL have timestamps within the specified range (inclusive of start_time, exclusive of end_time).

**Validates: Requirements 1.1, 1.4, 1.5**

### Property 2: Time Range Shortcut Conversion

*For any* valid time_range shortcut value (1m, 5m, 15m, 1h, 6h, 24h, 7d, 30d), the resolved time range SHALL have a duration exactly matching the shortcut specification, with end_time being the current time.

**Validates: Requirements 1.2**

### Property 3: Time Aggregation Response Format

*For any* query with an interval parameter, the response SHALL contain a time_series array where each element has a time field (_wstart) and the aggregated values, with time buckets spaced according to the specified interval.

**Validates: Requirements 2.1, 2.2, 2.3, 2.5, 2.6**

### Property 4: Chart Config Uniqueness and Validation

*For any* chart configuration, the chart_code SHALL be unique across all configurations, the chart_type SHALL be one of the valid types (line, bar, pie, gauge, scatter, heatmap), and the referenced data_view_code SHALL exist in the system.

**Validates: Requirements 3.1, 3.2, 3.6, 3.7, 3.8**

### Property 5: Chart Config JSON Serialization Round-Trip

*For any* valid chart configuration with x_axis_config, y_axis_config, series_config, and threshold_lines, storing and then retrieving the configuration SHALL produce an equivalent JSON structure.

**Validates: Requirements 3.3, 3.4, 3.5, 4.1, 4.2, 4.4**

### Property 6: UI Component Uniqueness and Validation

*For any* UI component, the component_code SHALL be unique across all components, and the component_type SHALL be one of the valid types (card, chart, table, gauge, indicator).

**Validates: Requirements 5.1, 5.2**

### Property 7: UI Component JSON Serialization Round-Trip

*For any* valid UI component with bindable_props and default_config, storing and then retrieving the component SHALL produce an equivalent JSON structure.

**Validates: Requirements 5.3, 5.4**

### Property 8: WebSocket Subscription Management

*For any* WebSocket connection, subscribing to a view_code/device_code combination and then triggering a data update SHALL result in the subscribed client receiving the update; disconnecting SHALL remove all subscriptions for that connection.

**Validates: Requirements 6.1, 6.2, 6.3, 6.4, 6.5**

### Property 9: Chart Data API Response Format

*For any* chart data query, the response SHALL include both the chart configuration and the data points; when threshold_lines are configured, they SHALL be included in the response.

**Validates: Requirements 7.6, 8.2, 8.3, 8.4, 8.5**

### Property 10: Component Query Filtering

*For any* component listing query with a component_type filter, all returned components SHALL have the specified component_type, and each component SHALL include component_code, component_name, component_type, and bindable_props.

**Validates: Requirements 9.3, 9.4**

### Property 11: Data View Time Parameter Backward Compatibility

*For any* data view query, when time parameters (time_range, start_time, end_time, interval) are provided, the response SHALL include a time_series array; when no time parameters are provided, the response SHALL maintain the existing single-object format.

**Validates: Requirements 10.1, 10.2, 10.3, 10.4**

## Error Handling

### 时间参数错误

| 错误场景 | HTTP 状态码 | 错误类型 | 错误消息 |
|----------|-------------|----------|----------|
| start_time > end_time | 400 | ValidationError | "end_time must be greater than start_time" |
| 无效的 time_range 值 | 400 | ValidationError | "Invalid time_range value. Must be one of: 1m, 5m, 15m, 1h, 6h, 24h, 7d, 30d" |
| 无效的 interval 值 | 400 | ValidationError | "Invalid interval value. Must be one of: 1m, 5m, 15m, 1h, 6h, 1d" |
| 无效的 ISO 8601 格式 | 400 | ValidationError | "Invalid datetime format. Use ISO 8601 format" |

### 图表配置错误

| 错误场景 | HTTP 状态码 | 错误类型 | 错误消息 |
|----------|-------------|----------|----------|
| chart_code 已存在 | 409 | ConflictError | "Chart config with code '{code}' already exists" |
| data_view_code 不存在 | 400 | ValidationError | "Data view '{code}' does not exist" |
| 无效的 chart_type | 400 | ValidationError | "Invalid chart_type. Must be one of: line, bar, pie, gauge, scatter, heatmap" |
| 无效的 JSON 配置 | 400 | ValidationError | "Invalid JSON structure for {field}" |

### WebSocket 错误

| 错误场景 | 消息类型 | 错误消息 |
|----------|----------|----------|
| 无效的 JSON 消息 | error | "Invalid JSON format" |
| 缺少必要参数 | error | "Missing view_code or device_code" |
| 无效的 view_code | error | "Data view '{code}' does not exist" |
| 未知的 action | error | "Unknown action: {action}" |

## Testing Strategy

### 测试方法

本功能采用双重测试策略：

1. **单元测试**：验证具体示例、边界情况和错误条件
2. **属性测试**：验证跨所有输入的通用属性

### 属性测试配置

- **测试框架**: pytest + hypothesis (Python)
- **最小迭代次数**: 100 次/属性
- **标签格式**: `Feature: metadata-enhancement, Property {number}: {property_text}`

### 测试覆盖范围

#### 第一阶段 (P0) - 基础查询增强

| 测试类型 | 测试内容 | 对应属性 |
|----------|----------|----------|
| 属性测试 | 时间范围过滤正确性 | Property 1 |
| 属性测试 | 时间快捷方式转换 | Property 2 |
| 属性测试 | 时间聚合响应格式 | Property 3 |
| 单元测试 | 无时间参数的向后兼容 | Req 1.3 |
| 单元测试 | 默认填充策略 | Req 2.4 |

#### 第二阶段 (P1) - 图表配置模块

| 测试类型 | 测试内容 | 对应属性 |
|----------|----------|----------|
| 属性测试 | 图表配置唯一性和验证 | Property 4 |
| 属性测试 | 图表配置 JSON 序列化 | Property 5 |
| 属性测试 | UI 组件唯一性和验证 | Property 6 |
| 属性测试 | UI 组件 JSON 序列化 | Property 7 |
| 属性测试 | 图表数据 API 响应格式 | Property 9 |
| 属性测试 | 组件查询过滤 | Property 10 |
| 单元测试 | 预置组件存在性 | Req 5.5 |
| 单元测试 | CRUD API 端点 | Req 7.1-7.5, 9.1-9.2 |

#### 第三阶段 (P2) - 实时能力

| 测试类型 | 测试内容 | 对应属性 |
|----------|----------|----------|
| 属性测试 | WebSocket 订阅管理 | Property 8 |
| 集成测试 | Redis 分布式状态 | Req 6.6 |

#### 增强现有功能

| 测试类型 | 测试内容 | 对应属性 |
|----------|----------|----------|
| 属性测试 | 数据视图时间参数兼容性 | Property 11 |

### 属性测试示例

```python
# tests/test_time_query_properties.py

from hypothesis import given, strategies as st
from datetime import datetime, timedelta

@given(
    start_offset=st.integers(min_value=1, max_value=30),
    duration_hours=st.integers(min_value=1, max_value=168)
)
def test_time_range_filtering(start_offset, duration_hours):
    """
    Feature: metadata-enhancement, Property 1: Time Range Query Filtering
    
    For any query with valid start_time and end_time parameters,
    all returned data points SHALL have timestamps within the specified range.
    """
    end_time = datetime.now() - timedelta(days=start_offset)
    start_time = end_time - timedelta(hours=duration_hours)
    
    # Execute query
    result = query_engine.query(
        view_code="test_view",
        device_code="test_device",
        start_time=start_time,
        end_time=end_time
    )
    
    # Verify all data points are within range
    for point in result.get("time_series", []):
        point_time = datetime.fromisoformat(point["time"])
        assert start_time <= point_time < end_time


@given(
    time_range=st.sampled_from(["1m", "5m", "15m", "1h", "6h", "24h", "7d", "30d"])
)
def test_time_range_shortcut_conversion(time_range):
    """
    Feature: metadata-enhancement, Property 2: Time Range Shortcut Conversion
    
    For any valid time_range shortcut value, the resolved time range
    SHALL have a duration exactly matching the shortcut specification.
    """
    params = TimeQueryParams(time_range=time_range)
    start, end = params.resolve_time_range()
    
    expected_durations = {
        "1m": timedelta(minutes=1),
        "5m": timedelta(minutes=5),
        "15m": timedelta(minutes=15),
        "1h": timedelta(hours=1),
        "6h": timedelta(hours=6),
        "24h": timedelta(hours=24),
        "7d": timedelta(days=7),
        "30d": timedelta(days=30),
    }
    
    actual_duration = end - start
    expected_duration = expected_durations[time_range]
    
    # Allow small tolerance for execution time
    assert abs((actual_duration - expected_duration).total_seconds()) < 1
```

```python
# tests/test_chart_config_properties.py

from hypothesis import given, strategies as st
import json

chart_type_strategy = st.sampled_from(["line", "bar", "pie", "gauge", "scatter", "heatmap"])

@given(
    chart_code=st.text(min_size=1, max_size=50, alphabet=st.characters(whitelist_categories=('L', 'N'))),
    chart_type=chart_type_strategy
)
def test_chart_config_uniqueness(chart_code, chart_type):
    """
    Feature: metadata-enhancement, Property 4: Chart Config Uniqueness and Validation
    
    For any chart configuration, the chart_code SHALL be unique,
    and the chart_type SHALL be one of the valid types.
    """
    # Create first config
    config1 = create_chart_config(chart_code=chart_code, chart_type=chart_type)
    assert config1 is not None
    
    # Attempt to create duplicate
    with pytest.raises(ConflictError):
        create_chart_config(chart_code=chart_code, chart_type=chart_type)


@given(
    x_axis=st.fixed_dictionaries({
        "type": st.sampled_from(["time", "category", "value"]),
        "field": st.text(min_size=1, max_size=50)
    }),
    y_axis=st.fixed_dictionaries({
        "type": st.just("value"),
        "name": st.text(min_size=1, max_size=50),
        "min": st.integers(min_value=0, max_value=100),
        "max": st.integers(min_value=100, max_value=1000)
    })
)
def test_chart_config_json_roundtrip(x_axis, y_axis):
    """
    Feature: metadata-enhancement, Property 5: Chart Config JSON Serialization Round-Trip
    
    For any valid chart configuration with JSON fields,
    storing and retrieving SHALL produce equivalent structures.
    """
    config = create_chart_config(
        chart_code=f"test_{uuid.uuid4().hex[:8]}",
        x_axis_config=x_axis,
        y_axis_config=y_axis
    )
    
    retrieved = get_chart_config(config.chart_code)
    
    assert retrieved.x_axis_config == x_axis
    assert retrieved.y_axis_config == y_axis
```
