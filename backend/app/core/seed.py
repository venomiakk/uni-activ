"""Idempotent development seed script for Uni Activ.

Populates PostgreSQL with baseline interest categories, sample university
organisations, synthetic upcoming events and a moderation inbox for development and
testing (the larger demo dataset lives in ``app.core.seed_demo``).

Run inside Docker:
    docker compose exec backend python -m app.core.seed
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, engine
from app.core.seed_demo import seed_demo
from app.events.models import Category, Event, EventSource, EventStatus
from app.ingestion.models import SourceType
from app.organisations.models import Organisation, OrganisationType

SEED_NAMESPACE = uuid.UUID("7a1c0b2e-9b42-4c6e-9f31-42b9a7e4d101")


def _seed_id(key: str) -> uuid.UUID:
    return uuid.uuid5(SEED_NAMESPACE, key)


CATEGORIES_DATA = [
    {
        "slug": "it-ai",
        "name": "IT & AI",
        "description": "Programming, machine learning, hackathons, and tech talks.",
        "icon": "cpu",
        "sort_order": 1,
    },
    {
        "slug": "workshops",
        "name": "Workshops",
        "description": "Hands-on training sessions, bootcamps, and practical labs.",
        "icon": "wrench",
        "sort_order": 2,
    },
    {
        "slug": "career",
        "name": "Career & Internships",
        "description": "Job fairs, CV clinics, employer meetups, and networking.",
        "icon": "briefcase",
        "sort_order": 3,
    },
    {
        "slug": "science",
        "name": "Science & Research",
        "description": "Conferences, guest lectures, and academic seminars.",
        "icon": "flask",
        "sort_order": 4,
    },
    {
        "slug": "sports",
        "name": "Sports & Recreation",
        "description": "Tournaments, running clubs, and recreational sports.",
        "icon": "trophy",
        "sort_order": 5,
    },
    {
        "slug": "culture",
        "name": "Culture & Arts",
        "description": "Film screenings, concerts, exhibitions, and theatre.",
        "icon": "music",
        "sort_order": 6,
    },
    {
        "slug": "volunteering",
        "name": "Volunteering & Social",
        "description": "Charity drives, sustainability projects, and community help.",
        "icon": "heart",
        "sort_order": 7,
    },
    {
        "slug": "student-life",
        "name": "Student Life",
        "description": "Integrations, campus festivals, and Student Council initiatives.",
        "icon": "users",
        "sort_order": 8,
    },
    {
        "slug": "international",
        "name": "International & Exchange",
        "description": "Erasmus and exchange students, language cafés, trips and internships.",
        "icon": "globe",
        "sort_order": 9,
    },
]

ORGANISATIONS_DATA = [
    {
        "slug": "ai-data-science-club",
        "name": "AI & Data Science Student Club",
        "short_name": "KNI AI",
        "type": OrganisationType.STUDENT_CLUB,
        "description": "Student research group exploring machine learning, LLMs, and applied AI.",
        "website_url": "https://example.edu/clubs/ai",
        "social_links": {"instagram": "https://instagram.com/example_ai_club"},
    },
    {
        "slug": "student-council",
        "name": "University Student Council",
        "short_name": "USS",
        "type": OrganisationType.STUDENT_COUNCIL,
        "description": (
            "Official student representation organising campus-wide cultural and social events."
        ),
        "website_url": "https://example.edu/student-council",
        "social_links": {"facebook": "https://facebook.com/example_student_council"},
    },
    {
        "slug": "university-career-office",
        "name": "University Career Office",
        "short_name": "Career Office",
        "type": OrganisationType.UNIVERSITY_UNIT,
        "description": (
            "Connects students with internships, graduate programs, and career workshops."
        ),
        "website_url": "https://example.edu/career",
        "social_links": {"linkedin": "https://linkedin.com/school/example-uni"},
    },
    {
        "slug": "university-sports-club",
        "name": "Academic Sports Association",
        "short_name": "AZS",
        "type": OrganisationType.STUDENT_CLUB,
        "description": "Inter-faculty leagues, open trainings, and campus sports tournaments.",
        "website_url": "https://example.edu/sports",
        "social_links": {},
    },
    {
        "slug": "student-film-society",
        "name": "Student Film & Culture Society",
        "short_name": "DKF",
        "type": OrganisationType.STUDENT_CLUB,
        "description": "Weekly cinema nights, discussions, and independent student art showcases.",
        "website_url": "https://example.edu/culture/dkf",
        "social_links": {},
    },
]


def _build_events_data(now: datetime) -> list[dict]:
    base_day = now.replace(hour=17, minute=0, second=0, microsecond=0)
    return [
        {
            "key": "evt-llm-workshop",
            "title": "Hands-On Workshop: Building Local LLM Apps with Python",
            "summary": "Build a practical RAG prototype in 2 hours using FastAPI and PostgreSQL.",
            "description": (
                "Bring your laptop for an interactive workshop covering structured JSON "
                "extraction, prompt evaluation, and connecting local models to a FastAPI backend."
            ),
            "start_at": base_day + timedelta(days=2),
            "end_at": base_day + timedelta(days=2, hours=2, minutes=30),
            "location_name": "Building B, Room 204",
            "is_online": False,
            "registration_url": "https://example.edu/events/llm-workshop/register",
            "registration_deadline": base_day + timedelta(days=1, hours=6),
            "is_free": True,
            "language": "en",
            "org_slug": "ai-data-science-club",
            "status": EventStatus.PUBLISHED,
            "category_slugs": ["it-ai", "workshops"],
            "sources": [
                {
                    "key": "src-llm-web",
                    "source_type": SourceType.WEB,
                    "source_name": "AI Club Website",
                    "source_url": "https://example.edu/clubs/ai/llm-workshop",
                },
                {
                    "key": "src-llm-email",
                    "source_type": SourceType.EMAIL,
                    "source_name": "Faculty Weekly Newsletter",
                    "source_url": None,
                },
            ],
        },
        {
            "key": "evt-career-fair",
            "title": "Spring Tech & Engineering Career Fair",
            "summary": "Meet 35+ companies offering summer internships and junior roles.",
            "description": (
                "Annual campus career fair featuring on-site CV reviews, lightning talks with "
                "engineering managers, and dedicated internship booths."
            ),
            "start_at": (base_day + timedelta(days=5)).replace(hour=10, minute=0),
            "end_at": (base_day + timedelta(days=5)).replace(hour=16, minute=0),
            "location_name": "Main Auditorium Hall",
            "is_online": False,
            "registration_url": "https://example.edu/career/spring-fair",
            "is_free": True,
            "language": "pl/en",
            "org_slug": "university-career-office",
            "status": EventStatus.PUBLISHED,
            "category_slugs": ["career", "it-ai"],
            "sources": [
                {
                    "key": "src-career-web",
                    "source_type": SourceType.WEB,
                    "source_name": "University Career Office Portal",
                    "source_url": "https://example.edu/career/spring-fair",
                },
            ],
        },
        {
            "key": "evt-cv-webinar",
            "title": "Online Clinic: Writing a Tech CV & LinkedIn Profile",
            "summary": "Live feedback session with recruiters on student CVs and portfolios.",
            "description": (
                "Learn how to highlight university projects, research workshops, and club "
                "leadership when applying for your first internship."
            ),
            "start_at": (base_day + timedelta(days=4)).replace(hour=18, minute=0),
            "end_at": (base_day + timedelta(days=4)).replace(hour=19, minute=30),
            "is_online": True,
            "online_url": "https://example.edu/meet/cv-clinic",
            "registration_url": "https://example.edu/career/cv-clinic",
            "is_free": True,
            "language": "pl",
            "org_slug": "university-career-office",
            "status": EventStatus.PUBLISHED,
            "category_slugs": ["career", "workshops"],
            "sources": [
                {
                    "key": "src-cv-rss",
                    "source_type": SourceType.RSS,
                    "source_name": "Career Office RSS",
                    "source_url": "https://example.edu/career/cv-clinic",
                },
            ],
        },
        {
            "key": "evt-badminton-cup",
            "title": "Inter-Faculty Badminton Cup",
            "summary": "Open singles and doubles tournament for all university students.",
            "description": (
                "No prior league experience required. Rackets available to borrow at the "
                "sports hall."
            ),
            "start_at": (base_day + timedelta(days=8)).replace(hour=11, minute=0),
            "end_at": (base_day + timedelta(days=8)).replace(hour=15, minute=0),
            "location_name": "University Sports Hall",
            "is_online": False,
            "registration_url": "https://example.edu/sports/badminton-cup",
            "is_free": True,
            "language": "pl",
            "org_slug": "university-sports-club",
            "status": EventStatus.PUBLISHED,
            "category_slugs": ["sports", "student-life"],
            "sources": [
                {
                    "key": "src-sports-web",
                    "source_type": SourceType.WEB,
                    "source_name": "AZS Announcements",
                    "source_url": "https://example.edu/sports/badminton-cup",
                },
            ],
        },
        {
            "key": "evt-film-night",
            "title": "Campus Film Night: Sci-Fi Classics & Discussion",
            "summary": "Evening screening followed by an informal Q&A on AI in cinema.",
            "description": (
                "Free popcorn for early arrivals! Join fellow students for a classic sci-fi "
                "screening and open discussion afterwards."
            ),
            "start_at": (base_day + timedelta(days=6)).replace(hour=19, minute=0),
            "end_at": (base_day + timedelta(days=6)).replace(hour=22, minute=0),
            "location_name": "Student Culture Club, Room 12",
            "is_online": False,
            "is_free": True,
            "language": "pl/en",
            "org_slug": "student-film-society",
            "status": EventStatus.PUBLISHED,
            "category_slugs": ["culture", "student-life"],
            "sources": [
                {
                    "key": "src-film-manual",
                    "source_type": SourceType.MANUAL,
                    "source_name": "DKF Poster Submission",
                    "source_url": "https://example.edu/culture/dkf/scifi-night",
                },
            ],
        },
        {
            "key": "evt-charity-hackathon-pending",
            "title": "Green Campus Charity Hackathon (Draft)",
            "summary": "24-hour student hackathon building sustainability tools for campus.",
            "description": (
                "Sample PENDING_REVIEW event for testing the admin moderation workflow."
            ),
            "start_at": (base_day + timedelta(days=14)).replace(hour=9, minute=0),
            "end_at": (base_day + timedelta(days=15)).replace(hour=15, minute=0),
            "location_name": "Innovation Lab",
            "is_online": False,
            "is_free": True,
            "language": "en",
            "org_slug": "student-council",
            "status": EventStatus.PENDING_REVIEW,
            "confidence_score": 0.68,
            "category_slugs": ["it-ai", "volunteering", "student-life"],
            "sources": [
                {
                    "key": "src-hack-email",
                    "source_type": SourceType.EMAIL,
                    "source_name": "Dedicated Ingestion Inbox",
                    "source_url": None,
                },
            ],
        },
    ]


async def seed_database(session: AsyncSession) -> dict[str, int]:
    """Insert synthetic dev records if they do not already exist."""
    created_counts = {"categories": 0, "organisations": 0, "events": 0, "event_sources": 0}

    # 1. Categories
    categories_by_slug: dict[str, Category] = {}
    for item in CATEGORIES_DATA:
        result = await session.execute(select(Category).where(Category.slug == item["slug"]))
        category = result.scalar_one_or_none()
        if category is None:
            category = Category(id=_seed_id(f"cat:{item['slug']}"), **item)
            session.add(category)
            created_counts["categories"] += 1
        categories_by_slug[item["slug"]] = category

    # 2. Organisations
    orgs_by_slug: dict[str, Organisation] = {}
    for item in ORGANISATIONS_DATA:
        result = await session.execute(
            select(Organisation).where(Organisation.slug == item["slug"])
        )
        org = result.scalar_one_or_none()
        if org is None:
            org = Organisation(id=_seed_id(f"org:{item['slug']}"), **item)
            session.add(org)
            created_counts["organisations"] += 1
        orgs_by_slug[item["slug"]] = org

    await session.flush()

    # 3. Events + EventSources
    now = datetime.now(UTC)
    for item in _build_events_data(now):
        event_id = _seed_id(item["key"])
        event = await session.get(Event, event_id)
        if event is None:
            event = Event(
                id=event_id,
                title=item["title"],
                summary=item.get("summary"),
                description=item.get("description"),
                start_at=item["start_at"],
                end_at=item.get("end_at"),
                location_name=item.get("location_name"),
                is_online=item.get("is_online", False),
                online_url=item.get("online_url"),
                registration_url=item.get("registration_url"),
                registration_deadline=item.get("registration_deadline"),
                is_free=item.get("is_free", True),
                language=item.get("language", "pl"),
                organisation_id=orgs_by_slug[item["org_slug"]].id,
                status=item["status"],
                confidence_score=item.get("confidence_score"),
                categories=[categories_by_slug[slug] for slug in item["category_slugs"]],
            )
            session.add(event)
            created_counts["events"] += 1

        for src in item["sources"]:
            source_id = _seed_id(src["key"])
            existing_src = await session.get(EventSource, source_id)
            if existing_src is None:
                session.add(
                    EventSource(
                        id=source_id,
                        event_id=event_id,
                        source_type=src["source_type"],
                        source_name=src["source_name"],
                        source_url=src.get("source_url"),
                    )
                )
                created_counts["event_sources"] += 1

    # 4. Richer synthetic demo dataset (TULive prototype): ~17 organisations, ~70 events, inbox
    await seed_demo(session, _seed_id, categories_by_slug, created_counts)

    await session.commit()
    return created_counts


async def main() -> None:
    try:
        async with async_session_factory() as session:
            counts = await seed_database(session)
        print(
            "Seed complete — created: "
            f"{counts['categories']} categories, "
            f"{counts['organisations']} organisations, "
            f"{counts['events']} events, "
            f"{counts['event_sources']} event sources."
        )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
