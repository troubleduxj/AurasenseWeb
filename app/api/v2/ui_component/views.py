# -*- coding: utf-8 -*-
from typing import Optional
from fastapi import APIRouter, Request, Query, Path
from tortoise.expressions import Q

from app.models.ui_component import UIComponent
from app.models.admin import User
from app.core.dependency import DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.log import logger

from .schemas import UIComponentResponse, UIComponentListResponse

router = APIRouter()

@router.get("/", summary="Get UI components list")
async def list_ui_components(
    request: Request,
    component_type: Optional[str] = Query(None, description="Component type filter"),
    is_active: Optional[bool] = Query(None, description="Active status filter"),
    is_builtin: Optional[bool] = Query(None, description="Builtin filter"),
    keyword: Optional[str] = Query(None, description="Keyword search"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Page size"),
    current_user: User = DependAuth
):
    formatter = create_formatter(request)
    try:
        logger.info(f"[UIComponentAPI] Getting components: type={component_type}")
        query = UIComponent.all()
        if component_type:
            query = query.filter(component_type=component_type)
        if is_active is not None:
            query = query.filter(is_active=is_active)
        if is_builtin is not None:
            query = query.filter(is_builtin=is_builtin)
        if keyword:
            query = query.filter(Q(component_name__icontains=keyword) | Q(component_code__icontains=keyword))
        total = await query.count()
        offset = (page - 1) * page_size
        components = await query.offset(offset).limit(page_size).order_by("component_type", "component_code")
        items = [_component_to_list_response(c) for c in components]
        return formatter.paginated_success(data=items, total=total, page=page, page_size=page_size, message="Success", resource_type="ui-components")
    except Exception as e:
        logger.error(f"[UIComponentAPI] Error: {e}", exc_info=True)
        return formatter.internal_error(f"Failed: {str(e)}")

@router.get("/{component_code}", summary="Get UI component detail")
async def get_ui_component(
    request: Request,
    component_code: str = Path(..., description="Component code"),
    current_user: User = DependAuth
):
    formatter = create_formatter(request)
    try:
        logger.info(f"[UIComponentAPI] Getting component: {component_code}")
        component = await UIComponent.filter(component_code=component_code).first()
        if not component:
            return formatter.not_found(message=f"Component not found: {component_code}", resource_type="UIComponent")
        return formatter.success(data=_component_to_response(component), message="Success", resource_type="ui-components", resource_id=component_code)
    except Exception as e:
        logger.error(f"[UIComponentAPI] Error: {e}", exc_info=True)
        return formatter.internal_error(f"Failed: {str(e)}")

def _component_to_response(component: UIComponent) -> dict:
    return {
        "id": component.id,
        "component_code": component.component_code,
        "component_name": component.component_name,
        "component_type": component.component_type,
        "description": component.description,
        "default_config": component.default_config,
        "bindable_props": component.bindable_props,
        "preview_image": component.preview_image,
        "is_active": component.is_active,
        "is_builtin": component.is_builtin,
        "created_at": component.created_at.isoformat() if component.created_at else None,
        "updated_at": component.updated_at.isoformat() if component.updated_at else None,
    }

def _component_to_list_response(component: UIComponent) -> dict:
    return {
        "id": component.id,
        "component_code": component.component_code,
        "component_name": component.component_name,
        "component_type": component.component_type,
        "description": component.description,
        "is_active": component.is_active,
        "is_builtin": component.is_builtin,
    }
