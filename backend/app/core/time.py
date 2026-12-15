"""Display-time-zone helpers. Weeks start on Monday, as in Poland."""

from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.core.config import settings

TZ = ZoneInfo(settings.app_tz)
DEFAULT_DURATION = timedelta(hours=2)  # assumed length of events without an end time


def now_utc() -> datetime:
    return datetime.now(UTC)


def now_local() -> datetime:
    return now_utc().astimezone(TZ)


def local(dt: datetime) -> datetime:
    return dt.astimezone(TZ)


def start_of_day(d: datetime) -> datetime:
    return datetime.combine(local(d).date(), time.min, TZ)


def end_of_day(d: datetime) -> datetime:
    return datetime.combine(local(d).date(), time.max, TZ)


def start_of_week(d: datetime) -> datetime:
    sod = start_of_day(d)
    return sod - timedelta(days=sod.weekday())


def local_day(dt: datetime) -> date:
    return local(dt).date()


def effective_end(start_at: datetime, end_at: datetime | None) -> datetime:
    return end_at or start_at + DEFAULT_DURATION
