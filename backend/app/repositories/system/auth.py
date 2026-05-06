from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.user import SystemUser


async def get_user_by_username(session: AsyncSession, username: str) -> SystemUser | None:
    statement = select(SystemUser).where(SystemUser.username == username)
    return await session.scalar(statement)


async def get_user_by_email(session: AsyncSession, email: str) -> SystemUser | None:
    statement = select(SystemUser).where(SystemUser.email == email)
    return await session.scalar(statement)


async def get_user_by_id(session: AsyncSession, user_id: UUID) -> SystemUser | None:
    return await session.get(SystemUser, user_id)
