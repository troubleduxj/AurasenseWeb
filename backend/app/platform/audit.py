"""Audit log enhancements: diff computation and soft replay.

Usage::

    from app.platform.audit import compute_diff, AuditReplayEngine

    diff = compute_diff(before={"name": "Alice"}, after={"name": "Bob"})
    # diff == {"name": {"old": "Alice", "new": "Bob"}}

    engine = AuditReplayEngine()
    await engine.replay(session, audit_log_entry)
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.audit_log import SystemAuditLog


def compute_diff(
    before: dict[str, Any] | None,
    after: dict[str, Any] | None,
) -> dict[str, Any] | None:
    """Return a field-level diff mapping.

    The result is ``None`` when both inputs are ``None`` or identical.
    Otherwise each changed field maps to ``{"old": ..., "new": ...}``.
    """
    b = before or {}
    a = after or {}
    all_keys = set(b) | set(a)
    diff = {}
    for key in all_keys:
        old = b.get(key)
        new = a.get(key)
        if old != new:
            diff[key] = {"old": old, "new": new}
    return diff if diff else None


class AuditReplayEngine:
    """Soft-replay engine that restores an entity to its ``before_value``.

    Replay is *soft* because it creates a new audit log entry rather than
    deleting history.  Callers must provide a ``resolver`` callback that
    maps ``(entity_type, entity_id)`` to the actual SQLAlchemy instance.
    """

    async def replay(
        self,
        session: AsyncSession,
        log_entry: SystemAuditLog,
        resolver: Any | None = None,
    ) -> dict[str, Any] | None:
        """Restore the entity referenced by *log_entry* to ``before_value``.

        Returns the applied ``before_value`` dict, or ``None`` if replay
        is not possible (missing ``before_value`` or unsupported action).
        """
        if log_entry.action not in ("update", "delete"):
            return None
        if log_entry.before_value is None:
            return None

        if resolver is not None:
            entity = await resolver(log_entry.target_type, log_entry.target_id)
            if entity is not None:
                for key, value in log_entry.before_value.items():
                    setattr(entity, key, value)

        # Record the replay as a new audit log entry for traceability.
        replay_log = SystemAuditLog(
            actor_user_id=log_entry.actor_user_id,
            actor_username=log_entry.actor_username,
            module="audit",
            action="replay",
            target_type=log_entry.target_type,
            target_id=log_entry.target_id,
            target_name=log_entry.target_name,
            status="success",
            message=f"Replayed from audit log {log_entry.id}",
            detail={"original_log_id": str(log_entry.id)},
            after_value=log_entry.before_value,
        )
        session.add(replay_log)
        await session.flush()
        return log_entry.before_value
