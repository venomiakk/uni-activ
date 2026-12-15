"""RFC 5545 calendar files: import into Google Calendar, Outlook or Apple Calendar without OAuth."""

from collections.abc import Iterable
from datetime import UTC, datetime, timedelta

from sqlalchemy import inspect

from app.core.time import effective_end, local
from app.events.models import Event

PRODID = "-//Uni Activ//Event Discovery//EN"


def _stamp(dt: datetime) -> str:
    return dt.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


def _esc(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace(";", r"\;")
        .replace(",", r"\,")
        .replace("\r", "")
        .replace("\n", r"\n")
    )


def _fold(line: str) -> list[str]:
    """Lines longer than 75 octets are folded (RFC 5545 §3.1)."""
    out, cur = [], ""
    for ch in line:
        if len((cur + ch).encode()) > 75:
            out.append(cur)
            cur = " " + ch
        else:
            cur += ch
    return [*out, cur]


def _location(e: Event) -> str:
    if e.is_online:
        return e.online_url or "Online"
    return ", ".join(p for p in (e.location_name, e.location_address) if p)


def _url(e: Event) -> str | None:
    if e.registration_url:
        return e.registration_url
    if "sources" in inspect(e).unloaded:  # never lazy-load in async code
        return None
    return next((s.source_url for s in e.sources if s.source_url), None)


def to_ics(events: Iterable[Event], name: str = "Uni Activ") -> str:
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        f"PRODID:{PRODID}",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_esc(name)}",
    ]
    now = _stamp(datetime.now(UTC))
    for e in events:
        description = e.summary or e.description or ""
        if e.organisation:
            description = f"{description}\n\nOrganiser: {e.organisation.name}".strip()
        lines += ["BEGIN:VEVENT", f"UID:{e.id}@uniactiv", f"DTSTAMP:{now}"]
        if e.is_all_day:
            first = local(e.start_at).date()
            last = local(e.end_at).date() if e.end_at else first
            lines += [
                f"DTSTART;VALUE=DATE:{first:%Y%m%d}",
                f"DTEND;VALUE=DATE:{last + timedelta(days=1):%Y%m%d}",
            ]
        else:
            lines += [
                f"DTSTART:{_stamp(e.start_at)}",
                f"DTEND:{_stamp(effective_end(e.start_at, e.end_at))}",
            ]
        lines.append(f"SUMMARY:{_esc(e.title)}")
        if loc := _location(e):
            lines.append(f"LOCATION:{_esc(loc)}")
        if description:
            lines.append(f"DESCRIPTION:{_esc(description)}")
        if url := _url(e):
            lines.append(f"URL:{url}")
        lines += [
            "BEGIN:VALARM",
            "TRIGGER:-PT2H",
            "ACTION:DISPLAY",
            f"DESCRIPTION:{_esc(e.title)}",
            "END:VALARM",
            "END:VEVENT",
        ]
    lines.append("END:VCALENDAR")
    return "\r\n".join(part for line in lines for part in _fold(line)) + "\r\n"
