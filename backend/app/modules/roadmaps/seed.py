from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.dsa.models import DsaCategory, DsaTopic
from app.modules.roadmaps.models import CareerTrack, CareerTrackSkill

TRACK_SEEDS = (
    (
        "software-engineer",
        "Software Engineer (DSA & Core Systems)",
        "Complete DSA mastery pathway from programming foundations through graphs and dynamic programming.",
        10,
        True,
    ),
    (
        "backend-developer",
        "Backend Developer",
        "Algorithms, data structures, relational databases, and API architecture.",
        10,
        True,
    ),
    (
        "competitive-programmer",
        "Competitive Programmer",
        "High-speed problem solving across graphs, DP, number theory, and range queries.",
        14,
        True,
    ),
    ("frontend-developer", "Frontend Developer", "UI architecture, state, and core DSA.", 8, False),
    (
        "full-stack-developer",
        "Full Stack Developer",
        "End-to-end web engineering + DSA.",
        12,
        False,
    ),
    ("ai-ml-engineer", "AI / ML Engineer", "Math, Python, and algorithmic foundations.", 12, False),
    ("data-engineer", "Data Engineer", "Pipelines, SQL, and core algorithms.", 10, False),
    (
        "cybersecurity-engineer",
        "Cybersecurity Engineer",
        "Systems, networks, and secure coding.",
        10,
        False,
    ),
)


def seed_career_tracks(db: Session) -> None:
    """Idempotently seed career tracks and link Software Engineer to Stages 1-11."""
    existing = {t.slug: t for t in db.scalars(select(CareerTrack)).all()}
    for slug, title, desc, hrs, active in TRACK_SEEDS:
        if slug not in existing:
            track = CareerTrack(
                slug=slug,
                title=title,
                description=desc,
                suggested_hours_per_week=hrs,
                is_active=active,
            )
            db.add(track)
            existing[slug] = track
    db.flush()

    swe = existing["software-engineer"]
    existing_links = {
        row.dsa_topic_id
        for row in db.scalars(
            select(CareerTrackSkill).where(CareerTrackSkill.track_id == swe.id)
        ).all()
    }
    if not existing_links:
        cats = {c.id: c.stage_number for c in db.scalars(select(DsaCategory)).all()}
        topics = db.scalars(select(DsaTopic).order_by(DsaTopic.sort_order.asc())).all()
        core_topics = [t for t in topics if cats.get(t.category_id, 99) <= 11]
        core_topics.sort(key=lambda t: (cats.get(t.category_id, 99), t.sort_order))
        for idx, topic in enumerate(core_topics, start=1):
            db.add(
                CareerTrackSkill(
                    track_id=swe.id,
                    dsa_topic_id=topic.id,
                    priority_order=idx,
                    is_required=True,
                )
            )

    db.commit()
