"""One-off script to hide System Audit Log and System Config from sidebar."""

from __future__ import annotations

import asyncio
import os
import sys

# Ensure backend is on path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy import update

from app.core.db import AsyncSessionLocal
from app.models.system.menu import SystemMenu


async def hide_duplicate_menu_items() -> None:
    async with AsyncSessionLocal() as session:
        await session.execute(
            update(SystemMenu)
            .where(SystemMenu.code.in_(["system:audit-log", "system:config"]))
            .values(is_visible=False),
        )
        await session.commit()
        print("Done: system:audit-log and system:config set to is_visible=False.")


if __name__ == "__main__":
    asyncio.run(hide_duplicate_menu_items())
