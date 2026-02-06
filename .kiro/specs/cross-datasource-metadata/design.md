# 跨数据源元数据管理架构设计文档

> **版本**: 1.1  
> **状态**: 设计阶段  
> **创建时间**: 2026-01-08  
> **更新时间**: 2026-01-08  

---

## 1. 架构概述

### 1.1 核心思想

在设备分类和物理数据源之间增加一个抽象层——**数据视图（DataView）**，实现跨数据源字段的灵活组合。

```
设备分类 (DeviceType)
    └── 数据视图 (DataView) [1:N]
        └── 视图字段映射 (ViewFieldMapping) [1:N]
            └── 数据源类型: tdengine | postgresql | computed
            └── 源表/超级表名
            └── 源字段名
            └── 关联条件
```

### 1.2 与现有模块的关系

#### 1.2.1 现有数据模型对比

| 维度 | DeviceDataModel（现有） | DataView（新增） |
|------|------------------------|-----------------|
| **定位** | 单设备类型的字段组合 | 跨数据源的字段组合 |
| **数据源** | 仅 TDengine（单超级表） | TDengine + PostgreSQL + 计算字段 |
| **字段来源** | 从 DeviceField 选择 | 可跨表、跨库映射 |
| **聚合能力** | 时间窗口聚合 | 子设备聚合 + 时间聚合 |
| **使用场景** | 实时监控、统计分析、AI分析 | 综合看板、虚拟设备、健康度计算 |

#### 1.2.2 模块关系图

```
┌─────────────────────────────────────────────────────────────────┐
│                      元数据管理模块                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  现有模块（保留，简单场景）                               │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │   │
│  │  │ DeviceField │──│DeviceData   │──│DeviceField  │      │   │
│  │  │ 字段定义    │  │Model 模型   │  │Mapping 映射 │      │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘      │   │
│  │         │                │                               │   │
│  │         └────────────────┼───────────────────────────────│   │
│  │                          ▼                               │   │
│  │                   单 TDengine 表查询                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  新增模块（扩展，复杂场景）                               │   │
│  │  ┌─────────────┐  ┌─────────────┐                       │   │
│  │  │  DataView   │──│ViewField    │                       │   │
│  │  │  数据视图   │  │Mapping 映射 │                       │   │
│  │  └─────────────┘  └─────────────┘                       │   │
│  │         │                │                               │   │
│  │         └────────────────┼───────────────────────────────│   │
│  │                          ▼                               │   │
│  │         ┌────────────────┼────────────────┐              │   │
│  │         ▼                ▼                ▼              │   │
│  │    TDengine 表1    TDengine 表2    PostgreSQL 表         │   │
│  │    (st_robot)      (st_welding)   (t_repair_record)      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

#### 1.2.3 使用场景划分

| 场景 | 推荐使用 | 原因 |
|------|---------|------|
| 单设备实时监控 | DeviceDataModel | 简单，性能好 |
| 单设备统计分析 | DeviceDataModel | 已有聚合配置 |
| AI 模型训练 | DeviceDataModel | 已有 AI 配置 |
| 焊接工作站综合监控 | DataView | 需跨多个超级表 |
| 设备健康度计算 | DataView | 需结合 PostgreSQL 数据 |
| 虚拟设备数据聚合 | DataView | 需聚合子设备数据 |
| 产线综合看板 | DataView | 需跨数据源组合 |

#### 1.2.4 长期演进路线

```
Phase 1 (当前)          Phase 2 (评估期)         Phase 3 (成熟期)
┌─────────────┐        ┌─────────────┐         ┌─────────────┐
│DeviceData   │        │DeviceData   │         │             │
│Model        │        │Model        │         │  DataView   │
│(简单场景)   │        │(简单模式)   │         │  (统一)     │
├─────────────┤   →    ├─────────────┤    →    │             │
│  DataView   │        │  DataView   │         │ 简单模式    │
│(复杂场景)   │        │(高级模式)   │         │ 高级模式    │
└─────────────┘        └─────────────┘         └─────────────┘
   并存                   整合入口                 完全合并
```

### 1.3 前端菜单结构

```
元数据管理 (/metadata)
├── 统一配置管理 (/metadata/unified)      # 保留
├── 字段配置管理 (/metadata/fields)       # 保留
├── 数据模型管理 (/metadata/models)       # 保留
├── 数据视图管理 (/metadata/data-views)   # 【新增】
├── 字段映射管理 (/metadata/mapping)      # 保留
└── 模型预览测试 (/metadata/preview)      # 保留
```

### 1.4 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                      前端应用层                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │ 设备卡片    │  │ 综合看板    │  │ 健康度面板  │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
└─────────┼────────────────┼────────────────┼─────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────┐
│                    统一查询 API                              │
│         GET /api/v2/data-views/{code}/query                 │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                  数据视图查询引擎                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  1. 解析视图定义                                     │   │
│  │  2. 按数据源分组字段                                 │   │
│  │  3. 并行查询各数据源                                 │   │
│  │  4. 合并结果                                         │   │
│  │  5. 执行计算字段                                     │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────┬─────────────────────────────────┬────────────────┘
           │                                 │
           ▼                                 ▼
┌─────────────────────┐           ┌─────────────────────┐
│     TDengine        │           │    PostgreSQL       │
│  ┌───────────────┐  │           │  ┌───────────────┐  │
│  │ st_robot      │  │           │  │ t_device_info │  │
│  │ st_welding    │  │           │  │ t_repair_rec  │  │
│  │ st_positioner │  │           │  │ t_alarm_rec   │  │
│  └───────────────┘  │           │  └───────────────┘  │
└─────────────────────┘           └─────────────────────┘
```

---

## 2. 数据模型详细设计

### 2.1 数据视图模型 (DataView)

```python
# app/models/data_view.py

from tortoise import fields
from tortoise.models import Model

class DataView(Model):
    """数据视图 - 支持跨数据源字段组合"""
    
    class Meta:
        table = "t_data_view"
        table_description = "数据视图定义表"
    
    id = fields.IntField(pk=True)
    view_name = fields.CharField(max_length=100, description="视图名称")
    view_code = fields.CharField(max_length=50, unique=True, description="视图编码")
    description = fields.TextField(null=True, description="视图描述")
    
    # 关联设备分类（可选）
    device_type_code = fields.CharField(max_length=50, null=True, description="关联设备分类编码")
    
    # 视图类型
    view_type = fields.CharField(
        max_length=20, 
        default="simple",
        description="视图类型: simple|composite|computed"
    )
    
    # 缓存策略
    cache_enabled = fields.BooleanField(default=False, description="是否启用缓存")
    cache_ttl = fields.IntField(default=60, description="缓存时间(秒)")
    
    # 时间戳
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    # 关联字段映射
    field_mappings: fields.ReverseRelation["ViewFieldMapping"]


class ViewFieldMapping(Model):
    """视图字段映射 - 定义字段来源"""
    
    class Meta:
        table = "t_view_field_mapping"
        table_description = "视图字段映射表"
    
    id = fields.IntField(pk=True)
    
    # 关联视图
    data_view = fields.ForeignKeyField(
        "models.DataView",
        related_name="field_mappings",
        on_delete=fields.CASCADE
    )
    
    # 目标字段
    field_name = fields.CharField(max_length=100, description="字段名称")
    field_alias = fields.CharField(max_length=100, null=True, description="字段别名")
    field_type = fields.CharField(max_length=50, null=True, description="字段类型")
    
    # 数据源配置
    data_source = fields.CharField(
        max_length=20,
        description="数据源: tdengine|postgresql|computed"
    )
    source_table = fields.CharField(max_length=100, null=True, description="源表名")
    source_field = fields.CharField(max_length=100, null=True, description="源字段名")
    
    # 关联条件
    join_condition = fields.TextField(null=True, description="关联条件")
    
    # 计算字段配置
    compute_expression = fields.TextField(null=True, description="计算表达式")
    compute_dependencies = fields.JSONField(null=True, description="依赖字段列表")
    
    # 聚合配置
    aggregation_type = fields.CharField(
        max_length=20, 
        null=True,
        description="聚合类型: sum|avg|max|min|count|last"
    )
    aggregation_scope = fields.CharField(
        max_length=20,
        null=True,
        description="聚合范围: children|all"
    )
    
    # 排序
    sort_order = fields.IntField(default=0, description="排序顺序")
```

