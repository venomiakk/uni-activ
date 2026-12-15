"""Student-facing API (02-api-contract.md §2) against the seeded test database."""

from datetime import datetime, timedelta

from httpx import AsyncClient

from app.core.time import TZ, now_local


async def _orgs(api: AsyncClient) -> dict[str, dict]:
    return {o["slug"]: o for o in (await api.get("/api/v1/organisations")).json()}


async def test_categories_are_ordered(api: AsyncClient) -> None:
    cats = (await api.get("/api/v1/categories")).json()
    assert [c["slug"] for c in cats][:2] == ["it-ai", "workshops"]
    assert "international" in {c["slug"] for c in cats}
    assert {"slug", "name", "icon", "sortOrder"} <= cats[0].keys()


async def test_feed_ranks_interests_and_follows_and_explains_itself(api: AsyncClient) -> None:
    orgs = await _orgs(api)
    gradient = orgs["kn-gradient"]["id"]
    res = await api.post(
        "/api/v1/events/feed",
        json={"interests": ["it-ai", "career"], "followedOrgIds": [gradient], "tab": "for_you"},
    )
    assert res.status_code == 200
    items = res.json()["items"]
    assert items, "seed should provide upcoming events"
    top = items[0]
    assert top["score"] >= 5
    assert top["reason"].startswith(("Because", "From", "Also"))
    for it in items:
        assert abs(sum(s["weight"] for s in it["signals"]) - it["score"]) < 0.01
        assert it["event"]["status"] == "PUBLISHED"
    # diversity: the first five picks are not all from one organisation
    assert len({it["event"]["organisation"]["id"] for it in items[:5]}) > 1


async def test_chronological_and_following_tabs(api: AsyncClient) -> None:
    chrono = (
        await api.post("/api/v1/events/feed", json={"tab": "chronological", "limit": 60})
    ).json()
    starts = [datetime.fromisoformat(it["event"]["startAt"]) for it in chrono["items"]]
    assert starts == sorted(starts)

    empty = (await api.post("/api/v1/events/feed", json={"tab": "following"})).json()
    assert empty["items"] == []

    esn = (await _orgs(api))["esn-tul"]["id"]
    following = (
        await api.post("/api/v1/events/feed", json={"tab": "following", "followedOrgIds": [esn]})
    ).json()
    assert following["items"]
    assert {it["event"]["organisation"]["id"] for it in following["items"]} == {esn}


async def test_unknown_interests_are_ignored(api: AsyncClient) -> None:
    res = await api.post("/api/v1/events/feed", json={"interests": ["nope"], "tab": "for_you"})
    assert res.status_code == 200
    assert all(not it["reason"].startswith("Because") for it in res.json()["items"])


async def test_search_filters(api: AsyncClient) -> None:
    res = (await api.get("/api/v1/events", params={"categories": "sports"})).json()
    assert res["total"] > 0
    assert all("sports" in e["categories"] for e in res["items"])

    free = (await api.get("/api/v1/events", params={"free": "true", "limit": 100})).json()
    assert all(e["isFree"] for e in free["items"])

    online = (await api.get("/api/v1/events", params={"online": "true"})).json()
    assert online["total"] > 0 and all(e["isOnline"] for e in online["items"])

    text = (await api.get("/api/v1/events", params={"q": "workshop", "limit": 100})).json()
    assert text["total"] > 0
    in_title = ["workshop" in e["title"].lower() for e in text["items"]]
    assert any(in_title)
    assert in_title == sorted(in_title, reverse=True)  # title hits rank above other hits

    week = (await api.get("/api/v1/events", params={"when": "week", "limit": 100})).json()
    sunday = now_local() + timedelta(days=6 - now_local().weekday())
    for e in week["items"]:
        assert datetime.fromisoformat(e["startAt"]).date() <= sunday.date()

    none = (await api.get("/api/v1/events", params={"categories": "does-not-exist"})).json()
    assert none == {"items": [], "total": 0}


async def test_pending_events_are_never_public(api: AsyncClient, admin_headers) -> None:
    queue = (await api.get("/api/v1/admin/review-queue", headers=admin_headers)).json()["items"]
    pending = queue[0]["event"]
    assert (await api.get(f"/api/v1/events/{pending['id']}")).status_code == 404
    found = (await api.get("/api/v1/events", params={"q": pending["title"], "limit": 100})).json()
    assert pending["id"] not in {e["id"] for e in found["items"]}
    looked_up = (await api.post("/api/v1/events/lookup", json={"ids": [pending["id"]]})).json()
    assert looked_up == []


