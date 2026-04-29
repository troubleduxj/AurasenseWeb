"""Unit tests for the data-permission engine."""

from uuid import UUID

import pytest
from sqlalchemy import Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.platform.data_permission import DataPermissionEngine, DataPermissionRule


class _Base(DeclarativeBase):
    pass


class _FakeEntity(_Base):
    __tablename__ = "fake_entities"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(36), nullable=False)
    department_id: Mapped[str] = mapped_column(String(36), nullable=False)
    secret: Mapped[str] = mapped_column(String(64), nullable=False)


@pytest.fixture
def engine():
    return create_engine("sqlite:///:memory:")


@pytest.fixture
def db_session(engine):
    _Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    _Base.metadata.drop_all(engine)


@pytest.fixture
def dp_engine():
    engine = DataPermissionEngine()
    yield engine
    engine.clear()


class TestDataPermissionEngine:
    # ------------------------------------------------------------------
    # Rule registration & matching
    # ------------------------------------------------------------------

    def test_register_and_rules_for(self, dp_engine: DataPermissionEngine) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["admin"],
                row_filter={"department_id": "${user.dept_id}"},
                priority=10,
            )
        )
        rules = dp_engine.rules_for("fake_entities", ["admin"])
        assert len(rules) == 1
        assert rules[0].priority == 10

    def test_global_rule_matches_all_roles(
        self, dp_engine: DataPermissionEngine
    ) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=[],
                hidden_fields=["secret"],
            )
        )
        assert len(dp_engine.rules_for("fake_entities", ["user"])) == 1
        assert len(dp_engine.rules_for("fake_entities", ["admin"])) == 1

    def test_no_matching_rules(self, dp_engine: DataPermissionEngine) -> None:
        assert dp_engine.rules_for("fake_entities", ["admin"]) == []

    # ------------------------------------------------------------------
    # Row-level SQL filtering
    # ------------------------------------------------------------------

    def test_apply_query_filter_literal(self, dp_engine, db_session, engine) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["dept_user"],
                row_filter={"department_id": "dept-a"},
            )
        )
        # seed data
        db_session.add_all(
            [
                _FakeEntity(id=1, owner_id="u1", department_id="dept-a", secret="s1"),
                _FakeEntity(id=2, owner_id="u2", department_id="dept-b", secret="s2"),
            ]
        )
        db_session.commit()

        query = select(_FakeEntity)
        filtered = dp_engine.apply_query_filter(
            query, _FakeEntity, "fake_entities", ["dept_user"], {}
        )
        result = db_session.execute(filtered).scalars().all()
        assert len(result) == 1
        assert result[0].department_id == "dept-a"

    def test_apply_query_filter_context_variable(
        self, dp_engine, db_session, engine
    ) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["owner"],
                row_filter={"owner_id": "${user.id}"},
            )
        )
        db_session.add_all(
            [
                _FakeEntity(id=1, owner_id="uuid-1", department_id="d1", secret="s1"),
                _FakeEntity(id=2, owner_id="uuid-2", department_id="d2", secret="s2"),
            ]
        )
        db_session.commit()

        query = select(_FakeEntity)
        filtered = dp_engine.apply_query_filter(
            query, _FakeEntity, "fake_entities", ["owner"], {"user": {"id": "uuid-1"}}
        )
        result = db_session.execute(filtered).scalars().all()
        assert len(result) == 1
        assert result[0].owner_id == "uuid-1"

    # ------------------------------------------------------------------
    # Post-query row guard
    # ------------------------------------------------------------------

    def test_can_access_row(self, dp_engine: DataPermissionEngine) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["dept_user"],
                row_filter={"department_id": "${user.dept_id}"},
            )
        )
        row = {"id": 1, "department_id": "dept-a", "secret": "x"}
        assert dp_engine.can_access_row(
            row, "fake_entities", ["dept_user"], {"user": {"dept_id": "dept-a"}}
        )
        assert not dp_engine.can_access_row(
            row, "fake_entities", ["dept_user"], {"user": {"dept_id": "dept-b"}}
        )

    # ------------------------------------------------------------------
    # Field-level filtering
    # ------------------------------------------------------------------

    def test_field_filter_visible(self, dp_engine: DataPermissionEngine) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["limited"],
                visible_fields=["id", "owner_id"],
            )
        )
        data = {"id": "1", "owner_id": "u1", "secret": "x", "department_id": "d1"}
        result = dp_engine.apply_field_filter(data, "fake_entities", ["limited"])
        assert set(result.keys()) == {"id", "owner_id"}

    def test_field_filter_hidden(self, dp_engine: DataPermissionEngine) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["admin"],
                hidden_fields=["secret"],
            )
        )
        data = {"id": "1", "owner_id": "u1", "secret": "x"}
        result = dp_engine.apply_field_filter(data, "fake_entities", ["admin"])
        assert "secret" not in result
        assert "id" in result

    def test_field_filter_combined_visible_and_hidden(
        self, dp_engine: DataPermissionEngine
    ) -> None:
        dp_engine.register(
            DataPermissionRule(
                entity_type="fake_entities",
                role_codes=["mixed"],
                visible_fields=["id", "owner_id", "secret"],
                hidden_fields=["secret"],
            )
        )
        data = {"id": "1", "owner_id": "u1", "secret": "x", "extra": "y"}
        result = dp_engine.apply_field_filter(data, "fake_entities", ["mixed"])
        assert set(result.keys()) == {"id", "owner_id"}

    def test_field_filter_no_rules_returns_copy(
        self, dp_engine: DataPermissionEngine
    ) -> None:
        data = {"id": "1", "secret": "x"}
        result = dp_engine.apply_field_filter(data, "fake_entities", ["nobody"])
        assert result == data
        assert result is not data
