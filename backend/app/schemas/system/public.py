from app.schemas.base import SchemaBase


class PublicBrandingRead(SchemaBase):
    system_title: str
    system_subtitle: str | None = None
    logo_text: str | None = None
