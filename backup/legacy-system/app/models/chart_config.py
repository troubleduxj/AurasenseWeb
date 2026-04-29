"""
图表配置模型 - 用于定义图表可视化配置

支持多种图表类型的元数据配置，包括：
- 轴配置（X轴、Y轴）
- 系列配置
- 阈值线配置
- 图例和提示框配置
- 数据刷新配置
"""

from tortoise import fields
from .base import BaseModel, TimestampMixin


class ChartConfig(TimestampMixin, BaseModel):
    """
    图表配置表
    
    用于定义图表的可视化配置，支持：
    - 多种图表类型：line, bar, pie, gauge, scatter, heatmap
    - 关联数据视图获取数据
    - 自定义轴配置和系列配置
    - 阈值线显示告警参考
    - 自动刷新配置
    """
    
    # 基础信息
    chart_code = fields.CharField(
        max_length=50, 
        unique=True, 
        index=True, 
        description="图表编码（唯一标识）"
    )
    chart_name = fields.CharField(max_length=100, description="图表名称")
    description = fields.TextField(null=True, description="图表描述")
    
    # 图表类型
    chart_type = fields.CharField(
        max_length=20,
        description="图表类型: line/bar/pie/gauge/scatter/heatmap"
    )
    
    # 关联数据视图
    data_view_code = fields.CharField(
        max_length=50, 
        index=True, 
        description="关联数据视图编码"
    )
    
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
    default_time_range = fields.CharField(
        max_length=20, 
        null=True, 
        description="默认时间范围"
    )
    default_interval = fields.CharField(
        max_length=20, 
        null=True, 
        description="默认聚合间隔"
    )
    refresh_interval = fields.IntField(
        default=0, 
        description="刷新间隔(秒)，0表示不自动刷新"
    )
    
    # 状态
    is_active = fields.BooleanField(default=True, index=True, description="是否激活")
    
    # 审计字段
    created_by = fields.IntField(null=True, description="创建人ID")
    updated_by = fields.IntField(null=True, description="更新人ID")
    
    class Meta:
        table = "t_chart_config"
        table_description = "图表配置表"
    
    def __str__(self):
        return f"ChartConfig({self.chart_code}: {self.chart_name})"
