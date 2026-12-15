from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.time import end_of_day, now_utc, start_of_week
from app.events.schemas import EventOut, FeedIn, FeedOut, ScoredEventOut, Signal
from app.events.service import category_names, upcoming_published
from app.recommendations.scoring import WEIGHTS, Profile, Scored, chronological, recommend

router = APIRouter(tags=["recommendations"])


def to_out(s: Scored) -> ScoredEventOut:
    return ScoredEventOut(
        event=EventOut.model_validate(s.event),
        score=s.score,
        reason=s.reason,
        signals=[Signal(label=label, weight=weight) for label, weight in s.signals],
    )


@router.post("/events/feed", response_model=FeedOut)
async def feed(body: FeedIn, db: Annotated[AsyncSession, Depends(get_db)]):
    """Stateless personalised feed: the profile is used for this response only and never stored."""
    now = now_utc()
    names = await category_names(db)
    profile = Profile(
        interests={s for s in body.interests if s in names},
        followed_org_ids=set(body.followed_org_ids),
    )
    events = await upcoming_published(db, now)
    if body.tab == "for_you":
        ranked = recommend(events, profile, names, now)
    elif body.tab == "week":
        week_end = end_of_day(start_of_week(now) + timedelta(days=6))
        ranked = chronological([e for e in events if e.start_at <= week_end], profile, names, now)
    elif body.tab == "following":
        ranked = chronological(
            [e for e in events if e.organisation_id in profile.followed_org_ids],
            profile,
            names,
            now,
        )
    else:
        ranked = chronological(events, profile, names, now)
    return FeedOut(tab=body.tab, items=[to_out(s) for s in ranked[: body.limit]], weights=WEIGHTS)