### 2.2 数据库迁移脚本

```sql
-- migrations/create_data_view_tables.sql

CREATE TABLE IF NOT EXISTS "t_data_view" (
    "id" SERIAL PRIMARY KEY,
    "view_name" VARCHAR(100) NOT NULL,
    "view_code" VARCHAR(50) UNIQUE NOT NULL,
    "description" TEXT,
    "device_type_code" VARCHAR(50),
    "view_type" VARCHAR(20) DEFAULT 'simple',
    "cache_enabled" BOOLEAN DEFAULT FALSE,
    "cache_ttl" INTEGER DEFAULT 60,
    "created_at" TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS "t_view_field_mapping" (
    "id" SERIAL PRIMARY KEY,
    "view_id" INTEGER NOT NULL REFERENCES "t_data_view"("id") ON DELETE CASCADE,
    "field_name" VARCHAR(100) NOT NULL,
    "field_alias" VARCHAR(100),
    "field_type" VARCHAR(50),
    "data_source" VARCHAR(20) NOT NULL,
    "source_table" VARCHAR(100),
    "source_field" VARCHAR(100),
    "join_condition" TEXT,
    "compute_expression" TEXT,
    "compute_dependencies" JSONB,
    "aggregation_type" VARCHAR(20),
    "aggregation_scope" VARCHAR(20),
    "sort_order" INTEGER DEFAULT 0
);

CREATE INDEX idx_data_view_code ON "t_data_view"("view_code");
CREATE INDEX idx_data_view_device_type ON "t_data_view"("device_type_code");
CREATE INDEX idx_field_mapping_view ON "t_view_field_mapping"("view_id");
```

---

## 3. 查询引擎设计

### 3.1 查询引擎核心类

```python
# app/services/data_view/query_engine.py

import asyncio
from typing import Dict, List, Any, Optional
from app.models.data_view import DataView, ViewFieldMapping
from app.core.tdengine import td_client
from app.core.database import get_db

class DataViewQueryEngine:
    """数据视图查询引擎"""
    
    def __init__(self):
        self._cache = {}  # 简单内存缓存，生产环境建议用 Redis
    
    async def query(
        self, 
        view_code: str, 
        device_code: str, 
        params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        统一查询接口
        
        Args:
            view_code: 视图编码
            device_code: 设备编码
            params: 额外查询参数
            
        Returns:
            合并后的查询结果
        """
        # 1. 获取视图定义
        view = await self._get_view(view_code)
        if not view:
            raise ValueError(f"视图不存在: {view_code}")
        
        # 2. 检查缓存
        cache_key = f"{view_code}:{device_code}"
        if view.cache_enabled and cache_key in self._cache:
            cached = self._cache[cache_key]
            if not self._is_cache_expired(cached, view.cache_ttl):
                return cached["data"]
        
        # 3. 按数据源分组字段
        tdengine_fields = []
        postgresql_fields = []
        computed_fields = []
        
        for mapping in view.field_mappings:
            if mapping.data_source == "tdengine":
                tdengine_fields.append(mapping)
            elif mapping.data_source == "postgresql":
                postgresql_fields.append(mapping)
            elif mapping.data_source == "computed":
                computed_fields.append(mapping)
        
        # 4. 并行查询各数据源
        context = {"device_code": device_code, **(params or {})}
        
        results = await asyncio.gather(
            self._query_tdengine(tdengine_fields, context),
            self._query_postgresql(postgresql_fields, context),
            return_exceptions=True
        )
        
        # 5. 合并结果
        merged = {}
        for result in results:
            if isinstance(result, Exception):
                continue  # 记录日志，继续处理
            merged.update(result)
        
        # 6. 执行计算字段
        final = self._compute_fields(merged, computed_fields)
        
        # 7. 更新缓存
        if view.cache_enabled:
            self._cache[cache_key] = {
                "data": final,
                "timestamp": asyncio.get_event_loop().time()
            }
        
        return final
    
    async def _get_view(self, view_code: str) -> Optional[DataView]:
        """获取视图定义"""
        return await DataView.filter(view_code=view_code).prefetch_related(
            "field_mappings"
        ).first()
    
    async def _query_tdengine(
        self, 
        fields: List[ViewFieldMapping], 
        context: Dict
    ) -> Dict[str, Any]:
        """查询 TDengine 数据"""
        if not fields:
            return {}
        
        result = {}
        
        # 按源表分组
        table_fields = {}
        for f in fields:
            table = f.source_table
            if table not in table_fields:
                table_fields[table] = []
            table_fields[table].append(f)
        
        # 查询每个表
        for table, field_list in table_fields.items():
            select_fields = [f.source_field for f in field_list]
            sql = f"""
                SELECT {', '.join(select_fields)}
                FROM {table}
                WHERE device_code = '{context['device_code']}'
                ORDER BY ts DESC
                LIMIT 1
            """
            
            data = await td_client.query(sql)
            if data:
                row = data[0]
                for f in field_list:
                    result[f.field_name] = row.get(f.source_field)
        
        return result
    
    async def _query_postgresql(
        self, 
        fields: List[ViewFieldMapping], 
        context: Dict
    ) -> Dict[str, Any]:
        """查询 PostgreSQL 数据"""
        if not fields:
            return {}
        
        result = {}
        
        for f in fields:
            # 构建查询
            condition = f.join_condition or "device_code = :device_code"
            sql = f"""
                SELECT {f.source_field} as value
                FROM {f.source_table}
                WHERE {condition}
            """
            
            # 执行查询
            async with get_db() as db:
                row = await db.fetch_one(sql, context)
                if row:
                    result[f.field_name] = row["value"]
        
        return result
    
    def _compute_fields(
        self, 
        data: Dict[str, Any], 
        computed_fields: List[ViewFieldMapping]
    ) -> Dict[str, Any]:
        """执行计算字段"""
        result = data.copy()
        
        for f in computed_fields:
            if not f.compute_expression:
                continue
            
            # 检查依赖字段是否都存在
            deps = f.compute_dependencies or []
            if not all(d in result for d in deps):
                continue
            
            # 安全执行表达式
            try:
                # 创建安全的执行环境
                safe_env = {name: result[name] for name in deps if name in result}
                value = eval(f.compute_expression, {"__builtins__": {}}, safe_env)
                result[f.field_name] = value
            except Exception as e:
                result[f.field_name] = None
        
        return result
    
    def _is_cache_expired(self, cached: Dict, ttl: int) -> bool:
        """检查缓存是否过期"""
        current = asyncio.get_event_loop().time()
        return (current - cached["timestamp"]) > ttl
```

---

## 4. API 接口设计

### 4.1 数据视图 CRUD API

