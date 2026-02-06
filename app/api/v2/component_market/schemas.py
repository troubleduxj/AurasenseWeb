# -*- coding: utf-8 -*-
"""
组件市场 API Schemas
"""

from typing import Optional, List, Any
from pydantic import BaseModel, Field
from decimal import Decimal


class ComponentConfigSchema(BaseModel):
    """组件配置"""
    vue_component: str = Field(..., description="Vue组件路径")
    props: dict = Field(default_factory=dict, description="组件属性定义")
    events: List[str] = Field(default_factory=list, description="组件事件列表")
    slots: List[str] = Field(default_factory=list, description="组件插槽列表")


class MarketComponentCreate(BaseModel):
    """创建市场组件请求"""
    name: str = Field(..., description="组件名称", max_length=100)
    code: str = Field(..., description="组件编码", max_length=50)
    category: str = Field(..., description="组件分类", max_length=50)
    description: Optional[str] = Field(None, description="组件描述")
    version: str = Field("1.0.0", description="版本号", max_length=20)
    changelog: Optional[str] = Field(None, description="更新日志")
    thumbnail: Optional[str] = Field(None, description="缩略图URL", max_length=500)
    preview_images: List[str] = Field(default_factory=list, description="预览图片列表")
    tags: List[str] = Field(default_factory=list, description="标签列表")
    component_config: dict = Field(default_factory=dict, description="组件配置")
    dependencies: List[str] = Field(default_factory=list, description="依赖列表")
    author: Optional[str] = Field(None, description="作者名称", max_length=100)
    author_url: Optional[str] = Field(None, description="作者主页", max_length=255)
    is_official: bool = Field(False, description="是否官方组件")


class MarketComponentUpdate(BaseModel):
    """更新市场组件请求"""
    name: Optional[str] = Field(None, max_length=100)
    category: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None
    version: Optional[str] = Field(None, max_length=20)
    changelog: Optional[str] = None
    thumbnail: Optional[str] = Field(None, max_length=500)
    preview_images: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    component_config: Optional[dict] = None
    dependencies: Optional[List[str]] = None
    author: Optional[str] = Field(None, max_length=100)
    author_url: Optional[str] = Field(None, max_length=255)
    is_official: Optional[bool] = None
    status: Optional[str] = Field(None, description="状态: pending/active/deprecated")


class ComponentRatingRequest(BaseModel):
    """组件评分请求"""
    rating: float = Field(..., ge=0, le=5, description="评分 0-5")


class MarketComponentResponse(BaseModel):
    """市场组件响应"""
    id: int
    name: str
    code: str
    category: str
    description: Optional[str]
    version: str
    changelog: Optional[str]
    thumbnail: Optional[str]
    preview_images: List[str]
    tags: List[str]
    component_config: dict
    dependencies: List[str]
    author: Optional[str]
    author_url: Optional[str]
    downloads: int
    rating: float
    rating_count: int
    is_official: bool
    status: str
    created_at: Optional[str]
    updated_at: Optional[str]
    is_installed: bool = False  # 当前用户是否已安装


class InstalledComponentResponse(BaseModel):
    """已安装组件响应"""
    id: int
    component_id: int
    component_code: str
    component_name: str
    installed_version: str
    is_active: bool
    installed_at: Optional[str]
    has_update: bool = False  # 是否有更新
    latest_version: Optional[str] = None
