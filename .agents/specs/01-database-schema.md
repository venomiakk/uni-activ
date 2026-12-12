# 01 – Database Schema Specification (Preliminary)

- **Project:** Uni Activ (*Discovering University Life: A Personalised Event Discovery Platform*)
- **Status:** Draft v0.1 (Preliminary — expected to evolve via Alembic migrations during development)
- **Database Engine:** PostgreSQL 18 (`pgvector/pgvector:pg18`)
- **ORM & Migrations:** SQLAlchemy 2.x (async) + Alembic (`backend/alembic/`)

---

## 1. Design Principles

1. **Single Database Only:** All relational data, semi-structured ingestion payloads (`JSONB`), and full-text / trigram search live in PostgreSQL.
2. **Account-Free Student UX:** There is **no `users` or `user_interests` table**. Student preferences (`interests`, `followedOrgIds`, `savedEventIds`) remain on-device and reference stable identifiers (`categories.slug`, `organisations.id`, `events.id`).
3. **Canonical Events + Multi-Source Attribution:** Duplicate announcements from email and web sources merge into a single canonical row in `events`, while preserving every original source link in `event_sources`.
4. **Timezone-Aware Timestamps:** All timestamps use `TIMESTAMPTZ` (stored in UTC).
5. **UUID Primary Keys:** All entity tables use `UUID` primary keys (`gen_random_uuid()` / Python `uuid4`).

---

## 2. PostgreSQL Extensions

Enabled in the initial Alembic migration:

| Extension | Purpose |
| :--- | :--- |
| `pg_trgm` | Trigram similarity for fuzzy search and duplicate event title detection. |
| `unaccent` | Accent-insensitive search (e.g., Polish/English event titles and locations). |

*(Deferred: `vector` (`pgvector`) is already available in `pgvector/pgvector:pg18` and will be enabled in a later migration if semantic embedding recommendations/deduplication are adopted — see OD-3 in `00-architecture.md`.)*

---

## 3. Entity-Relationship Overview

```mermaid
erDiagram
    organisations ||--o{ events : "organises"
    organisations ||--o{ ingestion_sources : "default_org"
    events ||--o{ event_categories : "has"
    categories ||--o{ event_categories : "tagged_on"
    events ||--o{ event_sources : "attributed_to"
    ingestion_sources ||--o{ ingestion_runs : "executes"
    ingestion_sources ||--o{ raw_items : "produces"
    ingestion_runs ||--o{ raw_items : "fetched_in"
    raw_items ||--o{ event_sources : "extracted_into"
```

---

## 4. Table Definitions

### 4.1 `organisations`
Student clubs, faculties, Student Council, and university units.

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `slug` | `VARCHAR(120)` | `UNIQUE NOT NULL` | Stable URL/client identifier (e.g., `samorzad-studentow`) |
| `name` | `VARCHAR(255)` | `NOT NULL` | Full display name |
| `short_name` | `VARCHAR(64)` | `NULL` | Abbreviation/acronym (e.g., `KNI`) |
| `type` | `VARCHAR(32)` | `NOT NULL` | `STUDENT_CLUB`, `FACULTY`, `STUDENT_COUNCIL`, `UNIVERSITY_UNIT`, `EXTERNAL` |
| `description` | `TEXT` | `NULL` | |
| `logo_url` | `TEXT` | `NULL` | |
| `website_url` | `TEXT` | `NULL` | |
| `social_links` | `JSONB` | `NOT NULL DEFAULT '{}'` | e.g., `{"instagram": "...", "facebook": "...", "linkedin": "..."}` |
| `is_active` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |

### 4.2 `categories`
Master catalog of interest categories used for onboarding, filtering, and stateless feed ranking.

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `slug` | `VARCHAR(64)` | `UNIQUE NOT NULL` | Stable key stored on student devices & QR codes (e.g., `it-ai`, `workshops`, `career`) |
| `name` | `VARCHAR(120)` | `NOT NULL` | Display label |
| `description` | `TEXT` | `NULL` | |
| `icon` | `VARCHAR(64)` | `NULL` | Optional UI icon identifier |
| `sort_order` | `INTEGER` | `NOT NULL DEFAULT 0` | Ordering in onboarding/filter chips |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |

