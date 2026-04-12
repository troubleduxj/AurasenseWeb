from fastapi.routing import APIRoute

from app.core.crud import CRUDBase
from app.log import logger
from app.models.admin import SysApiEndpoint as Api, SysApiGroup
from app.schemas.apis import ApiCreate, ApiUpdate
from app.core.permission_decorators import api_permission_change_event


class ApiController(CRUDBase[Api, ApiCreate, ApiUpdate]):
    def __init__(self):
        super().__init__(model=Api)

    async def get_or_create_default_group(self):
        """获取或创建默认分组"""
        default_group = await SysApiGroup.get_or_none(group_code="default")
        if not default_group:
            default_group = await SysApiGroup.create(
                group_code="default",
                group_name="默认分组",
                description="自动创建的API默认分组",
                status="active",
                sort_order=999,
            )
        return default_group

    @api_permission_change_event
    async def refresh_api(self):
        from app import app

        # 获取或创建默认分组
        default_group = await self.get_or_create_default_group()

        # 删除废弃API数据
        all_api_list = []
        for route in app.routes:
            # 只更新有鉴权的API
            if isinstance(route, APIRoute) and len(route.dependencies) > 0:
                all_api_list.append((list(route.methods)[0], route.path_format))
        delete_api = []
        for api in await Api.all():
            if (api.http_method, api.api_path) not in all_api_list:
                delete_api.append((api.http_method, api.api_path))
        for item in delete_api:
            method, path = item
            logger.debug(f"API Deleted {method} {path}")
            await Api.filter(http_method=method, api_path=path).delete()

        for route in app.routes:
            if isinstance(route, APIRoute) and len(route.dependencies) > 0:
                method = list(route.methods)[0]
                path = route.path_format
                summary = route.summary
                tags = list(route.tags)[0] if route.tags else "未分类"
                # 自动生成 api_code
                api_code = (
                    f"{method.lower()}_{path.strip('/').replace('/', '_').replace('{', '').replace('}', '') or 'root'}"
                )
                api_obj = await Api.filter(http_method=method, api_path=path).first()
                if api_obj:
                    await api_obj.update_from_dict(
                        dict(http_method=method, api_path=path, summary=summary, tags=tags)
                    ).save()
                else:
                    logger.debug(f"API Created {method} {path}")
                    await Api.create(
                        api_code=api_code,
                        api_name=summary or f"{method} {path}",
                        http_method=method,
                        api_path=path,
                        description=summary,
                        version="v2",
                        status="active",
                        is_public=False,
                        is_deprecated=False,
                        group_id=default_group.id,
                    )


api_controller = ApiController()
