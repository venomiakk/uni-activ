import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.calendar.ics import to_ics
from app.core.database import get_db
from app.events.models import Category
from app.events.schemas import CategoryOut, EventDetailOut, EventOut, EventPage, LookupIn
from app.events.service import (
    SearchFilters,
    Sort,
    When,
    get_event,
    known_category_slugs,
    published_by_ids,
    search_events,
    similar_events,
)

router = APIRouter(tags=["events"])
Db = Annotated[AsyncSession, Depends(get_db)]


@router.get("/categories", response_model=list[CategoryOut])
async def list_categories(db: Db):
    return (await db.scalars(select(Category).order_by(Category.sort_order, Category.slug))).all()


@router.get("/events", response_model=EventPage)
async def list_events(
    db: Db,
    q: str = "",
    categories: str = "",
    when: When = "all",
    free: bool = False,
    online: bool = False,
    organisation: uuid.UUID | None = None,
    sort: Sort = "relevance",
    limit: Annotated[int, Query(ge=1, le=100)] = 40,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    slugs = await known_category_slugs(db, (s.strip() for s in categories.split(",") if s.strip()))
    if categories.strip() and not slugs:
        return EventPage(items=[], total=0)
    events = await search_events(
        db,
        SearchFilters(
            q=q.strip(),
            categories=slugs,
            when=when,
            free=free,
            online=online,
            organisation=organisation,
            sort=sort,
        ),
    )
    return EventPage(items=events[offset : offset + limit], total=len(events))


@router.post("/events/lookup", response_model=list[EventOut])
async def lookup_events(body: LookupIn, db: Db):
    return await published_by_ids(db, body.ids)


@router.get("/events/{event_id}", response_model=EventDetailOut)
async def event_detail(event_id: uuid.UUID, db: Db):
    event = await get_event(db, event_id, published_only=True)
    if not event:
        raise HTTPException(404, "Event not found.")
    out = EventDetailOut.model_validate(event)
    out.similar = [EventOut.model_validate(e) for e in await similar_events(db, event)]
    return out


@router.get("/events/{event_id}/ics", response_class=Response)
async def event_ics(event_id: uuid.UUID, db: Db):
    event = await get_event(db, event_id, published_only=True)
    if not event:
        raise HTTPException(404, "Event not found.")
    return Response(
        to_ics([event], name=event.title),
        media_type="text/calendar; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="event-{event.id}.ics"'},
    )
