# Feature 03 – Search & Filters, Organisation Directory, Calendar View & `.ics` Export

- **Status:** Implemented (MVP slice 1)

## 1. Goal & Research Alignment
- **MoSCoW:** Must Have (search & filters, organisation directory, structured event details with source links); Should Have (calendar view, `.ics` export, saved events).
- **Survey:** calendar export/sync 51%, direct source links 41%, interest filtering 38%.

## 2. User Flow / Behaviour
- **Search** (`/search`): free text, category chips, date range (today / this week / weekend / 30 days), free entry, online, organisation; sort by best match or soonest. Filters live in the URL query so results can be shared.
- **Event page:** full details, registration link, every original source (merged duplicates show several), save, follow organiser, **Add to calendar** (`.ics`), similar events.
- **Organisations:** directory with type filter; profile page with upcoming events and follow button.
- **Calendar** (`/calendar`): month grid with saved, followed-club and suggested (score ≥ 4) events; **Export saved** downloads one `.ics` with all saved upcoming events.
- `.ics` files: RFC 5545, `UID:<event-id>@uniactiv`, UTC times (all-day events as `VALUE=DATE`), `LOCATION`, `URL` (registration or first source), and a `VALARM` 2 hours before.

**Edge cases:** an event without `endAt` is treated as 2 hours long in `.ics` and calendar overlap checks; online events show the online link instead of a place.

## 3. Data & API Impact
- `GET /events`, `GET /events/{id}`, `GET /events/{id}/ics`, `GET /calendar/export.ics`, `POST /calendar`, `GET /organisations`, `GET /organisations/{idOrSlug}` (`02-api-contract.md` §2). Read-only.

## 4. Acceptance Criteria
- [x] Combined filters narrow results (AND across filter types, OR within categories).
- [x] Non-published and finished events never appear in search, calendar or `.ics`.
- [x] `.ics` imports into Google Calendar / Outlook (valid CRLF line endings, escaped text).
- [x] Event pages list all sources with clickable original links.

## 5. Out of Scope
- Google/Apple Calendar OAuth sync, PostgreSQL FTS ranking (plain `ILIKE` for the MVP; `pg_trgm`/FTS can replace it without an API change).
