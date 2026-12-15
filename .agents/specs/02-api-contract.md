# 02 – REST API Contract

- **Project:** Uni Activ (*Discovering University Life: A Personalised Event Discovery Platform*)
- **Status:** Draft v0.1 (implemented by the first MVP slice: feed, search, calendar, organisations, submissions, admin moderation)
- **Base path:** `/api/v1` (Swagger: `/docs`, OpenAPI: `/openapi.json`)

---

## 1. Conventions

- **JSON field names are `camelCase`** (Pydantic aliases); database columns stay `snake_case`.
- **IDs** are UUID strings. Categories are referenced by their stable `slug`.
- **Timestamps** are ISO 8601 with offset, serialised in the server's display time zone (`APP_TZ`, default `Europe/Warsaw`). Relative ranges such as "today", "this week" and calendar days are computed in `APP_TZ` (weeks start on Monday).
- **Errors** use FastAPI's default shape: `{"detail": "<human readable message>"}` (or a list for 422 validation errors).
- **Students are anonymous.** Student preferences are sent in the request body (`interests`, `followedOrgIds`, `savedEventIds`) and are never stored or logged with identifiers.
- **Only published events are public.** Every public endpoint filters `events.status = 'PUBLISHED'`.

### 1.1 Shared schemas

`CategoryOut`
```json
{ "slug": "it-ai", "name": "IT & AI", "description": "…", "icon": "cpu", "sortOrder": 1 }
```

`OrganisationOut`
```json
{
  "id": "uuid", "slug": "ai-data-science-club", "name": "AI & Data Science Student Club",
  "shortName": "KNI AI", "type": "STUDENT_CLUB", "description": "…",
  "logoUrl": null, "websiteUrl": "https://…", "socialLinks": {"instagram": "https://…"},
  "isActive": true, "upcomingCount": 4
}
```

`EventOut` (list/card shape)
```json
{
  "id": "uuid", "title": "…", "summary": "…",
  "startAt": "2026-12-17T18:00:00+01:00", "endAt": "2026-12-17T20:00:00+01:00", "isAllDay": false,
  "locationName": "Building B, Room 204", "locationAddress": null,
  "isOnline": false, "onlineUrl": null,
  "registrationUrl": "https://…", "registrationDeadline": null,
  "isFree": true, "priceInfo": null, "language": "en", "imageUrl": null,
  "status": "PUBLISHED", "confidenceScore": null,
  "categories": ["it-ai", "workshops"],
  "organisation": { "id": "uuid", "slug": "…", "name": "…", "shortName": "…", "type": "STUDENT_CLUB" }
}
```

`EventDetailOut` = `EventOut` + `description` + `sources: EventSourceOut[]` + `similar: EventOut[]` (max 4 upcoming published events sharing a category).

`EventSourceOut`
```json
{ "id": "uuid", "sourceType": "WEB", "sourceName": "AI Club Website", "sourceUrl": "https://…", "createdAt": "…" }
```

`ScoredEventOut` (personalised feed item)
```json
{
  "event": EventOut,
  "score": 6.5,
  "reason": "Because you picked IT & AI",
  "signals": [ { "label": "Because you picked IT & AI", "weight": 3.0 }, { "label": "This week", "weight": 1.0 } ]
}
```

---

## 2. Public Endpoints

