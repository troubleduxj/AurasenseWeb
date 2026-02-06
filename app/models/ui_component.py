"""
UI组件注册模型

用于管理可与数据视图绑定的UI组件
"""

from tortoise import fields
from .base import BaseModel, TimestampMixin


class UIComponent(TimestampMixin, BaseModel):
    """
    UI组件注册表
    
    用于注册可与数据视图绑定的前端组件
    """
    
    # 基础信息
    component_code = fields.CharField(max_length=50, unique=True, index=True, description="组件编码（唯一标识）")
    component_name = fields.CharField(max_length=100, description="组件名称")
    component_type = fields.CharField(max_length=50, description="组件类型: card/chart/table/form/custom")
    description = fields.TextField(null=True, description="组件描述")
    
    # Vue组件信息
    vue_component = fields.CharField(max_length=200, null=True, description="Vue组件路径")
    
    # 可绑定属性配置
    bindable_props = fields.JSONField(
        default=list,
        description="可绑定的属性列表: [{name, label, type, unit, required}]"
    )
    
    # 默认配置
    default_config = fields.JSONField(
        default=dict,
        description="默认配置: {refreshInterval, showActions, ...}"
    )
    
    # 显示配置
    icon = fields.CharField(max_length=100, null=True, description="组件图标")
    preview_image = fields.CharField(max_length=255, null=True, description="预览图片URL")
    
    # 状态
    is_active = fields.BooleanField(default=True, index=True, description="是否激活")
    is_system = fields.BooleanField(default=False, description="是否系统内置")
    
    # 使用统计
    usage_count = fields.IntField(default=0, description="使用次数")
    
    # 审计字段
    created_by = fields.IntField(null=True, description="创建人ID")
    updated_by = fields.IntField(null=True, description="更新人ID")
    
    class Meta:
        table = "t_ui_component"
        table_description = "UI组件注册表"
        ordering = ["-created_at"]
        app = "models"
    
    def __str__(self):
        return f"UIComponent({self.component_code}: {self.component_name})"
