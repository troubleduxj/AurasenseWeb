# -*- coding: utf-8 -*-
"""
组件市场 API

提供组件市场的浏览、安装、发布等功能
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Query, Path, Body
from tortoise.expressions import Q

from app.models.component_market import MarketComponent, InstalledComponent
from app.models.admin import User
from app.core.dependency import DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.log import logger

from .schemas import (
    MarketComponentCreate,
    MarketComponentUpdate,
    ComponentRatingRequest,
)


router = APIRouter()


# ==================== 组件列表与详情 ====================

@router.get("/components", summary="获取组件市场列表")
async def list_market_components(
    request: Request,
    category: Optional[str] = Query(None, description="组件分类"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    tags: Optional[str] = Query(None, description="标签筛选，逗号分隔"),
    is_official: Optional[bool] = Query(None, description="是否官方组件"),
    sort_by: str = Query("downloads", description="排序字段: downloads/rating/created_at"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = DependAuth
):
    """
    获取组件市场列表
    
    支持按分类、关键词、标签筛选，支持多种排序方式
    """
    formatter = create_formatter(request)
    
    try:
        # 构建查询 - 只查询激活状态的组件
        query = MarketComponent.filter(status="active")
        
        if category:
            query = query.filter(category=category)
        
        if keyword:
            query = query.filter(
                Q(name__icontains=keyword) | 
                Q(code__icontains=keyword) |
                Q(description__icontains=keyword)
            )
        
        if is_official is not None:
            query = query.filter(is_official=is_official)
        
        # 标签筛选
        if tags:
            tag_list = [t.strip() for t in tags.split(",") if t.strip()]
            for tag in tag_list:
                query = query.filter(tags__contains=[tag])
        
        # 获取总数
        total = await query.count()
        
        # 排序
        order_field = f"-{sort_by}" if sort_by in ["downloads", "rating", "created_at"] else "-downloads"
        query = query.order_by(order_field)
        
        # 分页
        offset = (page - 1) * page_size
        components = await query.offset(offset).limit(page_size)
        
        # 获取当前用户已安装的组件
        installed_ids = set()
        if current_user:
            installed = await InstalledComponent.filter(
                user_id=current_user.id,
                is_active=True
            ).values_list("component_id", flat=True)
            installed_ids = set(installed)
        
        # 构建响应
        items = []
        for comp in components:
            item = await _component_to_response(comp)
            item["is_installed"] = comp.id in installed_ids
            items.append(item)
        
        return formatter.paginated_success(
            data=items,
            total=total,
            page=page,
            page_size=page_size,
            message="获取组件市场列表成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 获取组件列表异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取组件列表失败: {str(e)}")


@router.get("/components/{component_code}", summary="获取组件详情")
async def get_component_detail(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    获取组件详情
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "MarketComponent")
        
        # 检查是否已安装
        is_installed = False
        installed_version = None
        if current_user:
            installation = await InstalledComponent.filter(
                component=component,
                user_id=current_user.id,
                is_active=True
            ).first()
            if installation:
                is_installed = True
                installed_version = installation.installed_version
        
        response = await _component_to_response(component)
        response["is_installed"] = is_installed
        response["installed_version"] = installed_version
        
        return formatter.success(
            data=response,
            message="获取组件详情成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 获取组件详情异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取组件详情失败: {str(e)}")


@router.get("/categories", summary="获取组件分类列表")
async def get_categories(
    request: Request,
    current_user: User = DependAuth
):
    """
    获取所有组件分类及数量
    """
    formatter = create_formatter(request)
    
    try:
        # 获取所有激活组件的分类
        components = await MarketComponent.filter(status="active").all()
        
        # 统计各分类数量
        category_counts = {}
        for comp in components:
            cat = comp.category
            category_counts[cat] = category_counts.get(cat, 0) + 1
        
        # 分类标签映射
        category_labels = {
            "chart": "图表组件",
            "form": "表单组件",
            "table": "表格组件",
            "media": "媒体组件",
            "layout": "布局组件",
            "business": "业务组件",
            "basic": "基础组件",
            "advanced": "高级组件",
        }
        
        categories = [
            {
                "value": cat,
                "label": category_labels.get(cat, cat),
                "count": count
            }
            for cat, count in sorted(category_counts.items())
        ]
        
        return formatter.success(
            data=categories,
            message="获取分类列表成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 获取分类列表异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取分类列表失败: {str(e)}")


# ==================== 组件安装与卸载 ====================

@router.post("/components/{component_code}/install", summary="安装组件")
async def install_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    安装组件到当前用户
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code, status="active").first()
        
        if not component:
            return formatter.not_found(f"组件不存在或未激活: {component_code}", "MarketComponent")
        
        # 检查是否已安装
        existing = await InstalledComponent.filter(
            component=component,
            user_id=current_user.id
        ).first()
        
        if existing:
            if existing.is_active:
                return formatter.error(
                    message="组件已安装",
                    code=400,
                    error_type="AlreadyInstalled"
                )
            else:
                # 重新激活
                existing.is_active = True
                existing.installed_version = component.version
                await existing.save()
        else:
            # 创建安装记录
            await InstalledComponent.create(
                component=component,
                user_id=current_user.id,
                installed_version=component.version
            )
        
        # 更新下载次数
        component.downloads += 1
        await component.save()
        
        logger.info(f"[ComponentMarket] 用户 {current_user.id} 安装组件: {component_code}")
        
        return formatter.success(
            data={
                "component_code": component_code,
                "installed_version": component.version,
                "installed": True
            },
            message="组件安装成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 安装组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"安装组件失败: {str(e)}")


@router.post("/components/{component_code}/uninstall", summary="卸载组件")
async def uninstall_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    卸载组件
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "MarketComponent")
        
        installation = await InstalledComponent.filter(
            component=component,
            user_id=current_user.id,
            is_active=True
        ).first()
        
        if not installation:
            return formatter.error(
                message="组件未安装",
                code=400,
                error_type="NotInstalled"
            )
        
        # 软删除 - 设置为非激活
        installation.is_active = False
        await installation.save()
        
        logger.info(f"[ComponentMarket] 用户 {current_user.id} 卸载组件: {component_code}")
        
        return formatter.success(
            data={
                "component_code": component_code,
                "uninstalled": True
            },
            message="组件卸载成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 卸载组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"卸载组件失败: {str(e)}")


@router.get("/installed", summary="获取已安装组件列表")
async def list_installed_components(
    request: Request,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = DependAuth
):
    """
    获取当前用户已安装的组件列表
    """
    formatter = create_formatter(request)
    
    try:
        query = InstalledComponent.filter(
            user_id=current_user.id,
            is_active=True
        ).prefetch_related("component")
        
        total = await query.count()
        
        offset = (page - 1) * page_size
        installations = await query.offset(offset).limit(page_size)
        
        items = []
        for inst in installations:
            comp = inst.component
            has_update = comp.version != inst.installed_version
            items.append({
                "id": inst.id,
                "component_id": comp.id,
                "component_code": comp.code,
                "component_name": comp.name,
                "category": comp.category,
                "thumbnail": comp.thumbnail,
                "installed_version": inst.installed_version,
                "latest_version": comp.version,
                "has_update": has_update,
                "is_active": inst.is_active,
                "installed_at": inst.created_at.isoformat() if inst.created_at else None
            })
        
        return formatter.paginated_success(
            data=items,
            total=total,
            page=page,
            page_size=page_size,
            message="获取已安装组件列表成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 获取已安装组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取已安装组件失败: {str(e)}")


@router.post("/components/{component_code}/upgrade", summary="升级组件")
async def upgrade_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    升级已安装的组件到最新版本
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code, status="active").first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "MarketComponent")
        
        installation = await InstalledComponent.filter(
            component=component,
            user_id=current_user.id,
            is_active=True
        ).first()
        
        if not installation:
            return formatter.error(
                message="组件未安装",
                code=400,
                error_type="NotInstalled"
            )
        
        if installation.installed_version == component.version:
            return formatter.error(
                message="已是最新版本",
                code=400,
                error_type="AlreadyLatest"
            )
        
        # 更新版本
        old_version = installation.installed_version
        installation.installed_version = component.version
        await installation.save()
        
        logger.info(f"[ComponentMarket] 用户 {current_user.id} 升级组件 {component_code}: {old_version} -> {component.version}")
        
        return formatter.success(
            data={
                "component_code": component_code,
                "old_version": old_version,
                "new_version": component.version,
                "upgraded": True
            },
            message="组件升级成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 升级组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"升级组件失败: {str(e)}")


# ==================== 组件发布（管理员） ====================

@router.post("/components", summary="发布组件")
async def publish_component(
    request: Request,
    data: MarketComponentCreate = Body(...),
    current_user: User = DependAuth
):
    """
    发布新组件到市场（需要管理员权限）
    """
    formatter = create_formatter(request)
    
    try:
        # 检查编码是否已存在
        existing = await MarketComponent.filter(code=data.code).first()
        if existing:
            return formatter.error(
                message=f"组件编码已存在: {data.code}",
                code=400,
                error_type="DuplicateError"
            )
        
        # 创建组件
        component = await MarketComponent.create(
            name=data.name,
            code=data.code,
            category=data.category,
            description=data.description,
            version=data.version,
            changelog=data.changelog,
            thumbnail=data.thumbnail,
            preview_images=data.preview_images,
            tags=data.tags,
            component_config=data.component_config,
            dependencies=data.dependencies,
            author=data.author or current_user.username,
            author_url=data.author_url,
            is_official=data.is_official,
            status="active",  # 管理员发布直接激活
            created_by=current_user.id,
            reviewed_by=current_user.id
        )
        
        logger.info(f"[ComponentMarket] 用户 {current_user.id} 发布组件: {data.code}")
        
        return formatter.success(
            data=await _component_to_response(component),
            message="组件发布成功",
            code=201
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 发布组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"发布组件失败: {str(e)}")


@router.put("/components/{component_code}", summary="更新组件")
async def update_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    data: MarketComponentUpdate = Body(...),
    current_user: User = DependAuth
):
    """
    更新组件信息（需要管理员权限）
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "MarketComponent")
        
        update_data = data.model_dump(exclude_unset=True)
        
        for key, value in update_data.items():
            setattr(component, key, value)
        
        await component.save()
        
        logger.info(f"[ComponentMarket] 用户 {current_user.id} 更新组件: {component_code}")
        
        return formatter.success(
            data=await _component_to_response(component),
            message="组件更新成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 更新组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"更新组件失败: {str(e)}")


@router.delete("/components/{component_code}", summary="删除组件")
async def delete_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    删除组件（需要管理员权限）
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "MarketComponent")
        
        # 软删除 - 设置状态为 deprecated
        component.status = "deprecated"
        await component.save()
        
        logger.info(f"[ComponentMarket] 用户 {current_user.id} 删除组件: {component_code}")
        
        return formatter.success(
            data={"component_code": component_code, "deleted": True},
            message="组件删除成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 删除组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"删除组件失败: {str(e)}")


@router.post("/components/{component_code}/rate", summary="评分组件")
async def rate_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    data: ComponentRatingRequest = Body(...),
    current_user: User = DependAuth
):
    """
    为组件评分
    """
    formatter = create_formatter(request)
    
    try:
        component = await MarketComponent.filter(code=component_code, status="active").first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "MarketComponent")
        
        # 简单的评分计算（实际应该有单独的评分表）
        old_rating = float(component.rating)
        old_count = component.rating_count
        new_count = old_count + 1
        new_rating = (old_rating * old_count + data.rating) / new_count
        
        component.rating = round(new_rating, 1)
        component.rating_count = new_count
        await component.save()
        
        return formatter.success(
            data={
                "component_code": component_code,
                "rating": component.rating,
                "rating_count": component.rating_count
            },
            message="评分成功"
        )
        
    except Exception as e:
        logger.error(f"[ComponentMarket] 评分组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"评分失败: {str(e)}")


# ==================== 辅助函数 ====================

async def _component_to_response(component: MarketComponent) -> dict:
    """将组件模型转换为响应字典"""
    return {
        "id": component.id,
        "name": component.name,
        "code": component.code,
        "category": component.category,
        "description": component.description,
        "version": component.version,
        "changelog": component.changelog,
        "thumbnail": component.thumbnail,
        "preview_images": component.preview_images or [],
        "tags": component.tags or [],
        "component_config": component.component_config or {},
        "dependencies": component.dependencies or [],
        "author": component.author,
        "author_url": component.author_url,
        "downloads": component.downloads,
        "rating": float(component.rating),
        "rating_count": component.rating_count,
        "is_official": component.is_official,
        "status": component.status,
        "created_at": component.created_at.isoformat() if component.created_at else None,
        "updated_at": component.updated_at.isoformat() if component.updated_at else None
    }