| Method & Path | Purpose | Request | Response |
| :--- | :--- | :--- | :--- |
| `GET /categories` | Interest catalogue for onboarding and filters | — | `CategoryOut[]` (ordered by `sortOrder`) |
| `GET /organisations` | Organisation directory | `?type=STUDENT_CLUB` (optional) | `OrganisationOut[]` (active only, by name) |
| `GET /organisations/{idOrSlug}` | Organisation profile | — | `OrganisationOut` + `events: EventOut[]` (upcoming published); `404` if missing/inactive |
| `GET /events` | Search & filter | Query, see §2.1 | `{ "items": EventOut[], "total": int }` |
| `GET /events/{id}` | Event detail | — | `EventDetailOut`; `404` if not published |
| `POST /events/feed` | Stateless personalised feed | `FeedIn`, see §2.2 | `{ "tab": str, "items": ScoredEventOut[], "weights": {…} }` |
| `POST /events/lookup` | Resolve locally saved IDs | `{ "ids": uuid[] }` (max 200) | `EventOut[]` (published only, unknown IDs silently dropped, ordered by `startAt`) |
| `GET /events/{id}/ics` | Single-event `.ics` download | — | `text/calendar` attachment; `404` if not published |
| `GET /calendar/export.ics` | Batch `.ics` of saved events | `?ids=uuid,uuid,…` (max 200) | `text/calendar` attachment (published only) |
| `POST /calendar` | Month grid data | `CalendarIn`, see §2.3 | `{ "month": "2026-12", "gridStart": "2026-11-30", "items": [{ "event": EventOut, "kind": "saved"\|"followed"\|"suggested", "day": "2026-12-17" }] }` |
| `POST /submissions` | Anonymous "suggest an event" | `SubmissionIn`, see §2.4 | `201 { "id": uuid, "status": "PENDING_REVIEW" }` |

### 2.1 `GET /events` query parameters

| Param | Type | Default | Meaning |
| :--- | :--- | :--- | :--- |
| `q` | string | — | Case-insensitive text match on title, summary, description, location and organisation name. Every word must match somewhere. |
| `categories` | comma-separated slugs | — | Event has **any** of the categories. Unknown slugs are ignored. |
| `when` | `all`\|`today`\|`week`\|`weekend`\|`month` | `all` | Range overlapping the event (`month` = next 30 days). |
| `free` | bool | `false` | Only `isFree = true`. |
| `online` | bool | `false` | Only `isOnline = true`. |
| `organisation` | uuid | — | Hosted by this organisation. |
| `sort` | `relevance`\|`date` | `relevance` | `relevance` ranks title hits above other hits, then by date. Without `q` both sort by date. |
| `limit` / `offset` | int | `40` / `0` | `limit` max 100. |

Only events that have not ended yet are returned (`coalesce(end_at, start_at + 2 hours) >= now`; an event without an end counts as 2 hours long).

### 2.2 `FeedIn`

```json
{ "interests": ["it-ai", "career"], "followedOrgIds": ["uuid"], "tab": "for_you", "limit": 30 }
```

- `tab`: `for_you` (ranked, see `features/02-personalised-feed.md`), `week` (until Sunday 23:59, chronological), `following` (followed organisations only, chronological), `chronological` (unpersonalised baseline for RQ5).
- `interests` max 20 slugs, `followedOrgIds` max 200; unknown values are ignored. `limit` max 60 (default 30).
- Every tab returns `ScoredEventOut` so the client can always show "Why this order?".

### 2.3 `CalendarIn`

```json
{ "month": "2026-12", "interests": ["…"], "followedOrgIds": ["…"], "savedEventIds": ["…"] }
```

The grid is 6 weeks starting on the Monday on or before the 1st. An event appears once (on its local start day) with the strongest kind: `saved` > `followed` > `suggested` (`for_you` score ≥ 4).

### 2.4 `SubmissionIn`

```json
{
  "title": "…", "startAt": "2026-12-20T18:00:00+01:00", "endAt": null,
  "locationName": "…", "organisationId": null, "categories": ["culture"],
  "description": "…", "sourceUrl": "https://…", "contactEmail": null
}
```

- `title` 3–300 chars, `startAt` required and in the future, `description` ≤ 4000 chars, `sourceUrl` must be `http(s)` if set.
- Creates a `raw_items` row (`source_type = MANUAL`, `external_id = submission:<uuid>`, `raw_payload` = the submitted JSON), a `PENDING_REVIEW` event and an `event_sources` row ("Student suggestion"). `contactEmail` is kept only inside `raw_payload` and only if the student typed it.

