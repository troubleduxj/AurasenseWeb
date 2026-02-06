"""
页面发布 API
实现页面发布、取消发布和发布状态查询功能
"""
import re
import logging
from datetime import datetime
from typing import Optional, List
from fastapi import APIRouter, Path, Body
from pydantic import BaseModel, Field

from app.core.auth_dependencies import DependAuth
from app.models.admin import User, Menu, Role
from app.models.page_config import PageConfig
from app.core.exceptions import APIException

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Page Config Publish"])


# ============ Schemas ============

class PublishConfigSchema(BaseModel):
    """发布配置请求"""
    route_path: str = Field(..., max_length=200, description="路由路径，如 /custom/my-page")
    menu_parent_id: int = Field(..., description="父菜单ID")
    menu_name: str = Field(..., max_length=100, description="菜单显示名称")
    menu_icon: Optional[str] = Field(None, max_length=100, description="菜单图标")
    menu_order: int = Field(0, description="菜单排序")
    role_ids: List[int] = Field(default_factory=list, description="可访问该页面的角色ID列表")


class PublishStatusResponse(BaseModel):
    """发布状态响应"""
    is_published: bool
    route_path: Optional[str]
    menu_id: Optional[int]
    published_at: Optional[datetime]
    published_version: int


# ============ Helper Functions ============

ROUTE_PATH_PATTERN = re.compile(r'^/[a-zA-Z0-9\-_/]+$')


def validate_route_path(route_path: str) -> str:
    """验证并规范化路由路径"""
    if not route_path:
        raise APIException(400, "路由路径不能为空")
    
    if not route_path.startswith("/"):
        route_path = "/" + route_path
    
    route_path = route_path.rstrip("/")
    
    if not ROUTE_PATH_PATTERN.match(route_path):
        raise APIException(400, "路由路径格式无效，只能包含字母、数字、连字符和下划线")
    
    return route_path


def validate_page_config(page: PageConfig) -> None:
    """验证页面配置完整性"""
    if not page.layout_config:
        raise APIException(400, "页面布局配置为空，无法发布")
    
    layout = page.layout_config
    if isinstance(layout, dict):
        rows = layout.get("rows", [])
        if not rows:
            raise APIException(400, "页面没有任何布局行，无法发布")


