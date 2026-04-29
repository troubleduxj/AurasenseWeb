from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
from pathlib import Path
import sys

from sqlalchemy import delete, func, or_, select

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.db import AsyncSessionLocal, engine
from app.models.monitor.alarm_record import AlarmRecord
from app.models.monitor.alarm_rule import AlarmRule
from app.models.monitor.datasource import Datasource
from app.models.monitor.device_type import DeviceType
from app.services.monitor.seed import seed_monitoring_baseline


@dataclass
class CleanupScope:
    datasource_count: int
    device_type_count: int
    alarm_rule_count: int
    alarm_record_count: int


async def inspect_scope() -> CleanupScope:
    async with AsyncSessionLocal() as session:
        datasource_count = await session.scalar(
            select(func.count())
            .select_from(Datasource)
            .where(
                or_(
                    Datasource.code.like("collector-%"),
                    Datasource.description == "Created during API test",
                ),
            ),
        )
        device_type_count = await session.scalar(
            select(func.count())
            .select_from(DeviceType)
            .where(
                or_(
                    DeviceType.code.like("line-type-%"),
                    DeviceType.description == "Created during API test",
                ),
            ),
        )
        alarm_rule_count = await session.scalar(
            select(func.count())
            .select_from(AlarmRule)
            .where(
                or_(
                    AlarmRule.code.like("pressure-rule-%"),
                    AlarmRule.name == "Pressure Warning Alarm",
                ),
            ),
        )
        alarm_record_count = await session.scalar(
            select(func.count())
            .select_from(AlarmRecord)
            .where(
                AlarmRecord.rule_id.in_(
                    select(AlarmRule.id).where(
                        or_(
                            AlarmRule.code.like("pressure-rule-%"),
                            AlarmRule.name == "Pressure Warning Alarm",
                        ),
                    ),
                ),
            ),
        )

    return CleanupScope(
        datasource_count=datasource_count or 0,
        device_type_count=device_type_count or 0,
        alarm_rule_count=alarm_rule_count or 0,
        alarm_record_count=alarm_record_count or 0,
    )


async def apply_cleanup() -> CleanupScope:
    async with AsyncSessionLocal() as session:
        test_rule_ids = list(
            (
                await session.scalars(
                    select(AlarmRule.id).where(
                        or_(
                            AlarmRule.code.like("pressure-rule-%"),
                            AlarmRule.name == "Pressure Warning Alarm",
                        ),
                    ),
                )
            ).all(),
        )

        if test_rule_ids:
            await session.execute(delete(AlarmRecord).where(AlarmRecord.rule_id.in_(test_rule_ids)))

        await session.execute(
            delete(AlarmRule).where(
                or_(
                    AlarmRule.code.like("pressure-rule-%"),
                    AlarmRule.name == "Pressure Warning Alarm",
                ),
            ),
        )
        await session.execute(
            delete(DeviceType).where(
                or_(
                    DeviceType.code.like("line-type-%"),
                    DeviceType.description == "Created during API test",
                ),
            ),
        )
        await session.execute(
            delete(Datasource).where(
                or_(
                    Datasource.code.like("collector-%"),
                    Datasource.description == "Created during API test",
                ),
            ),
        )
        await session.commit()

        await seed_monitoring_baseline(session)

    return await inspect_scope()


async def main(apply: bool) -> int:
    before = await inspect_scope()
    print("Cleanup scope before:")
    print(f"  datasources: {before.datasource_count}")
    print(f"  device_types: {before.device_type_count}")
    print(f"  alarm_rules: {before.alarm_rule_count}")
    print(f"  alarm_records: {before.alarm_record_count}")

    if not apply:
        await engine.dispose()
        return 0

    after = await apply_cleanup()
    print("Cleanup scope after:")
    print(f"  datasources: {after.datasource_count}")
    print(f"  device_types: {after.device_type_count}")
    print(f"  alarm_rules: {after.alarm_rule_count}")
    print(f"  alarm_records: {after.alarm_record_count}")

    await engine.dispose()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Remove known API test artifacts from the dev database.")
    parser.add_argument("--apply", action="store_true", help="Execute the cleanup instead of dry-run inspection.")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(main(apply=args.apply)))
