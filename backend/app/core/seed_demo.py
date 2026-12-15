"""Loads ``seed_demo_data`` into the database (idempotent; called from ``app.core.seed``)."""

from __future__ import annotations

import random
import re
import uuid
from collections.abc import Callable
from datetime import date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.seed_demo_data import CATEGORY_MAP, FRESH_POSTS, ORG_TYPE_MAP, ORGS, TEMPLATES
from app.core.time import TZ, now_local
from app.events.models import Category, Event, EventSource, EventStatus
from app.ingestion.models import RawItem, RawItemStatus, SourceType
from app.organisations.models import Organisation

RANDOM_SEED = 20261207


def slugify(name: str) -> str:
    table = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
    return re.sub(r"[^a-z0-9]+", "-", name.translate(table).lower()).strip("-")


def at_local(day: date, hour: int, minute: int = 0) -> datetime:
    return datetime.combine(day, time(hour, minute), TZ)


def _cats(primary: str, tags: list[str]) -> list[str]:
    out: list[str] = []
    for key in [primary, *tags]:
        for slug in CATEGORY_MAP[key]:
            if slug not in out:
                out.append(slug)
    return out


def _source(kind: str, handle: str, org_slug: str) -> dict:
    if kind == "instagram":
        return {
            "source_type": SourceType.SOCIAL,
            "source_name": f"@{handle} on Instagram",
            "source_url": f"https://example.edu/social/instagram/{handle}",
        }
    if kind == "facebook":
        return {
            "source_type": SourceType.SOCIAL,
            "source_name": "Facebook event",
            "source_url": f"https://example.edu/social/facebook/{handle}",
        }
    return {
        "source_type": SourceType.WEB,
        "source_name": f"{handle}.example.edu",
        "source_url": f"https://example.edu/clubs/{org_slug}/news",
    }


async def seed_demo(
    session: AsyncSession,
    seed_id: Callable[[str], uuid.UUID],
    categories: dict[str, Category],
    counts: dict[str, int],
) -> None:
    r = random.Random(RANDOM_SEED)
    now = now_local()
    today = now.date()

    # Organisations
    orgs: dict[str, Organisation] = {}
    for name, short, legacy_type, _poster, handle, _verified, description in ORGS:
        slug = slugify(name)
        org = (await session.scalars(select(Organisation).where(Organisation.slug == slug))).first()
        if org is None:
            org = Organisation(
                id=seed_id(f"org:{slug}"),
                slug=slug,
                name=name,
                short_name=short,
                type=ORG_TYPE_MAP[legacy_type],
                description=description,
                website_url=f"https://example.edu/clubs/{slug}",
                social_links={"instagram": f"https://example.edu/social/instagram/{handle}"},
            )
            session.add(org)
            counts["organisations"] += 1
        orgs[name] = org
    await session.flush()

    # Published events: each template happens 1–3 times between 6 days ago and ~7 weeks ahead
    published: list[Event] = []
    for t_index, (title, cat, tags, org_name, hours, hour, entry, places, desc) in enumerate(
        TEMPLATES
    ):
        org = orgs[org_name]
        handle = ORGS[[o[0] for o in ORGS].index(org_name)][4]
        times = 1 if hours > 20 else 2 + r.randrange(2)
        used: set[int] = set()
        for occurrence in range(times):
            offset = r.randrange(52) - 6
            while offset in used:
                offset += 1
            used.add(offset)
            start = at_local(today + timedelta(days=offset), hour, 0 if r.random() < 0.5 else 30)
            campus, place = r.choice(places)
            kinds = ["instagram", "facebook", "web"][: 1 + r.randrange(3)]
            kind_entry = entry or ("free" if r.random() < 0.85 else "ticket")
            language = r.choice(["pl", "en", "pl/en"])
            # every random draw happens before the existence check, so re-runs stay in step
            price = f"{10 + r.randrange(6) * 5} zł"
            key = f"tul:{t_index}:{occurrence}"
            event = await session.get(Event, seed_id(key))
            if event is None:
                online = campus == "Online"
                event = Event(
                    id=seed_id(key),
                    title=title,
                    summary=desc.split(". ")[0].rstrip(".") + ".",
                    description=desc,
                    start_at=start,
                    end_at=start + timedelta(hours=hours),
                    location_name=place if online else f"{place} · {campus}",
                    is_online=online,
                    online_url=f"https://example.edu/meet/{slugify(title)}" if online else None,
                    registration_url=(
                        f"https://example.edu/register/{slugify(title)}"
                        if kind_entry == "registration"
                        else None
                    ),
                    is_free=kind_entry != "ticket",
                    price_info=price if kind_entry == "ticket" else None,
                    language=language,
                    organisation_id=org.id,
                    status=EventStatus.PUBLISHED,
                    categories=[categories[s] for s in _cats(cat, tags)],
                )
                session.add(event)
                counts["events"] += 1
                for i, kind in enumerate(kinds):
                    session.add(
                        EventSource(
                            id=seed_id(f"{key}:src:{i}"),
                            event_id=event.id,
                            **_source(kind, handle, org.slug),
                        )
                    )
                    counts["event_sources"] += 1
            published.append(event)
    await session.flush()

    # Moderation inbox: re-posts of upcoming events (duplicates) and fresh extracted posts
    upcoming = sorted((e for e in published if e.start_at > now), key=lambda e: e.start_at)
    for i, original in enumerate(upcoming[2:5]):
        if await session.get(RawItem, seed_id(f"tul:dup:{i}:raw")) is not None:
            continue
        await session.refresh(original, attribute_names=["categories"])
        org = next(o for o in orgs.values() if o.id == original.organisation_id)
        start_local = original.start_at.astimezone(TZ)
        text = (
            f"{original.title.upper()} — {start_local:%d.%m.%Y %H:%M}, {original.location_name}. "
            "Zapraszamy! / See you there!"
        )
        await _pending(
            session,
            seed_id,
            counts,
            key=f"tul:dup:{i}",
            title=original.title,
            start=original.start_at,
            end=original.end_at,
            location=original.location_name,
            org=org,
            confidence=0.9,
            category_objs=list(original.categories),
            kind="facebook" if i % 2 else "instagram",
            text=text,
            received=now - timedelta(hours=i + 1),
        )
    for i, (title, org_name, cat, in_days, hhmm, campus, place, conf) in enumerate(FRESH_POSTS):
        org = orgs[org_name]
        day = today + timedelta(days=in_days or 1)
        h, m = (int(x) for x in (hhmm or "12:00").split(":"))
        when = f"{day:%d.%m.%Y} {hhmm}".strip() if in_days else ""
        await _pending(
            session,
            seed_id,
            counts,
            key=f"tul:post:{i}",
            title=title,
            start=at_local(day, h, m),
            end=None,
            location=f"{place} · {campus}" if place else campus,
            org=org,
            confidence=conf,
            category_objs=[categories[s] for s in _cats(cat, [])],
            kind=["instagram", "facebook", "web"][i % 3],
            text=f"{title}! {when} {place} — link w bio / link in bio".replace("  ", " "),
            received=now - timedelta(minutes=90 * (i + 4)),
        )


