from sqlalchemy.ext.asyncio import AsyncSession

from app.core.seed import seed_database


async def test_seed_is_idempotent(db_session: AsyncSession) -> None:
    """The test database is already seeded once; a second run must create nothing."""
    counts = await seed_database(db_session)
    assert counts == {"categories": 0, "organisations": 0, "events": 0, "event_sources": 0}
