"""
页面版本管理 API
提供版本历史、版本对比、版本回滚等功能
"""
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from tortoise.transactions import in_transaction

from app.models.page_config import PageConfig
from app.models.page_version import PageVersion, PageVersionDiff


router = APIRouter(prefix="/page-config", tags=["页面版本管理"])


# ============ Schemas ============

class VersionCreateRequest(BaseModel):
    """创建版本请求"""
    version_tag: Optional[str] = None
    version_name: Optional[str] = None
    description: Optional[str] = None
    is_auto_save: bool = False


class VersionResponse(BaseModel):
    """版本响应"""
    id: int
    page_id: int
    version: int
    version_tag: Optional[str]
    version_name: Optional[str]
    description: Optional[str]
    page_name: str
    layout_mode: str
    is_published: bool
    is_auto_save: bool
    change_summary: List[str]
    created_by: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class VersionDetailResponse(VersionResponse):
    """版本详情响应（包含完整配置）"""
    layout_type: str
    layout_config: dict
    free_layout_config: dict


class DiffItem(BaseModel):
    """差异项"""
    path: str
    type: str  # added, removed, changed
    old_value: Optional[str] = None
    new_value: Optional[str] = None


class VersionDiffResponse(BaseModel):
    """版本对比响应"""
    page_id: int
    from_version: int
    to_version: int
    diff_summary: str
    diff_items: List[DiffItem]
    from_snapshot: dict
    to_snapshot: dict


class RollbackRequest(BaseModel):
    """回滚请求"""
    target_version: int
    create_backup: bool = True
    description: Optional[str] = None


# ============ 工具函数 ============

def compute_diff(old_config: dict, new_config: dict, path: str = "") -> List[DiffItem]:
    """计算两个配置之间的差异"""
    diff_items = []
    
    all_keys = set(old_config.keys()) | set(new_config.keys())
    
    for key in all_keys:
        current_path = f"{path}.{key}" if path else key
        old_value = old_config.get(key)
        new_value = new_config.get(key)
        
        if key not in old_config:
            diff_items.append(DiffItem(
                path=current_path,
                type="added",
                new_value=str(new_value)[:200]
            ))
        elif key not in new_config:
            diff_items.append(DiffItem(
                path=current_path,
                type="removed",
                old_value=str(old_value)[:200]
            ))
        elif isinstance(old_value, dict) and isinstance(new_value, dict):
            diff_items.extend(compute_diff(old_value, new_value, current_path))
        elif old_value != new_value:
            diff_items.append(DiffItem(
                path=current_path,
                type="changed",
                old_value=str(old_value)[:200],
                new_value=str(new_value)[:200]
            ))
    
    return diff_items


def generate_change_summary(diff_items: List[DiffItem]) -> List[str]:
    """生成变更摘要"""
    summary = []
    added = len([d for d in diff_items if d.type == "added"])
    removed = len([d for d in diff_items if d.type == "removed"])
    changed = len([d for d in diff_items if d.type == "changed"])
    
    if added:
        summary.append(f"新增 {added} 项配置")
    if removed:
        summary.append(f"删除 {removed} 项配置")
    if changed:
        summary.append(f"修改 {changed} 项配置")
    
    return summary if summary else ["无变更"]


# ============ API 端点 ============