```python
# app/api/v2/data_view/routes.py

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel

router = APIRouter(prefix="/data-views", tags=["数据视图"])

class FieldMappingCreate(BaseModel):
    field_name: str
    field_alias: Optional[str] = None
    field_type: Optional[str] = None
    data_source: str  # tdengine | postgresql | computed
    source_table: Optional[str] = None
    source_field: Optional[str] = None
    join_condition: Optional[str] = None
    compute_expression: Optional[str] = None
    compute_dependencies: Optional[List[str]] = None
    aggregation_type: Optional[str] = None
    aggregation_scope: Optional[str] = None
    sort_order: int = 0

class DataViewCreate(BaseModel):
    view_name: str
    view_code: str
    description: Optional[str] = None
    device_type_code: Optional[str] = None
    view_type: str = "simple"
    cache_enabled: bool = False
    cache_ttl: int = 60
    field_mappings: List[FieldMappingCreate] = []

class DataViewResponse(BaseModel):
    id: int
    view_name: str
    view_code: str
    description: Optional[str]
    device_type_code: Optional[str]
    view_type: str
    cache_enabled: bool
    cache_ttl: int
    field_mappings: List[dict]

@router.post("", response_model=DataViewResponse)
async def create_data_view(data: DataViewCreate):
    """创建数据视图"""
    # 检查编码是否已存在
    existing = await DataView.filter(view_code=data.view_code).first()
    if existing:
        raise HTTPException(400, f"视图编码已存在: {data.view_code}")
    
    # 创建视图
    view = await DataView.create(
        view_name=data.view_name,
        view_code=data.view_code,
        description=data.description,
        device_type_code=data.device_type_code,
        view_type=data.view_type,
        cache_enabled=data.cache_enabled,
        cache_ttl=data.cache_ttl
    )
    
    # 创建字段映射
    for mapping in data.field_mappings:
        await ViewFieldMapping.create(
            data_view=view,
            **mapping.dict()
        )
    
    return await _view_to_response(view)

@router.get("", response_model=List[DataViewResponse])
async def list_data_views(device_type_code: Optional[str] = None):
    """获取数据视图列表"""
    query = DataView.all()
    if device_type_code:
        query = query.filter(device_type_code=device_type_code)
    
    views = await query.prefetch_related("field_mappings")
    return [await _view_to_response(v) for v in views]

@router.get("/{view_code}", response_model=DataViewResponse)
async def get_data_view(view_code: str):
    """获取数据视图详情"""
    view = await DataView.filter(view_code=view_code).prefetch_related(
        "field_mappings"
    ).first()
    
    if not view:
        raise HTTPException(404, f"视图不存在: {view_code}")
    
    return await _view_to_response(view)

@router.get("/{view_code}/query")
async def query_data_view(
    view_code: str,
    device_code: str,
    params: Optional[str] = None
):
    """查询数据视图"""
    import json
    
    engine = DataViewQueryEngine()
    query_params = json.loads(params) if params else {}
    
    result = await engine.query(view_code, device_code, query_params)
    return {"code": 200, "data": result}
```

---

## 5. 前端集成设计

### 5.1 数据视图配置界面

```vue
<!-- web/src/views/system/data-view/index.vue -->

<template>
  <div class="data-view-config">
    <!-- 视图列表 -->
    <el-table :data="views" v-loading="loading">
      <el-table-column prop="view_name" label="视图名称" />
      <el-table-column prop="view_code" label="视图编码" />
      <el-table-column prop="view_type" label="类型">
        <template #default="{ row }">
          <el-tag :type="getTypeTag(row.view_type)">
            {{ getTypeLabel(row.view_type) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="device_type_code" label="关联设备分类" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" @click="editView(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteView(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>
    
    <!-- 编辑对话框 -->
    <el-dialog v-model="dialogVisible" title="数据视图配置" width="80%">
      <el-form :model="form" label-width="120px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="视图名称" required>
              <el-input v-model="form.view_name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="视图编码" required>
              <el-input v-model="form.view_code" :disabled="!!form.id" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <!-- 字段映射配置 -->
        <el-divider>字段映射</el-divider>
        <FieldMappingEditor v-model="form.field_mappings" />
      </el-form>
    </el-dialog>
  </div>
</template>
```

### 5.2 数据视图查询 Hook

```javascript
// web/src/composables/useDataView.js

import { ref, computed } from 'vue'
import { queryDataView } from '@/api/v2/data-view'

export function useDataView(viewCode) {
  const data = ref({})
  const loading = ref(false)
  const error = ref(null)
  
  const query = async (deviceCode, params = {}) => {
    loading.value = true
    error.value = null
    
    try {
      const result = await queryDataView(viewCode, deviceCode, params)
      data.value = result.data
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }
  
  return {
    data,
    loading,
    error,
    query
  }
}
```

---

## 6. 配置示例

### 6.1 焊接工作站综合视图

```json
{
  "view_name": "焊接工作站综合视图",
  "view_code": "welding_station_view",
  "view_type": "composite",
  "field_mappings": [
    {
      "field_name": "robot_status",
      "field_alias": "机器人状态",
      "data_source": "tdengine",
      "source_table": "st_robot",
      "source_field": "status",
      "join_condition": "device_code = :robot_code"
    },
    {
      "field_name": "welding_current",
      "field_alias": "焊接电流",
      "data_source": "tdengine",
      "source_table": "st_welding",
      "source_field": "current",
      "join_condition": "device_code = :welder_code"
    },
    {
      "field_name": "last_maintenance",
      "field_alias": "上次维护时间",
      "data_source": "postgresql",
      "source_table": "t_device_repair_record",
      "source_field": "repair_date",
      "join_condition": "device_id IN (:device_ids) ORDER BY repair_date DESC LIMIT 1"
    }
  ]
}
```

### 6.2 设备健康度视图

```json
{
  "view_name": "设备健康度视图",
  "view_code": "device_health_view",
  "view_type": "computed",
  "field_mappings": [
    {
      "field_name": "current_temp",
      "data_source": "tdengine",
      "source_table": "st_welding",
      "source_field": "temperature"
    },
    {
      "field_name": "repair_count",
      "data_source": "postgresql",
      "source_table": "t_device_repair_record",
      "source_field": "COUNT(*)",
      "join_condition": "device_id = :device_id AND repair_date > NOW() - INTERVAL '30 days'"
    },
    {
      "field_name": "health_score",
      "data_source": "computed",
      "compute_expression": "max(0, 100 - repair_count * 5)",
      "compute_dependencies": ["repair_count"]
    }
  ]
}
```

---

## 7. 页面组件与数据视图绑定方案

### 7.1 绑定架构概述

```
┌─────────────────────────────────────────────────────────────────────┐
│                        组件绑定层                                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐ │
│  │  静态绑定       │    │  动态绑定       │    │  自动绑定       │ │
│  │  (硬编码)       │    │  (配置化)       │    │  (约定优于配置) │ │
│  └────────┬────────┘    └────────┬────────┘    └────────┬────────┘ │
│           │                      │                      │          │
│           ▼                      ▼                      ▼          │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    useDataView Hook                          │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │   │
│  │  │ query()     │  │ subscribe() │  │ transform() │          │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘          │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                              │                                      │
│                              ▼                                      │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                 数据视图查询引擎                              │   │
│  └─────────────────────────────────────────────────────────────┘   │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 7.2 三种绑定模式

#### 7.2.1 静态绑定（开发时确定）

适用于固定功能的页面组件，视图编码在代码中硬编码。

```vue
<!-- 焊接工作站监控面板 -->
<script setup>
import { useDataView } from '@/composables/useDataView'
import { onMounted, watch } from 'vue'

const props = defineProps({
  deviceCode: { type: String, required: true }
})

// 静态绑定到特定视图
const { data, loading, error, query } = useDataView('welding_station_view')

onMounted(() => {
  query({ device_code: props.deviceCode })
})

// 设备切换时重新查询
watch(() => props.deviceCode, (newCode) => {
  query({ device_code: newCode })
})
</script>

