import uuid
from typing import Any, Literal

from pydantic import Field, field_validator, model_validator

from app.core.schemas import CamelModel, LocalDateTime
from app.core.time import TZ
from app.events.models import EventStatus
from app.organisations.schemas import OrganisationRef


class CategoryOut(CamelModel):
    slug: str
    name: str
    description: str | None = None
    icon: str | None = None
    sort_order: int = 0


class EventOut(CamelModel):
    id: uuid.UUID
    title: str
    summary: str | None = None
    start_at: LocalDateTime
    end_at: LocalDateTime | None = None
    is_all_day: bool = False
    location_name: str | None = None
    location_address: str | None = None
    is_online: bool = False
    online_url: str | None = None
    registration_url: str | None = None
    registration_deadline: LocalDateTime | None = None
    is_free: bool = True
    price_info: str | None = None
    language: str = "pl"
    image_url: str | None = None
    status: str
    confidence_score: float | None = None
    categories: list[str] = Field(default_factory=list)
    organisation: OrganisationRef | None = None

    @field_validator("categories", mode="before")
    @classmethod
    def category_slugs(cls, v: Any) -> Any:
        """ORM Category objects → their slugs, in catalogue order."""
        if v and not isinstance(v[0], str):
            return [c.slug for c in sorted(v, key=lambda c: (c.sort_order, c.slug))]
        return v


class EventSourceOut(CamelModel):
    id: uuid.UUID
    source_type: str
    source_name: str
    source_url: str | None = None
    created_at: LocalDateTime


class EventDetailOut(EventOut):
    description: str | None = None
    sources: list[EventSourceOut] = Field(default_factory=list)
    similar: list[EventOut] = Field(default_factory=list)


class EventPage(CamelModel):
    items: list[EventOut]
    total: int


class Signal(CamelModel):
    label: str
    weight: float


class ScoredEventOut(CamelModel):
    event: EventOut
    score: float
    reason: str
    signals: list[Signal]


FeedTab = Literal["for_you", "week", "following", "chronological"]


class FeedIn(CamelModel):
    interests: list[str] = Field(default_factory=list, max_length=20)
    followed_org_ids: list[uuid.UUID] = Field(default_factory=list, max_length=200)
    tab: FeedTab = "for_you"
    limit: int = Field(default=30, ge=1, le=60)


class FeedOut(CamelModel):
    tab: FeedTab
    items: list[ScoredEventOut]
    weights: dict[str, float]


class LookupIn(CamelModel):
    ids: list[uuid.UUID] = Field(default_factory=list, max_length=200)


class EventIn(CamelModel):
    """Admin create/update payload."""

    title: str = Field(min_length=3, max_length=300)
    summary: str | None = None
    description: str | None = None
    start_at: LocalDateTime
    end_at: LocalDateTime | None = None
    is_all_day: bool = False
    location_name: str | None = Field(default=None, max_length=255)
    location_address: str | None = Field(default=None, max_length=255)
    is_online: bool = False
    online_url: str | None = None
    registration_url: str | None = None
    registration_deadline: LocalDateTime | None = None
    is_free: bool = True
    price_info: str | None = Field(default=None, max_length=120)
    language: str = Field(default="pl", max_length=16)
    image_url: str | None = None
    organisation_id: uuid.UUID | None = None
    status: EventStatus = EventStatus.PUBLISHED
    categories: list[str] = Field(default_factory=list, max_length=12)

    @field_validator(
        "summary",
        "description",
        "location_name",
        "location_address",
        "online_url",
        "registration_url",
        "price_info",
        "image_url",
        mode="before",
    )
    @classmethod
    def blank_to_none(cls, v: Any) -> Any:
        return None if isinstance(v, str) and not v.strip() else v

    @model_validator(mode="after")
    def check_times(self) -> EventIn:
        # Times without an offset (e.g. from <input type="datetime-local">) are display-zone times.
        for name in ("start_at", "end_at", "registration_deadline"):
            value = getattr(self, name)
            if value is not None and value.tzinfo is None:
                setattr(self, name, value.replace(tzinfo=TZ))
        if self.end_at and self.end_at < self.start_at:
            raise ValueError("The end time is before the start time.")
        return self
