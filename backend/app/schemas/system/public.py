from app.schemas.base import SchemaBase


class PublicBrandingRead(SchemaBase):
    system_title: str
    system_subtitle: str | None = None
    logo_text: str | None = None


class PublicThemeBrandRead(SchemaBase):
    hue: int = 215
    saturation: float = 0.85


class PublicThemeRead(SchemaBase):
    mode: str = "auto"
    preset: str = "industrial-blue"
    brand: PublicThemeBrandRead = PublicThemeBrandRead()
    allow_user_override: bool = True


class PublicSsoProviderRead(SchemaBase):
    enabled: bool = False
    provider: str = "oidc"
    display_name: str = "企业单点登录"
    authorize_path: str = "/api/v1/auth/sso/authorize"
    start_path: str = "/api/v1/auth/sso/start"
