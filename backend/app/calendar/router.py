import re
import uuid
from datetime import date, datetime, time, timedelta
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import Field, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.calendar.ics import to_ics
from app.core.database import get_db
from app.core.schemas import CamelModel
from app.core.time import TZ, effective_end, local_day, now_local, now_utc
from app.events.models import Event, EventStatus
from app.events.schemas import EventOut
from app.events.service import category_names, published_by_ids, with_card_relations
from app.recommendations.scoring import SUGGEST_THRESHOLD, Profile, score_event

router = APIRouter(tags=["calendar"])
Db = Annotated[AsyncSession, Depends(get_db)]
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class CalendarIn(CamelModel):
    month: str | None = None
    interests: list[str] = Field(default_factory=list, max_length=20)
    followed_org_ids: list[uuid.UUID] = Field(default_factory=list, max_length=200)
    saved_event_ids: list[uuid.UUID] = Field(default_factory=list, max_length=500)

    @field_validator("month")
    @classmethod
    def valid_month(cls, v: str | None) -> str | None:
        if v is not None and not MONTH.match(v):
            raise ValueError("Use the YYYY-MM format.")
        return v


class CalendarItem(CamelModel):
    event: EventOut
    kind: Literal["saved", "followed", "suggested"]
    day: date


class CalendarOut(CamelModel):
    month: str
    grid_start: date
    items: list[CalendarItem]


@router.post("/calendar", response_model=CalendarOut)
async def month_view(body: CalendarIn, db: Db):
    month = body.month or now_local().strftime("%Y-%m")
    first = date.fromisoformat(f"{month}-01")
    grid_start = first - timedelta(days=first.weekday())
    grid_end = grid_start + timedelta(days=42)
    start = datetime.combine(grid_start, time.min, TZ)
    end = datetime.combine(grid_end, time.min, TZ)

    q = with_card_relations(
        select(Event)
        .where(Event.status == EventStatus.PUBLISHED, Event.start_at >= start, Event.start_at < end)
        .order_by(Event.start_at)
    )
    events = (await db.scalars(q)).all()
    names = await category_names(db)
    profile = Profile(interests=set(body.interests), followed_org_ids=set(body.followed_org_ids))
    saved, now = set(body.saved_event_ids), now_utc()

    items: list[CalendarItem] = []
    for e in events:
        if e.id in saved:
            kind = "saved"
        elif e.organisation_id in profile.followed_org_ids:
            kind = "followed"
        elif e.start_at >= now and score_event(e, profile, names, now).score >= SUGGEST_THRESHOLD:
            kind = "suggested"
        else:
            continue
        items.append(
            CalendarItem(event=EventOut.model_validate(e), kind=kind, day=local_day(e.start_at))
        )
    return CalendarOut(month=month, grid_start=grid_start, items=items)


@router.get("/calendar/export.ics", response_class=Response)
async def export_saved(db: Db, ids: Annotated[str, Query(max_length=200 * 37)] = ""):
    try:
        wanted = [uuid.UUID(x) for x in ids.split(",") if x.strip()][:200]
    except ValueError as err:
        raise HTTPException(422, "ids must be comma-separated UUIDs.") from err
    now = now_utc()
    events = [
        e
        for e in await published_by_ids(db, wanted, with_sources=True)
        if effective_end(e.start_at, e.end_at) >= now
    ]
    return Response(
        to_ics(events, name="My saved events"),
        media_type="text/calendar; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="uniactiv-saved.ics"'},
    )
