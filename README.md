# Uni Activ

**Discovering University Life: A Personalised Event Discovery Platform** — a university project developed for the Research-Based Workshop (RBW) course.

> **Current Status:** MVP with synthetic data. Backend (FastAPI + Alembic + `uv`), PostgreSQL (`pgvector/pgvector:pg18`) and a Vue 3 frontend run in Docker. Real ingestion (web / email / LLM extraction) is not implemented yet; the seed creates synthetic events and pending posts instead. The final UI shell (Vue 3 PWA vs. Ionic + Vue, OD-1) is still open.
> Specifications live in [`.agents/specs/`](.agents/specs/00-architecture.md).

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (with Docker Compose v2)
- *(Optional, for local IDE IntelliSense & managing Python dependencies)* [`uv`](https://docs.astral.sh/uv/):
  - **Windows (PowerShell):**
    ```powershell
    winget install --id=astral-sh.uv -e
    # or: powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    ```
  - **macOS:**
    ```bash
    brew install uv
    # or: curl -LsSf https://astral.sh/uv/install.sh | sh
    ```
  - **Linux:**
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    ```

*(Python does not need to be installed locally just to run or test the backend — everything runs inside Docker.)*

---

## Quick Start

1. **(Optional) Create your local `.env` file** from the template:
   ```powershell
   Copy-Item .env.example .env
   ```
   `.env.example` documents all variables and is committed to Git; `.env` is git-ignored for your local overrides and secrets. If you skip this step, Docker Compose falls back to the default dev values.

2. **Build and start PostgreSQL + FastAPI:**
   ```powershell
   docker compose up --build -d
   ```
   To also start **Adminer** (web UI for inspecting the database):
   ```powershell
   docker compose --profile dev up --build -d
   ```

3. **Apply database migrations** (creates all tables on a fresh clone):
   ```powershell
   docker compose exec backend alembic upgrade head
   ```

4. **Load the synthetic demo data** (categories, 22 organisations, ~80 events and a moderation queue):
   ```powershell
   docker compose exec backend python -m app.core.seed
   ```

5. **Verify everything is running:**
   - Student app: `http://localhost:5173` (or your `FRONTEND_PORT`). No account: pick 3+ interests and the profile stays in this browser.
   - Admin panel: `http://localhost:5173/admin`, sign in with `ADMIN_API_TOKEN` from `.env` (default `change-me-in-local-env`).
   - Health check: `http://localhost:8000/health` (should return `{"status":"ok","database":"connected"}`)
   - Interactive API docs (Swagger): `http://localhost:8000/docs`
   - Adminer (if `--profile dev` was used): `http://localhost:8080` (or your `ADMINER_PORT` from `.env`)
     - System: `PostgreSQL` | Server: `db` | Username / Password / Database: values from `.env` (default `uniactiv` / `uniactiv_dev_password` / `uniactiv`)

---

## What the MVP Does

| Area | Student side (no account) | Spec |
| :--- | :--- | :--- |
| Profile | Interests, followed clubs and saved events in `localStorage`; move to another device by QR link or JSON file (merge or replace) | `features/01-local-profile-and-transfer.md` |
| Feed | "For you" ranking with a visible reason per event, plus This week, Clubs I follow and Chronological tabs | `features/02-personalised-feed.md` |
| Search & calendar | Text search with category / date / free / online filters, month calendar, `.ics` download for one event or all saved ones | `features/03-search-calendar-and-ics.md` |
| Suggest | Students submit a poster they saw; it lands in the moderation inbox | `02-api-contract.md` |
| Admin | Token sign-in, inbox of pending posts with duplicate hints, edit + publish / reject / merge, events and organisations CRUD | `features/04-admin-moderation.md` |

The full endpoint list is in [`.agents/specs/02-api-contract.md`](.agents/specs/02-api-contract.md) and in Swagger at `/docs`.

---

## Local Environment & IDE IntelliSense (`uv`)

Running VS Code locally with a `backend\.venv` gives you fast IntelliSense (Pylance, Ruff, Pytest) while keeping the actual app and PostgreSQL running in Docker.

1. **Create / sync the local virtual environment:**
   ```powershell
   cd backend
   uv sync --extra dev
   ```
   This creates `backend\.venv` (git-ignored) and generates/updates `backend\uv.lock` (commit `uv.lock` to Git).

2. **Select the interpreter in VS Code:**
   Press `Ctrl + Shift + P` (macOS: `Cmd + Shift + P`) → **Python: Select Interpreter** → choose `backend/.venv/Scripts/python.exe` (Windows) or `backend/.venv/bin/python` (macOS/Linux).

3. **Stay in sync after `git pull`:**
   Whenever `backend/pyproject.toml` or `backend/uv.lock` changes:
   ```powershell
   # Update local .venv for VS Code
   cd backend
   uv sync --extra dev

   # Rebuild Docker container so it gets the updated packages
   cd ..
   docker compose up --build
   ```

*(Docker masks `/app/.venv` and installs its own Linux environment in `/opt/venv`, so your local Windows `backend\.venv` will never conflict with the container.)*

---

## Managing Python Dependencies

`backend/pyproject.toml` (and `backend/uv.lock`) is the single source of truth for both your local `.venv` and Docker.

```powershell
cd backend

# Add a runtime dependency (updates pyproject.toml, uv.lock, and backend/.venv)
uv add <package>

# Add a dev-only dependency (testing / linting)
uv add --optional dev <package>

# Remove a dependency
uv remove <package>
```

After adding or removing packages, rebuild the Docker container from the project root:
```powershell
docker compose up --build
```

---

## Useful Commands

### Docker Compose Lifecycle
```powershell
# Start in the background (detached)
docker compose up -d

# Start with Adminer (without rebuilding the image)
docker compose --profile dev up

# Check running containers (add -a to include stopped/failed ones)
docker compose ps
docker compose ps -a

# Follow backend logs
docker compose logs -f backend

# Stop containers (keeps database data)
docker compose down

# Stop containers AND wipe the PostgreSQL volume (fresh DB)
docker compose down -v

# Rebuild after changing backend/pyproject.toml, backend/uv.lock, or backend/Dockerfile
docker compose up --build
```

### Running Tests & Linting (Inside the Container)
The API tests need PostgreSQL: they create and seed a separate `<database>_test` database (override with `TEST_DATABASE_URL`) and roll back every test, so your dev data is untouched. Without a reachable database they are skipped.
```powershell
# Run the test suite
docker compose exec backend pytest

# Run tests with verbose output
docker compose exec backend pytest -v

# Run Ruff linter / check formatting
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
```

### Frontend
```powershell
# Logs of the Vite dev server
docker compose logs -f frontend

# Type-check and production build (inside the container)
docker compose exec frontend npx vue-tsc --noEmit
docker compose exec frontend npm run build
```
Outside Docker: `cd frontend; npm install; npm run dev` (set `BACKEND_URL` when the API is not on `http://localhost:8000`).

### Database Migrations (Alembic)

Alembic tracks **schema structure** (not your local database rows, which live in the Docker `pg_data` volume).

```powershell
# Apply all pending migrations (run on fresh clone and after git pull)
docker compose exec backend alembic upgrade head

# Auto-generate a migration after editing SQLAlchemy models
docker compose exec backend alembic revision --autogenerate -m "describe_change"

# Roll back the last migration
docker compose exec backend alembic downgrade -1

# Reset all tables (drop & recreate empty schema without restarting Docker)
docker compose exec backend alembic downgrade base
docker compose exec backend alembic upgrade head
```

### Seeding Synthetic Dev Data (Optional)
To populate PostgreSQL with baseline `categories`, sample `organisations`, and synthetic upcoming `events` (safe to run multiple times — existing seed records are skipped):
```powershell
docker compose exec backend python -m app.core.seed
```
*(This script never runs automatically on startup or migrations — it is 100% opt-in for local development.)*

**Schema change workflow:**
1. Update [`.agents/specs/01-database-schema.md`](.agents/specs/01-database-schema.md) and edit the SQLAlchemy model in `backend/app/<module>/models.py` (if adding a new `models.py` file, import it in `backend/alembic/env.py`).
2. Run `alembic revision --autogenerate -m "..."` and **inspect the generated file** in `backend/alembic/versions/` before applying it:
   - Additive changes (new tables, nullable columns, `NOT NULL` columns with `server_default`, indexes) preserve all existing rows.
   - **Renames:** Autogenerate may emit `drop_column` + `add_column` (which deletes data) — edit it to `op.alter_column(..., new_column_name=...)` instead.
   - **`NOT NULL` without a default** will fail if the table already has rows — add a `server_default` or backfill data first.
3. Run `docker compose exec backend alembic upgrade head` and commit both the model and the new migration file to Git.

---

## Tips & Common Gotchas

- **Changing Postgres credentials in `.env`:** PostgreSQL only reads `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` when the `pg_data` volume is first initialised. If you change them later, reset the volume with `docker compose down -v` and start again.
- **Port already allocated (e.g., `8080` for Adminer):** Override `ADMINER_PORT=8081` (or `BACKEND_PORT` / `POSTGRES_PORT`) in `.env` and restart with `docker compose --profile dev up`.
- **Changing dependencies:** Code edits inside `backend/` hot-reload automatically via the volume mount (`./backend:/app`), but changes to `backend/pyproject.toml`, `backend/uv.lock`, or `backend/Dockerfile` require `docker compose up --build`.
- **Database host inside vs. outside Docker:** Inside Docker, the backend automatically connects to `db:5432`. If you run `uvicorn` or `alembic` directly on your host machine outside Docker, `DATABASE_URL` in `.env` points to `localhost:5432`.
- **Spec-Driven Development:** Read [`.agents/specs/00-architecture.md`](.agents/specs/00-architecture.md) and update/add specs in `.agents/specs/` before implementing new database tables or API endpoints.
