# Uni Activ – Agent Instructions

## Project Overview
**Uni Activ** (*Discovering University Life: A Personalised Event Discovery Platform*) is a university project developed for the **Research-Based Workshop (RBW)** course.

Its goal is to aggregate scattered university event announcements (official websites, university emails, student organisations, and social media) into a single, centralised, interest-personalised platform for students.

## Tech Stack
- **Backend & Ingestion:** Python 3.14 with **FastAPI** (modular monolith: REST API + background ingestion/extraction workers), managed with **`uv`** (`backend/pyproject.toml` + `backend/uv.lock`).
- **Database:** **PostgreSQL** (`pgvector/pgvector:pg18`, single database: relational core + `JSONB` for raw payloads + `pg_trgm`/FTS + optional `pgvector`).
- **Frontend:** **Vue 3 + TypeScript + Vite + Pinia + vue-router** in `frontend/` (first MVP, plain Vue web app). The final shell is still TBD between **Vue 3 PWA** and **Ionic + Vue (Capacitor)** (OD-1), so keep state (`src/stores/`), API clients and storage (`src/services/`) decoupled from UI components.
- **Account-Free Student UX:** Do **not** build student accounts, login, or server-side user tables. Student preferences (interests, followed organisations, saved events) are stored locally on the client device and sent statelessly to the API (with QR/JSON cross-device transfer). Only admin moderation endpoints require authentication.
- **Infrastructure:** **Docker & Docker Compose** for reproducible local development across the team.

## Backend Tooling & Commands
- **Dependencies:** Always manage Python dependencies via `uv` inside `backend/` (`uv add <pkg>`, `uv add --optional dev <pkg>`, `uv remove <pkg>`, `uv sync --extra dev`) so `backend/pyproject.toml` and `backend/uv.lock` stay in sync. Rebuild the image (`docker compose up --build`) after dependency or `backend/Dockerfile` changes.
- **Containerised Execution:** Inside Docker, packages live in `/opt/venv` (and `/app/.venv` is masked so host `.venv` never collides). Run checks via `docker compose exec backend pytest`, `docker compose exec backend ruff check .`, and `docker compose exec backend alembic upgrade head`.
- **Dev Seed Data:** Run `docker compose exec backend python -m app.core.seed` (idempotent, opt-in) to populate baseline categories, sample organisations, and synthetic events for local development/testing.

## Spec-Driven Development (SDD)
This repository follows **Spec-Driven Development**. Specifications in `.agents/specs/` are the single source of truth.

1. **Read before coding:** Always read `.agents/specs/00-architecture.md` and the relevant specification(s) in `.agents/specs/` before designing or modifying code.
2. **Spec first, code second:** Do not implement new features, endpoints, or schema changes without an approved specification in `.agents/specs/`.
3. **Keep specs in sync:** If implementation reveals a necessary architectural or contract change, update the corresponding spec file first (or in the same change) and flag the deviation clearly.

## Key Specifications
- `.agents/specs/00-architecture.md` — System architecture, containers, modules, and open decisions.
- `.agents/specs/01-database-schema.md` — PostgreSQL schema *(draft v0.1, preliminary)*.
- `.agents/specs/02-api-contract.md` — REST API contract (`/api/v1`, camelCase JSON, admin bearer token).
- `.agents/specs/03-ingestion-pipeline.md` — Email, web, and LLM extraction pipeline *(planned)*.
- `.agents/specs/features/` — Feature specifications: `01-local-profile-and-transfer`, `02-personalised-feed`, `03-search-calendar-and-ics`, `04-admin-moderation`.

## Frontend Tooling & Commands
- `docker compose up` starts the Vite dev server on `http://localhost:5173` (proxies `/api` and `/health` to the backend).
- Outside Docker: `cd frontend; npm install; npm run dev` (set `BACKEND_URL` if the API is not on `localhost:8000`). Type-check with `npx vue-tsc --noEmit`, build with `npm run build`.

## Rules & Skills
- Project rules live in `.agents/rules/`.
- Reusable workflows live in `.agents/skills/` (use `sdd-feature` when drafting or implementing a new feature).
