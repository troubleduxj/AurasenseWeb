import asyncio
import asyncpg

DSN = "postgresql://dm_v3_app:DmV3_App_2026@127.0.0.1:5432/device_monitor_v3_rebuild"


async def main():
    conn = await asyncpg.connect(DSN)
    rows = await conn.fetch(
        "SELECT config_value FROM system_config_entries WHERE config_key='page.settings'"
    )
    if rows:
        print(rows[0]["config_value"])
    else:
        print("NOT FOUND")
    await conn.close()


if __name__ == "__main__":
    asyncio.run(main())
