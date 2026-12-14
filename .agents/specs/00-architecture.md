# 00 – System Architecture Specification

- **Project:** Uni Activ (*Discovering University Life: A Personalised Event Discovery Platform*)
- **Context:** Research-Based Workshop (RBW)
- **Status:** Draft v1.0 (Initial Architecture)

---

## 1. Purpose & Research Alignment

Uni Activ solves the fragmentation of university extracurricular event announcements across emails, university portals, faculty websites, social media, and physical notice boards.

### Research Question (Main RQ)
> *To what extent can a centralised, interest-based event discovery platform improve the perceived accessibility and relevance of university extracurricular activities for students?*

### Key Survey Drivers (N = 39)
- **79%** of students have missed interesting university events; **77%** rated the proposed platform useful; **74%** agreed personalisation helps; **69%** expect time savings.
- **Top requested features:** Centralised feed (69%), calendar export/sync (51%), reminders (44%), direct source links (41%), interest filtering (38%).
- **Top risks to mitigate in architecture:** Excessive notifications (72%), outdated/duplicated posts (62%), reluctance to create yet another account.

### MoSCoW Scope Mapping
- **Must Have (MVP):** Interest selection, unified event feed, organisation directory, structured event details with original source links, search & filters, admin event management.
- **Should Have:** Basic recommendation algorithm, saved events, `.ics` calendar export, event classification, duplicate detection, calendar view.
- **Could Have:** Advanced ML/embedding recommendations, push notifications, automated social media ingestion, automated event extraction (LLM/OCR), direct Google Calendar sync, organisation self-service portal.

---

## 2. High-Level System Architecture

Uni Activ is structured as a **Dockerised modular monolith** on the backend paired with a **local-first, account-free Vue 3 frontend** and a **single PostgreSQL database**.

```mermaid
flowchart LR
    subgraph Client ["Client Device (Mobile / Desktop)"]
        UI["Frontend: Vue 3\n(PWA or Ionic + Capacitor)"]
        LS["Local Persistence\n(localStorage / IndexedDB)"]
        QR["Profile Transfer\n(QR Code / JSON)"]
        UI <--> LS
        UI <--> QR
    end

    subgraph Docker ["Docker Compose Environment"]
        Proxy["Reverse Proxy (Nginx)\n(Prod / Unified Origin)"]
        subgraph Backend ["Backend: Python + FastAPI"]
            API["REST API Layer\n(Feed, Search, Orgs, ICS, Admin)"]
            Rec["Recommendation &\nRanking Module"]
            Ingest["Ingestion Workers\n(Web, Email, Scheduler)"]
            Extract["Extraction & Deduplication\n(LLM / Rules / Similarity)"]
        end
        DB[("PostgreSQL\nRelational + JSONB +\npg_trgm / pgvector")]
    end

    subgraph External ["External Sources & Services"]
        Web["University & Faculty Websites / RSS"]
        Mail["Dedicated Ingestion Inbox\n(IMAP / Graph API / Webhook)"]
        LLM["LLM API / Local Ollama\n(Structured JSON Extraction)"]
    end

    UI -- "HTTPS / REST\n(Stateless preferences)" --> Proxy
    Proxy --> API
    API --> Rec
    API <--> DB
    Rec --> DB
    Ingest --> Web
    Ingest --> Mail
    Ingest --> Extract
    Extract --> LLM
    Extract --> DB
```

---

## 3. Component Breakdown

### 3.1 Frontend (`frontend/`)
- **Core Stack:** Vue 3 (Composition API, `<script setup>`), TypeScript, Vite, Pinia, Vue Router.
- **UI Shell (Open Decision — see Section 8):**
  - *Option 1:* **Vue 3 PWA** (`vite-plugin-pwa` + Tailwind CSS / component library) — fastest team development, 100% Dockerised workflow, zero app-store friction.
  - *Option 2:* **Ionic + Vue 3 + Capacitor** — native mobile UI components + ability to build native Android `.apk` / iOS `.ipa` alongside the web/PWA build.
- **Architectural Requirement:** Business logic (API client, Pinia stores, storage adapter, `.ics` download trigger, QR/JSON profile serialisation, domain types) must live in framework-agnostic TypeScript modules (`src/services/`, `src/stores/`, `src/types/`, `src/composables/`) with zero UI-framework imports, so switching or evolving the UI shell requires rewriting only `src/views/` and `src/components/`.

