"""Performance benchmarks for auth and system management endpoints."""

from fastapi.testclient import TestClient

from app.main import app


class TestAuthBenchmarks:
    def test_benchmark_login(self, auth_headers: dict[str, str], benchmark) -> None:
        """Benchmark the login endpoint.

        ``auth_headers`` fixture ensures the bootstrap admin user is seeded
        before the benchmark runs.
        """
        client = TestClient(app)

        def _login():
            return client.post(
                "/api/v1/auth/login",
                json={"username": "admin", "password": "Admin123!"},
            )

        result = benchmark(_login)
        assert result.status_code == 200

    def test_benchmark_current_user(
        self, auth_headers: dict[str, str], benchmark
    ) -> None:
        """Benchmark the /auth/me endpoint."""
        client = TestClient(app)

        def _get_me():
            return client.get("/api/v1/auth/me", headers=auth_headers)

        result = benchmark(_get_me)
        assert result.status_code == 200


class TestSystemManagementBenchmarks:
    def test_benchmark_list_users(
        self, auth_headers: dict[str, str], benchmark
    ) -> None:
        """Benchmark listing users."""
        client = TestClient(app)

        def _list_users():
            return client.get("/api/v1/system/users", headers=auth_headers)

        result = benchmark(_list_users)
        assert result.status_code == 200

    def test_benchmark_list_roles(
        self, auth_headers: dict[str, str], benchmark
    ) -> None:
        """Benchmark listing roles."""
        client = TestClient(app)

        def _list_roles():
            return client.get("/api/v1/system/roles", headers=auth_headers)

        result = benchmark(_list_roles)
        assert result.status_code == 200

    def test_benchmark_list_menus(
        self, auth_headers: dict[str, str], benchmark
    ) -> None:
        """Benchmark listing menus."""
        client = TestClient(app)

        def _list_menus():
            return client.get("/api/v1/system/menus", headers=auth_headers)

        result = benchmark(_list_menus)
        assert result.status_code == 200

    def test_benchmark_user_access(
        self, auth_headers: dict[str, str], benchmark
    ) -> None:
        """Benchmark the user access endpoint."""
        client = TestClient(app)

        def _get_access():
            return client.get("/api/v1/system/access", headers=auth_headers)

        result = benchmark(_get_access)
        assert result.status_code == 200


class TestHealthBenchmarks:
    def test_benchmark_health_check(self, benchmark) -> None:
        """Benchmark the health check endpoint."""
        client = TestClient(app)

        def _health():
            return client.get("/api/v1/health")

        result = benchmark(_health)
        assert result.status_code == 200

    def test_benchmark_public_branding(self, benchmark) -> None:
        """Benchmark the public branding endpoint."""
        client = TestClient(app)

        def _branding():
            return client.get("/api/v1/system/configs/public/branding")

        result = benchmark(_branding)
        assert result.status_code == 200
