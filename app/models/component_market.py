# -*- coding: utf-8 -*-
"""
组件市场模型

用于管理组件市场中的组件和用户安装记录
"""

from tortoise import fields
from .base import BaseModel, TimestampMixin


class MarketComponent(TimestampMixin, BaseModel):
    """
    组件市场 - 组件表
    
    存储可供安装的组件信息
    """
    
    # 基础信息
    name = fields.CharField(max_length=100, description="组件名称")
    code = fields.CharField(max_length=50, unique=True, index=True, description="组件编码（唯一标识）")
    category = fields.CharField(max_length=50, index=True, description="组件分类: chart/form/table/media/layout/business")
    description = fields.TextField(null=True, description="组件描述")
    
    # 版本信息
    version = fields.CharField(max_length=20, description="当前版本")
    changelog = fields.TextField(null=True, description="版本更新日志")
    
    # 展示信息
    thumbnail = fields.CharField(max_length=500, null=True, description="缩略图URL")
    preview_images = fields.JSONField(default=list, description="预览图片列表")
    tags = fields.JSONField(default=list, description="标签列表")
    
    # 组件配置
    component_config = fields.JSONField(default=dict, description="组件配置: {vueComponent, props, events, slots}")
    dependencies = fields.JSONField(default=list, description="依赖列表")
    
    # 作者信息
    author = fields.CharField(max_length=100, null=True, description="作者名称")
    author_url = fields.CharField(max_length=255, null=True, description="作者主页")
    
    # 统计信息
    downloads = fields.IntField(default=0, description="下载次数")
    rating = fields.DecimalField(max_digits=2, decimal_places=1, default=0, description="评分 0-5")
    rating_count = fields.IntField(default=0, description="评分人数")
    
    # 状态
    is_official = fields.BooleanField(default=False, index=True, description="是否官方组件")
    status = fields.CharField(max_length=20, default="active", index=True, description="状态: pending/active/deprecated")
    
    # 审计字段
    created_by = fields.IntField(null=True, description="创建人ID")
    reviewed_by = fields.IntField(null=True, description="审核人ID")
    reviewed_at = fields.DatetimeField(null=True, description="审核时间")
    
    class Meta:
        table = "t_market_component"
        table_description = "组件市场 - 组件表"
        ordering = ["-downloads", "-created_at"]
        app = "models"
    
    def __str__(self):
        return f"MarketComponent({self.code}: {self.name} v{self.version})"


class InstalledComponent(TimestampMixin, BaseModel):
    """
    组件市场 - 已安装组件表
    
    记录用户安装的组件
    """
    
    # 关联信息
    component = fields.ForeignKeyField(
        "models.MarketComponent",
        related_name="installations",
        on_delete=fields.CASCADE,
        description="关联的市场组件"
    )
    user_id = fields.IntField(index=True, description="安装用户ID")
    
    # 版本信息
    installed_version = fields.CharField(max_length=20, description="安装的版本")
    
    # 状态
    is_active = fields.BooleanField(default=True, description="是否启用")
    
    class Meta:
        table = "t_installed_component"
        table_description = "组件市场 - 已安装组件表"
        ordering = ["-created_at"]
        unique_together = [("component", "user_id")]
        app = "models"
    
    def __str__(self):
        return f"InstalledComponent(user={self.user_id}, component={self.component_id})"