### 3.2 Backend (`backend/`)
- **Core Stack:** Python 3.14 (`python:3.14-slim`), **FastAPI**, **Pydantic v2**, **SQLAlchemy 2.x (async)**, **Alembic**, **APScheduler** (or lightweight worker process).
- **Internal Module Structure:**
  - `api/` — Versioned REST endpoints (`/api/v1/...`) and auto-generated OpenAPI/Swagger docs.
  - `events/` — CRUD, filtering, full-text search, source attribution, moderation status (`PUBLISHED`, `PENDING_REVIEW`, `ARCHIVED`).
  - `organisations/` — Student club, faculty, and Student Council directory.
  - `recommendations/` — Stateless ranking engine comparing user-supplied interests and followed organisations against event tags/metadata (supports A/B evaluation of personalised vs chronological feed for **RQ5**).
  - `calendar/` — Dynamic `.ics` (iCalendar) file generation for single events or batches of saved events.
  - `ingestion/` — Source connectors (websites, RSS, dedicated email inbox), HTML/MIME parsers, LLM structured extractor, and deduplication pipeline.
  - `admin/` — Protected moderation and manual event/source management endpoints (admin-only auth; students remain account-free).

### 3.3 Database (`PostgreSQL`)
A **single PostgreSQL instance** (image `pgvector/pgvector:pg18`) handles all persistence:
- **Relational Core:** `events`, `organisations`, `categories`/`tags`, `event_sources`, `ingestion_runs`.
- **Semi-Structured Data (`JSONB`):** Raw scraped HTML metadata, raw parsed email payloads, and LLM extraction metadata (eliminating the need for MongoDB).
- **Search & Deduplication:** PostgreSQL Full-Text Search + `pg_trgm` trigram similarity for fuzzy duplicate detection; optional `pgvector` embeddings for semantic recommendations and cross-source deduplication.

---

## 4. Account-Free Persistence & Cross-Device Sync

To eliminate onboarding friction and privacy concerns, **students do not create accounts**:

1. **Local Storage:**
   - Profile schema stored locally as a versioned JSON object:
     ```json
     {
       "version": 1,
       "interests": ["tech-ai", "hackathons", "careers"],
       "followedOrgIds": ["org-uuid-1"],
       "savedEventIds": ["evt-uuid-1", "evt-uuid-2"],
       "preferredView": "feed",
       "notificationMode": "quiet",
       "theme": "dark",
       "onboardingCompleted": true
     }
     ```
   - Stored in `localStorage` (via Pinia persisted state) or `IndexedDB` (`Dexie.js`) when offline event caching is enabled. (If packaged natively with Capacitor, backed by `@capacitor/preferences`.)
2. **Stateless Personalised Feed:**
   - The client sends `interests` and `followedOrgIds` in feed requests (e.g., `POST /api/v1/events/feed`).
   - The backend ranks and returns events without persisting student PII.
3. **Cross-Device Transfer (No Accounts):**
   - **Primary (QR Code):** Profile JSON is compressed/Base64-encoded into a deep link (`https://<host>/import?data=...`) rendered as a QR code for instant laptop ↔ phone transfer.
   - **Backup (JSON File):** Export/import of `uniactiv-profile.json` with schema validation and merge/overwrite choice.

---

## 5. Data Ingestion Pipeline

```text
[Source: Web / RSS / Dedicated Email Inbox]
   │
   ├─► 1. Fetch & Parse (httpx + BeautifulSoup/Playwright | imap-tools / Graph API)
   │      • Preserve registration <a href="..."> links when stripping HTML
   │      • Retain email `Date` header and poster image attachments
   ├─► 2. Technical Deduplication (unique source URL / email Message-ID in `raw_items`)
   ├─► 3. Event Classification (filter out non-event administrative notices)
   ├─► 4. Structured Extraction (LLM JSON Schema -> title, start/end, location,
   │      registration_url, organizer, categories, summary, confidence_score)
   │      • Multimodal/OCR fallback when details are embedded in a poster image
   ├─► 5. Semantic Deduplication (date window + title/embedding similarity)
   │      • Merge duplicate sources under one canonical event (multiple source links)
   └─► 6. Publish or Queue (`PUBLISHED` if high confidence, else `PENDING_REVIEW`)
```

