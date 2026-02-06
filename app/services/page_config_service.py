from typing import List, Optional, Tuple
from tortoise.expressions import Q
from app.models.page_config import PageConfig
from app.schemas.page_config import PageConfigCreate, PageConfigUpdate
from app.core.exceptions import APIException

class PageConfigService:
    @staticmethod
    async def create_page(data: PageConfigCreate) -> PageConfig:
        # 检查 page_code 是否存在
        if await PageConfig.filter(page_code=data.page_code).exists():
            raise APIException(400, f"页面编码 {data.page_code} 已存在")
        
        page = await PageConfig.create(**data.model_dump())
        return page

    @staticmethod
    async def update_page(page_id: int, data: PageConfigUpdate) -> PageConfig:
        page = await PageConfig.filter(id=page_id).first()
        if not page:
            raise APIException(404, "页面配置不存在")
        
        # 系统内置页面保护
        if page.is_system and data.is_active is False:
             # 通常系统页面不允许禁用，视需求而定，这里先允许修改其他属性
             pass

        update_data = data.model_dump(exclude_unset=True)
        if not update_data:
            return page

        await page.update_from_dict(update_data)
        await page.save()
        return page

    @staticmethod
    async def get_page(page_id: int) -> PageConfig:
        page = await PageConfig.filter(id=page_id).first()
        if not page:
            raise APIException(404, "页面配置不存在")
        return page

    @staticmethod
    async def get_page_by_code(page_code: str) -> PageConfig:
        page = await PageConfig.filter(page_code=page_code).first()
        if not page:
            raise APIException(404, f"页面配置 {page_code} 不存在")
        return page

    @staticmethod
    async def list_pages(
        page: int = 1,
        page_size: int = 20,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> Tuple[List[PageConfig], int]:
        query = PageConfig.all()
        
        if keyword:
            query = query.filter(
                Q(page_name__contains=keyword) | 
                Q(page_code__contains=keyword)
            )
            
        if is_active is not None:
            query = query.filter(is_active=is_active)
            
        total = await query.count()
        items = await query.offset((page - 1) * page_size).limit(page_size).order_by("-updated_at")
        
        return items, total

    @staticmethod
    async def delete_page(page_id: int):
        page = await PageConfig.filter(id=page_id).first()
        if not page:
            raise APIException(404, "页面配置不存在")
            
        if page.is_system:
            raise APIException(403, "系统内置页面无法删除")
            
        await page.delete()