<template>
  <div class="welding-station-panel" v-loading="loading">
    <div class="metric-item">
      <span class="label">机器人状态</span>
      <span class="value">{{ data?.robot_status }}</span>
    </div>
    <div class="metric-item">
      <span class="label">焊接电流</span>
      <span class="value">{{ data?.welding_current }} A</span>
    </div>
    <div class="metric-item">
      <span class="label">健康度</span>
      <span class="value">{{ data?.health_score }}%</span>
    </div>
  </div>
</template>
```

#### 7.2.2 动态绑定（运行时配置）

适用于可配置的通用组件，视图编码通过 props 或配置传入。

```vue
<!-- 通用数据卡片组件 -->
<script setup>
import { useDataView } from '@/composables/useDataView'
import { onMounted, watch, computed } from 'vue'

const props = defineProps({
  // 数据视图编码（动态传入）
  viewCode: { type: String, required: true },
  // 设备编码
  deviceCode: { type: String, required: true },
  // 字段显示配置
  fieldConfig: {
    type: Array,
    default: () => []
    // 格式: [{ field: 'robot_status', label: '机器人状态', format: 'status' }]
  },
  // 刷新间隔（秒）
  refreshInterval: { type: Number, default: 0 }
})

// 动态绑定视图
const { data, loading, error, query, viewInfo, fetchViewInfo } = useDataView(props.viewCode)

// 获取视图元信息（用于自动渲染字段）
onMounted(async () => {
  await fetchViewInfo()
  await query({ device_code: props.deviceCode })
  
  // 设置自动刷新
  if (props.refreshInterval > 0) {
    setInterval(() => {
      query({ device_code: props.deviceCode })
    }, props.refreshInterval * 1000)
  }
})

// 视图切换时重新加载
watch(() => props.viewCode, async (newCode) => {
  await fetchViewInfo()
  await query({ device_code: props.deviceCode })
})

// 合并字段配置：优先使用 props 配置，否则使用视图定义
const displayFields = computed(() => {
  if (props.fieldConfig.length > 0) {
    return props.fieldConfig
  }
  // 从视图定义中提取字段
  return viewInfo.value?.field_mappings?.map(f => ({
    field: f.field_name,
    label: f.field_alias || f.field_name,
    type: f.field_type
  })) || []
})
</script>

<template>
  <div class="data-view-card" v-loading="loading">
    <div v-if="error" class="error-state">
      <span>{{ error.message }}</span>
    </div>
    <template v-else>
      <div 
        v-for="field in displayFields" 
        :key="field.field"
        class="field-item"
      >
        <span class="field-label">{{ field.label }}</span>
        <span class="field-value">{{ data?.[field.field] ?? '-' }}</span>
      </div>
    </template>
  </div>
</template>
```

#### 7.2.3 自动绑定（约定优于配置）

基于设备分类自动匹配数据视图，无需手动指定视图编码。

```vue
<!-- 设备卡片 - 自动绑定模式 -->
<script setup>
import { useAutoDataView } from '@/composables/useAutoDataView'
import { onMounted } from 'vue'

const props = defineProps({
  device: { type: Object, required: true }
})

// 自动根据设备分类匹配视图
const { 
  data, 
  loading, 
  viewCode,  // 自动匹配到的视图编码
  query 
} = useAutoDataView(props.device.device_type)

onMounted(() => {
  query({ device_code: props.device.device_code })
})
</script>
```

### 7.3 自动绑定 Hook 实现

```javascript
// web/src/composables/useAutoDataView.js

import { ref, computed } from 'vue'
import { useDataView } from './useDataView'
import { dataViewApi } from '@/api/v2/data-view'

/**
 * 自动数据视图绑定 Hook
 * 根据设备分类自动匹配对应的数据视图
 * 
 * @param {string} deviceTypeCode - 设备分类编码
 * @param {Object} options - 配置选项
 */
export function useAutoDataView(deviceTypeCode, options = {}) {
  const {
    fallbackViewCode = null,  // 无匹配时的降级视图
    preferredViewType = null, // 优先选择的视图类型
  } = options

  const matchedViewCode = ref(null)
  const matchLoading = ref(false)
  const matchError = ref(null)

  // 查找匹配的视图
  async function findMatchingView() {
    if (!deviceTypeCode) {
      matchedViewCode.value = fallbackViewCode
      return
    }

    matchLoading.value = true
    matchError.value = null

    try {
      // 查询该设备分类关联的视图
      const res = await dataViewApi.getDataViewList({
        device_type_code: deviceTypeCode,
        view_type: preferredViewType,
      })

      const views = res.data || []
      
      if (views.length > 0) {
        // 优先选择 simple 类型，其次 composite，最后 computed
        const priorityOrder = ['simple', 'composite', 'computed']
        const sorted = views.sort((a, b) => {
          return priorityOrder.indexOf(a.view_type) - priorityOrder.indexOf(b.view_type)
        })
        matchedViewCode.value = sorted[0].view_code
      } else {
        matchedViewCode.value = fallbackViewCode
      }
    } catch (err) {
      matchError.value = err
      matchedViewCode.value = fallbackViewCode
    } finally {
      matchLoading.value = false
    }
  }

  // 初始化时查找视图
  findMatchingView()

  // 使用匹配到的视图
  const dataView = computed(() => {
    if (!matchedViewCode.value) return null
    return useDataView(matchedViewCode.value, options)
  })

  return {
    // 匹配状态
    viewCode: matchedViewCode,
    matchLoading,
    matchError,
    
    // 代理 useDataView 的属性和方法
    data: computed(() => dataView.value?.data.value),
    loading: computed(() => matchLoading.value || dataView.value?.loading.value),
    error: computed(() => matchError.value || dataView.value?.error.value),
    
    query: (...args) => dataView.value?.query(...args),
    refresh: () => dataView.value?.refresh(),
    
    // 重新匹配视图
    rematch: findMatchingView,
  }
}
```

### 7.4 组件配置器设计

为低代码/可视化配置场景提供数据视图选择器。

```vue
<!-- web/src/components/config/DataViewSelector.vue -->
<template>
  <div class="data-view-selector">
    <n-form-item label="数据来源">
      <n-radio-group v-model:value="dataSourceType">
        <n-radio value="auto">自动匹配</n-radio>
        <n-radio value="manual">手动选择</n-radio>
        <n-radio value="none">不使用</n-radio>
      </n-radio-group>
    </n-form-item>

    <!-- 手动选择模式 -->
    <template v-if="dataSourceType === 'manual'">
      <n-form-item label="数据视图">
        <n-select
          v-model:value="selectedViewCode"
          :options="viewOptions"
          :loading="loading"
          placeholder="选择数据视图"
          filterable
          clearable
        />
      </n-form-item>

      <!-- 字段绑定配置 -->
      <n-form-item v-if="selectedViewCode" label="字段绑定">
        <div class="field-bindings">
          <div 
            v-for="(binding, index) in fieldBindings" 
            :key="index"
            class="binding-row"
          >
            <n-select
              v-model:value="binding.componentProp"
              :options="componentPropOptions"
              placeholder="组件属性"
              style="width: 150px"
            />
            <span class="binding-arrow">←</span>
            <n-select
              v-model:value="binding.viewField"
              :options="viewFieldOptions"
              placeholder="视图字段"
              style="width: 150px"
            />
            <n-button text @click="removeBinding(index)">
              <n-icon><DeleteOutlined /></n-icon>
            </n-button>
          </div>
          <n-button dashed @click="addBinding">
            + 添加绑定
          </n-button>
        </div>
      </n-form-item>
    </template>

    <!-- 自动匹配模式 -->
    <template v-if="dataSourceType === 'auto'">
      <n-form-item label="匹配规则">
        <n-input 
          v-model:value="autoMatchRule"
          placeholder="基于 device_type_code 自动匹配"
          disabled
        />
      </n-form-item>
      <n-form-item label="降级视图">
        <n-select
          v-model:value="fallbackViewCode"
          :options="viewOptions"
          placeholder="无匹配时使用"
          clearable
        />
      </n-form-item>
    </template>

    <!-- 刷新配置 -->
    <n-form-item label="刷新间隔">
      <n-input-number 
        v-model:value="refreshInterval"
        :min="0"
        :max="3600"
        placeholder="0 表示不自动刷新"
      >
        <template #suffix>秒</template>
      </n-input-number>
    </n-form-item>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { dataViewApi } from '@/api/v2/data-view'

