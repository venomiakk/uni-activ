import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.time import now_utc
from app.events.models import Event, EventStatus
from app.events.schemas import EventOut
from app.events.service import ends_after, with_card_relations
from app.organisations.models import Organisation, OrganisationType
from app.organisations.schemas import OrganisationOut

router = APIRouter(tags=["organisations"])
Db = Annotated[AsyncSession, Depends(get_db)]


class OrganisationDetailOut(OrganisationOut):
    events: list[EventOut] = []


async def upcoming_counts(db: AsyncSession) -> dict[uuid.UUID, int]:
    rows = await db.execute(
        select(Event.organisation_id, func.count())
        .where(Event.status == EventStatus.PUBLISHED, ends_after(now_utc()))
        .group_by(Event.organisation_id)
    )
    return {org_id: n for org_id, n in rows.all() if org_id}


def org_out(org: Organisation, counts: dict[uuid.UUID, int]) -> OrganisationOut:
    out = OrganisationOut.model_validate(org)
    out.upcoming_count = counts.get(org.id, 0)
    return out


@router.get("/organisations", response_model=list[OrganisationOut])
async def list_organisations(db: Db, type: OrganisationType | None = None):
    q = select(Organisation).where(Organisation.is_active.is_(True)).order_by(Organisation.name)
    if type:
        q = q.where(Organisation.type == type)
    counts = await upcoming_counts(db)
    return [org_out(o, counts) for o in (await db.scalars(q)).all()]


@router.get("/organisations/{id_or_slug}", response_model=OrganisationDetailOut)
async def organisation_detail(id_or_slug: str, db: Db):
    try:
        cond = Organisation.id == uuid.UUID(id_or_slug)
    except ValueError:
        cond = Organisation.slug == id_or_slug
    org = (
        await db.scalars(select(Organisation).where(cond, Organisation.is_active.is_(True)))
    ).first()
    if not org:
        raise HTTPException(404, "Organisation not found.")
    events = (
        await db.scalars(
            with_card_relations(
                select(Event)
                .where(
                    Event.organisation_id == org.id,
                    Event.status == EventStatus.PUBLISHED,
                    ends_after(now_utc()),
                )
                .order_by(Event.start_at)
            )
        )
    ).all()
    # Built from OrganisationOut: validating the ORM object directly would lazy-load org.events.
    base = OrganisationOut.model_validate(org).model_dump()
    return OrganisationDetailOut(
        **{**base, "upcoming_count": len(events)},
        events=[EventOut.model_validate(e) for e in events],
    )
