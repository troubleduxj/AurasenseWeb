"""Sample plugin – demonstrates the Plugin protocol."""

from typing import Any

from fastapi import APIRouter

from app.platform.plugin import Plugin


class SamplePlugin(Plugin):
    name = "sample"
    version = "0.1.0"
    dependencies: list[str] = []

    def register_routes(self, router: APIRouter) -> None:
        @router.get("/sample/hello")
        async def hello() -> dict[str, str]:
            return {"message": "Hello from sample plugin!"}

    def register_permissions(self) -> list[str]:
        return ["sample:read"]

    def register_menus(self) -> list[dict[str, Any]]:
        return [
            {
                "code": "sample_root",
                "title": "Sample",
                "path": "/sample",
                "route_name": "sample",
                "component": "Layout",
                "icon": "experiment",
                "menu_type": "directory",
                "sort": 900,
                "children": [
                    {
                        "code": "sample_hello",
                        "title": "Hello",
                        "path": "/sample/hello",
                        "route_name": "sample_hello",
                        "component": "sample/hello/index",
                        "menu_type": "page",
                        "sort": 1,
                        "permission_code": "sample:read",
                    },
                ],
            },
        ]

    async def seed_data(self, session: Any) -> None:
        # Seed plugin-specific baseline data if needed
        pass
