# Feature 02 – Personalised Feed (Explainable Ranking)

- **Status:** Implemented (MVP slice 1). Resolves **OD-3 → Option A** (weighted tag + followed-organisation scoring).

## 1. Goal & Research Alignment
- **MoSCoW:** Must Have (unified feed), Should Have (basic recommendation algorithm).
- **RQ5:** the feed offers an unpersonalised **chronological** tab as a baseline so personalised vs chronological can be compared.
- **Survey:** 74% agreed personalisation helps; 72% fear excessive notifications → the feed explains itself instead of pushing.

## 2. User Flow / Behaviour
- Tabs: **For you**, **This week**, **Clubs I follow**, **Chronological** (`POST /events/feed`, `tab`).
- Each card shows one human-readable reason ("Because you picked IT & AI"). **Why this order?** reveals every signal and weight.

### Scoring (stateless, `backend/app/recommendations/scoring.py`)
| Signal | Weight |
| :--- | :--- |
| First event category that matches an interest | +3.0 |
| Each further matching category (max 2) | +1.0 |
| Organisation is followed | +2.5 |
| Starts within 2 days / 7 days / 14 days | +1.5 / +1.0 / +0.5 |
| Starts more than 30 days away | −0.5 |
| Diversity: each earlier pick from the same organisation | −1.0 (greedy re-rank) |

- Reason = strongest personal signal (interest or follow); otherwise "Coming up soon".
- Popularity is **not** used: the server does not know who saved what (account-free).

**Edge cases:** empty interests and follows → For you degrades to time-based ordering; `following` tab with no follows → empty list (UI shows a hint to follow clubs).

## 3. Data & API Impact
- `POST /events/feed` (see `02-api-contract.md` §2.2). Reads `events`, `event_categories`, `organisations`. No writes.

## 4. Acceptance Criteria
- [x] An event matching an interest and a followed organisation outranks an otherwise identical unmatched event.
- [x] No organisation fills the top of the feed alone (diversity penalty applied).
- [x] Chronological tab is strictly ordered by `startAt` and ignores interests.
- [x] Only upcoming `PUBLISHED` events are returned.
- [x] Every item has a `reason` and `signals` whose weights sum to `score`.

## 5. Out of Scope
- Embeddings / `pgvector`, collaborative filtering, click tracking.
