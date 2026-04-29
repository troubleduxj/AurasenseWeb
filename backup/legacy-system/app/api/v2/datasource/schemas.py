"""
数据源管理 Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class ConnectionConfig(BaseModel):
    """连接配置"""
    host: str = Field(..., description="主机地址")
    port: int = Field(..., description="端口")
    database: Optional[str] = Field(None, description="数据库名")
    username: Optional[str] = Field(None, description="用户名")
    password: Optional[str] = Field(None, description="密码")
    extra_params: Optional[Dict[str, Any]] = Field(None, description="额外参数")


class DatasourceCreate(BaseModel):
    """创建数据源"""
    name: str = Field(..., min_length=1, max_length=100, description="数据源名称")
    datasource_type: str = Field(..., description="数据源类型")
    connection_config: ConnectionConfig = Field(..., description="连接配置")
    description: Optional[str] = Field(None, description="描述")
    is_active: bool = Field(True, description="是否激活")
    order_num: int = Field(0, description="排序号")


class DatasourceUpdate(BaseModel):
    """更新数据源"""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="数据源名称")
    connection_config: Optional[ConnectionConfig] = Field(None, description="连接配置")
    description: Optional[str] = Field(None, description="描述")
    is_active: Optional[bool] = Field(None, description="是否激活")
    order_num: Optional[int] = Field(None, description="排序号")


class DatasourceResponse(BaseModel):
    """数据源响应"""
    id: int
    datasource_code: str
    name: str
    datasource_type: str
    connection_config: Dict[str, Any]
    status: str
    last_connected_at: Optional[datetime]
    last_error: Optional[str]
    description: Optional[str]
    is_active: bool
    order_num: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TableInfo(BaseModel):
    """表信息"""
    name: str = Field(..., description="表名")
    type: str = Field(..., description="表类型")
    rows: Optional[int] = Field(None, description="行数")
    comment: Optional[str] = Field(None, description="注释")


class TreeNodeInfo(BaseModel):
    """树节点信息"""
    key: str = Field(..., description="节点key")
    label: str = Field(..., description="节点标签")
    type: str = Field(..., description="节点类型: datasource, stable, table, database")
    is_leaf: bool = Field(False, description="是否叶子节点")
    children: Optional[List["TreeNodeInfo"]] = Field(None, description="子节点")
    extra: Optional[Dict[str, Any]] = Field(None, description="额外信息")


class TestConnectionResult(BaseModel):
    """测试连接结果"""
    success: bool
    message: str
    latency_ms: Optional[float] = None
