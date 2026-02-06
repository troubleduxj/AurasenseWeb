from tortoise import fields, models

class PageConfig(models.Model):
    """页面配置模型"""
    id = fields.IntField(pk=True)
    page_code = fields.CharField(max_length=50, unique=True, description="页面编码")
    page_name = fields.CharField(max_length=100, description="页面名称")
    description = fields.CharField(max_length=500, null=True, description="页面描述")
    layout_type = fields.CharField(max_length=20, default="grid", description="布局类型: grid, flex, custom")
    layout_mode = fields.CharField(max_length=20, default="grid", description="布局模式: grid(栅格布局), free(自由布局)")
    layout_config = fields.JSONField(default=dict, description="布局配置JSON")
    free_layout_config = fields.JSONField(default=dict, description="自由布局配置JSON，包含组件位置、尺寸、层级等信息")
    is_active = fields.BooleanField(default=True, description="是否启用")
    is_system = fields.BooleanField(default=False, description="是否系统内置")
    
    # 发布相关字段
    is_published = fields.BooleanField(default=False, description="是否已发布")
    route_path = fields.CharField(max_length=200, null=True, description="路由路径")
    menu_id = fields.BigIntField(null=True, description="所属菜单ID")
    published_at = fields.DatetimeField(null=True, description="发布时间")
    published_version = fields.IntField(default=0, description="发布版本")
    
    # 版本管理字段
    current_version = fields.IntField(default=1, description="当前版本号")
    draft_config = fields.JSONField(null=True, description="草稿配置，用于自动保存")
    last_auto_save_at = fields.DatetimeField(null=True, description="最后自动保存时间")
    
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    updated_at = fields.DatetimeField(auto_now=True, description="更新时间")
    
    class Meta:
        table = "t_page_config"
        table_description = "页面配置表"

    def __str__(self):
        return f"{self.page_name} ({self.page_code})"
