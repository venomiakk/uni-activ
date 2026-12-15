"""Admin moderation & management (features/04-admin-moderation.md). Students never reach these."""

import secrets
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.database import get_db
from app.core.schemas import CamelModel, LocalDateTime
from app.core.time import now_utc
from app.events.dedupe import find_duplicates
from app.events.models import Category, Event, EventSource, EventStatus
from app.events.schemas import EventDetailOut, EventIn, EventOut, EventPage
from app.events.service import ends_after, with_card_relations
from app.ingestion.models import SourceType
from app.organisations.models import Organisation
from app.organisations.router import org_out, upcoming_counts
from app.organisations.schemas import OrganisationIn, OrganisationOut

bearer = HTTPBearer(auto_error=False)


def require_admin(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> None:
    if not creds or not secrets.compare_digest(
        creds.credentials.encode(), settings.admin_api_token.encode()
    ):
        raise HTTPException(401, "Admin token required.", headers={"WWW-Authenticate": "Bearer"})


router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])
Db = Annotated[AsyncSession, Depends(get_db)]


# --- schemas ------------------------------------------------------------------------------------


class Duplicate(CamelModel):
    event: EventOut
    match: float


class RawItemOut(CamelModel):
    id: uuid.UUID
    source_type: str
    source_url: str | None = None
    raw_payload: dict
    extracted_payload: dict | None = None
    fetched_at: LocalDateTime


class AdminEventOut(EventDetailOut):
    raw_items: list[RawItemOut] = []
    duplicates: list[Duplicate] = []


class ReviewItem(CamelModel):
    event: EventOut
    source_name: str | None = None
    source_type: str | None = None
    received_at: LocalDateTime
    duplicates: list[Duplicate]


class ReviewQueue(CamelModel):
    items: list[ReviewItem]


class Stats(CamelModel):
    pending: int
    published: int
    upcoming: int
    organisations: int
    rejected: int


class MergeIn(CamelModel):
    target_event_id: uuid.UUID


# --- helpers ------------------------------------------------------------------------------------


async def load_event(db: AsyncSession, event_id: uuid.UUID) -> Event:
    q = with_card_relations(select(Event).where(Event.id == event_id)).options(
        selectinload(Event.sources).selectinload(EventSource.raw_item)
    )
    event = (await db.scalars(q.execution_options(populate_existing=True))).first()
    if not event:
        raise HTTPException(404, "Event not found.")
    return event


async def admin_out(db: AsyncSession, event: Event) -> AdminEventOut:
    out = AdminEventOut.model_validate(event)
    raws = {s.raw_item.id: s.raw_item for s in event.sources if s.raw_item}
    out.raw_items = [RawItemOut.model_validate(r) for r in raws.values()]
    out.duplicates = [
        Duplicate(event=EventOut.model_validate(e), match=m)
        for e, m in await find_duplicates(db, event)
    ]
    return out


async def apply_event(db: AsyncSession, event: Event, body: EventIn) -> None:
    data = body.model_dump(exclude={"categories"})
    if body.organisation_id and not await db.get(Organisation, body.organisation_id):
        raise HTTPException(422, "Unknown organisation.")
    cats = list(
        (await db.scalars(select(Category).where(Category.slug.in_(body.categories)))).all()
    )
    unknown = set(body.categories) - {c.slug for c in cats}
    if unknown:
        raise HTTPException(422, f"Unknown categories: {', '.join(sorted(unknown))}.")
    for key, value in data.items():
        setattr(event, key, value)
    event.status = str(body.status)
    event.categories = cats


# --- dashboard & inbox --------------------------------------------------------------------------


@router.get("/session")
async def session():
    return {"ok": True}


@router.get("/stats", response_model=Stats)
async def stats(db: Db):
    rows = dict((await db.execute(select(Event.status, func.count()).group_by(Event.status))).all())
    upcoming = await db.scalar(
        select(func.count()).where(Event.status == EventStatus.PUBLISHED, ends_after(now_utc()))
    )
    orgs = await db.scalar(select(func.count()).select_from(Organisation))
    return Stats(
        pending=rows.get(EventStatus.PENDING_REVIEW, 0),
        published=rows.get(EventStatus.PUBLISHED, 0),
        rejected=rows.get(EventStatus.REJECTED, 0),
        upcoming=upcoming or 0,
        organisations=orgs or 0,
    )


@router.get("/review-queue", response_model=ReviewQueue)
async def review_queue(db: Db):
    q = with_card_relations(
        select(Event).where(Event.status == EventStatus.PENDING_REVIEW)
    ).options(selectinload(Event.sources))
    events = (await db.scalars(q)).all()
    items = []
    for e in sorted(
        events,
        key=lambda e: (e.confidence_score if e.confidence_score is not None else -1, e.created_at),
    ):
        src = min(e.sources, key=lambda s: s.created_at) if e.sources else None
        items.append(
            ReviewItem(
                event=EventOut.model_validate(e),
                source_name=src.source_name if src else None,
                source_type=src.source_type if src else None,
                received_at=src.created_at if src else e.created_at,
                duplicates=[
                    Duplicate(event=EventOut.model_validate(d), match=m)
                    for d, m in await find_duplicates(db, e)
                ],
            )
        )
    return ReviewQueue(items=items)


