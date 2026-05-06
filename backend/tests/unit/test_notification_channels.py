from __future__ import annotations

import uuid

from fastapi.testclient import TestClient

from app.main import app


class TestNotificationChannelsApi:
    def test_create_list_test_and_retry_notification_channel(self, auth_headers: dict[str, str], monkeypatch) -> None:
        from app.services.system import notification_channels as notification_channels_service

        sent_messages: list[dict[str, str]] = []

        class _FakeChannel:
            async def send(self, recipient: str, content) -> None:
                sent_messages.append(
                    {
                        "recipient": recipient,
                        "title": content.title,
                        "body": content.body,
                    }
                )

        monkeypatch.setattr(
            notification_channels_service,
            "_build_channel_runtime",
            lambda channel_type, config_json: _FakeChannel(),
        )

        channel_code = f"notify-{uuid.uuid4().hex[:8]}"

        with TestClient(app) as client:
            create_response = client.post(
                "/api/v1/system/notification-channels",
                headers=auth_headers,
                json={
                    "code": channel_code,
                    "name": "QA Email Channel",
                    "channel_type": "email",
                    "enabled": True,
                    "config_json": {
                        "host": "smtp.example.com",
                        "port": 587,
                        "username": "qa@example.com",
                        "password": "secret",
                        "from_email": "qa@example.com",
                        "use_tls": True,
                    },
                    "description": "created by unit test",
                },
            )
            assert create_response.status_code == 201
            channel_payload = create_response.json()
            channel_id = channel_payload["id"]
            assert channel_payload["code"] == channel_code
            assert channel_payload["channel_type"] == "email"

            list_response = client.get(
                "/api/v1/system/notification-channels",
                headers=auth_headers,
            )
            assert list_response.status_code == 200
            listed_channel = next(item for item in list_response.json() if item["code"] == channel_code)
            assert listed_channel["config_json"]["password"] != "secret"
            assert listed_channel["config_json"]["password"]

            update_response = client.put(
                f"/api/v1/system/notification-channels/{channel_id}",
                headers=auth_headers,
                json={
                    "name": "QA Email Channel Updated",
                    "enabled": False,
                },
            )
            assert update_response.status_code == 200
            assert update_response.json()["name"] == "QA Email Channel Updated"
            assert update_response.json()["enabled"] is False

            test_response = client.post(
                f"/api/v1/system/notification-channels/{channel_id}/test",
                headers=auth_headers,
                json={
                    "recipient": "ops@example.com",
                    "title": "Health Alert",
                    "content": "A test notification body",
                },
            )
            assert test_response.status_code == 200
            assert test_response.json()["success"] is True
            assert sent_messages[-1] == {
                "recipient": "ops@example.com",
                "title": "Health Alert",
                "body": "A test notification body",
            }

            log_response = client.get(
                "/api/v1/system/notification-channels/delivery-logs?status=success",
                headers=auth_headers,
            )
            assert log_response.status_code == 200
            logs = log_response.json()
            matched_log = next(
                item for item in logs if item["recipient"] == "ops@example.com" and item["title"] == "Health Alert"
            )
            assert matched_log["status"] == "success"

            retry_response = client.post(
                f"/api/v1/system/notification-channels/delivery-logs/{matched_log['id']}/retry",
                headers=auth_headers,
            )
            assert retry_response.status_code == 200
            assert retry_response.json()["status"] == "success"
            assert sent_messages[-1] == {
                "recipient": "ops@example.com",
                "title": "Health Alert",
                "body": "A test notification body",
            }

            delete_response = client.delete(
                f"/api/v1/system/notification-channels/{channel_id}",
                headers=auth_headers,
            )
            assert delete_response.status_code == 204
