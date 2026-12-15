"""Pure unit tests for the ranking and duplicate scoring (no database)."""

import uuid
from datetime import UTC, datetime, timedelta

from app.calendar.ics import to_ics
from app.events.dedupe import match_score, title_similarity
from app.events.models import Category, Event
from app.organisations.models import Organisation
from app.recommendations.scoring import WEIGHTS, Profile, chronological, recommend, score_event

NOW = datetime(2026, 12, 15, 12, tzinfo=UTC)
IT = Category(slug="it-ai", name="IT & AI", sort_order=1)
CAREER = Category(slug="career", name="Career", sort_order=3)
SPORT = Category(slug="sports", name="Sports", sort_order=5)
NAMES = {"it-ai": "IT & AI", "career": "Career", "sports": "Sports"}


def make_org(name: str) -> Organisation:
    return Organisation(id=uuid.uuid4(), slug=name.lower(), name=name, type="STUDENT_CLUB")


def make_event(title: str, org: Organisation, cats: list[Category], days: float) -> Event:
    return Event(
        id=uuid.uuid4(),
        title=title,
        organisation=org,
        organisation_id=org.id,
        categories=cats,
        start_at=NOW + timedelta(days=days),
        end_at=None,
    )


def test_interest_and_follow_signals() -> None:
    club = make_org("Club")
    e = make_event("Hack", club, [IT, CAREER], days=1)
    s = score_event(e, Profile({"it-ai", "career"}, {club.id}), NAMES, NOW)
    labels = [label for label, _ in s.signals]
    assert labels[0] == "Because you picked IT & AI"
    assert "Also matches Career" in labels
    assert (
        s.score
        == WEIGHTS["interest_primary"]
        + WEIGHTS["interest_extra"]
        + WEIGHTS["followed_org"]
        + WEIGHTS["soon_2d"]
    )
    assert s.reason == "Because you picked IT & AI"


def test_time_signals_and_fallback_reason() -> None:
    club = make_org("Club")
    far = score_event(make_event("Far", club, [SPORT], days=40), Profile(), NAMES, NOW)
    assert far.score == WEIGHTS["far_away"] and far.reason == "Coming up soon"


def test_diversity_penalty_interleaves_organisers() -> None:
    a, b = make_org("A"), make_org("B")
    events = [make_event(f"A{i}", a, [IT], days=1 + i * 0.1) for i in range(3)]
    events.append(make_event("B0", b, [IT], days=1.5))
    ranked = recommend(events, Profile({"it-ai"}), NAMES, NOW)
    assert [r.event.title for r in ranked][:2] == ["A0", "B0"]


def test_chronological_ignores_scores() -> None:
    a = make_org("A")
    late = make_event("late", a, [IT], days=5)
    early = make_event("early", a, [SPORT], days=1)
    ranked = chronological([late, early], Profile({"it-ai"}), NAMES, NOW)
    assert [r.event.title for r in ranked] == ["early", "late"]


def test_duplicate_matching() -> None:
    a = make_org("A")
    original = make_event("ESN Pub Quiz", a, [], days=3)
    repost = make_event("ESN PUB QUIZ!", a, [], days=3)
    other = make_event("Blood donation day", a, [], days=3)
    assert title_similarity("ESN Pub Quiz", "esn pub quiz!") == 1.0
    assert match_score(repost, original) >= 0.9
    assert match_score(other, original) < 0.45


def test_ics_escapes_and_folds() -> None:
    org = make_org("Club")
    e = make_event("Talk; with, commas " + "x" * 80, org, [IT], days=1)
    e.location_name, e.is_online, e.is_all_day = "Room 1", False, False
    e.summary, e.description, e.registration_url = "Line one\nLine two", None, None
    body = to_ics([e])
    assert "SUMMARY:Talk\\; with\\, commas" in body
    assert all(len(line.encode()) <= 75 for line in body.split("\r\n"))
    assert "Line one\\nLine two" in body.replace("\r\n ", "")
