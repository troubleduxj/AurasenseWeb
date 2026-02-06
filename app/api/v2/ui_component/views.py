# -*- coding: utf-8 -*-
"""
UI组件管理 API

提供UI组件的 CRUD 操作接口，用于数据视图绑定
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Query, Path, Body
from pydantic import BaseModel, Field
from tortoise.exceptions import IntegrityError

from app.models.ui_component import UIComponent
from app.models.admin import User
from app.core.dependency import DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.log import logger


router = APIRouter()


# ==================== Schemas ====================

class BindableProp(BaseModel):
    """可绑定属性"""
    name: str = Field(..., description="属性名称")
    label: str = Field(..., description="属性标签")
    type: str = Field(..., description="属性类型: string/number/boolean/datetime/status/percentage")
    unit: Optional[str] = Field(None, description="单位")
    required: bool = Field(False, description="是否必填")


class UIComponentCreate(BaseModel):
    """创建UI组件请求"""
    component_code: str = Field(..., description="组件编码", max_length=50)
    component_name: str = Field(..., description="组件名称", max_length=100)
    component_type: str = Field(..., description="组件类型", max_length=50)
    description: Optional[str] = Field(None, description="组件描述")
    vue_component: Optional[str] = Field(None, description="Vue组件路径", max_length=200)
    bindable_props: List[BindableProp] = Field(default_factory=list, description="可绑定属性")
    default_config: dict = Field(default_factory=dict, description="默认配置")
    icon: Optional[str] = Field(None, description="组件图标", max_length=100)
    is_active: bool = Field(True, description="是否激活")


class UIComponentUpdate(BaseModel):
    """更新UI组件请求"""
    component_name: Optional[str] = Field(None, max_length=100)
    component_type: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None
    vue_component: Optional[str] = Field(None, max_length=200)
    bindable_props: Optional[List[BindableProp]] = None
    default_config: Optional[dict] = None
    icon: Optional[str] = Field(None, max_length=100)
    is_active: Optional[bool] = None


# ==================== API Endpoints ====================

@router.post("/", summary="创建UI组件")
async def create_ui_component(
    request: Request,
    data: UIComponentCreate = Body(...),
    current_user: User = DependAuth
):
    """
    创建UI组件
    
    用于注册可与数据视图绑定的前端组件
    """
    formatter = create_formatter(request)
    
    try:
        logger.info(f"[UIComponentAPI] 创建UI组件: {data.component_code}")
        
        # 检查编码是否已存在
        existing = await UIComponent.filter(component_code=data.component_code).first()
        if existing:
            return formatter.error(
                message=f"组件编码已存在: {data.component_code}",
                code=400,
                error_type="DuplicateError"
            )
        
        # 创建组件
        component = await UIComponent.create(
            component_code=data.component_code,
            component_name=data.component_name,
            component_type=data.component_type,
            description=data.description,
            vue_component=data.vue_component,
            bindable_props=[p.model_dump() for p in data.bindable_props],
            default_config=data.default_config,
            icon=data.icon,
            is_active=data.is_active,
            created_by=current_user.id,
            updated_by=current_user.id
        )
        
        return formatter.success(
            data=await _component_to_response(component),
            message="UI组件创建成功",
            code=201
        )
        
    except IntegrityError as e:
        logger.error(f"[UIComponentAPI] 创建组件失败 - 数据完整性错误: {e}")
        return formatter.error(
            message="数据完整性错误，请检查输入",
            code=400,
            error_type="IntegrityError"
        )
    except Exception as e:
        logger.error(f"[UIComponentAPI] 创建组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"创建UI组件失败: {str(e)}")


@router.get("/", summary="获取UI组件列表")
async def list_ui_components(
    request: Request,
    component_type: Optional[str] = Query(None, description="组件类型筛选"),
    is_active: Optional[bool] = Query(None, description="激活状态筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = DependAuth
):
    """
    获取UI组件列表
    """
    formatter = create_formatter(request)
    
    try:
        from tortoise.expressions import Q
        
        # 构建查询
        query = UIComponent.all()
        
        if component_type:
            query = query.filter(component_type=component_type)
        
        if is_active is not None:
            query = query.filter(is_active=is_active)
        
        if keyword:
            query = query.filter(
                Q(component_name__icontains=keyword) | Q(component_code__icontains=keyword)
            )
        
        # 获取总数
        total = await query.count()
        
        # 分页查询
        offset = (page - 1) * page_size
        components = await query.offset(offset).limit(page_size).order_by("-created_at")
        
        # 构建响应
        items = [await _component_to_response(c) for c in components]
        
        return formatter.paginated_success(
            data=items,
            total=total,
            page=page,
            page_size=page_size,
            message="获取UI组件列表成功"
        )
        
    except Exception as e:
        logger.error(f"[UIComponentAPI] 获取组件列表异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取UI组件列表失败: {str(e)}")


@router.get("/types", summary="获取组件类型列表")
async def get_component_types(
    request: Request,
    current_user: User = DependAuth
):
    """
    获取所有组件类型
    """
    formatter = create_formatter(request)
    
    try:
        # 获取所有不重复的组件类型
        components = await UIComponent.filter(is_active=True).all()
        types = list(set(c.component_type for c in components))
        
        type_options = [
            {"label": _get_type_label(t), "value": t}
            for t in sorted(types)
        ]
        
        return formatter.success(
            data=type_options,
            message="获取组件类型成功"
        )
        
    except Exception as e:
        logger.error(f"[UIComponentAPI] 获取组件类型异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取组件类型失败: {str(e)}")


@router.get("/{component_code}", summary="获取UI组件详情")
async def get_ui_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    获取UI组件详情
    """
    formatter = create_formatter(request)
    
    try:
        component = await UIComponent.filter(component_code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "UIComponent")
        
        return formatter.success(
            data=await _component_to_response(component),
            message="获取UI组件详情成功"
        )
        
    except Exception as e:
        logger.error(f"[UIComponentAPI] 获取组件详情异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取UI组件详情失败: {str(e)}")


