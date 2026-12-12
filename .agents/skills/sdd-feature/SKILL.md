---
name: sdd-feature
description: >-
  Spec-Driven Development procedure for designing, specifying, implementing, and
  verifying a new Uni Activ feature. Use when the user asks to add a new feature,
  write a feature specification, or implement functionality from `.agents/specs/`.
---

# SDD Feature Lifecycle

Follow this four-stage workflow whenever creating or implementing a feature in **Uni Activ**.

## Stage 1: Context Check
1. Read `.agents/specs/00-architecture.md` and check existing specs in `.agents/specs/` (database schema, API contract, ingestion pipeline).
2. Identify whether the requested feature already has a spec in `.agents/specs/features/`.
3. Check `.agents/rules/tech-constraints.md` to ensure no constraints are violated (e.g., no student accounts, PostgreSQL-only, UI-shell-agnostic Vue logic).

## Stage 2: Draft or Refine the Specification
If no spec exists (or the existing spec needs updates):
1. Create `.agents/specs/features/NN-<kebab-case-name>.md` containing:
   - **Goal & Research Alignment** (MoSCoW priority + RQ / survey link)
   - **User Flow & Edge Cases**
   - **Data & API Changes** (explicit schemas, endpoints, status codes)
   - **Acceptance Criteria** (verifiable checklist)
   - **Out of Scope**
2. If the feature changes the database schema or REST API, update `.agents/specs/01-database-schema.md` and/or `.agents/specs/02-api-contract.md` accordingly.
3. Present the spec summary and open questions to the user for approval **before** writing application code (unless the user explicitly asked to proceed straight to implementation).

## Stage 3: Implement Against the Spec
1. Implement backend changes first (Alembic migration → SQLAlchemy models → Pydantic schemas → service logic → FastAPI router → tests).
2. Implement frontend changes cleanly separated by layer (API client → Pinia store / local persistence → UI components).
3. Keep changes strictly scoped to the approved specification.

## Stage 4: Verify & Sync
1. Run relevant automated tests, linters, and Docker checks.
2. Verify every item in the spec's **Acceptance Criteria**.
3. If any edge case or design detail changed during implementation, update the spec file so `.agents/specs/` remains accurate.
