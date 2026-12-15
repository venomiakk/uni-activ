"""
Stateless, explainable recommendation score (features/02-personalised-feed.md, OD-3 option A).

Each upcoming event gets points from transparent signals; the strongest personal signal becomes the
"Because you…" line on the card. Nothing about the student is stored: interests and followed
organisations arrive in the request.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from app.events.models import Event

WEIGHTS: dict[str, float] = {
    "interest_primary": 3.0,  # first event category that matches an interest
    "interest_extra": 1.0,  # each further matching category (max 2)
    "followed_org": 2.5,  # organiser is followed
    "soon_2d": 1.5,
    "soon_7d": 1.0,
    "soon_14d": 0.5,
    "far_away": -0.5,  # more than 30 days out
    "same_org_penalty": 1.0,  # diversity: per earlier pick from the same organiser
}
SUGGEST_THRESHOLD = 4.0  # calendar "suggested" events
PERSONAL_PREFIXES = ("Because", "Also matches", "From")


@dataclass
class Profile:
    interests: set[str] = field(default_factory=set)
    followed_org_ids: set[uuid.UUID] = field(default_factory=set)


@dataclass
class Scored:
    event: Event
    score: float
    reason: str
    signals: list[tuple[str, float]]


def _category_slugs(e: Event) -> list[str]:
    return [c.slug for c in sorted(e.categories, key=lambda c: (c.sort_order, c.slug))]


def score_event(e: Event, profile: Profile, names: dict[str, str], now: datetime) -> Scored:
    signals: list[tuple[str, float]] = []

    matches = [s for s in _category_slugs(e) if s in profile.interests]
    if matches:
        signals.append(
            (f"Because you picked {names.get(matches[0], matches[0])}", WEIGHTS["interest_primary"])
        )
        for slug in matches[1:3]:
            signals.append((f"Also matches {names.get(slug, slug)}", WEIGHTS["interest_extra"]))
    if e.organisation_id and e.organisation_id in profile.followed_org_ids:
        org_name = e.organisation.name if e.organisation else "a club"
        signals.append((f"From {org_name}, which you follow", WEIGHTS["followed_org"]))

    days = (e.start_at - now).total_seconds() / 86400
    if days <= 2:
        signals.append(("Happening soon", WEIGHTS["soon_2d"]))
    elif days <= 7:
        signals.append(("This week", WEIGHTS["soon_7d"]))
    elif days <= 14:
        signals.append(("Within two weeks", WEIGHTS["soon_14d"]))
    elif days > 30:
        signals.append(("More than a month away", WEIGHTS["far_away"]))

    score = round(sum(w for _, w in signals), 2)
    personal = sorted(
        (s for s in signals if s[0].startswith(PERSONAL_PREFIXES)), key=lambda s: -s[1]
    )
    reason = personal[0][0] if personal else "Coming up soon"
    return Scored(e, score, reason, signals)


def recommend(
    events: list[Event], profile: Profile, names: dict[str, str], now: datetime
) -> list[Scored]:
    """Personalised ranking with a greedy diversity pass so one club cannot take over the feed."""
    pool = sorted(
        (score_event(e, profile, names, now) for e in events),
        key=lambda s: (-s.score, s.event.start_at),
    )
    out: list[Scored] = []
    per_org: dict[uuid.UUID | None, int] = {}

    def adjusted(s: Scored) -> float:
        org = s.event.organisation_id
        return s.score - (per_org.get(org, 0) * WEIGHTS["same_org_penalty"] if org else 0)

    while pool:
        best = max(
            range(len(pool)), key=lambda i: (adjusted(pool[i]), -pool[i].event.start_at.timestamp())
        )
        pick = pool.pop(best)
        per_org[pick.event.organisation_id] = per_org.get(pick.event.organisation_id, 0) + 1
        out.append(pick)
    return out


def chronological(
    events: list[Event], profile: Profile, names: dict[str, str], now: datetime
) -> list[Scored]:
    """Unpersonalised baseline (RQ5): plain start-time order, scores shown only for transparency."""
    return [score_event(e, profile, names, now) for e in sorted(events, key=lambda e: e.start_at)]
