# Uni Activ

**Discovering University Life: A Personalised Event Discovery Platform** — a university project developed for the Research-Based Workshop (RBW) course.

> **Current Status:** Backend (FastAPI + Alembic + `uv`) and PostgreSQL (`pgvector/pgvector:pg18`) Docker setup are ready. The frontend shell (Vue 3 PWA vs. Ionic + Vue) is not yet scaffolded.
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

4. **Verify everything is running:**
   - Health check: `http://localhost:8000/health` (should return `{"status":"ok","database":"connected"}`)
   - Interactive API docs (Swagger): `http://localhost:8000/docs`
   - Adminer (if `--profile dev` was used): `http://localhost:8080` (or your `ADMINER_PORT` from `.env`)
     - System: `PostgreSQL` | Server: `db` | Username / Password / Database: values from `.env` (default `uniactiv` / `uniactiv_dev_password` / `uniactiv`)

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
```powershell
# Run the test suite
docker compose exec backend pytest

# Run tests with verbose output
docker compose exec backend pytest -v

# Run Ruff linter / check formatting
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
```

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