@router.put("/{component_code}", summary="更新UI组件")
async def update_ui_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    data: UIComponentUpdate = Body(...),
    current_user: User = DependAuth
):
    """
    更新UI组件
    """
    formatter = create_formatter(request)
    
    try:
        component = await UIComponent.filter(component_code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "UIComponent")
        
        # 系统内置组件不允许修改核心属性
        if component.is_system:
            # 只允许修改部分属性
            allowed_fields = {"description", "icon", "is_active"}
            update_data = data.model_dump(exclude_unset=True)
            for key in list(update_data.keys()):
                if key not in allowed_fields:
                    del update_data[key]
        else:
            update_data = data.model_dump(exclude_unset=True)
        
        # 处理 bindable_props
        if "bindable_props" in update_data and update_data["bindable_props"] is not None:
            update_data["bindable_props"] = [
                p.model_dump() if hasattr(p, 'model_dump') else p 
                for p in update_data["bindable_props"]
            ]
        
        update_data["updated_by"] = current_user.id
        
        for key, value in update_data.items():
            setattr(component, key, value)
        
        await component.save()
        
        return formatter.success(
            data=await _component_to_response(component),
            message="UI组件更新成功"
        )
        
    except Exception as e:
        logger.error(f"[UIComponentAPI] 更新组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"更新UI组件失败: {str(e)}")


@router.delete("/{component_code}", summary="删除UI组件")
async def delete_ui_component(
    request: Request,
    component_code: str = Path(..., description="组件编码"),
    current_user: User = DependAuth
):
    """
    删除UI组件
    """
    formatter = create_formatter(request)
    
    try:
        component = await UIComponent.filter(component_code=component_code).first()
        
        if not component:
            return formatter.not_found(f"组件不存在: {component_code}", "UIComponent")
        
        # 系统内置组件不允许删除
        if component.is_system:
            return formatter.error(
                message="系统内置组件不允许删除",
                code=403,
                error_type="ForbiddenError"
            )
        
        await component.delete()
        
        return formatter.success(
            data={"component_code": component_code, "deleted": True},
            message="UI组件删除成功"
        )
        
    except Exception as e:
        logger.error(f"[UIComponentAPI] 删除组件异常: {e}", exc_info=True)
        return formatter.internal_error(f"删除UI组件失败: {str(e)}")


# ==================== 辅助函数 ====================

async def _component_to_response(component: UIComponent) -> dict:
    """将组件模型转换为响应字典"""
    return {
        "id": component.id,
        "component_code": component.component_code,
        "component_name": component.component_name,
        "component_type": component.component_type,
        "description": component.description,
        "vue_component": component.vue_component,
        "bindable_props": component.bindable_props or [],
        "default_config": component.default_config or {},
        "icon": component.icon,
        "is_active": component.is_active,
        "is_system": component.is_system,
        "usage_count": component.usage_count,
        "created_by": component.created_by,
        "updated_by": component.updated_by,
        "created_at": component.created_at.isoformat() if component.created_at else None,
        "updated_at": component.updated_at.isoformat() if component.updated_at else None
    }


def _get_type_label(type_code: str) -> str:
    """获取组件类型标签"""
    type_labels = {
        "card": "卡片组件",
        "chart": "图表组件",
        "table": "表格组件",
        "form": "表单组件",
        "custom": "自定义组件",
    }
    return type_labels.get(type_code, type_code)