@router.get("/{page_id}/versions", response_model=List[VersionResponse])
async def list_versions(
    page_id: int,
    include_auto_save: bool = Query(False, description="是否包含自动保存的版本"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """获取页面版本历史列表"""
    query = PageVersion.filter(page_id=page_id)
    
    if not include_auto_save:
        query = query.filter(is_auto_save=False)
    
    versions = await query.order_by("-version").offset(offset).limit(limit)
    return [VersionResponse.model_validate(v.__dict__) for v in versions]


@router.get("/{page_id}/versions/{version}", response_model=VersionDetailResponse)
async def get_version_detail(page_id: int, version: int):
    """获取指定版本的详细信息"""
    page_version = await PageVersion.filter(page_id=page_id, version=version).first()
    if not page_version:
        raise HTTPException(status_code=404, detail="版本不存在")
    
    return VersionDetailResponse.model_validate(page_version.__dict__)


@router.post("/{page_id}/versions", response_model=VersionResponse)
async def create_version(page_id: int, request: VersionCreateRequest):
    """创建新版本（保存当前配置为新版本）"""
    page = await PageConfig.filter(id=page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="页面不存在")
    
    async with in_transaction():
        # 获取最新版本号
        latest_version = await PageVersion.filter(page_id=page_id).order_by("-version").first()
        new_version = (latest_version.version + 1) if latest_version else 1
        
        # 计算变更摘要
        change_summary = []
        if latest_version:
            old_config = {
                "layout_config": latest_version.layout_config,
                "free_layout_config": latest_version.free_layout_config
            }
            new_config = {
                "layout_config": page.layout_config,
                "free_layout_config": page.free_layout_config
            }
            diff_items = compute_diff(old_config, new_config)
            change_summary = generate_change_summary(diff_items)
        else:
            change_summary = ["初始版本"]
        
        # 创建版本记录
        version = await PageVersion.create(
            page_id=page_id,
            version=new_version,
            version_tag=request.version_tag,
            version_name=request.version_name or f"版本 {new_version}",
            description=request.description,
            page_name=page.page_name,
            layout_type=page.layout_type,
            layout_mode=page.layout_mode,
            layout_config=page.layout_config,
            free_layout_config=page.free_layout_config,
            is_published=False,
            is_auto_save=request.is_auto_save,
            change_summary=change_summary
        )
        
        # 更新页面当前版本号
        page.current_version = new_version
        await page.save()
    
    return VersionResponse.model_validate(version.__dict__)


@router.post("/{page_id}/auto-save")
async def auto_save_draft(page_id: int, config: dict):
    """自动保存草稿"""
    page = await PageConfig.filter(id=page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="页面不存在")
    
    page.draft_config = config
    page.last_auto_save_at = datetime.now()
    await page.save()
    
    return {"success": True, "saved_at": page.last_auto_save_at}


@router.get("/{page_id}/draft")
async def get_draft(page_id: int):
    """获取草稿配置"""
    page = await PageConfig.filter(id=page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="页面不存在")
    
    return {
        "has_draft": page.draft_config is not None,
        "draft_config": page.draft_config,
        "last_auto_save_at": page.last_auto_save_at
    }


@router.delete("/{page_id}/draft")
async def discard_draft(page_id: int):
    """丢弃草稿"""
    page = await PageConfig.filter(id=page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="页面不存在")
    
    page.draft_config = None
    page.last_auto_save_at = None
    await page.save()
    
    return {"success": True}


@router.get("/{page_id}/versions/compare", response_model=VersionDiffResponse)
async def compare_versions(
    page_id: int,
    from_version: int = Query(..., description="源版本号"),
    to_version: int = Query(..., description="目标版本号")
):
    """对比两个版本的差异"""
    from_ver = await PageVersion.filter(page_id=page_id, version=from_version).first()
    to_ver = await PageVersion.filter(page_id=page_id, version=to_version).first()
    
    if not from_ver or not to_ver:
        raise HTTPException(status_code=404, detail="版本不存在")
    
    # 计算差异
    old_config = {
        "page_name": from_ver.page_name,
        "layout_type": from_ver.layout_type,
        "layout_mode": from_ver.layout_mode,
        "layout_config": from_ver.layout_config,
        "free_layout_config": from_ver.free_layout_config
    }
    new_config = {
        "page_name": to_ver.page_name,
        "layout_type": to_ver.layout_type,
        "layout_mode": to_ver.layout_mode,
        "layout_config": to_ver.layout_config,
        "free_layout_config": to_ver.free_layout_config
    }
    
    diff_items = compute_diff(old_config, new_config)
    summary = generate_change_summary(diff_items)
    
    return VersionDiffResponse(
        page_id=page_id,
        from_version=from_version,
        to_version=to_version,
        diff_summary="; ".join(summary),
        diff_items=diff_items,
        from_snapshot=old_config,
        to_snapshot=new_config
    )


@router.post("/{page_id}/rollback", response_model=VersionResponse)
async def rollback_version(page_id: int, request: RollbackRequest):
    """回滚到指定版本"""
    page = await PageConfig.filter(id=page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="页面不存在")
    
    target_version = await PageVersion.filter(
        page_id=page_id, 
        version=request.target_version
    ).first()
    if not target_version:
        raise HTTPException(status_code=404, detail="目标版本不存在")
    
    async with in_transaction():
        # 如果需要，先创建当前版本的备份
        if request.create_backup:
            latest_version = await PageVersion.filter(page_id=page_id).order_by("-version").first()
            backup_version = (latest_version.version + 1) if latest_version else 1
            
            await PageVersion.create(
                page_id=page_id,
                version=backup_version,
                version_name=f"回滚前备份 (v{page.current_version})",
                description=f"回滚到 v{request.target_version} 前的自动备份",
                page_name=page.page_name,
                layout_type=page.layout_type,
                layout_mode=page.layout_mode,
                layout_config=page.layout_config,
                free_layout_config=page.free_layout_config,
                is_auto_save=True,
                change_summary=["回滚前自动备份"]
            )
        
        # 恢复目标版本的配置
        page.page_name = target_version.page_name
        page.layout_type = target_version.layout_type
        page.layout_mode = target_version.layout_mode
        page.layout_config = target_version.layout_config
        page.free_layout_config = target_version.free_layout_config
        page.draft_config = None
        page.last_auto_save_at = None
        await page.save()
        
        # 创建回滚版本记录
        latest = await PageVersion.filter(page_id=page_id).order_by("-version").first()
        new_version = (latest.version + 1) if latest else 1
        
        rollback_record = await PageVersion.create(
            page_id=page_id,
            version=new_version,
            version_name=f"回滚到 v{request.target_version}",
            description=request.description or f"从 v{page.current_version} 回滚到 v{request.target_version}",
            page_name=target_version.page_name,
            layout_type=target_version.layout_type,
            layout_mode=target_version.layout_mode,
            layout_config=target_version.layout_config,
            free_layout_config=target_version.free_layout_config,
            change_summary=[f"回滚到版本 {request.target_version}"]
        )
        
        page.current_version = new_version
        await page.save()
    
    return VersionResponse.model_validate(rollback_record.__dict__)


@router.delete("/{page_id}/versions/{version}")
async def delete_version(page_id: int, version: int):
    """删除指定版本（不能删除当前版本和已发布版本）"""
    page = await PageConfig.filter(id=page_id).first()
    if not page:
        raise HTTPException(status_code=404, detail="页面不存在")
    
    if page.current_version == version:
        raise HTTPException(status_code=400, detail="不能删除当前版本")
    
    page_version = await PageVersion.filter(page_id=page_id, version=version).first()
    if not page_version:
        raise HTTPException(status_code=404, detail="版本不存在")
    
    if page_version.is_published:
        raise HTTPException(status_code=400, detail="不能删除已发布的版本")
    
    await page_version.delete()
    
    return {"success": True, "message": f"版本 {version} 已删除"}