---

## 3. Admin Endpoints

All `/admin/*` endpoints require `Authorization: Bearer <ADMIN_API_TOKEN>` (`.env`). Missing/wrong token → `401 {"detail": "Admin token required."}`. Comparison is constant-time.

| Method & Path | Purpose | Request | Response |
| :--- | :--- | :--- | :--- |
| `GET /admin/session` | Check a token | — | `{ "ok": true }` |
| `GET /admin/stats` | Dashboard counters | — | `{ "pending": int, "published": int, "upcoming": int, "organisations": int, "rejected": int }` |
| `GET /admin/review-queue` | Moderation inbox | — | `{ "items": [ ReviewItem ] }`, lowest confidence first |
| `GET /admin/events` | All events | `?status=&q=&limit=&offset=` | `{ "items": EventOut[], "total": int }` (newest start first) |
| `GET /admin/events/{id}` | Edit / review view | — | `AdminEventOut` (`EventDetailOut` + `rawItems` + `duplicates`) |
| `POST /admin/events` | Create (manual entry) | `EventIn` | `201 AdminEventOut` (+ `MANUAL` source "Added by admin") |
| `PUT /admin/events/{id}` | Update | `EventIn` | `AdminEventOut` |
| `DELETE /admin/events/{id}` | Delete | — | `204` |
| `POST /admin/events/{id}/publish` | Approve | optional `EventIn` (save + publish in one step) | `AdminEventOut` with `status = PUBLISHED` |
| `POST /admin/events/{id}/reject` | Reject | — | `AdminEventOut` with `status = REJECTED` |
| `POST /admin/events/{id}/merge` | Merge a duplicate into a canonical event | `{ "targetEventId": uuid }` | `AdminEventOut` of the **target**; the merged event's sources move to the target and the merged event is deleted. `400` if merging into itself, `404` if either is missing. |
| `GET /admin/organisations` | All organisations (incl. inactive) | — | `OrganisationOut[]` |
| `POST /admin/organisations` | Create | `OrganisationIn` | `201 OrganisationOut`; `409` on duplicate slug |
| `PUT /admin/organisations/{id}` | Update | `OrganisationIn` | `OrganisationOut`; `409` on duplicate slug |

`ReviewItem`
```json
{ "event": EventOut, "sourceName": "Dedicated Ingestion Inbox", "sourceType": "EMAIL", "receivedAt": "…",
  "duplicates": [ { "event": EventOut, "match": 0.82 } ] }
```

`duplicates`: up to 3 candidates starting within ±7 days (any status except `REJECTED`, excluding itself) scored `0.7 × title word Jaccard + 0.2 same local day (0.08 if ±1 day) + 0.1 same organisation`, threshold `0.45`, capped at `0.99`.

`EventIn`
```json
{
  "title": "…", "summary": null, "description": null,
  "startAt": "…", "endAt": null, "isAllDay": false,
  "locationName": null, "locationAddress": null, "isOnline": false, "onlineUrl": null,
  "registrationUrl": null, "registrationDeadline": null, "isFree": true, "priceInfo": null,
  "language": "pl", "imageUrl": null, "organisationId": null,
  "status": "PUBLISHED", "categories": ["it-ai"]
}
```
Validation: `endAt ≥ startAt`; `status` ∈ `PUBLISHED`, `PENDING_REVIEW`, `REJECTED`, `ARCHIVED`; unknown category slugs → `422`; unknown `organisationId` → `422`.

`OrganisationIn`: `slug` (`^[a-z0-9]+(-[a-z0-9]+)*$`), `name`, `shortName`, `type` (`OrganisationType`), `description`, `logoUrl`, `websiteUrl`, `socialLinks`, `isActive`.

---

## 4. System Endpoints

| Method & Path | Purpose |
| :--- | :--- |
| `GET /health` | `{"status": "ok", "database": "connected"}` or `503` when the database is unreachable |
