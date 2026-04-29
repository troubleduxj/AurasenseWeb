from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    project_name: str = "aurasenseweb-sample"
    database_url: str = (
        "postgresql+asyncpg://postgres:postgres@localhost/aurasenseweb-sample"
    )
    auth_secret_key: str = "change-me"
    auth_access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()
