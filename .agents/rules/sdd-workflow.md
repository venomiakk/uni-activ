---
description: Spec-Driven Development (SDD) workflow rules for Uni Activ.
---

# Spec-Driven Development Workflow

All non-trivial work in this repository must follow a spec-first lifecycle anchored in `.agents/specs/`.

## Core Rules
1. **Source of Truth:** `.agents/specs/` defines *what* the system does and *how* modules interact. Code must conform to the specs, not vice versa.
2. **No Silent Drift:** Never invent undocumented API endpoints, database columns, or architectural dependencies during implementation. If a spec is incomplete or ambiguous, ask for clarification or propose a spec update first.
3. **Small, Focused Specs:**
   - Cross-cutting specs live at `.agents/specs/NN-<topic>.md` (`00-architecture.md`, `01-database-schema.md`, `02-api-contract.md`, `03-ingestion-pipeline.md`).
   - Individual feature specs live at `.agents/specs/features/NN-<feature-name>.md`.
4. **Definition of Done:** A task is only complete when:
   - The implementation matches all acceptance criteria in its spec.
   - Automated tests / verification steps defined in the spec pass.
   - Any discovered edge cases or contract adjustments are reflected back in `.agents/specs/`.

## Required Sections for Feature Specs
Every file in `.agents/specs/features/` must include:
1. **Goal & Research Alignment** (which MoSCoW tier / RQ / survey insight it addresses).
2. **User Flow / Behaviour** (happy path + edge cases).
3. **Data & API Impact** (references to schema tables and endpoints).
4. **Acceptance Criteria** (concrete, testable checklist).
5. **Out of Scope** (explicitly prevents scope creep).