const props = defineProps({
  modelValue: { type: Object, default: () => ({}) },
  componentProps: { type: Array, default: () => [] }, // 组件可绑定的属性列表
})

const emit = defineEmits(['update:modelValue'])

// 状态
const dataSourceType = ref('auto')
const selectedViewCode = ref(null)
const fallbackViewCode = ref(null)
const refreshInterval = ref(0)
const fieldBindings = ref([])
const viewList = ref([])
const loading = ref(false)

// 视图选项
const viewOptions = computed(() => 
  viewList.value.map(v => ({
    label: `${v.view_name} (${v.view_code})`,
    value: v.view_code,
  }))
)

// 视图字段选项
const viewFieldOptions = computed(() => {
  const view = viewList.value.find(v => v.view_code === selectedViewCode.value)
  return view?.field_mappings?.map(f => ({
    label: f.field_alias || f.field_name,
    value: f.field_name,
  })) || []
})

// 组件属性选项
const componentPropOptions = computed(() => 
  props.componentProps.map(p => ({
    label: p.label || p.name,
    value: p.name,
  }))
)

// 加载视图列表
async function loadViews() {
  loading.value = true
  try {
    const res = await dataViewApi.getDataViewList()
    viewList.value = res.data || []
  } finally {
    loading.value = false
  }
}

// 添加/删除绑定
function addBinding() {
  fieldBindings.value.push({ componentProp: null, viewField: null })
}

function removeBinding(index) {
  fieldBindings.value.splice(index, 1)
}

// 同步到 modelValue
watch([dataSourceType, selectedViewCode, fallbackViewCode, refreshInterval, fieldBindings], () => {
  emit('update:modelValue', {
    dataSourceType: dataSourceType.value,
    viewCode: selectedViewCode.value,
    fallbackViewCode: fallbackViewCode.value,
    refreshInterval: refreshInterval.value,
    fieldBindings: fieldBindings.value,
  })
}, { deep: true })

onMounted(loadViews)
</script>
```

### 7.5 增强版 DeviceCard 组件

整合数据视图绑定能力的设备卡片组件。

```vue
<!-- web/src/components/card/DeviceCardV2.vue -->
<template>
  <n-card class="device-card-v2" hoverable @click="handleClick">
    <!-- 头部 -->
    <div class="card-header">
      <div class="device-icon" :class="iconClass">
        <TheIcon :icon="deviceIcon" :size="24" />
      </div>
      <div class="device-info">
        <h3 class="device-name">{{ device.device_name }}</h3>
        <span class="device-code">{{ device.device_code }}</span>
      </div>
      <div class="device-status">
        <n-tag :type="statusType" size="small">{{ statusText }}</n-tag>
      </div>
    </div>

    <!-- 数据视图内容 -->
    <div class="card-content" v-loading="viewLoading">
      <!-- 使用数据视图渲染 -->
      <template v-if="useDataViewBinding && viewData">
        <div 
          v-for="field in displayFields" 
          :key="field.field"
          class="data-item"
        >
          <span class="data-label">{{ field.label }}</span>
          <span class="data-value" :class="getValueClass(field)">
            {{ formatValue(viewData[field.field], field) }}
          </span>
        </div>
      </template>
      
      <!-- 降级：使用传入的 monitoringFields -->
      <template v-else-if="monitoringFields.length > 0">
        <GroupedMonitoringData
          :monitoring-fields="monitoringFields"
          :realtime-data="device"
        />
      </template>
      
      <!-- 最终降级：显示基础信息 -->
      <template v-else>
        <div class="data-item">
          <span class="data-label">设备类型</span>
          <span class="data-value">{{ device.device_type }}</span>
        </div>
        <div class="data-item">
          <span class="data-label">在线地址</span>
          <span class="data-value">{{ device.online_address || '-' }}</span>
        </div>
      </template>
    </div>

    <!-- 操作栏 -->
    <div class="card-actions" v-if="showActions">
      <slot name="actions" :device="device">
        <n-button size="small" secondary @click.stop="$emit('view-details', device)">
          查看详情
        </n-button>
      </slot>
    </div>
  </n-card>
</template>

<script setup>
import { computed, onMounted, onUnmounted, watch } from 'vue'
import { useDataView } from '@/composables/useDataView'
import { useAutoDataView } from '@/composables/useAutoDataView'

const props = defineProps({
  device: { type: Object, required: true },
  
  // 数据视图绑定配置
  dataViewConfig: {
    type: Object,
    default: () => ({
      dataSourceType: 'auto',  // 'auto' | 'manual' | 'none'
      viewCode: null,
      fallbackViewCode: null,
      refreshInterval: 0,
      fieldBindings: [],
    })
  },
  
  // 兼容旧版：监控字段配置
  monitoringFields: { type: Array, default: () => [] },
  showActions: { type: Boolean, default: true },
})

const emit = defineEmits(['click', 'view-details'])

// 根据配置选择绑定方式
const useDataViewBinding = computed(() => 
  props.dataViewConfig.dataSourceType !== 'none'
)

// 数据视图 Hook
const dataViewHook = computed(() => {
  const config = props.dataViewConfig
  
  if (config.dataSourceType === 'manual' && config.viewCode) {
    return useDataView(config.viewCode)
  }
  
  if (config.dataSourceType === 'auto') {
    return useAutoDataView(props.device.device_type, {
      fallbackViewCode: config.fallbackViewCode,
    })
  }
  
  return null
})

// 视图数据
const viewData = computed(() => dataViewHook.value?.data.value)
const viewLoading = computed(() => dataViewHook.value?.loading.value)

// 显示字段
const displayFields = computed(() => {
  const bindings = props.dataViewConfig.fieldBindings
  if (bindings?.length > 0) {
    return bindings.map(b => ({
      field: b.viewField,
      label: b.componentProp, // 或从视图定义获取 alias
    }))
  }
  // 从视图定义获取
  return dataViewHook.value?.viewInfo.value?.field_mappings?.map(f => ({
    field: f.field_name,
    label: f.field_alias || f.field_name,
    type: f.field_type,
  })) || []
})

// 查询数据
async function fetchData() {
  if (dataViewHook.value && props.device.device_code) {
    await dataViewHook.value.query({ 
      device_code: props.device.device_code 
    })
  }
}

// 自动刷新
let refreshTimer = null

function setupAutoRefresh() {
  const interval = props.dataViewConfig.refreshInterval
  if (interval > 0) {
    refreshTimer = setInterval(fetchData, interval * 1000)
  }
}

function clearAutoRefresh() {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
}

// 生命周期
onMounted(() => {
  fetchData()
  setupAutoRefresh()
})

onUnmounted(() => {
  clearAutoRefresh()
})

// 设备变化时重新查询
watch(() => props.device.device_code, fetchData)

// 格式化值
function formatValue(value, field) {
  if (value === null || value === undefined) return '-'
  
  // 根据字段类型格式化
  switch (field.type) {
    case 'float':
      return Number(value).toFixed(2)
    case 'percentage':
      return `${value}%`
    case 'temperature':
      return `${value}°C`
    default:
      return value
  }
}

