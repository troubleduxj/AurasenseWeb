from functools import lru_cache
from urllib.parse import quote_plus

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = Field(default="AurasenseWeb Backend", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    app_debug: bool = Field(default=True, alias="APP_DEBUG")
    api_prefix: str = Field(default="/api/v1", alias="API_PREFIX")
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8000, alias="PORT")

    # CORS (B-09)
    cors_origins: str = Field(default="http://localhost:5173", alias="CORS_ORIGINS")
    cors_allow_credentials: bool = Field(default=True, alias="CORS_ALLOW_CREDENTIALS")
    cors_allow_methods: str = Field(
        default="GET,POST,PUT,DELETE,PATCH,OPTIONS", alias="CORS_ALLOW_METHODS"
    )
    cors_allow_headers: str = Field(default="*", alias="CORS_ALLOW_HEADERS")

    # Rate limiting (B-06)
    rate_limit_default: str = Field(default="100/minute", alias="RATE_LIMIT_DEFAULT")
    rate_limit_auth: str = Field(default="5/minute", alias="RATE_LIMIT_AUTH")

    # Plugin system (B-13)
    plugins: str = Field(default="", alias="PLUGINS")
    monitor_seed_demo_data: bool = Field(
        default=False,
        alias="MONITOR_SEED_DEMO_DATA",
    )

    postgres_host: str = Field(default="127.0.0.1", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_user: str = Field(default="postgres", alias="POSTGRES_USER")
    postgres_password: str = Field(default="change_me", alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(default="device_monitor", alias="POSTGRES_DB")
    postgres_schema: str = Field(default="public", alias="POSTGRES_SCHEMA")

    redis_url: str = Field(default="redis://127.0.0.1:6379/0", alias="REDIS_URL")

    # Provider backends (P2-02)
    cache_provider: str = Field(default="memory", alias="CACHE_PROVIDER")
    cache_redis_url: str | None = Field(default=None, alias="CACHE_REDIS_URL")

    storage_provider: str = Field(default="local", alias="STORAGE_PROVIDER")
    storage_local_dir: str = Field(default="uploads", alias="STORAGE_LOCAL_DIR")
    storage_local_url: str = Field(default="/uploads", alias="STORAGE_LOCAL_URL")
    storage_s3_endpoint: str | None = Field(default=None, alias="STORAGE_S3_ENDPOINT")
    storage_s3_bucket: str = Field(
        default="monitor-platform", alias="STORAGE_S3_BUCKET"
    )
    storage_s3_access_key: str | None = Field(
        default=None, alias="STORAGE_S3_ACCESS_KEY"
    )
    storage_s3_secret_key: str | None = Field(
        default=None, alias="STORAGE_S3_SECRET_KEY"
    )
    storage_s3_region: str = Field(default="us-east-1", alias="STORAGE_S3_REGION")
    storage_s3_public_url: str | None = Field(
        default=None, alias="STORAGE_S3_PUBLIC_URL"
    )

    notification_channels: str = Field(default="in_app", alias="NOTIFICATION_CHANNELS")

    webhook_delivery_mode: str = Field(default="sync", alias="WEBHOOK_DELIVERY_MODE")

    # Task queue / Event bus provider backends (P2-01)
    task_queue_provider: str = Field(default="memory", alias="TASK_QUEUE_PROVIDER")
    task_queue_redis_url: str | None = Field(default=None, alias="TASK_QUEUE_REDIS_URL")
    admin_import_async_enabled: bool = Field(default=True, alias="ADMIN_IMPORT_ASYNC_ENABLED")
    admin_import_async_threshold: int = Field(default=500, alias="ADMIN_IMPORT_ASYNC_THRESHOLD")
    admin_import_chunk_size: int = Field(default=100, alias="ADMIN_IMPORT_CHUNK_SIZE")
    admin_import_source_retention_days: int = Field(default=30, alias="ADMIN_IMPORT_SOURCE_RETENTION_DAYS")
    admin_import_report_retention_days: int = Field(default=180, alias="ADMIN_IMPORT_REPORT_RETENTION_DAYS")
    admin_import_max_file_size_mb: int = Field(default=20, alias="ADMIN_IMPORT_MAX_FILE_SIZE_MB")
    admin_import_allowed_extensions: str = Field(default="json,csv,xlsx", alias="ADMIN_IMPORT_ALLOWED_EXTENSIONS")
    admin_import_queued_timeout_minutes: int = Field(default=30, alias="ADMIN_IMPORT_QUEUED_TIMEOUT_MINUTES")
    admin_import_heartbeat_timeout_minutes: int = Field(default=10, alias="ADMIN_IMPORT_HEARTBEAT_TIMEOUT_MINUTES")
    admin_import_cancelling_timeout_minutes: int = Field(default=10, alias="ADMIN_IMPORT_CANCELLING_TIMEOUT_MINUTES")
    admin_import_max_attempts: int = Field(default=1, alias="ADMIN_IMPORT_MAX_ATTEMPTS")

    event_bus_provider: str = Field(default="memory", alias="EVENT_BUS_PROVIDER")
    event_bus_redis_url: str | None = Field(default=None, alias="EVENT_BUS_REDIS_URL")
    disable_system_bootstrap: bool = Field(
        default=False, alias="DISABLE_SYSTEM_BOOTSTRAP"
    )
    disable_plugin_sync: bool = Field(default=False, alias="DISABLE_PLUGIN_SYNC")
    disable_plugin_migrations: bool = Field(
        default=False, alias="DISABLE_PLUGIN_MIGRATIONS"
    )
    disable_plugin_seed: bool = Field(default=False, alias="DISABLE_PLUGIN_SEED")
    disable_plugin_startup: bool = Field(default=False, alias="DISABLE_PLUGIN_STARTUP")
    disable_scheduler: bool = Field(default=False, alias="DISABLE_SCHEDULER")
    auth_secret_key: str = Field(
        default="aurasenseweb-dev-secret-key",
        alias="AUTH_SECRET_KEY",
    )
    auth_access_token_expire_minutes: int = Field(
        default=480,
        alias="AUTH_ACCESS_TOKEN_EXPIRE_MINUTES",
    )
    auth_password_iterations: int = Field(
        default=600_000,
        alias="AUTH_PASSWORD_ITERATIONS",
    )
    sso_enabled: bool = Field(default=False, alias="SSO_ENABLED")
    sso_provider: str = Field(default="oidc", alias="SSO_PROVIDER")
    sso_display_name: str = Field(default="企业单点登录", alias="SSO_DISPLAY_NAME")
    sso_authorization_endpoint: str = Field(
        default="",
        alias="SSO_AUTHORIZATION_ENDPOINT",
    )
    sso_token_endpoint: str = Field(default="", alias="SSO_TOKEN_ENDPOINT")
    sso_userinfo_endpoint: str = Field(default="", alias="SSO_USERINFO_ENDPOINT")
    sso_client_id: str = Field(default="", alias="SSO_CLIENT_ID")
    sso_client_secret: str = Field(default="", alias="SSO_CLIENT_SECRET")
    sso_scope: str = Field(default="openid profile email", alias="SSO_SCOPE")
    sso_redirect_uri: str = Field(
        default="http://localhost:3100/api/v1/auth/sso/callback",
        alias="SSO_REDIRECT_URI",
    )
    sso_username_claim: str = Field(
        default="preferred_username",
        alias="SSO_USERNAME_CLAIM",
    )
    sso_email_claim: str = Field(default="email", alias="SSO_EMAIL_CLAIM")
    sso_frontend_callback_path: str = Field(
        default="/login/callback",
        alias="SSO_FRONTEND_CALLBACK_PATH",
    )
    sso_state_ttl_seconds: int = Field(
        default=600,
        alias="SSO_STATE_TTL_SECONDS",
    )
    bootstrap_admin_username: str = Field(
        default="admin", alias="BOOTSTRAP_ADMIN_USERNAME"
    )
    bootstrap_admin_password: str = Field(
        default="Admin123!", alias="BOOTSTRAP_ADMIN_PASSWORD"
    )
    bootstrap_admin_display_name: str = Field(
        default="System Administrator",
        alias="BOOTSTRAP_ADMIN_DISPLAY_NAME",
    )

    @property
    def database_url(self) -> str:
        encoded_password = quote_plus(self.postgres_password)
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{encoded_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def enabled_plugins(self) -> list[str]:
        plugins = ["system"]
        for plugin in self.plugins.split(","):
            normalized = plugin.strip()
            if normalized and normalized not in plugins:
                plugins.append(normalized)
        return plugins


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
