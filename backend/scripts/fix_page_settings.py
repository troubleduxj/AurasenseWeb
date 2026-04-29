import asyncio
import json
import os

import asyncpg

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://dm_v3_app:DmV3_App_2026@127.0.0.1:5432/device_monitor_v3_rebuild",
)


async def main() -> None:
    # Strip the +asyncpg prefix if present for raw asyncpg connection
    dsn = DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
    conn = await asyncpg.connect(dsn)
    try:
        row = await conn.fetchrow(
            "SELECT id, value FROM system_config_entries WHERE key = 'page.settings'"
        )
        if row is None:
            print("Config 'page.settings' not found.")
            return

        data = json.loads(row["value"])
        pages = data.setdefault("pages", {})

        for page_key in ("system.user", "system.role"):
            if page_key in pages:
                pages[page_key]["header_mode"] = "default"
                pages[page_key]["show_summary_cards"] = True
            else:
                pages[page_key] = {
                    "header_mode": "default",
                    "show_summary_cards": True,
                    "show_page_description": True,
                    "toolbar_mode": "default",
                }

        new_value = json.dumps(data, ensure_ascii=False)
        await conn.execute(
            "UPDATE system_config_entries SET value = $1 WHERE key = 'page.settings'",
            new_value,
        )
        print("Updated page.settings successfully.")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
