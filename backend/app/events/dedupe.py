"""Semantic duplicate candidates for moderation: fuzzy title match + same day + same organiser."""

import re
import unicodedata
from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.time import local_day
from app.events.models import Event, EventStatus
from app.events.service import with_card_relations

STOP = {
    "the",
    "a",
    "an",
    "and",
    "of",
    "for",
    "in",
    "on",
    "at",
    "to",
    "with",
    "i",
    "w",
    "z",
    "na",
    "do",
}
THRESHOLD = 0.45
WINDOW = timedelta(days=7)


def _words(s: str) -> set[str]:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^\w\s]", " ", s)
    return {w for w in s.split() if w and w not in STOP}


def title_similarity(a: str, b: str) -> float:
    wa, wb = _words(a), _words(b)
    if not wa or not wb:
        return 0.0
    inter = len(wa & wb)
    return inter / (len(wa) + len(wb) - inter)


def match_score(event: Event, other: Event) -> float:
    m = title_similarity(event.title, other.title) * 0.7
    diff = abs((local_day(event.start_at) - local_day(other.start_at)).days)
    if diff == 0:
        m += 0.2
    elif diff <= 1:
        m += 0.08
    if event.organisation_id and event.organisation_id == other.organisation_id:
        m += 0.1
    return min(0.99, round(m, 2))


async def find_duplicates(
    db: AsyncSession, event: Event, limit: int = 3
) -> list[tuple[Event, float]]:
    """Candidates starting within a week of the event, best first."""
    q = with_card_relations(
        select(Event).where(
            Event.id != event.id,
            Event.status != EventStatus.REJECTED,
            Event.start_at.between(event.start_at - WINDOW, event.start_at + WINDOW),
        )
    )
    scored = [(other, match_score(event, other)) for other in (await db.scalars(q)).all()]
    return sorted((x for x in scored if x[1] >= THRESHOLD), key=lambda x: -x[1])[:limit]
