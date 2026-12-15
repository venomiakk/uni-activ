# Feature 01 – Local Profile, Onboarding & Cross-Device Transfer

- **Status:** Implemented (MVP slice 1)

## 1. Goal & Research Alignment
- **MoSCoW:** Must Have (interest selection), Should Have (saved events).
- **Survey:** "Reluctance to create yet another account" was a top risk, so students get personalisation without an account (`00-architecture.md` §4).

## 2. User Flow / Behaviour
1. On the first visit (no local profile) the app opens `/welcome`: a short intro, then pick **at least 3** interests from `GET /categories`, then optionally follow organisations from `GET /organisations`.
2. The profile is saved to `localStorage` under `uniactiv.profile`:
   ```json
   { "version": 1, "interests": ["it-ai"], "followedOrgIds": ["uuid"], "savedEventIds": ["uuid"],
     "preferredView": "feed", "theme": "light" }
   ```
3. Saving an event or following an organisation updates the profile immediately (Pinia store, persisted on every change).
4. **Profile → Move to another device**:
   - **QR code:** the profile is JSON → UTF-8 → Base64URL and put into `<origin>/import?data=<payload>`. Scanning it with a phone camera opens the app on the import page.
   - **JSON file:** download `uniactiv-profile.json`; import it with a file picker.
5. The import page validates the payload, shows a summary (counts) and lets the student choose **Merge** (union of lists, keep this device's theme) or **Replace**.
6. **Reset** clears the local profile and returns to `/welcome`.

**Edge cases**
- Invalid/corrupt `localStorage` → treated as no profile (onboarding again); never crashes.
- Import payload invalid, wrong `version`, or too large (> 20 interests, > 500 IDs per list) → error message, nothing changes.
- Unknown category slugs / deleted events are dropped silently when the data is used (feed and lookup ignore unknown values).

## 3. Data & API Impact
- No server tables (no student accounts). Uses `GET /categories`, `GET /organisations`, `POST /events/lookup`.
- Frontend: `src/services/profile.ts` (schema, validation, encode/decode, merge), `src/stores/profile.ts` (Pinia + persistence). UI components do not touch `localStorage` directly.

## 4. Acceptance Criteria
- [x] A first-time visitor is sent to onboarding; fewer than 3 interests cannot be saved.
- [x] Reloading the page keeps interests, follows and saved events.
- [x] The QR link and the JSON file round-trip to an identical profile (unit-checked by `decodeProfile(encodeProfile(p))`).
- [x] Merge and Replace both work; invalid payloads change nothing.
- [x] No request ever sends a profile to an endpoint that stores it.

## 5. Out of Scope
- Server-side sync, accounts, push notifications, IndexedDB offline caching, native Capacitor storage.