function getValueClass(field) {
  // 可根据值范围返回不同样式
  return ''
}

function handleClick() {
  emit('click', props.device)
}
</script>
```

### 7.6 使用示例

#### 场景1：设备列表页面使用自动绑定

```vue
<!-- 设备列表页面 -->
<template>
  <div class="device-list">
    <DeviceCardV2
      v-for="device in devices"
      :key="device.id"
      :device="device"
      :data-view-config="{
        dataSourceType: 'auto',
        refreshInterval: 5,
      }"
      @view-details="handleViewDetails"
    />
  </div>
</template>
```

#### 场景2：看板页面使用手动绑定

```vue
<!-- 焊接工作站看板 -->
<template>
  <div class="dashboard">
    <DeviceCardV2
      :device="stationDevice"
      :data-view-config="{
        dataSourceType: 'manual',
        viewCode: 'welding_station_view',
        refreshInterval: 3,
        fieldBindings: [
          { componentProp: '机器人状态', viewField: 'robot_status' },
          { componentProp: '焊接电流', viewField: 'welding_current' },
          { componentProp: '健康度', viewField: 'health_score' },
        ]
      }"
    />
  </div>
</template>
```

#### 场景3：低代码配置器中使用

```vue
<!-- 低代码页面配置器 -->
<template>
  <div class="page-designer">
    <!-- 组件属性面板 -->
    <div class="property-panel">
      <DataViewSelector
        v-model="selectedComponent.dataViewConfig"
        :component-props="selectedComponent.bindableProps"
      />
    </div>
  </div>
</template>
```

### 7.7 API 扩展

为支持自动绑定，需要扩展数据视图 API：

```python
# app/api/v2/data_view/views.py

@router.get("/by-device-type/{device_type_code}")
async def get_views_by_device_type(
    device_type_code: str,
    view_type: Optional[str] = None
):
    """
    根据设备分类获取关联的数据视图
    用于自动绑定场景
    """
    query = DataView.filter(device_type_code=device_type_code)
    if view_type:
        query = query.filter(view_type=view_type)
    
    views = await query.prefetch_related("field_mappings")
    return {
        "code": 200,
        "data": [await _view_to_response(v) for v in views]
    }
```

### 7.8 绑定模式对比

| 特性 | 静态绑定 | 动态绑定 | 自动绑定 |
|------|---------|---------|---------|
| 配置方式 | 代码硬编码 | Props/配置传入 | 约定自动匹配 |
| 灵活性 | 低 | 高 | 中 |
| 开发成本 | 低 | 中 | 低 |
| 适用场景 | 固定功能页面 | 可配置组件 | 通用设备卡片 |
| 维护成本 | 需改代码 | 改配置即可 | 改视图定义 |
| 推荐使用 | 专用面板 | 低代码平台 | 设备列表 |


---

## 8. 实战案例：设备卡片与数据视图绑定

本章节通过一个完整的案例，演示如何在"组件管理"中注册设备卡片组件，并在"数据视图管理"中创建对应的视图进行关联。

### 8.1 案例概述

```
┌─────────────────────────────────────────────────────────────────────┐
│                        案例流程                                      │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Step 1: 组件管理                    Step 2: 数据视图管理            │
│  ┌─────────────────────┐            ┌─────────────────────┐        │
│  │ 注册"设备卡片"组件   │            │ 创建"设备卡片视图"  │        │
│  │ - 定义可绑定属性     │ ────────▶ │ - 配置字段映射      │        │
│  │ - 设置默认配置       │            │ - 关联设备分类      │        │
│  └─────────────────────┘            └─────────────────────┘        │
│                                              │                      │
│                                              ▼                      │
│                                     Step 3: 组件绑定配置            │
│                                     ┌─────────────────────┐        │
│                                     │ 在视图中配置组件绑定 │        │
│                                     │ - 选择目标组件      │        │
│                                     │ - 配置字段映射      │        │
│                                     └─────────────────────┘        │
│                                              │                      │
│                                              ▼                      │
│                                     Step 4: 页面使用               │
│                                     ┌─────────────────────┐        │
│                                     │ 设备列表页面自动    │        │
│                                     │ 使用绑定的视图渲染  │        │
│                                     └─────────────────────┘        │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

### 8.2 数据模型扩展

#### 8.2.1 组件注册表 (t_ui_component)

```sql
-- 新增：UI组件注册表
CREATE TABLE IF NOT EXISTS "t_ui_component" (
    "id" SERIAL PRIMARY KEY,
    "component_code" VARCHAR(50) UNIQUE NOT NULL,
    "component_name" VARCHAR(100) NOT NULL,
    "component_type" VARCHAR(50) NOT NULL,  -- card | chart | table | form
    "description" TEXT,
    "vue_component" VARCHAR(200),           -- Vue组件路径
    "bindable_props" JSONB DEFAULT '[]',    -- 可绑定的属性列表
    "default_config" JSONB DEFAULT '{}',    -- 默认配置
    "icon" VARCHAR(100),
    "is_active" BOOLEAN DEFAULT TRUE,
    "created_at" TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- 示例数据：设备卡片组件
INSERT INTO "t_ui_component" (component_code, component_name, component_type, description, vue_component, bindable_props, default_config, icon) VALUES
('device_card_v2', '设备卡片V2', 'card', '支持数据视图绑定的增强版设备卡片', 
 '@/components/card/DeviceCardV2.vue',
 '[
   {"name": "device_name", "label": "设备名称", "type": "string", "required": true},
   {"name": "device_code", "label": "设备编码", "type": "string", "required": true},
   {"name": "device_status", "label": "设备状态", "type": "status"},
   {"name": "current", "label": "电流", "type": "number", "unit": "A"},
   {"name": "voltage", "label": "电压", "type": "number", "unit": "V"},
   {"name": "temperature", "label": "温度", "type": "number", "unit": "°C"},
   {"name": "health_score", "label": "健康度", "type": "percentage"},
   {"name": "last_maintenance", "label": "上次维护", "type": "datetime"},
   {"name": "alarm_count", "label": "报警次数", "type": "number"}
 ]',
 '{"refreshInterval": 5, "showActions": true}',
 'material-symbols:credit-card'
);
```

#### 8.2.2 数据视图扩展：组件绑定配置

```sql
-- 在 t_data_view 表中添加组件绑定字段
ALTER TABLE "t_data_view" ADD COLUMN IF NOT EXISTS "component_bindings" JSONB DEFAULT '[]';

-- component_bindings 结构示例:
-- [
--   {
--     "component_code": "device_card_v2",
--     "is_default": true,
--     "field_mappings": [
--       {"component_prop": "current", "view_field": "welding_current"},
--       {"component_prop": "voltage", "view_field": "welding_voltage"},
--       {"component_prop": "health_score", "view_field": "health_score"}
--     ]
--   }
-- ]
```

### 8.3 Step 1: 在组件管理中注册设备卡片

#### 8.3.1 组件注册 API

```python
# app/api/v2/ui_component/views.py

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/ui-components", tags=["UI组件管理"])

class BindableProp(BaseModel):
    name: str
    label: str
    type: str  # string | number | status | datetime | percentage
    unit: Optional[str] = None
    required: bool = False

class ComponentCreate(BaseModel):
    component_code: str
    component_name: str
    component_type: str
    description: Optional[str] = None
    vue_component: str
    bindable_props: List[BindableProp] = []
    default_config: dict = {}
    icon: Optional[str] = None

@router.post("")
async def create_component(data: ComponentCreate):
    """注册UI组件"""
    # 检查编码是否已存在
    existing = await UIComponent.filter(component_code=data.component_code).first()
    if existing:
        raise HTTPException(400, f"组件编码已存在: {data.component_code}")
    
    component = await UIComponent.create(**data.dict())
    return {"success": True, "data": component}

@router.get("")
async def list_components(component_type: Optional[str] = None):
    """获取组件列表"""
    query = UIComponent.filter(is_active=True)
    if component_type:
        query = query.filter(component_type=component_type)
    
    components = await query.all()
    return {"success": True, "data": components}

@router.get("/{component_code}")
async def get_component(component_code: str):
    """获取组件详情"""
    component = await UIComponent.filter(component_code=component_code).first()
    if not component:
        raise HTTPException(404, f"组件不存在: {component_code}")
    return {"success": True, "data": component}
```

