from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.db import AsyncSessionLocal, engine
from app.services.monitor.seed import seed_monitoring_baseline


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed_monitoring_baseline(session)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
