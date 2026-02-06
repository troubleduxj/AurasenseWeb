import logging
from typing import List
from fastapi import APIRouter, Depends, Query, Path, Body
from app.core.auth_dependencies import DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.models.admin import User
from app.schemas.page_config import (
    PageConfigCreate, 
    PageConfigUpdate, 
    PageConfigResponse
)
from app.services.page_config_service import PageConfigService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Page Config"])

@router.post("", summary="创建页面配置", response_model=None)
async def create_page_config(
    data: PageConfigCreate,
    current_user: User = DependAuth
):
    """
    创建新的页面配置
    """
    try:
        logger.info(f"Creating page config: {data.page_code}")
        page = await PageConfigService.create_page(data)
        logger.info(f"Page config created: {page.id}")
        return {
            "code": 200,
            "message": "创建成功",
            "data": PageConfigResponse.model_validate(page)
        }
    except Exception as e:
        logger.error(f"Error creating page config: {e}", exc_info=True)
        raise

@router.put("/{page_id}", summary="更新页面配置", response_model=None)
async def update_page_config(
    page_id: int = Path(..., description="页面ID"),
    data: PageConfigUpdate = Body(...),
    current_user: User = DependAuth
):
    """
    更新页面配置
    """
    page = await PageConfigService.update_page(page_id, data)
    return {
        "code": 200,
        "message": "更新成功",
        "data": PageConfigResponse.model_validate(page)
    }

@router.get("", summary="获取页面列表", response_model=None)
async def list_page_configs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query(None, description="搜索关键词"),
    is_active: bool = Query(None, description="启用状态"),
    current_user: User = DependAuth
):
    """
    获取页面配置列表
    """
    items, total = await PageConfigService.list_pages(
        page=page,
        page_size=page_size,
        keyword=keyword,
        is_active=is_active
    )
    
    data = [PageConfigResponse.model_validate(item) for item in items]
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": data,
        "total": total,
        "page": page,
        "page_size": page_size
    }

@router.get("/{page_id}", summary="获取页面详情", response_model=None)
async def get_page_config(
    page_id: int = Path(..., description="页面ID"),
    current_user: User = DependAuth
):
    """
    根据ID获取页面详情
    """
    page = await PageConfigService.get_page(page_id)
    return {
        "code": 200,
        "message": "获取成功",
        "data": PageConfigResponse.model_validate(page)
    }

@router.get("/code/{page_code}", summary="根据编码获取页面详情", response_model=None)
async def get_page_config_by_code(
    page_code: str = Path(..., description="页面编码"),
    current_user: User = DependAuth
):
    """
    根据编码获取页面详情 (渲染器使用)
    """
    page = await PageConfigService.get_page_by_code(page_code)
    return {
        "code": 200,
        "message": "获取成功",
        "data": PageConfigResponse.model_validate(page)
    }

@router.delete("/{page_id}", summary="删除页面配置", response_model=None)
async def delete_page_config(
    page_id: int = Path(..., description="页面ID"),
    current_user: User = DependAuth
):
    """
    删除页面配置
    """
    await PageConfigService.delete_page(page_id)
    return {
        "code": 200,
        "message": "删除成功"
    }