#### 8.3.2 组件管理界面扩展

```vue
<!-- web/src/views/system/components/ComponentRegistry.vue -->
<template>
  <n-card title="组件注册">
    <n-form ref="formRef" :model="formData" :rules="rules" label-placement="left" label-width="100px">
      <n-grid :cols="2" :x-gap="24">
        <n-gi>
          <n-form-item label="组件编码" path="component_code">
            <n-input v-model:value="formData.component_code" placeholder="如: device_card_v2" />
          </n-form-item>
        </n-gi>
        <n-gi>
          <n-form-item label="组件名称" path="component_name">
            <n-input v-model:value="formData.component_name" placeholder="如: 设备卡片V2" />
          </n-form-item>
        </n-gi>
        <n-gi>
          <n-form-item label="组件类型" path="component_type">
            <n-select v-model:value="formData.component_type" :options="typeOptions" />
          </n-form-item>
        </n-gi>
        <n-gi>
          <n-form-item label="Vue组件" path="vue_component">
            <n-input v-model:value="formData.vue_component" placeholder="@/components/card/DeviceCardV2.vue" />
          </n-form-item>
        </n-gi>
      </n-grid>
      
      <!-- 可绑定属性配置 -->
      <n-divider>可绑定属性</n-divider>
      <BindablePropsEditor v-model:value="formData.bindable_props" />
    </n-form>
  </n-card>
</template>
```

### 8.4 Step 2: 创建设备卡片数据视图

#### 8.4.1 焊机设备卡片视图配置

```json
{
  "view_name": "焊机设备卡片视图",
  "view_code": "welding_device_card_view",
  "description": "用于焊机设备卡片展示的数据视图，包含实时数据和统计信息",
  "device_type_code": "welding",
  "view_type": "composite",
  "cache_enabled": true,
  "cache_ttl": 5,
  "field_mappings": [
    {
      "field_name": "welding_current",
      "field_alias": "焊接电流",
      "field_type": "float",
      "data_source": "tdengine",
      "source_table": "st_welding",
      "source_field": "current",
      "sort_order": 1
    },
    {
      "field_name": "welding_voltage",
      "field_alias": "焊接电压",
      "field_type": "float",
      "data_source": "tdengine",
      "source_table": "st_welding",
      "source_field": "voltage",
      "sort_order": 2
    },
    {
      "field_name": "temperature",
      "field_alias": "设备温度",
      "field_type": "float",
      "data_source": "tdengine",
      "source_table": "st_welding",
      "source_field": "temperature",
      "sort_order": 3
    },
    {
      "field_name": "last_maintenance",
      "field_alias": "上次维护",
      "field_type": "datetime",
      "data_source": "postgresql",
      "source_table": "t_device_repair_record",
      "source_field": "repair_date",
      "join_condition": "device_code = :device_code ORDER BY repair_date DESC LIMIT 1",
      "sort_order": 4
    },
    {
      "field_name": "alarm_count_30d",
      "field_alias": "近30天报警",
      "field_type": "integer",
      "data_source": "postgresql",
      "source_table": "t_device_alarm_history",
      "source_field": "COUNT(*)",
      "join_condition": "device_code = :device_code AND alarm_time > NOW() - INTERVAL '30 days'",
      "sort_order": 5
    },
    {
      "field_name": "health_score",
      "field_alias": "健康度",
      "field_type": "percentage",
      "data_source": "computed",
      "compute_expression": "max(0, 100 - alarm_count_30d * 2 - (temperature > 80 ? 10 : 0))",
      "compute_dependencies": ["alarm_count_30d", "temperature"],
      "sort_order": 6
    }
  ],
  "component_bindings": [
    {
      "component_code": "device_card_v2",
      "is_default": true,
      "field_mappings": [
        {"component_prop": "current", "view_field": "welding_current"},
        {"component_prop": "voltage", "view_field": "welding_voltage"},
        {"component_prop": "temperature", "view_field": "temperature"},
        {"component_prop": "health_score", "view_field": "health_score"},
        {"component_prop": "last_maintenance", "view_field": "last_maintenance"},
        {"component_prop": "alarm_count", "view_field": "alarm_count_30d"}
      ]
    }
  ]
}
```

### 8.5 Step 3: 数据视图管理界面增加组件绑定

#### 8.5.1 组件绑定编辑器

```vue
<!-- web/src/views/metadata/data-views/components/ComponentBindingEditor.vue -->
<template>
  <div class="component-binding-editor">
    <n-card v-for="(binding, index) in bindings" :key="index" size="small" class="binding-card">
      <template #header>
        <n-space align="center">
          <n-icon :component="WidgetsOutlined" />
          <span>{{ getComponentName(binding.component_code) }}</span>
          <n-tag v-if="binding.is_default" type="success" size="small">默认</n-tag>
        </n-space>
      </template>
      <template #header-extra>
        <n-space>
          <n-button size="small" @click="setDefault(index)" :disabled="binding.is_default">
            设为默认
          </n-button>
          <n-button size="small" type="error" @click="removeBinding(index)">
            移除
          </n-button>
        </n-space>
      </template>
      
      <!-- 字段映射表格 -->
      <n-data-table
        :columns="mappingColumns"
        :data="binding.field_mappings"
        size="small"
        :pagination="false"
      />
      
      <n-button dashed block class="mt-2" @click="addFieldMapping(index)">
        + 添加字段映射
      </n-button>
    </n-card>
    
    <!-- 添加组件绑定 -->
    <n-card size="small" class="add-binding-card">
      <n-space>
        <n-select
          v-model:value="newComponentCode"
          :options="availableComponents"
          placeholder="选择要绑定的组件"
          style="width: 250px"
        />
        <n-button type="primary" @click="addBinding" :disabled="!newComponentCode">
          添加组件绑定
        </n-button>
      </n-space>
    </n-card>
  </div>
</template>

<script setup>
import { ref, computed, h } from 'vue'
import { NSelect, NButton, NTag } from 'naive-ui'
import { WidgetsOutlined } from '@vicons/material'

const props = defineProps({
  value: { type: Array, default: () => [] },
  viewFields: { type: Array, default: () => [] },  // 视图字段列表
  components: { type: Array, default: () => [] }   // 可用组件列表
})

const emit = defineEmits(['update:value'])

const bindings = computed({
  get: () => props.value,
  set: (val) => emit('update:value', val)
})

const newComponentCode = ref(null)

// 可用组件选项（排除已绑定的）
const availableComponents = computed(() => {
  const boundCodes = bindings.value.map(b => b.component_code)
  return props.components
    .filter(c => !boundCodes.includes(c.component_code))
    .map(c => ({
      label: `${c.component_name} (${c.component_code})`,
      value: c.component_code
    }))
})

// 字段映射表格列
const mappingColumns = computed(() => [
  {
    title: '组件属性',
    key: 'component_prop',
    render: (row, rowIndex, bindingIndex) => h(NSelect, {
      value: row.component_prop,
      options: getComponentProps(bindings.value[bindingIndex]?.component_code),
      size: 'small',
      onUpdateValue: (val) => updateMapping(bindingIndex, rowIndex, 'component_prop', val)
    })
  },
  {
    title: '视图字段',
    key: 'view_field',
    render: (row, rowIndex, bindingIndex) => h(NSelect, {
      value: row.view_field,
      options: props.viewFields.map(f => ({ label: f.field_alias || f.field_name, value: f.field_name })),
      size: 'small',
      onUpdateValue: (val) => updateMapping(bindingIndex, rowIndex, 'view_field', val)
    })
  },
  {
    title: '操作',
    key: 'actions',
    width: 80,
    render: (row, rowIndex, bindingIndex) => h(NButton, {
      size: 'small',
      type: 'error',
      text: true,
      onClick: () => removeFieldMapping(bindingIndex, rowIndex)
    }, { default: () => '删除' })
  }
])

function getComponentName(code) {
  return props.components.find(c => c.component_code === code)?.component_name || code
}

function getComponentProps(code) {
  const comp = props.components.find(c => c.component_code === code)
  return comp?.bindable_props?.map(p => ({
    label: `${p.label} (${p.name})`,
    value: p.name
  })) || []
}

function addBinding() {
  if (!newComponentCode.value) return
  
  const newBindings = [...bindings.value, {
    component_code: newComponentCode.value,
    is_default: bindings.value.length === 0,
    field_mappings: []
  }]
  
  emit('update:value', newBindings)
  newComponentCode.value = null
}

function removeBinding(index) {
  const newBindings = bindings.value.filter((_, i) => i !== index)
  emit('update:value', newBindings)
}

function setDefault(index) {
  const newBindings = bindings.value.map((b, i) => ({
    ...b,
    is_default: i === index
  }))
  emit('update:value', newBindings)
}

function addFieldMapping(bindingIndex) {
  const newBindings = [...bindings.value]
  newBindings[bindingIndex].field_mappings.push({
    component_prop: null,
    view_field: null
  })
  emit('update:value', newBindings)
}

function removeFieldMapping(bindingIndex, mappingIndex) {
  const newBindings = [...bindings.value]
  newBindings[bindingIndex].field_mappings.splice(mappingIndex, 1)
  emit('update:value', newBindings)
}

function updateMapping(bindingIndex, mappingIndex, key, value) {
  const newBindings = [...bindings.value]
  newBindings[bindingIndex].field_mappings[mappingIndex][key] = value
  emit('update:value', newBindings)
}
</script>

<style scoped>
.binding-card {
  margin-bottom: 16px;
}
.add-binding-card {
  border-style: dashed;
}
.mt-2 {
  margin-top: 8px;
}
</style>
```

