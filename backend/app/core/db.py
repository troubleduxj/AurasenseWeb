from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings

connect_args: dict[str, object] = {}
execution_options: dict[str, object] = {}

if settings.postgres_schema and settings.postgres_schema != "public":
    connect_args["server_settings"] = {"search_path": f"{settings.postgres_schema},public"}
    execution_options["schema_translate_map"] = {None: settings.postgres_schema}

engine = create_async_engine(
    settings.database_url,
    echo=settings.app_debug,
    future=True,
    poolclass=NullPool,
    connect_args=connect_args,
    execution_options=execution_options,
)
AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session
