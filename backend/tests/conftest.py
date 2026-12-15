"""
Test fixtures.

- ``client``: the app without a database (health checks with a mocked DB).
- ``api``: the app on a real PostgreSQL *test* database, seeded once per run. Each test runs
  inside a transaction that is rolled back afterwards, so tests cannot see each other's writes.

The test database is ``TEST_DATABASE_URL`` or, by default, ``DATABASE_URL`` with ``_test``
appended to the database name (inside Docker: ``uniactiv_test`` next to the dev database). It is
created if missing and its schema is rebuilt at the start of every run. DB tests are skipped if
PostgreSQL is unreachable.
"""

import asyncio
import os
import warnings
from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app


def _test_url() -> str:
    if url := os.environ.get("TEST_DATABASE_URL"):
        return url
    url = make_url(settings.database_url)
    return url.set(database=f"{url.database}_test").render_as_string(hide_password=False)


TEST_URL = _test_url()


async def _prepare_database() -> None:
    url = make_url(TEST_URL)
    admin = create_async_engine(
        url.set(database="postgres"), poolclass=NullPool, isolation_level="AUTOCOMMIT"
    )
    async with admin.connect() as conn:
        exists = await conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": url.database}
        )
        if not exists:
            await conn.execute(text(f'CREATE DATABASE "{url.database}"'))
    await admin.dispose()

    engine = create_async_engine(TEST_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE"))
        await conn.execute(text("CREATE SCHEMA public"))
        available = set(
            (await conn.scalars(text("SELECT name FROM pg_available_extensions"))).all()
        )
        for ext in ("pg_trgm", "unaccent"):
            if ext in available:
                await conn.execute(text(f"CREATE EXTENSION IF NOT EXISTS {ext}"))
        if "pg_trgm" not in available:
            # Some local PostgreSQL builds ship without contrib; the Docker image has it.
            warnings.warn(
                "pg_trgm unavailable: creating the schema without ix_events_title_trgm",
                stacklevel=1,
            )
            events = Base.metadata.tables["events"]
            events.indexes = {i for i in events.indexes if i.name != "ix_events_title_trgm"}
        await conn.run_sync(Base.metadata.create_all)

    from app.core.seed import seed_database

    async with async_sessionmaker(engine, expire_on_commit=False)() as session:
        await seed_database(session)
    await engine.dispose()


@pytest.fixture(scope="session")
def database() -> str:
    try:
        asyncio.run(_prepare_database())
    except (OSError, ConnectionError) as err:
        pytest.skip(f"PostgreSQL test database unreachable ({err})")
    return TEST_URL


@pytest.fixture
async def db_session(database: str) -> AsyncIterator[AsyncSession]:
    engine = create_async_engine(database, poolclass=NullPool)
    conn = await engine.connect()
    outer = await conn.begin()
    factory = async_sessionmaker(
        bind=conn, expire_on_commit=False, join_transaction_mode="create_savepoint"
    )
    async with factory() as session:
        yield session
    await outer.rollback()
    await conn.close()
    await engine.dispose()


@pytest.fixture
async def api(db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    """Client whose requests share the test transaction (a fresh session per request)."""
    bind = db_session.bind
    factory = async_sessionmaker(
        bind=bind, expire_on_commit=False, join_transaction_mode="create_savepoint"
    )

    async def override() -> AsyncIterator[AsyncSession]:
        async with factory() as session:
            yield session

    app.dependency_overrides[get_db] = override
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {settings.admin_api_token}"}


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
