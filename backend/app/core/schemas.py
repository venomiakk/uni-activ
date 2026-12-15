from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, PlainSerializer
from pydantic.alias_generators import to_camel

from app.core.time import TZ


class CamelModel(BaseModel):
    """API models: camelCase on the wire, snake_case in Python."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, from_attributes=True)


# Datetimes are returned in the display time zone (with offset), see 02-api-contract.md §1.
LocalDateTime = Annotated[
    datetime,
    PlainSerializer(lambda d: d.astimezone(TZ).isoformat(), return_type=str, when_used="json"),
]