async def create_or_update_menu(
    parent_id: int,
    name: str,
    path: str,
    icon: Optional[str],
    order: int,
    page_id: int,
    existing_menu_id: Optional[int] = None,
    permission_code: Optional[str] = None
) -> Menu:
    """
    创建或更新菜单
    
    Args:
        parent_id: 父菜单ID，0表示根级菜单
        name: 菜单名称
        path: 路由路径
        icon: 菜单图标
        order: 排序号
        page_id: 关联的页面配置ID
        existing_menu_id: 已存在的菜单ID（用于更新）
        permission_code: 权限编码
        
    Returns:
        Menu: 创建或更新后的菜单对象
        
    Raises:
        APIException: 当父菜单不存在或路由路径冲突时
    """
    # 验证父菜单存在性（parent_id > 0 时需要验证）
    if parent_id and parent_id > 0:
        parent_menu = await Menu.get_or_none(id=parent_id)
        if not parent_menu:
            raise APIException(400, f"父菜单 ID {parent_id} 不存在")
    
    # 检查路由路径是否已被其他菜单使用
    existing_path_menu = await Menu.filter(path=path).first()
    if existing_path_menu and existing_path_menu.id != existing_menu_id:
        raise APIException(400, f"路由路径 {path} 已被其他菜单使用")
    
    # 生成权限编码（如果未提供）
    if not permission_code:
        # 从路由路径生成权限编码，如 /custom/my-page -> custom:my-page:view
        path_parts = path.strip('/').replace('-', '_').replace('/', ':')
        permission_code = f"{path_parts}:view" if path_parts else f"page:{page_id}:view"
    
    # 动态页面渲染器组件路径
    component_path = f"DynamicPageRenderer?pageId={page_id}"
    
    # 更新已存在的菜单
    if existing_menu_id:
        menu = await Menu.get_or_none(id=existing_menu_id)
        if menu:
            menu.name = name
            menu.path = path
            menu.icon = icon
            menu.order_num = order
            menu.parent_id = parent_id if parent_id > 0 else None
            menu.component = component_path
            menu.perms = permission_code
            menu.updated_at = datetime.now()
            await menu.save()
            logger.info(f"Menu {menu.id} updated: name={name}, path={path}")
            return menu
    
    # 创建新菜单
    menu = await Menu.create(
        name=name,
        path=path,
        icon=icon or "FileOutlined",  # 默认图标
        order_num=order,
        parent_id=parent_id if parent_id > 0 else None,
        menu_type="menu",  # 菜单类型
        component=component_path,
        perms=permission_code,
        visible=True,
        status=True,
        is_frame=False,
        is_cache=True,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    logger.info(f"Menu {menu.id} created: name={name}, path={path}")
    return menu


async def setup_page_permissions(menu_id: int, role_ids: List[int]) -> None:
    """
    配置页面权限 - 将菜单分配给指定角色
    
    Args:
        menu_id: 菜单ID
        role_ids: 角色ID列表
        
    Note:
        通过t_sys_role_menu表建立角色与菜单的关联关系
        此函数会先清除现有权限，再添加新的权限配置
    """
    from tortoise import Tortoise
    
    try:
        conn = Tortoise.get_connection("default")
        
        # 先清除该菜单的现有角色权限（用于更新场景）
        await conn.execute_query(
            "DELETE FROM t_sys_role_menu WHERE menu_id = $1",
            [menu_id]
        )
        logger.debug(f"Cleared existing permissions for menu {menu_id}")
        
        if not role_ids:
            logger.info(f"No roles specified for menu {menu_id}, permissions cleared")
            return
        
        # 验证角色是否存在
        existing_roles = await Role.filter(id__in=role_ids).values_list('id', flat=True)
        valid_role_ids = [rid for rid in role_ids if rid in existing_roles]
        
        if not valid_role_ids:
            logger.warning(f"No valid roles found from {role_ids}")
            return
        
        # 为每个角色添加菜单权限
        for role_id in valid_role_ids:
            await conn.execute_query(
                "INSERT INTO t_sys_role_menu (role_id, menu_id) VALUES ($1, $2)",
                [role_id, menu_id]
            )
            logger.info(f"Added menu {menu_id} permission to role {role_id}")
        
        logger.info(f"Permission setup completed for menu {menu_id}, roles: {valid_role_ids}")
        
    except Exception as e:
        logger.error(f"Error setting up permissions for menu {menu_id}: {e}", exc_info=True)
        raise


async def remove_menu_permissions(menu_id: int) -> None:
    """
    移除菜单的所有角色权限
    
    Args:
        menu_id: 菜单ID
    """
    from tortoise import Tortoise
    
    try:
        conn = Tortoise.get_connection("default")
        await conn.execute_query(
            "DELETE FROM t_sys_role_menu WHERE menu_id = $1",
            [menu_id]
        )
        logger.info(f"Removed all permissions for menu {menu_id}")
    except Exception as e:
        logger.error(f"Error removing permissions for menu {menu_id}: {e}", exc_info=True)


async def get_available_roles() -> List[dict]:
    """
    获取可用于权限配置的角色列表
    
    Returns:
        List[dict]: 角色列表，包含id, name, role_key
    """
    roles = await Role.filter(
        status="0",  # 正常状态
        del_flag="0"  # 未删除
    ).order_by("role_sort")
    
    return [
        {
            "id": role.id,
            "name": role.role_name,
            "role_key": role.role_key,
            "description": role.remark
        }
        for role in roles
    ]


async def clear_menu_cache() -> None:
    """清理菜单缓存"""
    try:
        from app.core.redis import redis_client
        if redis_client:
            # 清理所有菜单相关的缓存键
            keys = await redis_client.keys("menu:*")
            if keys:
                await redis_client.delete(*keys)
            # 清理用户菜单缓存
            user_menu_keys = await redis_client.keys("user:*:menus")
            if user_menu_keys:
                await redis_client.delete(*user_menu_keys)
            logger.info("Menu cache cleared successfully")
    except Exception as e:
        logger.warning(f"Failed to clear menu cache: {e}")


async def get_menu_tree_for_select() -> List[dict]:
    """
    获取菜单树用于选择父菜单
    
    Returns:
        List[dict]: 菜单树结构，包含id, name, children
    """
    # 获取所有目录和菜单类型的菜单（排除按钮）
    menus = await Menu.filter(
        menu_type__in=["catalog", "menu", "CATALOG", "MENU"],
        status=True,
        visible=True
    ).order_by("order_num")
    
    # 构建菜单映射
    menu_map = {}
    for menu in menus:
        menu_map[menu.id] = {
            "id": menu.id,
            "name": menu.name,
            "path": menu.path,
            "icon": menu.icon,
            "parent_id": menu.parent_id,
            "children": []
        }
    
    # 构建树结构
    tree = []
    for menu_id, menu_data in menu_map.items():
        parent_id = menu_data["parent_id"]
        if parent_id and parent_id in menu_map:
            menu_map[parent_id]["children"].append(menu_data)
        else:
            tree.append(menu_data)
    
    return tree


# ============ API Endpoints ============

@router.get("/menu-tree", summary="获取菜单树", response_model=None)
async def get_menu_tree(
    current_user: User = DependAuth
):
    """
    获取菜单树用于发布时选择父菜单
    
    返回可用于作为父菜单的菜单树结构
    """
    try:
        tree = await get_menu_tree_for_select()
        return {
            "code": 200,
            "message": "获取成功",
            "data": tree
        }
    except Exception as e:
        logger.error(f"Error getting menu tree: {e}", exc_info=True)
        raise APIException(500, f"获取菜单树失败: {str(e)}")


@router.get("/validate-route-path", summary="验证路由路径唯一性", response_model=None)
async def validate_route_path_uniqueness(
    route_path: str,
    exclude_page_id: Optional[int] = None,
    current_user: User = DependAuth
):
    """
    验证路由路径是否可用
    
    Args:
        route_path: 要验证的路由路径
        exclude_page_id: 排除的页面ID（用于更新时排除自身）
        
    Returns:
        is_available: 路由路径是否可用
        message: 提示信息
    """
    try:
        # 验证路由路径格式
        if not route_path:
            return {
                "code": 200,
                "message": "验证成功",
                "data": {
                    "is_available": False,
                    "message": "路由路径不能为空"
                }
            }
        
        # 规范化路由路径
        if not route_path.startswith("/"):
            route_path = "/" + route_path
        route_path = route_path.rstrip("/")
        
        # 格式验证
        if not ROUTE_PATH_PATTERN.match(route_path):
            return {
                "code": 200,
                "message": "验证成功",
                "data": {
                    "is_available": False,
                    "message": "路由路径格式无效，只能包含字母、数字、连字符和下划线"
                }
            }
        
        # 检查是否已被其他页面使用
        query = PageConfig.filter(
            route_path=route_path,
            is_published=True
        )
        if exclude_page_id:
            query = query.exclude(id=exclude_page_id)
        
        existing_page = await query.first()
        if existing_page:
            return {
                "code": 200,
                "message": "验证成功",
                "data": {
                    "is_available": False,
                    "message": f"该路由路径已被页面「{existing_page.page_name}」使用"
                }
            }
        
        # 检查是否已被菜单使用
        existing_menu = await Menu.filter(path=route_path).first()
        if existing_menu:
            # 如果是当前页面关联的菜单，则允许
            if exclude_page_id:
                page = await PageConfig.get_or_none(id=exclude_page_id)
                if page and page.menu_id == existing_menu.id:
                    return {
                        "code": 200,
                        "message": "验证成功",
                        "data": {
                            "is_available": True,
                            "message": "路由路径可用"
                        }
                    }
            
            return {
                "code": 200,
                "message": "验证成功",
                "data": {
                    "is_available": False,
                    "message": f"该路由路径已被菜单「{existing_menu.name}」使用"
                }
            }
        
        return {
            "code": 200,
            "message": "验证成功",
            "data": {
                "is_available": True,
                "message": "路由路径可用"
            }
        }
        
    except Exception as e:
        logger.error(f"Error validating route path: {e}", exc_info=True)
        raise APIException(500, f"验证路由路径失败: {str(e)}")


@router.get("/roles", summary="获取可用角色列表", response_model=None)
async def get_roles_for_permission(
    current_user: User = DependAuth
):
    """
    获取可用于权限配置的角色列表
    
    返回所有正常状态的角色，用于发布时选择可访问页面的角色
    """
    try:
        roles = await get_available_roles()
        return {
            "code": 200,
            "message": "获取成功",
            "data": roles
        }
    except Exception as e:
        logger.error(f"Error getting roles: {e}", exc_info=True)
        raise APIException(500, f"获取角色列表失败: {str(e)}")


@router.post("/{page_id}/publish", summary="发布页面", response_model=None)
async def publish_page(
    page_id: int = Path(..., description="页面ID"),
    config: PublishConfigSchema = Body(...),
    current_user: User = DependAuth
):
    """
    发布页面到系统
    
    - 验证页面配置完整性
    - 创建/更新菜单
    - 配置权限
    - 更新页面发布状态
    """
    try:
        page = await PageConfig.get_or_none(id=page_id)
        if not page:
            raise APIException(404, "页面配置不存在")
        
        validate_page_config(page)
        route_path = validate_route_path(config.route_path)
        
        existing_page = await PageConfig.filter(
            route_path=route_path,
            is_published=True
        ).exclude(id=page_id).first()
        if existing_page:
            raise APIException(400, f"路由路径 {route_path} 已被其他页面使用")
        
        menu = await create_or_update_menu(
            parent_id=config.menu_parent_id,
            name=config.menu_name,
            path=route_path,
            icon=config.menu_icon,
            order=config.menu_order,
            page_id=page_id,
            existing_menu_id=page.menu_id
        )
        
        # 配置角色权限 - 将菜单分配给指定角色
        await setup_page_permissions(menu.id, config.role_ids)
        
        page.is_published = True
        page.route_path = route_path
        page.menu_id = menu.id
        page.published_at = datetime.now()
        page.published_version = (page.published_version or 0) + 1
        await page.save()
        
        # 清理菜单缓存
        await clear_menu_cache()
        
        logger.info(f"Page {page_id} published successfully, menu_id={menu.id}")
        
        return {
            "code": 200,
            "message": "发布成功",
            "data": {
                "page_id": page_id,
                "menu_id": menu.id,
                "route_path": route_path,
                "published_version": page.published_version
            }
        }
        
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error publishing page {page_id}: {e}", exc_info=True)
        raise APIException(500, f"发布失败: {str(e)}")


@router.post("/{page_id}/unpublish", summary="取消发布页面", response_model=None)
async def unpublish_page(
    page_id: int = Path(..., description="页面ID"),
    current_user: User = DependAuth
):
    """取消发布页面"""
    try:
        page = await PageConfig.get_or_none(id=page_id)
        if not page:
            raise APIException(404, "页面配置不存在")
        
        if not page.is_published:
            raise APIException(400, "页面未发布")
        
        if page.menu_id:
            menu = await Menu.get_or_none(id=page.menu_id)
            if menu:
                children_count = await Menu.filter(parent_id=menu.id).count()
                if children_count > 0:
                    raise APIException(400, "关联菜单下有子菜单，无法取消发布")
                
                # 先移除菜单的角色权限
                await remove_menu_permissions(page.menu_id)
                
                await menu.delete()
                logger.info(f"Menu {page.menu_id} deleted for page {page_id}")
        
        page.is_published = False
        page.route_path = None
        page.menu_id = None
        await page.save()
        
        # 清理菜单缓存
        await clear_menu_cache()
        
        logger.info(f"Page {page_id} unpublished successfully")
        
        return {
            "code": 200,
            "message": "取消发布成功",
            "data": {"page_id": page_id}
        }
        
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error unpublishing page {page_id}: {e}", exc_info=True)
        raise APIException(500, f"取消发布失败: {str(e)}")


@router.get("/{page_id}/publish-status", summary="获取发布状态", response_model=None)
async def get_publish_status(
    page_id: int = Path(..., description="页面ID"),
    current_user: User = DependAuth
):
    """获取页面发布状态"""
    try:
        page = await PageConfig.get_or_none(id=page_id)
        if not page:
            raise APIException(404, "页面配置不存在")
        
        menu_info = None
        assigned_roles = []
        
        if page.menu_id:
            menu = await Menu.get_or_none(id=page.menu_id)
            if menu:
                menu_info = {
                    "id": menu.id,
                    "name": menu.name,
                    "path": menu.path,
                    "icon": menu.icon,
                    "parent_id": menu.parent_id
                }
                
                # 获取已分配的角色
                from tortoise import Tortoise
                conn = Tortoise.get_connection("default")
                role_records = await conn.execute_query_dict(
                    """
                    SELECT r.id, r.role_name as name, r.role_key
                    FROM t_sys_role r
                    JOIN t_sys_role_menu rm ON r.id = rm.role_id
                    WHERE rm.menu_id = $1 AND r.status = '0' AND r.del_flag = '0'
                    """,
                    [page.menu_id]
                )
                assigned_roles = role_records
        
        return {
            "code": 200,
            "message": "获取成功",
            "data": {
                "is_published": page.is_published,
                "route_path": page.route_path,
                "menu_id": page.menu_id,
                "menu_info": menu_info,
                "assigned_roles": assigned_roles,
                "published_at": page.published_at.isoformat() if page.published_at else None,
                "published_version": page.published_version or 0
            }
        }
        
    except APIException:
        raise
    except Exception as e:
        logger.error(f"Error getting publish status for page {page_id}: {e}", exc_info=True)
        raise APIException(500, f"获取发布状态失败: {str(e)}")