# --- events -------------------------------------------------------------------------------------


@router.get("/events", response_model=EventPage)
async def list_events(
    db: Db,
    status: EventStatus | None = None,
    q: str = "",
    limit: Annotated[int, Query(ge=1, le=200)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
):
    query = select(Event).outerjoin(Organisation, Event.organisation_id == Organisation.id)
    if status:
        query = query.where(Event.status == status)
    for w in q.lower().split()[:8]:
        query = query.where(or_(Event.title.ilike(f"%{w}%"), Organisation.name.ilike(f"%{w}%")))
    total = await db.scalar(select(func.count()).select_from(query.subquery()))
    rows = await db.scalars(
        with_card_relations(query.order_by(Event.start_at.desc()).limit(limit).offset(offset))
    )
    return EventPage(items=list(rows.all()), total=total or 0)


@router.get("/events/{event_id}", response_model=AdminEventOut)
async def event_detail(event_id: uuid.UUID, db: Db):
    return await admin_out(db, await load_event(db, event_id))


@router.post("/events", status_code=201, response_model=AdminEventOut)
async def create_event(body: EventIn, db: Db):
    event = Event()
    await apply_event(db, event, body)
    db.add(event)
    await db.flush()
    db.add(
        EventSource(event_id=event.id, source_type=SourceType.MANUAL, source_name="Added by admin")
    )
    await db.commit()
    return await admin_out(db, await load_event(db, event.id))


@router.put("/events/{event_id}", response_model=AdminEventOut)
async def update_event(event_id: uuid.UUID, body: EventIn, db: Db):
    event = await load_event(db, event_id)
    await apply_event(db, event, body)
    await db.commit()
    return await admin_out(db, await load_event(db, event_id))


@router.delete("/events/{event_id}", status_code=204)
async def delete_event(event_id: uuid.UUID, db: Db):
    event = await load_event(db, event_id)
    await db.delete(event)
    await db.commit()
    return Response(status_code=204)


@router.post("/events/{event_id}/publish", response_model=AdminEventOut)
async def publish_event(event_id: uuid.UUID, db: Db, body: EventIn | None = None):
    event = await load_event(db, event_id)
    if body:
        await apply_event(db, event, body)
    event.status = EventStatus.PUBLISHED
    await db.commit()
    return await admin_out(db, await load_event(db, event_id))


@router.post("/events/{event_id}/reject", response_model=AdminEventOut)
async def reject_event(event_id: uuid.UUID, db: Db):
    event = await load_event(db, event_id)
    event.status = EventStatus.REJECTED
    await db.commit()
    return await admin_out(db, await load_event(db, event_id))


@router.post("/events/{event_id}/merge", response_model=AdminEventOut)
async def merge_event(event_id: uuid.UUID, body: MergeIn, db: Db):
    """Move every source of the duplicate onto the canonical event, then delete the duplicate."""
    if event_id == body.target_event_id:
        raise HTTPException(400, "An event cannot be merged into itself.")
    await load_event(db, event_id)
    await load_event(db, body.target_event_id)
    await db.execute(
        update(EventSource)
        .where(EventSource.event_id == event_id)
        .values(event_id=body.target_event_id)
    )
    await db.execute(delete(Event).where(Event.id == event_id))
    await db.commit()
    db.expunge_all()
    return await admin_out(db, await load_event(db, body.target_event_id))


# --- organisations ------------------------------------------------------------------------------


@router.get("/organisations", response_model=list[OrganisationOut])
async def list_organisations(db: Db):
    counts = await upcoming_counts(db)
    orgs = (await db.scalars(select(Organisation).order_by(Organisation.name))).all()
    return [org_out(o, counts) for o in orgs]


async def save_org(db: AsyncSession, org: Organisation, body: OrganisationIn) -> OrganisationOut:
    for key, value in body.model_dump().items():
        setattr(org, key, value)
    org.type = str(body.type)
    try:
        await db.commit()
    except IntegrityError as err:
        await db.rollback()
        raise HTTPException(409, "Another organisation already uses this slug.") from err
    await db.refresh(org)
    return org_out(org, await upcoming_counts(db))


@router.post("/organisations", status_code=201, response_model=OrganisationOut)
async def create_organisation(body: OrganisationIn, db: Db):
    org = Organisation()
    db.add(org)
    return await save_org(db, org, body)


@router.put("/organisations/{org_id}", response_model=OrganisationOut)
async def update_organisation(org_id: uuid.UUID, body: OrganisationIn, db: Db):
    org = await db.get(Organisation, org_id)
    if not org:
        raise HTTPException(404, "Organisation not found.")
    return await save_org(db, org, body)
