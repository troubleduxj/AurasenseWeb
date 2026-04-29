"""API routes for OrderManagement plugin."""

from fastapi import APIRouter, Depends
from app.core.security import require_permission

router = APIRouter(prefix="/order-management", tags=["OrderManagement"])


@router.get("/list")
async def list_items(
    current_user=Depends(require_permission("order_management:list:view")),
):
    return [{"id": 1, "name": "Sample Item"}]