### 4.3 `events`
Canonical, deduplicated university events.

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `title` | `VARCHAR(300)` | `NOT NULL` | |
| `summary` | `TEXT` | `NULL` | Short 1–2 sentence feed card preview |
| `description` | `TEXT` | `NULL` | Full structured description |
| `start_at` | `TIMESTAMPTZ` | `NOT NULL` | Event start timestamp (UTC) |
| `end_at` | `TIMESTAMPTZ` | `NULL` | Optional end timestamp (UTC) |
| `is_all_day` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | Used for `.ics` and calendar rendering |
| `location_name` | `VARCHAR(255)` | `NULL` | Building / room / campus name |
| `location_address` | `VARCHAR(255)` | `NULL` | Street address if off-campus |
| `is_online` | `BOOLEAN` | `NOT NULL DEFAULT FALSE` | |
| `online_url` | `TEXT` | `NULL` | Meeting/stream link |
| `registration_url` | `TEXT` | `NULL` | Direct sign-up form link |
| `registration_deadline` | `TIMESTAMPTZ` | `NULL` | |
| `is_free` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | |
| `price_info` | `VARCHAR(120)` | `NULL` | Free-text cost note if not free |
| `language` | `VARCHAR(16)` | `NOT NULL DEFAULT 'pl'` | e.g., `pl`, `en`, `pl/en` |
| `image_url` | `TEXT` | `NULL` | Event banner/poster URL |
| `organisation_id` | `UUID` | `FK -> organisations.id ON DELETE SET NULL`, `NULL` | Primary host organisation |
| `status` | `VARCHAR(32)` | `NOT NULL DEFAULT 'PENDING_REVIEW'` | `PUBLISHED`, `PENDING_REVIEW`, `REJECTED`, `ARCHIVED` |
| `confidence_score` | `FLOAT` | `NULL` | LLM extraction confidence (`0.0–1.0`); `NULL` for manual admin entries |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |

### 4.4 `event_categories`
Many-to-many join table between `events` and `categories`.

| Column | Type | Constraints |
| :--- | :--- | :--- |
| `event_id` | `UUID` | `PK, FK -> events.id ON DELETE CASCADE` |
| `category_id` | `UUID` | `PK, FK -> categories.id ON DELETE CASCADE` |

### 4.5 `ingestion_sources`
Configured external sources (official portals, RSS feeds, dedicated email rules).

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `name` | `VARCHAR(200)` | `NOT NULL` | Human-readable source label |
| `source_type` | `VARCHAR(32)` | `NOT NULL` | `WEB`, `RSS`, `EMAIL`, `SOCIAL`, `MANUAL` |
| `url_or_identifier` | `TEXT` | `NOT NULL` | Feed URL, webpage URL, or mailbox rule key |
| `default_organisation_id` | `UUID` | `FK -> organisations.id ON DELETE SET NULL`, `NULL` | Fallback organisation when not extracted |
| `is_enabled` | `BOOLEAN` | `NOT NULL DEFAULT TRUE` | |
| `fetch_interval_minutes` | `INTEGER` | `NOT NULL DEFAULT 60` | Polling cadence |
| `config` | `JSONB` | `NOT NULL DEFAULT '{}'` | Connector-specific selectors/headers |
| `last_fetched_at` | `TIMESTAMPTZ` | `NULL` | |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |

