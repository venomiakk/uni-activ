import uuid
from typing import Any

from pydantic import Field, field_validator

from app.core.schemas import CamelModel
from app.organisations.models import OrganisationType


class OrganisationRef(CamelModel):
    id: uuid.UUID
    slug: str
    name: str
    short_name: str | None = None
    type: str


class OrganisationOut(OrganisationRef):
    description: str | None = None
    logo_url: str | None = None
    website_url: str | None = None
    social_links: dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True
    upcoming_count: int = 0


class OrganisationIn(CamelModel):
    slug: str = Field(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=120)
    name: str = Field(min_length=2, max_length=255)
    short_name: str | None = Field(default=None, max_length=64)
    type: OrganisationType
    description: str | None = None
    logo_url: str | None = None
    website_url: str | None = None
    social_links: dict[str, str] = Field(default_factory=dict)
    is_active: bool = True

    @field_validator("short_name", "description", "logo_url", "website_url", mode="before")
    @classmethod
    def blank_to_none(cls, v: Any) -> Any:
        return None if isinstance(v, str) and not v.strip() else v
