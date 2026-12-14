# Uni Activ – Agent Instructions

## Project Overview
**Uni Activ** (*Discovering University Life: A Personalised Event Discovery Platform*) is a university project developed for the **Research-Based Workshop (RBW)** course.

Its goal is to aggregate scattered university event announcements (official websites, university emails, student organisations, and social media) into a single, centralised, interest-personalised platform for students.

## Tech Stack
- **Backend & Ingestion:** Python 3.14 with **FastAPI** (modular monolith: REST API + background ingestion/extraction workers), managed with **`uv`** (`backend/pyproject.toml` + `backend/uv.lock`).
- **Database:** **PostgreSQL** (`pgvector/pgvector:pg18`, single database: relational core + `JSONB` for raw payloads + `pg_trgm`/FTS + optional `pgvector`).
- **Frontend:** **Vue 3 + TypeScript + Vite + Pinia** — UI shell is currently TBD between **Vue 3 PWA** and **Ionic + Vue (Capacitor)**. Keep state, API clients, and storage decoupled from UI components.
- **Account-Free Student UX:** Do **not** build student accounts, login, or server-side user tables. Student preferences (interests, followed organisations, saved events) are stored locally on the client device and sent statelessly to the API (with QR/JSON cross-device transfer). Only admin moderation endpoints require authentication.
- **Infrastructure:** **Docker & Docker Compose** for reproducible local development across the team.

## Backend Tooling & Commands
- **Dependencies:** Always manage Python dependencies via `uv` inside `backend/` (`uv add <pkg>`, `uv add --optional dev <pkg>`, `uv remove <pkg>`, `uv sync --extra dev`) so `backend/pyproject.toml` and `backend/uv.lock` stay in sync. Rebuild the image (`docker compose up --build`) after dependency or `backend/Dockerfile` changes.
- **Containerised Execution:** Inside Docker, packages live in `/opt/venv` (and `/app/.venv` is masked so host `.venv` never collides). Run checks via `docker compose exec backend pytest`, `docker compose exec backend ruff check .`, and `docker compose exec backend alembic upgrade head`.
- **Dev Seed Data:** Run `docker compose exec backend python -m app.core.seed` (idempotent, opt-in) to populate baseline categories, sample organisations, and synthetic events for local development/testing.

## Frontend Tooling & Commands
- **Dependencies:** Manage frontend dependencies via `npm` inside `frontend/` (`npm install <pkg>`, `npm install -D <pkg>`, `npm uninstall <pkg>`) so `frontend/package.json` and `frontend/package-lock.json` stay in sync. Rebuild the image (`docker compose up --build`) after dependency or `frontend/Dockerfile` changes.
- **Containerised Execution:** The `frontend` service runs on `node:26-slim` (port `${FRONTEND_PORT:-8100}`), mounts `./frontend:/app`, and masks `/app/node_modules` so host `node_modules` never collides. Run checks via `docker compose exec frontend npm run typecheck`, `docker compose exec frontend npm run test`, and `docker compose exec frontend npm run build`.
- **Native Mobile (Capacitor):** Web/PWA dev and Android Emulator HMR run against the Dockerised Vite server (`CAP_SERVER_URL=http://10.0.2.2:8100 npx cap sync android`), while native builds (`frontend/android/`, git-ignored) run locally via Android Studio or CI.

## Spec-Driven Development (SDD)
This repository follows **Spec-Driven Development**. Specifications in `.agents/specs/` are the single source of truth.

1. **Read before coding:** Always read `.agents/specs/00-architecture.md` and the relevant specification(s) in `.agents/specs/` before designing or modifying code.
2. **Spec first, code second:** Do not implement new features, endpoints, or schema changes without an approved specification in `.agents/specs/`.
3. **Keep specs in sync:** If implementation reveals a necessary architectural or contract change, update the corresponding spec file first (or in the same change) and flag the deviation clearly.

## Key Specifications
- `.agents/specs/00-architecture.md` — System architecture, containers, modules, and open decisions.
- `.agents/specs/01-database-schema.md` — PostgreSQL schema *(draft v0.1, preliminary)*.
- `.agents/specs/02-api-contract.md` — REST API contract *(planned)*.
- `.agents/specs/03-ingestion-pipeline.md` — Email, web, and LLM extraction pipeline *(planned)*.
- `.agents/specs/features/` — Individual feature specifications *(planned)*.

## Rules & Skills
- Project rules live in `.agents/rules/`.
- Reusable workflows live in `.agents/skills/` (use `sdd-feature` when drafting or implementing a new feature).
