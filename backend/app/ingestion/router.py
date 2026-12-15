"""Anonymous "suggest an event" submissions (features/04-admin-moderation.md)."""

import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.schemas import CamelModel, LocalDateTime
from app.core.time import TZ, now_utc
from app.events.models import Category, Event, EventSource, EventStatus
from app.events.service import known_category_slugs
from app.ingestion.models import RawItem, RawItemStatus, SourceType
from app.organisations.models import Organisation

router = APIRouter(tags=["submissions"])


class SubmissionIn(CamelModel):
    title: str = Field(min_length=3, max_length=300)
    start_at: LocalDateTime
    end_at: LocalDateTime | None = None
    location_name: str | None = Field(default=None, max_length=255)
    organisation_id: uuid.UUID | None = None
    categories: list[str] = Field(default_factory=list, max_length=6)
    description: str | None = Field(default=None, max_length=4000)
    source_url: str | None = Field(default=None, max_length=2000)
    contact_email: str | None = Field(default=None, max_length=255)

    @field_validator("location_name", "description", "source_url", "contact_email", mode="before")
    @classmethod
    def blank_to_none(cls, v: Any) -> Any:
        return None if isinstance(v, str) and not v.strip() else v

    @field_validator("source_url")
    @classmethod
    def http_only(cls, v: str | None) -> str | None:
        if v and not v.lower().startswith(("http://", "https://")):
            raise ValueError("The link must start with http:// or https://")
        return v


class SubmissionOut(CamelModel):
    id: uuid.UUID
    status: str


@router.post("/submissions", status_code=201, response_model=SubmissionOut)
async def submit_event(body: SubmissionIn, db: Annotated[AsyncSession, Depends(get_db)]):
    start = body.start_at if body.start_at.tzinfo else body.start_at.replace(tzinfo=TZ)
    end = (
        body.end_at
        if (body.end_at is None or body.end_at.tzinfo)
        else body.end_at.replace(tzinfo=TZ)
    )
    if start < now_utc():
        raise HTTPException(422, "The event has to be in the future.")
    if end and end < start:
        raise HTTPException(422, "The end time is before the start time.")
    if body.organisation_id and not await db.get(Organisation, body.organisation_id):
        raise HTTPException(422, "Unknown organisation.")

    slugs = await known_category_slugs(db, body.categories)
    categories = list((await db.scalars(select(Category).where(Category.slug.in_(slugs)))).all())

    raw_id = uuid.uuid4()
    raw = RawItem(
        id=raw_id,
        source_type=SourceType.MANUAL,
        external_id=f"submission:{raw_id}",
        source_url=body.source_url,
        raw_payload={"kind": "student_suggestion", **body.model_dump(mode="json", by_alias=True)},
        extracted_payload=None,
        processing_status=RawItemStatus.EXTRACTED,
        processed_at=now_utc(),
    )
    event = Event(
        title=body.title.strip(),
        description=body.description,
        start_at=start,
        end_at=end,
        location_name=body.location_name,
        organisation_id=body.organisation_id,
        status=EventStatus.PENDING_REVIEW,
        confidence_score=None,
        categories=categories,
    )
    db.add_all([raw, event])
    await db.flush()
    db.add(
        EventSource(
            event_id=event.id,
            raw_item_id=raw.id,
            source_type=SourceType.MANUAL,
            source_name="Student suggestion",
            source_url=body.source_url,
            external_id=raw.external_id,
        )
    )
    await db.commit()
    return SubmissionOut(id=event.id, status=EventStatus.PENDING_REVIEW)
