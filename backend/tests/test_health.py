import pytest
from httpx import AsyncClient


async def test_health_ok(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    async def mock_check_db() -> bool:
        return True

    monkeypatch.setattr("app.main.check_db_connection", mock_check_db)

    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


async def test_health_degraded(client: AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:
    async def mock_check_db() -> bool:
        return False

    monkeypatch.setattr("app.main.check_db_connection", mock_check_db)

    response = await client.get("/health")
    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "unreachable"}
