# Uni Activ

**Discovering University Life: A Personalised Event Discovery Platform** — a university project developed for the Research-Based Workshop (RBW) course.

> **Current Status:** Backend (FastAPI + Alembic + `uv`), PostgreSQL (`pgvector/pgvector:pg18`), and the Ionic + Vue 3 + Capacitor frontend prototype (`frontend-ionic-vue`) are set up in Docker.
> Architecture & specifications live in [`.agents/specs/`](.agents/specs/00-architecture.md).

## Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Frontend Development](#frontend-development)
  - [Web View (Docker)](#1-web-view-docker--recommended-for-daily-development)
  - [Android App (Emulator + Live HMR)](#2-android-app-android-studio-emulator-with-live-hmr)
  - [iOS / iPhone (Untested)](#3-ios--iphone-xcode--untested)
- [Backend Development](#backend-development)
  - [Local IntelliSense & Dependencies (`uv`)](#1-local-intellisense--dependencies-uv)
  - [Tests & Linting](#2-tests--linting)
  - [Database Migrations (Alembic)](#3-database-migrations-alembic)
  - [Seeding Synthetic Dev Data](#4-seeding-synthetic-dev-data-optional)
- [Docker Compose Cheat Sheet](#docker-compose-cheat-sheet)
- [Tips & Common Gotchas](#tips--common-gotchas)

---

## Prerequisites

**Required (for running the full web stack):**
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (with Docker Compose v2)

*(Python and Node.js do not need to be installed locally just to run the web app, backend, or database — everything runs inside Docker.)*

**Optional (for local IDE IntelliSense & managing dependencies):**
- **Backend:** [`uv`](https://docs.astral.sh/uv/)
  - **Windows (PowerShell):** `winget install --id=astral-sh.uv -e`
  - **macOS:** `brew install uv`
  - **Linux:** `curl -LsSf https://astral.sh/uv/install.sh | sh`
- **Frontend & Mobile (Capacitor):**
  - **Node.js 24+** (Node 26 LTS recommended, matching `frontend/Dockerfile`)
  - **Android Studio** (bundles JDK 21 automatically — no separate JDK install required) for Android Emulator / `.apk` builds
  - **macOS + Xcode** for iOS Simulator / iPhone builds

---

## Quick Start

1. **(Optional) Create your local `.env` file** from the template:
   ```powershell
   Copy-Item .env.example .env
   ```
   `.env.example` documents all variables and is committed to Git; `.env` is git-ignored for local overrides and secrets. If skipped, Docker Compose uses the default dev values.

2. **Build and start PostgreSQL + FastAPI + Ionic/Vue frontend:**
   ```powershell
   docker compose up --build -d
   ```
   Add `--profile dev` to also start **Adminer** for inspecting PostgreSQL in the browser.
      ```powershell
   docker compose --profile dev up --build -d 
   ```

3. **Apply database migrations** (creates all tables on a fresh clone):
   ```powershell
   docker compose exec backend alembic upgrade head
   ```

### Services & URLs

| Service | Default URL | Notes |
| :--- | :--- | :--- |
| **Frontend (Web View)** | `http://localhost:8100` | Override via `FRONTEND_PORT`; proxies `/api` & `/health` to `backend:8000` |
| **Backend Health** | `http://localhost:8000/health` | Should return `{"status":"ok","database":"connected"}` |
| **API Docs (Swagger)** | `http://localhost:8000/docs` | Override port via `BACKEND_PORT` |
| **Adminer** *(optional)* | `http://localhost:9100` | Started with `--profile dev`; Server: `db`, default user/pass/db: `uniactiv` / `uniactiv_dev_password` / `uniactiv` |
---
*(Check ports in .env)*

## Frontend Development

Built with **Vue 3 + TypeScript + Vite + Pinia + Ionic + Capacitor**. Business logic (`frontend/src/services/`, `src/stores/`, `src/types/`) is kept strictly decoupled from Ionic UI components (`src/views/`).

### 1. Web View (Docker — Recommended for Daily Development)

Docker Compose runs the Vite dev server on `http://localhost:8100` with Hot Module Replacement (HMR) and proxies `/api` and `/health` requests to `http://backend:8000`.

```powershell
# Run frontend checks inside the container
docker compose exec frontend npm run typecheck
docker compose exec frontend npm run test
docker compose exec frontend npm run build
```

*(Tip: Open Chrome/Edge DevTools and toggle Device Toolbar to preview mobile layouts.)*

#### VS Code IntelliSense & Managing npm Dependencies
Docker masks `/app/node_modules`, so your local `frontend/node_modules` never conflicts with the Linux container.

1. Install the **Vue (Official)** (`Vue.volar`) VS Code extension.
2. Sync local packages once (creates git-ignored `frontend/node_modules`):
   ```powershell
   cd frontend
   npm install
   ```
3. To add/remove packages, run `npm install <pkg>` / `npm uninstall <pkg>` inside `frontend/` (updates `package.json` and `package-lock.json`), then rebuild the container from the repo root:
   ```powershell
   docker compose up --build
   ```

---

### 2. Android App (Android Studio Emulator with Live HMR)

Native Android builds run on your host via Android Studio while Vite runs inside Docker, giving you instant HMR inside the emulator.

#### Android Studio & Virtual Device setup (first time)
1. Install [Android Studio](https://developer.android.com/studio) and complete the first-run **Setup Wizard** (installs the Android SDK, `adb` Platform-Tools, and Android Emulator).
2. Open **Tools → Device Manager** → click **+ (Create Virtual Device)**.
3. Pick a phone profile (e.g., **Pixel 8** / **Pixel 9**) → **Next**.
4. Download and select a recent **System Image** (Google APIs / Play, e.g., API 35–37) → **Next** → **Finish**.
5. *(Only if Gradle Sync reports a JDK version error)* Open **Settings → Build, Execution, Deployment → Build Tools → Gradle → Gradle JDK** and select Android Studio's bundled **`jbr-21`**.

#### One-time project setup
1. Ensure Docker is running (`docker compose up -d`) and `http://localhost:8100` loads in your browser.
2. Generate the local Android project (git-ignored) and point it at Docker Vite (`10.0.2.2` maps to your host's `localhost` from the Android Emulator):
   ```powershell
   cd frontend
   npm install
   npm run build
   npx cap add android
   $env:CAP_SERVER_URL="http://10.0.2.2:8100"; npx cap sync android
   ```
   *(macOS/Linux: `CAP_SERVER_URL="http://10.0.2.2:8100" npx cap sync android`)*
   *(The one-time `npm run build` creates `dist/` so Capacitor initialises `android/app/src/main/assets/`; at runtime the app still loads live HMR from `CAP_SERVER_URL`.)*
3. **Android 17 (API 37) Local Network Permission (debug-only):**
   Android 17 blocks local IP access (`10.0.2.2`) with `net::ERR_LOCAL_NETWORK_PERMISSION_MISSING` unless `ACCESS_LOCAL_NETWORK` is declared and granted. Create `frontend/android/app/src/debug/AndroidManifest.xml` (debug builds only, so production builds stay clean):
   ```xml
   <?xml version="1.0" encoding="utf-8"?>
   <manifest xmlns:android="http://schemas.android.com/apk/res/android">
       <uses-permission android:name="android.permission.ACCESS_LOCAL_NETWORK" />
   </manifest>
   ```
4. Open Android Studio (`npx cap open android`, or **File → Open** → `frontend/android`), wait for Gradle Sync, select your emulator, and click **Run (▶)**.
5. Grant the local network permission once on the emulator:
   ```powershell
   adb shell pm grant edu.uniactiv.app android.permission.ACCESS_LOCAL_NETWORK
   ```
   *(Or in the emulator UI: **Settings → Apps → Uni Activ → Permissions → Nearby devices → Allow**.)*
   Click **Run (▶)** again — the app loads `http://10.0.2.2:8100` with live Vite HMR.

#### Daily Android workflow
Once set up, you do **not** need to re-run `cap add` or `cap sync`:
1. Start Docker (`docker compose up -d`).
2. Click **Run (▶)** in Android Studio.
3. Edit `frontend/src/` — changes hot-reload automatically.

*(Only re-run `$env:CAP_SERVER_URL="http://10.0.2.2:8100"; npx cap sync android` after adding/removing Capacitor plugins or editing `frontend/capacitor.config.ts`.)*

#### Building a standalone Android `.apk` (without Docker/Vite)
```powershell
cd frontend
Remove-Item Env:CAP_SERVER_URL -ErrorAction SilentlyContinue
npm run build
npx cap sync android
```
Then build/run from Android Studio (loads bundled `dist/` assets offline).

---

### 3. iOS / iPhone (Xcode — Untested)

> **Note:** The iOS setup below has **not been tested** yet and may require tweaks (e.g., Apple Developer signing in Xcode, or `NSLocalNetworkUsageDescription` / `NSAppTransportSecurity` entries in `Info.plist` for plain HTTP dev servers on iOS).

**Requirements:** macOS with Xcode installed, plus Docker running (`docker compose up -d`).

1. Install the iOS platform and generate the Xcode project:
   ```bash
   cd frontend
   npm install
   npm install @capacitor/ios
   npm run build
   npx cap add ios
   ```
2. Sync with the Docker Vite server for live HMR:
   - **iOS Simulator (same Mac):** `CAP_SERVER_URL="http://localhost:8100" npx cap sync ios`
   - **Physical iPhone (same Wi-Fi):** `CAP_SERVER_URL="http://<YOUR_MAC_LAN_IP>:8100" npx cap sync ios`
3. Open Xcode (`npx cap open ios`), pick a Simulator (or connected iPhone with a Development Team under **Signing & Capabilities**), and click **Run (▶)**.
4. For a standalone bundle (without Vite HMR), unset `CAP_SERVER_URL`, run `npm run build && npx cap sync ios`, and run from Xcode.

---

## Backend Development

Built with **Python 3.14 + FastAPI + SQLAlchemy 2.x (async) + Alembic**, managed with **`uv`**.

### 1. Local IntelliSense & Dependencies (`uv`)

Docker masks `/app/.venv` and installs its own Linux environment in `/opt/venv`, so your host `backend\.venv` never conflicts with the container.

1. **Create / sync the local virtual environment** (creates git-ignored `backend\.venv` and syncs `backend\uv.lock`):
   ```powershell
   cd backend
   uv sync --extra dev
   ```
2. **Select the interpreter in VS Code:**
   `Ctrl + Shift + P` (macOS: `Cmd + Shift + P`) → **Python: Select Interpreter** → `backend/.venv/Scripts/python.exe` (Windows) or `backend/.venv/bin/python` (macOS/Linux).
3. **Add or remove Python packages** (`backend/pyproject.toml` + `backend/uv.lock` are the single source of truth):
   ```powershell
   cd backend
   uv add <package>                 # runtime dependency
   uv add --optional dev <package>  # dev-only (testing / linting)
   uv remove <package>
   ```
   After dependency changes (or after `git pull` when `pyproject.toml`/`uv.lock` change), run `uv sync --extra dev` locally and `docker compose up --build` from the repo root.

### 2. Tests & Linting

```powershell
# Run the test suite
docker compose exec backend pytest
docker compose exec backend pytest -v

# Run Ruff linter / check formatting
docker compose exec backend ruff check .
docker compose exec backend ruff format --check .
```

### 3. Database Migrations (Alembic)

Alembic tracks **schema structure** (local rows live in the Docker `pg_data` volume).

```powershell
# Apply all pending migrations (fresh clone & after git pull)
docker compose exec backend alembic upgrade head

# Auto-generate a migration after editing SQLAlchemy models
docker compose exec backend alembic revision --autogenerate -m "describe_change"

# Roll back the last migration
docker compose exec backend alembic downgrade -1

# Reset all tables (drop & recreate empty schema without restarting Docker)
docker compose exec backend alembic downgrade base
docker compose exec backend alembic upgrade head
```

**Schema change workflow:**
1. Update [`.agents/specs/01-database-schema.md`](.agents/specs/01-database-schema.md) and edit the SQLAlchemy model in `backend/app/<module>/models.py` (import any new `models.py` in `backend/alembic/env.py`).
2. Run `alembic revision --autogenerate -m "..."` and **inspect the generated file** in `backend/alembic/versions/` before applying:
   - Additive changes (new tables, nullable columns, `NOT NULL` with `server_default`, indexes) preserve existing rows.
   - **Renames:** Autogenerate may emit `drop_column` + `add_column` (deletes data) — change it to `op.alter_column(..., new_column_name=...)`.
   - **`NOT NULL` without a default** fails on non-empty tables — add a `server_default` or backfill first.
3. Run `docker compose exec backend alembic upgrade head` and commit both the model and migration file.

### 4. Seeding Synthetic Dev Data (Optional)

Populate PostgreSQL with baseline `categories`, sample `organisations`, and synthetic upcoming `events` (idempotent — safe to re-run):

```powershell
docker compose exec backend python -m app.core.seed
```

*(Never runs automatically on startup or migrations — 100% opt-in for local development.)*

---

## Docker Compose Cheat Sheet

```powershell
# Start in the background (detached)
docker compose up -d

# Start with Adminer
docker compose --profile dev up -d

# Rebuild after dependency or Dockerfile changes
docker compose up --build

# Check running containers (add -a for stopped/failed ones)
docker compose ps
docker compose ps -a

# Follow logs (backend or frontend)
docker compose logs -f backend
docker compose logs -f frontend

# Stop containers (keeps database data)
docker compose down

# Stop containers AND wipe PostgreSQL volume (fresh DB)
docker compose down -v
```

---

## Tips & Common Gotchas

- **Changing Postgres credentials in `.env`:** PostgreSQL only reads `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` when `pg_data` is first initialised. Reset the volume with `docker compose down -v` if you change them later.
- **Port already allocated:** Override `FRONTEND_PORT`, `BACKEND_PORT`, `POSTGRES_PORT`, or `ADMINER_PORT` in `.env` and restart Docker Compose.
- **Changing dependencies:** Code edits inside `backend/` and `frontend/` hot-reload automatically via volume mounts, but changes to `pyproject.toml`, `uv.lock`, `package.json`, `package-lock.json`, or either `Dockerfile` require `docker compose up --build`.
- **Android Emulator `net::ERR_LOCAL_NETWORK_PERMISSION_MISSING`:** On Android 17 (API 37), ensure `frontend/android/app/src/debug/AndroidManifest.xml` declares `android.permission.ACCESS_LOCAL_NETWORK` and grant it once via `adb shell pm grant edu.uniactiv.app android.permission.ACCESS_LOCAL_NETWORK` (or App Permissions → Nearby devices).
- **Android Studio Gradle JDK:** Android Studio bundles JDK 21 (`jbr`). If running Gradle from a terminal fails due to another JDK on `PATH`, set `JAVA_HOME` to Android Studio's `jbr` directory.
- **Database host inside vs. outside Docker:** Inside Docker, the backend connects to `db:5432`. Running `uvicorn`/`alembic` directly on your host uses `DATABASE_URL` (`localhost:5432`) from `.env`.
- **Spec-Driven Development:** Read [`.agents/specs/00-architecture.md`](.agents/specs/00-architecture.md) and update/add specs in `.agents/specs/` before implementing new tables or API endpoints.
