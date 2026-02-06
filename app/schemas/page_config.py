from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime

class PageConfigCreate(BaseModel):
    """创建页面配置请求"""
    page_code: str = Field(..., max_length=50, description="页面编码")
    page_name: str = Field(..., max_length=100, description="页面名称")
    description: Optional[str] = Field(None, max_length=500, description="页面描述")
    layout_type: str = Field("grid", max_length=20, description="布局类型")
    layout_mode: str = Field("grid", max_length=20, description="布局模式: grid(栅格布局), free(自由布局)")
    layout_config: Dict[str, Any] = Field(default_factory=dict, description="布局配置")
    free_layout_config: Dict[str, Any] = Field(default_factory=dict, description="自由布局配置")
    is_active: bool = Field(True, description="是否启用")
    is_system: bool = Field(False, description="是否系统内置")

class PageConfigUpdate(BaseModel):
    """更新页面配置请求"""
    page_name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    layout_type: Optional[str] = Field(None, max_length=20)
    layout_mode: Optional[str] = Field(None, max_length=20, description="布局模式: grid(栅格布局), free(自由布局)")
    layout_config: Optional[Dict[str, Any]] = None
    free_layout_config: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class PageConfigResponse(BaseModel):
    """页面配置响应"""
    id: int
    page_code: str
    page_name: str
    description: Optional[str]
    layout_type: str
    layout_mode: str = "grid"
    layout_config: Dict[str, Any]
    free_layout_config: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool
    is_system: bool
    # 发布相关字段
    is_published: bool = False
    route_path: Optional[str] = None
    menu_id: Optional[int] = None
    published_at: Optional[datetime] = None
    published_version: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