### 4.6 `ingestion_runs`
Execution log for scheduled or manual ingestion jobs.

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `source_id` | `UUID` | `FK -> ingestion_sources.id ON DELETE CASCADE`, `NOT NULL` | |
| `status` | `VARCHAR(32)` | `NOT NULL DEFAULT 'RUNNING'` | `RUNNING`, `SUCCEEDED`, `PARTIAL`, `FAILED` |
| `started_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |
| `finished_at` | `TIMESTAMPTZ` | `NULL` | |
| `items_fetched` | `INTEGER` | `NOT NULL DEFAULT 0` | |
| `items_created` | `INTEGER` | `NOT NULL DEFAULT 0` | |
| `items_merged` | `INTEGER` | `NOT NULL DEFAULT 0` | Semantic duplicates merged into existing events |
| `items_ignored` | `INTEGER` | `NOT NULL DEFAULT 0` | Filtered out as non-events |
| `error_message` | `TEXT` | `NULL` | |

### 4.7 `raw_items`
Raw ingested payloads (`JSONB`) for technical deduplication, auditing, and re-extraction.

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `source_id` | `UUID` | `FK -> ingestion_sources.id ON DELETE SET NULL`, `NULL` | |
| `run_id` | `UUID` | `FK -> ingestion_runs.id ON DELETE SET NULL`, `NULL` | |
| `source_type` | `VARCHAR(32)` | `NOT NULL` | `WEB`, `RSS`, `EMAIL`, `SOCIAL`, `MANUAL` |
| `external_id` | `VARCHAR(512)` | `NOT NULL` | Canonical URL or email `Message-ID` |
| `source_url` | `TEXT` | `NULL` | Direct link if available |
| `raw_payload` | `JSONB` | `NOT NULL` | Raw HTML metadata / parsed email headers & body |
| `extracted_payload` | `JSONB` | `NULL` | Structured JSON returned by LLM/rule extractor |
| `processing_status` | `VARCHAR(32)` | `NOT NULL DEFAULT 'NEW'` | `NEW`, `EXTRACTED`, `IGNORED_NON_EVENT`, `FAILED` |
| `error_message` | `TEXT` | `NULL` | |
| `fetched_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |
| `processed_at` | `TIMESTAMPTZ` | `NULL` | |

**Constraints:** `UNIQUE (source_type, external_id)` — enforces technical deduplication.

### 4.8 `event_sources`
Maps one or more original source announcements to a single canonical `events` row.

| Column | Type | Constraints | Notes |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | |
| `event_id` | `UUID` | `FK -> events.id ON DELETE CASCADE`, `NOT NULL` | |
| `raw_item_id` | `UUID` | `FK -> raw_items.id ON DELETE SET NULL`, `NULL` | |
| `source_type` | `VARCHAR(32)` | `NOT NULL` | `WEB`, `RSS`, `EMAIL`, `SOCIAL`, `MANUAL` |
| `source_name` | `VARCHAR(200)` | `NOT NULL` | Display label (e.g., "Faculty of IT News") |
| `source_url` | `TEXT` | `NULL` | Clickable original announcement URL |
| `external_id` | `VARCHAR(512)` | `NULL` | |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL DEFAULT now()` | |

---

## 5. Indexes

| Table | Index | Purpose |
| :--- | :--- | :--- |
| `events` | `ix_events_status_start_at (status, start_at)` | Fast upcoming published event feed & calendar queries |
| `events` | `ix_events_organisation_start_at (organisation_id, start_at)` | Organisation profile event listing |
| `events` | `ix_events_title_trgm` (`GIN (title gin_trgm_ops)`) | Fuzzy title search & semantic duplicate candidate lookup |
| `event_categories` | `ix_event_categories_category_id (category_id, event_id)` | Fast interest-based filtering |
| `event_sources` | `ix_event_sources_event_id (event_id)` | Loading source links for event detail view |
| `raw_items` | `uq_raw_items_source_type_external_id` (`UNIQUE (source_type, external_id)`) | Technical deduplication |
| `raw_items` | `ix_raw_items_processing_status (processing_status)` | Querying pending items for extraction |

---

## 6. Module Mapping (SQLAlchemy Models)

Following the modular monolith layout in `00-architecture.md`:
- `backend/app/organisations/models.py` → `Organisation`
- `backend/app/events/models.py` → `Category`, `Event`, `EventSource`, `event_categories`
- `backend/app/ingestion/models.py` → `IngestionSource`, `IngestionRun`, `RawItem`

All model modules must be imported in `backend/alembic/env.py` so `alembic revision --autogenerate` detects every table.

---

## 7. Preliminary Seed Categories (Reference)

Suggested starter set of stable `categories.slug` values (can be adjusted in seed scripts):
`it-ai`, `workshops`, `career`, `science`, `sports`, `culture`, `volunteering`, `student-life`.