- **Email Privacy Rule:** Only a **dedicated project mailbox** (fed via filtered auto-forwarding from test/partner accounts or club mailing lists) is connected — never personal student inboxes.
- **Social Media Strategy:** Avoid fragile credentialed scraping of Facebook/Instagram. Focus automated ingestion on official portals, RSS, and emails; support social media via RSS bridges, partner club feeds, or quick paste-link/upload-poster extraction in the admin panel.

---

## 6. Docker Compose Topology

All team members run the stack locally via a single `docker-compose.yml`:

| Service | Image / Build | Purpose | Notes |
| :--- | :--- | :--- | :--- |
| `db` | `pgvector/pgvector:pg18` | Primary PostgreSQL database | Persistent named volume `pg_data` |
| `backend` | `./backend/Dockerfile` (`python:3.14-slim`) | FastAPI REST API + scheduler | Hot-reload via `uvicorn --reload` in dev |
| `frontend` | `./frontend/Dockerfile` (`node:26-slim`) | Vue 3 Vite dev server (or Nginx in prod) | Exposed on `${FRONTEND_PORT:-8100}`; mounts `./frontend:/app` and masks `/app/node_modules`; enables `watch.usePolling` for Windows/Docker HMR; proxies `/api` and `/health` to `http://backend:8000` over the Compose network |
| `adminer` | `adminer` *(dev profile)* | Lightweight DB browser | Optional helper for inspecting tables |

*(Note: With Ionic + Capacitor, web/PWA development and Android Emulator HMR run against the Dockerised Vite server via `CAP_SERVER_URL=http://10.0.2.2:8100 npx cap sync android` — with a debug-only `ACCESS_LOCAL_NETWORK` permission manifest for Android 17 / API 37 — while native Android `.apk` builds run locally via Android Studio or in GitHub Actions CI, and iOS builds run via Xcode on macOS [untested], rather than inside Docker.)*

---

## 7. Security & Privacy Considerations

- **Zero Student PII on Server:** Student preferences remain on-device; stateless feed queries are not logged with personal identifiers.
- **Admin Endpoints:** Protected via simple token/JWT authentication (configured via `.env` credentials) so only authorised maintainers can approve `PENDING_REVIEW` events or trigger ingestion runs.
- **Secrets Management:** IMAP App Passwords, LLM API keys, and DB credentials live exclusively in `.env` (git-ignored) with `.env.example` committed to Git.

---

## 8. Open Decisions (To Be Finalised Before Implementation)

| ID | Decision | Options | Impact |
| :--- | :--- | :--- | :--- |
| **OD-1** | Frontend UI Shell | **A:** Vue 3 PWA (`vite-plugin-pwa` + Tailwind)<br>**B:** Ionic + Vue 3 + Capacitor (PWA + native `.apk`) | Affects UI component library and mobile build pipeline; does **not** affect backend, DB, or API contract. *(Currently prototyping Option B on branch `frontend-ionic-vue`.)* |
| **OD-2** | LLM Provider for Extraction | **A:** Cloud API (e.g., Gemini API)<br>**B:** Local Ollama container | Affects extraction accuracy, multimodal poster handling, and Docker RAM requirements. |
| **OD-3** | MVP Recommendation Engine | **A:** Weighted tag + followed-org scoring (SQL/Python)<br>**B:** Semantic cosine similarity (`pgvector`) | Option A is fastest for MVP; Option B can layer on top seamlessly. |

---

## 9. Next Specifications to Author

1. `.agents/specs/01-database-schema.md` — Exact PostgreSQL tables, columns, indexes, and constraints *(draft v0.1 created)*.
2. `.agents/specs/02-api-contract.md` — REST endpoints, request/response Pydantic schemas, and error formats.
3. `.agents/specs/03-ingestion-pipeline.md` — Concrete university sources, IMAP setup, LLM JSON schema prompt, and deduplication thresholds.
4. `.agents/specs/features/` — Individual MVP feature specs (starting with onboarding + QR sync, personalised feed, and `.ics` export).