async def test_event_detail_sources_similar_and_ics(api: AsyncClient) -> None:
    first = (await api.get("/api/v1/events", params={"sort": "date"})).json()["items"][0]
    detail = (await api.get(f"/api/v1/events/{first['id']}")).json()
    assert detail["sources"] and detail["sources"][0]["sourceName"]
    assert all(s["id"] != first["id"] for s in detail["similar"])

    ics = await api.get(f"/api/v1/events/{first['id']}/ics")
    assert ics.status_code == 200
    assert ics.headers["content-type"].startswith("text/calendar")
    body = ics.text
    assert body.startswith("BEGIN:VCALENDAR\r\n") and body.endswith("END:VCALENDAR\r\n")
    assert "BEGIN:VALARM" in body and f"UID:{first['id']}@uniactiv" in body


async def test_lookup_and_batch_export(api: AsyncClient) -> None:
    items = (await api.get("/api/v1/events", params={"sort": "date", "limit": 3})).json()["items"]
    ids = [e["id"] for e in items]
    unknown = "00000000-0000-0000-0000-000000000000"
    found = (await api.post("/api/v1/events/lookup", json={"ids": [*ids, unknown]})).json()
    assert [e["id"] for e in found] == ids

    ics = (await api.get("/api/v1/calendar/export.ics", params={"ids": ",".join(ids)})).text
    assert ics.count("BEGIN:VEVENT") == 3
    assert (await api.get("/api/v1/calendar/export.ics", params={"ids": "x"})).status_code == 422


async def test_calendar_month_kinds(api: AsyncClient) -> None:
    upcoming = (await api.get("/api/v1/events", params={"sort": "date", "limit": 100})).json()
    saved = upcoming["items"][0]
    month = datetime.fromisoformat(saved["startAt"]).astimezone(TZ).strftime("%Y-%m")
    every_org = [o["id"] for o in (await api.get("/api/v1/organisations")).json()]
    res = await api.post(
        "/api/v1/calendar",
        json={"month": month, "savedEventIds": [saved["id"]], "followedOrgIds": every_org},
    )
    assert res.status_code == 200
    data = res.json()
    kinds = {it["event"]["id"]: it["kind"] for it in data["items"]}
    assert kinds[saved["id"]] == "saved"
    assert "followed" in kinds.values()
    assert datetime.fromisoformat(data["gridStart"]).weekday() == 0
    assert (await api.post("/api/v1/calendar", json={"month": "2026-13"})).status_code == 422


async def test_organisations(api: AsyncClient) -> None:
    orgs = await _orgs(api)
    assert len(orgs) >= 20
    detail = (await api.get("/api/v1/organisations/esn-tul")).json()
    assert detail["name"] == "ESN TUL"
    assert detail["upcomingCount"] == len(detail["events"]) > 0
    by_id = await api.get(f"/api/v1/organisations/{detail['id']}")
    assert by_id.json()["slug"] == "esn-tul"
    assert (await api.get("/api/v1/organisations/nope")).status_code == 404
    clubs = (await api.get("/api/v1/organisations", params={"type": "FACULTY"})).json()
    assert clubs and all(o["type"] == "FACULTY" for o in clubs)


async def test_submission_creates_pending_event(api: AsyncClient, admin_headers) -> None:
    start = (now_local() + timedelta(days=5)).replace(microsecond=0)
    res = await api.post(
        "/api/v1/submissions",
        json={
            "title": "Board games night in DS7",
            "startAt": start.isoformat(),
            "locationName": "DS7 common room",
            "categories": ["student-life", "bogus"],
            "sourceUrl": "https://example.edu/post/1",
        },
    )
    assert res.status_code == 201
    body = res.json()
    assert body["status"] == "PENDING_REVIEW"

    detail = (await api.get(f"/api/v1/admin/events/{body['id']}", headers=admin_headers)).json()
    assert detail["status"] == "PENDING_REVIEW"
    assert detail["categories"] == ["student-life"]
    assert [s["sourceName"] for s in detail["sources"]] == ["Student suggestion"]
    assert detail["rawItems"][0]["rawPayload"]["kind"] == "student_suggestion"
    assert (await api.get(f"/api/v1/events/{body['id']}")).status_code == 404

    past = (now_local() - timedelta(days=1)).isoformat()
    bad = await api.post("/api/v1/submissions", json={"title": "Old", "startAt": past})
    assert bad.status_code == 422
    bad_url = await api.post(
        "/api/v1/submissions",
        json={"title": "Link", "startAt": start.isoformat(), "sourceUrl": "javascript:alert(1)"},
    )
    assert bad_url.status_code == 422
