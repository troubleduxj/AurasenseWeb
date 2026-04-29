"""Check if system:config:update menu/permission exists in DB."""
import asyncio
from app.core.db import AsyncSessionLocal
from app.models.system.menu import SystemMenu
from sqlalchemy import select


async def main():
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(SystemMenu).where(SystemMenu.permission_code.in_([
                "system:config:view",
                "system:config:create",
                "system:config:update",
            ]))
        )
        menus = result.scalars().all()
        for m in menus:
            print(
                f"Menu: {m.code}, permission={m.permission_code}, "
                f"enabled={m.is_enabled}, visible={m.is_visible}, type={m.menu_type}"
            )
        if not menus:
            print("No system:config permissions found in DB!")


if __name__ == "__main__":
    asyncio.run(main())
