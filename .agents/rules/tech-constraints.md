---
description: Non-negotiable technical constraints and architectural guardrails for Uni Activ.
---

# Technical Constraints & Guardrails

## Backend & Database
- **Language & Framework:** Python 3.14 (`python:3.14-slim`) with **FastAPI**, **Pydantic v2**, and **SQLAlchemy 2.x** (async) + **Alembic** for migrations.
- **Package Management:** Use **`uv`** (`backend/pyproject.toml` + `backend/uv.lock`) both locally and in `backend/Dockerfile` (which installs into `/opt/venv`). Never add dependencies with bare `pip install` without updating `pyproject.toml` and `uv.lock`.
- **Single Database Only:** Use **PostgreSQL** exclusively. Do **not** introduce MongoDB or a second database engine; store unstructured scraped/email payloads in `JSONB` columns.
- **Clean Modularity:** Organise the Python backend into clear domain modules (`api`, `events`, `organisations`, `recommendations`, `ingestion`, `calendar`, `admin`) so ingestion workers can later be scaled or split if ever needed.
- **Calendar Export:** Use standard **`.ics` (iCalendar)** generation for calendar export; do not require Google/Apple OAuth for MVP.

## Frontend & Account-Free UX
- **Framework:** **Vue 3** (Composition API, `<script setup>`, TypeScript, Pinia, Vite).
- **UI Shell Flexibility (TBD):** Because the choice between **Vue 3 PWA** and **Ionic + Vue (Capacitor)** is still open, keep API clients, Pinia stores, profile serialisation (QR/JSON), and business logic strictly decoupled from UI components.
- **No Student User Accounts:** Do not build student registration, login, or password storage. Store student preferences (interests, followed organisations, saved event IDs) locally on the client and send them statelessly when requesting personalised feeds.
- **Cross-Device Sync:** Support profile transfer via **QR code** and **JSON export/import** without server-side user accounts.

## Data Ingestion & Quality
- **Privacy First:** Never connect personal student mailboxes directly. Email ingestion must use a dedicated project ingestion inbox (via filtered forwarding or mailing list subscription).
- **Deduplication & Moderation:** Every ingested item must be deduplicated technically (source ID / `Message-ID` / URL) and checked semantically (date + title similarity). Low-confidence extractions must default to `PENDING_REVIEW` rather than publishing broken data.
- **No Anti-Bot Bypass:** Do not implement CAPTCHA bypasses or fragile credentialed scrapers for Facebook/Instagram. Prefer official portals, RSS, email newsletters, and structured submission/extraction workflows.

## Infrastructure & Language
- **Docker First:** Every service required to run the application locally must be defined in `docker-compose.yml` with environment variables documented in `.env.example`.
- **Language:** All code, comments, database identifiers, API contracts, and `.agents/` files must be written in **English**. (User-facing UI copy may support PL/EN later via i18n.)