async def _pending(
    session: AsyncSession,
    seed_id: Callable[[str], uuid.UUID],
    counts: dict[str, int],
    *,
    key: str,
    title: str,
    start: datetime,
    end: datetime | None,
    location: str | None,
    org: Organisation,
    confidence: float,
    category_objs: list[Category],
    kind: str,
    text: str,
    received: datetime,
) -> None:
    # Skip if the item exists — or was already moderated (a merged duplicate keeps its raw item).
    if await session.get(RawItem, seed_id(f"{key}:raw")) is not None:
        return
    handle = next((o[4] for o in ORGS if o[0] == org.name), org.slug)
    source = _source(kind, handle, org.slug)
    raw = RawItem(
        id=seed_id(f"{key}:raw"),
        source_type=source["source_type"],
        external_id=f"synthetic:{key}",
        source_url=source["source_url"],
        raw_payload={"synthetic": True, "channel": kind, "author": f"@{handle}", "text": text},
        extracted_payload={
            "title": title,
            "startAt": start.isoformat(),
            "locationName": location,
            "organisationSlug": org.slug,
            "confidence": confidence,
        },
        processing_status=RawItemStatus.EXTRACTED,
        fetched_at=received,
        processed_at=received,
    )
    event = Event(
        id=seed_id(key),
        title=title,
        start_at=start,
        end_at=end,
        location_name=location,
        organisation_id=org.id,
        status=EventStatus.PENDING_REVIEW,
        confidence_score=confidence,
        categories=category_objs,
    )
    session.add_all([raw, event])
    await session.flush()
    session.add(
        EventSource(
            id=seed_id(f"{key}:src"),
            event_id=event.id,
            raw_item_id=raw.id,
            external_id=raw.external_id,
            created_at=received,
            **source,
        )
    )
    counts["events"] += 1
    counts["event_sources"] += 1
