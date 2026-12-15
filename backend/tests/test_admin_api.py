"""Admin moderation & management API (02-api-contract.md §3)."""

from datetime import timedelta

from httpx import AsyncClient

from app.core.time import now_local


async def test_admin_requires_token(api: AsyncClient, admin_headers) -> None:
    assert (await api.get("/api/v1/admin/session")).status_code == 401
    wrong = {"Authorization": "Bearer nope"}
    assert (await api.get("/api/v1/admin/stats", headers=wrong)).status_code == 401
    assert (await api.get("/api/v1/admin/session", headers=admin_headers)).json() == {"ok": True}


async def test_stats_and_review_queue(api: AsyncClient, admin_headers) -> None:
    stats = (await api.get("/api/v1/admin/stats", headers=admin_headers)).json()
    assert stats["pending"] >= 9 and stats["published"] > 50

    queue = (await api.get("/api/v1/admin/review-queue", headers=admin_headers)).json()["items"]
    assert len(queue) == stats["pending"]
    confidences = [q["event"]["confidenceScore"] for q in queue if q["event"]["confidenceScore"]]
    assert confidences == sorted(confidences)
    reposts = [q for q in queue if q["duplicates"] and q["duplicates"][0]["match"] >= 0.9]
    assert len(reposts) >= 3, "seeded re-posts should be flagged as duplicates"


async def test_publish_and_reject(api: AsyncClient, admin_headers) -> None:
    queue = (await api.get("/api/v1/admin/review-queue", headers=admin_headers)).json()["items"]
    fresh = [q["event"] for q in queue if not q["duplicates"]]
    to_publish, to_reject = fresh[0], fresh[1]

    published = await api.post(
        f"/api/v1/admin/events/{to_publish['id']}/publish", headers=admin_headers
    )
    assert published.json()["status"] == "PUBLISHED"
    assert (await api.get(f"/api/v1/events/{to_publish['id']}")).status_code == 200

    rejected = await api.post(
        f"/api/v1/admin/events/{to_reject['id']}/reject", headers=admin_headers
    )
    assert rejected.json()["status"] == "REJECTED"
    assert (await api.get(f"/api/v1/events/{to_reject['id']}")).status_code == 404


async def test_publish_with_edits(api: AsyncClient, admin_headers) -> None:
    item = (await api.get("/api/v1/admin/review-queue", headers=admin_headers)).json()["items"][0]
    start = (now_local() + timedelta(days=3)).replace(hour=18, minute=0, second=0, microsecond=0)
    body = {
        "title": "Edited title",
        "startAt": start.strftime("%Y-%m-%dT%H:%M"),  # no offset = display time zone
        "categories": ["culture"],
        "status": "PENDING_REVIEW",
    }
    res = await api.post(
        f"/api/v1/admin/events/{item['event']['id']}/publish", json=body, headers=admin_headers
    )
    data = res.json()
    assert data["status"] == "PUBLISHED" and data["title"] == "Edited title"
    assert data["startAt"].startswith(start.strftime("%Y-%m-%dT18:00"))
    assert data["categories"] == ["culture"]


async def test_merge_moves_sources(api: AsyncClient, admin_headers) -> None:
    queue = (await api.get("/api/v1/admin/review-queue", headers=admin_headers)).json()["items"]
    repost = next(q for q in queue if q["duplicates"])
    target_id = repost["duplicates"][0]["event"]["id"]
    before = (await api.get(f"/api/v1/admin/events/{target_id}", headers=admin_headers)).json()

    self_merge = await api.post(
        f"/api/v1/admin/events/{target_id}/merge",
        json={"targetEventId": target_id},
        headers=admin_headers,
    )
    assert self_merge.status_code == 400

    res = await api.post(
        f"/api/v1/admin/events/{repost['event']['id']}/merge",
        json={"targetEventId": target_id},
        headers=admin_headers,
    )
    assert res.status_code == 200
    after = res.json()
    assert after["id"] == target_id
    assert len(after["sources"]) == len(before["sources"]) + 1
    assert after["rawItems"], "the merged post's raw item stays reachable"
    missing = await api.get(f"/api/v1/admin/events/{repost['event']['id']}", headers=admin_headers)
    assert missing.status_code == 404


async def test_event_crud_and_validation(api: AsyncClient, admin_headers) -> None:
    orgs = (await api.get("/api/v1/admin/organisations", headers=admin_headers)).json()
    start = now_local() + timedelta(days=10)
    body = {
        "title": "Admin-made workshop",
        "startAt": start.isoformat(),
        "endAt": (start + timedelta(hours=2)).isoformat(),
        "organisationId": orgs[0]["id"],
        "categories": ["workshops"],
        "isFree": False,
        "priceInfo": "20 zł",
    }
    created = await api.post("/api/v1/admin/events", json=body, headers=admin_headers)
    assert created.status_code == 201
    event = created.json()
    assert event["status"] == "PUBLISHED" and event["sources"][0]["sourceName"] == "Added by admin"

    updated = await api.put(
        f"/api/v1/admin/events/{event['id']}",
        json={**body, "title": "Renamed"},
        headers=admin_headers,
    )
    assert updated.json()["title"] == "Renamed"

    bad_time = {**body, "endAt": (start - timedelta(hours=1)).isoformat()}
    assert (
        await api.post("/api/v1/admin/events", json=bad_time, headers=admin_headers)
    ).status_code == 422
    bad_cat = {**body, "categories": ["nope"]}
    assert (
        await api.post("/api/v1/admin/events", json=bad_cat, headers=admin_headers)
    ).status_code == 422

    listed = (
        await api.get("/api/v1/admin/events", params={"q": "Renamed"}, headers=admin_headers)
    ).json()
    assert [e["id"] for e in listed["items"]] == [event["id"]]

    assert (
        await api.delete(f"/api/v1/admin/events/{event['id']}", headers=admin_headers)
    ).status_code == 204
    assert (
        await api.get(f"/api/v1/admin/events/{event['id']}", headers=admin_headers)
    ).status_code == 404


async def test_organisation_create_update_conflict(api: AsyncClient, admin_headers) -> None:
    body = {"slug": "chess-club", "name": "Chess Club", "type": "STUDENT_CLUB", "shortName": ""}
    created = await api.post("/api/v1/admin/organisations", json=body, headers=admin_headers)
    assert created.status_code == 201
    org = created.json()
    assert org["shortName"] is None

    dup = await api.post("/api/v1/admin/organisations", json=body, headers=admin_headers)
    assert dup.status_code == 409

    updated = await api.put(
        f"/api/v1/admin/organisations/{org['id']}",
        json={**body, "name": "Chess & Go Club", "isActive": False},
        headers=admin_headers,
    )
    assert updated.json()["name"] == "Chess & Go Club"
    public = {o["slug"] for o in (await api.get("/api/v1/organisations")).json()}
    assert "chess-club" not in public  # inactive organisations are hidden from students

    bad_slug = await api.post(
        "/api/v1/admin/organisations", json={**body, "slug": "Bad Slug"}, headers=admin_headers
    )
    assert bad_slug.status_code == 422
