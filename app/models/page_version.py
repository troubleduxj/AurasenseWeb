"""
页面版本管理模型
用于存储页面配置的历史版本，支持版本对比和回滚
"""
from tortoise import fields, models


class PageVersion(models.Model):
    """页面版本历史模型"""
    id = fields.IntField(pk=True)
    page_id = fields.IntField(description="关联的页面配置ID")
    version = fields.IntField(description="版本号")
    version_tag = fields.CharField(max_length=50, null=True, description="版本标签，如 v1.0.0")
    version_name = fields.CharField(max_length=100, null=True, description="版本名称")
    description = fields.CharField(max_length=500, null=True, description="版本描述/备注")
    
    # 快照数据
    page_name = fields.CharField(max_length=100, description="页面名称快照")
    layout_type = fields.CharField(max_length=20, description="布局类型快照")
    layout_mode = fields.CharField(max_length=20, description="布局模式快照")
    layout_config = fields.JSONField(default=dict, description="布局配置快照")
    free_layout_config = fields.JSONField(default=dict, description="自由布局配置快照")
    
    # 版本元数据
    is_published = fields.BooleanField(default=False, description="是否为发布版本")
    is_auto_save = fields.BooleanField(default=False, description="是否为自动保存的草稿")
    change_summary = fields.JSONField(default=list, description="变更摘要列表")
    
    # 操作信息
    created_by = fields.CharField(max_length=50, null=True, description="创建人")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    
    class Meta:
        table = "t_page_version"
        table_description = "页面版本历史表"
        indexes = [
            ("page_id", "version"),
            ("page_id", "created_at"),
        ]
        ordering = ["-version"]

    def __str__(self):
        return f"Page {self.page_id} - v{self.version}"


class PageVersionDiff(models.Model):
    """页面版本差异记录"""
    id = fields.IntField(pk=True)
    page_id = fields.IntField(description="关联的页面配置ID")
    from_version = fields.IntField(description="源版本号")
    to_version = fields.IntField(description="目标版本号")
    diff_data = fields.JSONField(default=dict, description="差异数据JSON")
    diff_summary = fields.CharField(max_length=500, null=True, description="差异摘要")
    created_at = fields.DatetimeField(auto_now_add=True, description="创建时间")
    
    class Meta:
        table = "t_page_version_diff"
        table_description = "页面版本差异表"
        indexes = [
            ("page_id", "from_version", "to_version"),
        ]

    def __str__(self):
        return f"Page {self.page_id}: v{self.from_version} -> v{self.to_version}"
