"""Event queries shared by the public API, the feed, the calendar and the admin panel."""

from __future__ import annotations

import uuid
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Literal

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.time import DEFAULT_DURATION, end_of_day, now_utc, start_of_day, start_of_week
from app.events.models import Category, Event, EventStatus
from app.organisations.models import Organisation

When = Literal["all", "today", "week", "weekend", "month"]
Sort = Literal["relevance", "date"]


def with_card_relations(q: Select) -> Select:
    return q.options(selectinload(Event.categories), selectinload(Event.organisation))


def ends_after(moment: datetime):
    """SQL: the event has not finished by `moment` (events without an end last 2 hours)."""
    return func.coalesce(Event.end_at, Event.start_at + DEFAULT_DURATION) >= moment


async def category_names(db: AsyncSession) -> dict[str, str]:
    rows = await db.execute(select(Category.slug, Category.name))
    return {slug: name for slug, name in rows.all()}


async def known_category_slugs(db: AsyncSession, slugs: Iterable[str]) -> list[str]:
    wanted = list(dict.fromkeys(slugs))
    if not wanted:
        return []
    rows = await db.scalars(select(Category.slug).where(Category.slug.in_(wanted)))
    known = set(rows.all())
    return [s for s in wanted if s in known]


async def upcoming_published(db: AsyncSession, now: datetime | None = None) -> list[Event]:
    q = with_card_relations(
        select(Event)
        .where(Event.status == EventStatus.PUBLISHED, ends_after(now or now_utc()))
        .order_by(Event.start_at)
    )
    return list((await db.scalars(q)).all())


async def published_by_ids(
    db: AsyncSession, ids: Sequence[uuid.UUID], *, with_sources: bool = False
) -> list[Event]:
    if not ids:
        return []
    q = with_card_relations(
        select(Event)
        .where(Event.status == EventStatus.PUBLISHED, Event.id.in_(list(ids)))
        .order_by(Event.start_at)
    )
    if with_sources:
        q = q.options(selectinload(Event.sources))
    return list((await db.scalars(q)).all())


async def get_event(db: AsyncSession, event_id: uuid.UUID, *, published_only: bool) -> Event | None:
    q = with_card_relations(select(Event).where(Event.id == event_id)).options(
        selectinload(Event.sources)
    )
    if published_only:
        q = q.where(Event.status == EventStatus.PUBLISHED)
    return (await db.scalars(q)).first()


async def similar_events(db: AsyncSession, event: Event, limit: int = 4) -> list[Event]:
    cat_ids = [c.id for c in event.categories]
    if not cat_ids:
        return []
    q = with_card_relations(
        select(Event)
        .where(
            Event.status == EventStatus.PUBLISHED,
            Event.id != event.id,
            ends_after(now_utc()),
            Event.categories.any(Category.id.in_(cat_ids)),
        )
        .order_by(Event.start_at)
        .limit(limit)
    )
    return list((await db.scalars(q)).all())


# --- search -------------------------------------------------------------------------------------


@dataclass
class SearchFilters:
    q: str = ""
    categories: list[str] = field(default_factory=list)
    when: When = "all"
    free: bool = False
    online: bool = False
    organisation: uuid.UUID | None = None
    sort: Sort = "relevance"


def when_range(when: When, now: datetime) -> tuple[datetime, datetime] | None:
    if when == "today":
        return now, end_of_day(now)
    if when == "week":
        return now, end_of_day(start_of_week(now) + timedelta(days=6))
    if when == "weekend":
        monday = start_of_week(now)
        return max(start_of_day(monday + timedelta(days=5)), now), end_of_day(
            monday + timedelta(days=6)
        )
    if when == "month":
        return now, end_of_day(now + timedelta(days=30))
    return None


def _words(q: str) -> list[str]:
    return [w for w in q.lower().split() if w][:8]


def _like(word: str) -> str:
    escaped = word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def text_score(e: Event, words: list[str]) -> int:
    """Title hits weigh more than organiser hits, which weigh more than other hits."""
    s = 0
    for w in words:
        if w in e.title.lower():
            s += 3
        if e.organisation and w in e.organisation.name.lower():
            s += 2
        for text in (e.summary, e.description, e.location_name):
            if text and w in text.lower():
                s += 1
    return s


async def search_events(db: AsyncSession, f: SearchFilters) -> list[Event]:
    now = now_utc()
    q = (
        select(Event)
        .outerjoin(Organisation, Event.organisation_id == Organisation.id)
        .where(Event.status == EventStatus.PUBLISHED, ends_after(now))
    )
    rng = when_range(f.when, now)
    if rng:
        q = q.where(ends_after(rng[0]), Event.start_at <= rng[1])
    if f.categories:
        q = q.where(Event.categories.any(Category.slug.in_(f.categories)))
    if f.free:
        q = q.where(Event.is_free.is_(True))
    if f.online:
        q = q.where(Event.is_online.is_(True))
    if f.organisation:
        q = q.where(Event.organisation_id == f.organisation)
    words = _words(f.q)
    for w in words:
        pattern = _like(w)
        q = q.where(
            or_(
                Event.title.ilike(pattern),
                Event.summary.ilike(pattern),
                Event.description.ilike(pattern),
                Event.location_name.ilike(pattern),
                Organisation.name.ilike(pattern),
            )
        )
    events = list((await db.scalars(with_card_relations(q.order_by(Event.start_at)))).all())
    if words and f.sort == "relevance":
        events.sort(key=lambda e: (-text_score(e, words), e.start_at))
    return events
