# Feature 04 – Event Suggestions & Admin Moderation

- **Status:** Implemented (MVP slice 1). Automated ingestion (web/RSS/email/LLM) is **not** part of this slice: pending items come from student suggestions and the synthetic seed.

## 1. Goal & Research Alignment
- **MoSCoW:** Must Have (admin event management); Should Have (duplicate detection, event classification).
- **Survey:** 62% worried about outdated/duplicated posts → nothing low-confidence is published without review; duplicates are merged, not repeated.

## 2. User Flow / Behaviour
- **Student:** `/suggest` form (no account) → `POST /submissions` → thank-you message. The event is `PENDING_REVIEW` and invisible to students.
- **Admin sign-in:** `/admin/login`, paste the `ADMIN_API_TOKEN`; kept in `sessionStorage` only (gone when the tab closes). Wrong token → error.
- **Inbox** (`/admin`): pending events, lowest extraction confidence first, with source, received time and possible duplicates.
- **Review** (`/admin/review/:id`): original raw payload (email/post text) next to editable fields; actions:
  - **Publish** (optionally saving edits first),
  - **Merge into…** a duplicate candidate (sources move to the canonical event, the duplicate row is deleted),
  - **Reject** (kept as `REJECTED` for auditing).
- **Events:** list with status filter and search; create, edit, delete.
- **Organisations:** list, create, edit, deactivate.

**Edge cases:** merging into itself → 400; editing with `endAt < startAt` → 422 with a readable message; deleting an organisation is not offered (deactivate instead, `ON DELETE SET NULL` keeps events).

## 3. Data & API Impact
- Writes `events`, `event_categories`, `event_sources`, `raw_items`, `organisations`. No schema change.
- Endpoints: `POST /submissions`, `/admin/*` (`02-api-contract.md` §3).

## 4. Acceptance Criteria
- [x] All `/admin/*` endpoints return 401 without the correct bearer token.
- [x] A suggestion creates exactly one pending event, one raw item and one event source.
- [x] Publish makes the event appear in public search; reject and pending never do.
- [x] Merge leaves one event that lists the sources of both.
- [x] Duplicate candidates are found for a re-posted event with a near-identical title on the same day.

## 5. Out of Scope
- Admin user accounts/roles (single shared token for the MVP), audit log, automated ingestion connectors, LLM extraction, rate limiting of suggestions.