### 8.6 Step 4: 设备列表页面集成

#### 8.6.1 修改设备基础信息页面

```vue
<!-- web/src/views/device/baseinfo/index.vue 卡片视图部分修改 -->
<template>
  <!-- ... 其他代码 ... -->
  
  <!-- 卡片视图 - 使用 DeviceCardV2 -->
  <div v-if="viewMode === 'card'" class="card-container">
    <div class="device-grid">
      <DeviceCardV2
        v-for="device in cardData"
        :key="device.id"
        :device="device"
        :data-view-config="{
          dataSourceType: 'auto',
          refreshInterval: 5,
        }"
        @click="handleEdit"
        @view-details="handleViewDetails"
        @view-data="handleViewData"
      />
    </div>
  </div>
</template>

<script setup>
import { DeviceCardV2 } from '@/components/card'
// ... 其他导入和逻辑
</script>
```

### 8.7 完整工作流程

```
用户操作流程:

1. 【高级设置 → 组件管理】
   └── 查看已注册的 "设备卡片V2" 组件
   └── 确认可绑定属性: current, voltage, temperature, health_score 等

2. 【元数据管理 → 数据视图管理】
   └── 点击"新建视图"
   └── 填写基本信息:
       - 视图名称: 焊机设备卡片视图
       - 视图编码: welding_device_card_view
       - 设备分类: welding (焊机)
       - 视图类型: composite (组合视图)
   └── 配置字段映射:
       - welding_current ← TDengine.st_welding.current
       - welding_voltage ← TDengine.st_welding.voltage
       - temperature ← TDengine.st_welding.temperature
       - last_maintenance ← PostgreSQL.t_device_repair_record.repair_date
       - alarm_count_30d ← PostgreSQL.t_device_alarm_history.COUNT(*)
       - health_score ← 计算字段
   └── 配置组件绑定:
       - 选择组件: 设备卡片V2
       - 映射字段: current ← welding_current, voltage ← welding_voltage ...
   └── 保存视图

3. 【设备管理 → 设备基础信息】
   └── 切换到卡片视图
   └── 焊机设备卡片自动使用 welding_device_card_view 视图
   └── 显示实时电流、电压、温度、健康度等数据
   └── 数据每5秒自动刷新

4. 【效果验证】
   └── 卡片显示跨数据源的综合数据
   └── TDengine 实时数据 + PostgreSQL 统计数据 + 计算字段
   └── 无需修改前端代码，通过配置即可调整显示内容
```

### 8.8 案例总结

通过本案例，我们实现了：

1. **组件注册机制** - 在组件管理中注册可配置的UI组件，定义其可绑定属性
2. **数据视图配置** - 在数据视图管理中创建跨数据源的视图，配置字段映射
3. **组件绑定配置** - 在数据视图中配置与UI组件的绑定关系
4. **自动绑定机制** - 页面组件根据设备分类自动匹配对应的数据视图
5. **零代码调整** - 通过配置即可调整卡片显示的数据内容，无需修改前端代码

这种设计模式的优势：
- **解耦** - UI组件与数据源完全解耦
- **灵活** - 通过配置即可调整数据展示
- **可扩展** - 新增设备类型只需配置新视图
- **可维护** - 数据逻辑集中在数据视图层管理


### 8.9 实际集成完成记录

#### 8.9.1 已完成的集成工作

**日期**: 2026-01-08

**集成内容**: 将 `DeviceInfoCard` 组件集成到设备基础信息管理页面

**修改的文件**:

1. `web/src/views/device/baseinfo/index.vue`
   - 导入 `DeviceInfoCard` 组件
   - 添加 `enableDataView` 配置变量（默认为 `false`，可通过配置开启）
   - 将卡片视图中的内联模板替换为 `DeviceInfoCard` 组件
   - 保持原有样式和功能不变

2. `web/src/components/card/DeviceInfoCard.vue`
   - 修复 `require` 语法为 ES Module 动态导入
   - 支持数据视图模式和传统模式的切换

**集成代码示例**:

```vue
<!-- 卡片视图部分 -->
<div class="device-grid grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 2xl:grid-cols-6 gap-4">
  <DeviceInfoCard
    v-for="device in (data as DeviceInfo[])"
    :key="device.id"
    :device="device"
    :use-data-view="enableDataView"
    :get-device-type-name="getDeviceTypeName"
    :get-device-type-icon="getDeviceTypeIcon"
    @click="handleEdit(device)"
    @edit="handleEdit"
    @delete="(d) => handleDelete([d.id])"
    @view-data="(d) => router.push({ path: '/data-model/preview', query: { device_code: d.device_code, device_name: d.device_name, device_type: d.device_type } })"
    @view-repair="handleViewRepairRecords"
  />
</div>
```

**配置说明**:

- `enableDataView` 默认为 `false`，保持现有功能不变
- 设置为 `true` 后，卡片将通过数据视图获取扩展数据（如上次维修日期、报警次数等）
- 数据视图需要在"数据视图管理"页面预先配置

**后续步骤**:

1. 在数据视图管理页面创建"设备信息卡片视图"
2. 配置字段映射（关联 PostgreSQL 跨表查询）
3. 将 `enableDataView` 设置为 `true` 启用数据视图模式
4. 验证卡片显示扩展数据

