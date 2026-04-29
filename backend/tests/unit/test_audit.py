"""Unit tests for audit log enhancements (diff + replay)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from app.platform.audit import AuditReplayEngine, compute_diff


class TestComputeDiff:
    def test_empty_inputs_return_none(self) -> None:
        assert compute_diff(None, None) is None

    def test_identical_dicts_return_none(self) -> None:
        d = {"name": "Alice", "age": 30}
        assert compute_diff(d, d) is None

    def test_added_field(self) -> None:
        before = {"name": "Alice"}
        after = {"name": "Alice", "age": 30}
        diff = compute_diff(before, after)
        assert diff == {"age": {"old": None, "new": 30}}

    def test_removed_field(self) -> None:
        before = {"name": "Alice", "age": 30}
        after = {"name": "Alice"}
        diff = compute_diff(before, after)
        assert diff == {"age": {"old": 30, "new": None}}

    def test_changed_field(self) -> None:
        before = {"name": "Alice"}
        after = {"name": "Bob"}
        diff = compute_diff(before, after)
        assert diff == {"name": {"old": "Alice", "new": "Bob"}}

    def test_multiple_changes(self) -> None:
        before = {"a": 1, "b": 2, "c": 3}
        after = {"a": 1, "b": 20, "d": 4}
        diff = compute_diff(before, after)
        assert diff == {
            "b": {"old": 2, "new": 20},
            "c": {"old": 3, "new": None},
            "d": {"old": None, "new": 4},
        }

    def test_nested_values_treated_as_opaque(self) -> None:
        before = {"meta": {"x": 1}}
        after = {"meta": {"x": 2}}
        diff = compute_diff(before, after)
        # The nested dict is compared as a whole.
        assert diff is not None
        assert "meta" in diff
        assert diff["meta"]["old"] == {"x": 1}
        assert diff["meta"]["new"] == {"x": 2}


class TestAuditReplayEngine:
    @pytest.mark.anyio
    async def test_replay_update_success(self) -> None:
        session = AsyncMock()
        entry = MagicMock()
        entry.action = "update"
        entry.target_type = "user"
        entry.target_id = "123"
        entry.target_name = "Alice"
        entry.before_value = {"name": "Alice", "age": 29}
        entry.id = "log-uuid"
        entry.actor_user_id = None
        entry.actor_username = None

        engine = AuditReplayEngine()
        result = await engine.replay(session, entry)

        assert result == {"name": "Alice", "age": 29}
        session.add.assert_called_once()
        session.flush.assert_awaited_once()

    @pytest.mark.anyio
    async def test_replay_with_resolver(self) -> None:
        session = AsyncMock()
        entity = MagicMock()
        resolver = AsyncMock(return_value=entity)

        entry = MagicMock()
        entry.action = "update"
        entry.target_type = "user"
        entry.target_id = "456"
        entry.target_name = "Bob"
        entry.before_value = {"status": "inactive"}
        entry.id = "log-2"
        entry.actor_user_id = None
        entry.actor_username = None

        engine = AuditReplayEngine()
        result = await engine.replay(session, entry, resolver=resolver)

        assert result == {"status": "inactive"}
        resolver.assert_awaited_once_with("user", "456")
        assert entity.status == "inactive"

    @pytest.mark.anyio
    async def test_replay_skips_unsupported_action(self) -> None:
        session = AsyncMock()
        entry = MagicMock()
        entry.action = "create"
        entry.before_value = None

        engine = AuditReplayEngine()
        result = await engine.replay(session, entry)
        assert result is None
        session.add.assert_not_called()

    @pytest.mark.anyio
    async def test_replay_skips_missing_before_value(self) -> None:
        session = AsyncMock()
        entry = MagicMock()
        entry.action = "update"
        entry.before_value = None

        engine = AuditReplayEngine()
        result = await engine.replay(session, entry)
        assert result is None
        session.add.assert_not_called()

    @pytest.mark.anyio
    async def test_replay_delete_action(self) -> None:
        session = AsyncMock()
        entry = MagicMock()
        entry.action = "delete"
        entry.target_type = "user"
        entry.target_id = "789"
        entry.target_name = "Charlie"
        entry.before_value = {"name": "Charlie", "active": True}
        entry.id = "log-3"
        entry.actor_user_id = None
        entry.actor_username = None

        engine = AuditReplayEngine()
        result = await engine.replay(session, entry)
        assert result == {"name": "Charlie", "active": True}
        session.add.assert_called_once()
