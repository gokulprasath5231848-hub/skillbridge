import uuid
from collections import defaultdict
from datetime import UTC, datetime, timedelta

from fastapi import HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.modules.auth.service import record_audit_event
from app.modules.dsa.dag import DagCycleError, validate_dag_edges
from app.modules.dsa.models import (
    DsaCategory,
    DsaCurriculumVersion,
    DsaLesson,
    DsaProblem,
    DsaProblemAttempt,
    DsaTopic,
    DsaTopicPrerequisite,
    StudentDsaProgress,
    StudentDsaReview,
)
from app.modules.dsa.schemas import (
    AdminDsaTopicCreate,
    AdminDsaTopicUpdate,
    CheckpointQuestionOut,
    CheckpointQuestionResultOut,
    DsaCategoryOut,
    DsaCheckpointResultOut,
    DsaCheckpointSubmitIn,
    DsaLessonOut,
    DsaPrerequisiteRefOut,
    DsaProblemAttemptIn,
    DsaProblemOut,
    DsaProgressSummaryOut,
    DsaRevisionItemOut,
    DsaRoadmapEdgeOut,
    DsaRoadmapNodeOut,
    DsaRoadmapOut,
    DsaTopicDetailOut,
    DsaTopicSummaryOut,
)


def _get_student_progress_map(db: Session, user_id: uuid.UUID) -> dict[uuid.UUID, str]:
    rows = db.scalars(select(StudentDsaProgress).where(StudentDsaProgress.user_id == user_id)).all()
    return {row.topic_id: row.mastery_state for row in rows}


def _get_prereq_map(db: Session) -> dict[uuid.UUID, list[uuid.UUID]]:
    edges = db.scalars(select(DsaTopicPrerequisite)).all()
    prereqs: dict[uuid.UUID, list[uuid.UUID]] = defaultdict(list)
    for edge in edges:
        prereqs[edge.topic_id].append(edge.prerequisite_topic_id)
    return prereqs


def _is_topic_unlocked(
    prereq_ids: list[uuid.UUID],
    progress_map: dict[uuid.UUID, str],
) -> bool:
    if not prereq_ids:
        return True
    return all(progress_map.get(pid) == "MASTERED" for pid in prereq_ids)


def list_categories(db: Session) -> list[DsaCategoryOut]:
    categories = db.scalars(select(DsaCategory).order_by(DsaCategory.stage_number.asc())).all()
    topics = db.scalars(select(DsaTopic)).all()
    counts: dict[uuid.UUID, int] = defaultdict(int)
    for topic in topics:
        counts[topic.category_id] += 1

    return [
        DsaCategoryOut(
            id=cat.id,
            stage_number=cat.stage_number,
            slug=cat.slug,
            title=cat.title,
            description=cat.description,
            topic_count=counts[cat.id],
        )
        for cat in categories
    ]


def list_topics(
    db: Session,
    user_id: uuid.UUID,
    category_id: uuid.UUID | None = None,
    availability_status: str | None = None,
    search: str | None = None,
) -> list[DsaTopicSummaryOut]:
    cats = {c.id: c.stage_number for c in db.scalars(select(DsaCategory)).all()}
    stmt = select(DsaTopic).order_by(DsaTopic.sort_order.asc(), DsaTopic.title.asc())
    if category_id is not None:
        stmt = stmt.where(DsaTopic.category_id == category_id)
    if availability_status is not None:
        stmt = stmt.where(DsaTopic.availability_status == availability_status)
    if search:
        stmt = stmt.where(DsaTopic.title.ilike(f"%{search.strip()}%"))

    topics = db.scalars(stmt).all()
    prereq_map = _get_prereq_map(db)
    progress_map = _get_student_progress_map(db, user_id)

    return [
        DsaTopicSummaryOut(
            id=topic.id,
            category_id=topic.category_id,
            stage_number=cats.get(topic.category_id, 0),
            parent_topic_id=topic.parent_topic_id,
            slug=topic.slug,
            title=topic.title,
            difficulty=topic.difficulty,
            availability_status=topic.availability_status,
            sort_order=topic.sort_order,
            prerequisite_ids=prereq_map[topic.id],
            is_unlocked=_is_topic_unlocked(prereq_map[topic.id], progress_map),
            mastery_state=progress_map.get(topic.id, "NOT_STARTED"),
        )
        for topic in topics
    ]


def get_topic_detail(
    db: Session,
    user_id: uuid.UUID,
    topic_id: uuid.UUID,
) -> DsaTopicDetailOut:
    topic = db.scalar(select(DsaTopic).where(DsaTopic.id == topic_id))
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DSA topic not found.")

    category = db.scalar(select(DsaCategory).where(DsaCategory.id == topic.category_id))
    all_topics = {t.id: t for t in db.scalars(select(DsaTopic)).all()}
    all_edges = db.scalars(select(DsaTopicPrerequisite)).all()
    progress_map = _get_student_progress_map(db, user_id)

    prereq_ids = [e.prerequisite_topic_id for e in all_edges if e.topic_id == topic.id]
    dependent_ids = [e.topic_id for e in all_edges if e.prerequisite_topic_id == topic.id]

    return DsaTopicDetailOut(
        id=topic.id,
        category_id=topic.category_id,
        stage_number=category.stage_number if category else 0,
        parent_topic_id=topic.parent_topic_id,
        slug=topic.slug,
        title=topic.title,
        summary=topic.summary,
        difficulty=topic.difficulty,
        availability_status=topic.availability_status,
        sort_order=topic.sort_order,
        version=topic.version,
        prerequisite_ids=prereq_ids,
        is_unlocked=_is_topic_unlocked(prereq_ids, progress_map),
        mastery_state=progress_map.get(topic.id, "NOT_STARTED"),
        prerequisites=[
            DsaPrerequisiteRefOut(
                id=all_topics[pid].id,
                slug=all_topics[pid].slug,
                title=all_topics[pid].title,
                availability_status=all_topics[pid].availability_status,
                mastery_state=progress_map.get(pid, "NOT_STARTED"),
            )
            for pid in prereq_ids
            if pid in all_topics
        ],
        dependents=[
            DsaPrerequisiteRefOut(
                id=all_topics[did].id,
                slug=all_topics[did].slug,
                title=all_topics[did].title,
                availability_status=all_topics[did].availability_status,
                mastery_state=progress_map.get(did, "NOT_STARTED"),
            )
            for did in dependent_ids
            if did in all_topics
        ],
    )


def get_dsa_roadmap(db: Session, user_id: uuid.UUID) -> DsaRoadmapOut:
    cats = {c.id: c.stage_number for c in db.scalars(select(DsaCategory)).all()}
    topics = db.scalars(select(DsaTopic).order_by(DsaTopic.sort_order.asc())).all()
    edges = db.scalars(select(DsaTopicPrerequisite)).all()
    progress_map = _get_student_progress_map(db, user_id)

    prereq_map: dict[uuid.UUID, list[uuid.UUID]] = defaultdict(list)
    for edge in edges:
        prereq_map[edge.topic_id].append(edge.prerequisite_topic_id)

    nodes = [
        DsaRoadmapNodeOut(
            id=t.id,
            slug=t.slug,
            title=t.title,
            stage_number=cats.get(t.category_id, 0),
            availability_status=t.availability_status,
            is_unlocked=_is_topic_unlocked(prereq_map[t.id], progress_map),
            mastery_state=progress_map.get(t.id, "NOT_STARTED"),
        )
        for t in topics
    ]
    edge_outs = [
        DsaRoadmapEdgeOut(source_id=e.prerequisite_topic_id, target_id=e.topic_id) for e in edges
    ]
    return DsaRoadmapOut(nodes=nodes, edges=edge_outs)


def get_dsa_progress_summary(db: Session, user_id: uuid.UUID) -> DsaProgressSummaryOut:
    topics = db.scalars(select(DsaTopic)).all()
    progress_map = _get_student_progress_map(db, user_id)

    available = sum(1 for t in topics if t.availability_status in {"AVAILABLE", "REVIEWED"})
    mastered = sum(1 for s in progress_map.values() if s == "MASTERED")
    practicing = sum(1 for s in progress_map.values() if s == "PRACTICING")
    learning = sum(1 for s in progress_map.values() if s == "LEARNING")
    needs_rev = sum(1 for s in progress_map.values() if s == "NEEDS_REVISION")

    return DsaProgressSummaryOut(
        total_topics=len(topics),
        available_topics=available,
        mastered_count=mastered,
        practicing_count=practicing,
        learning_count=learning,
        needs_revision_count=needs_rev,
    )


def _validate_and_replace_prerequisites(
    db: Session,
    topic_id: uuid.UUID,
    prerequisite_ids: list[uuid.UUID],
) -> None:
    existing_edges = [
        (str(e.prerequisite_topic_id), str(e.topic_id))
        for e in db.scalars(select(DsaTopicPrerequisite)).all()
        if e.topic_id != topic_id
    ]
    proposed_edges = existing_edges + [(str(pid), str(topic_id)) for pid in prerequisite_ids]
    try:
        validate_dag_edges(proposed_edges)
    except DagCycleError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    db.execute(delete(DsaTopicPrerequisite).where(DsaTopicPrerequisite.topic_id == topic_id))
    for pid in dict.fromkeys(prerequisite_ids):
        db.add(DsaTopicPrerequisite(topic_id=topic_id, prerequisite_topic_id=pid))


def admin_create_topic(
    db: Session,
    payload: AdminDsaTopicCreate,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> DsaTopic:
    cat = db.scalar(select(DsaCategory).where(DsaCategory.id == payload.category_id))
    if cat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found.")

    if db.scalar(select(DsaTopic).where(DsaTopic.slug == payload.slug)) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Topic slug exists.")

    topic = DsaTopic(
        category_id=payload.category_id,
        parent_topic_id=payload.parent_topic_id,
        slug=payload.slug,
        title=payload.title.strip(),
        summary=payload.summary.strip(),
        difficulty=payload.difficulty,
        availability_status=payload.availability_status,
        sort_order=payload.sort_order,
    )
    db.add(topic)
    db.flush()

    if payload.prerequisite_ids:
        _validate_and_replace_prerequisites(db, topic.id, payload.prerequisite_ids)

    db.add(
        DsaCurriculumVersion(
            changed_by=admin_user_id,
            change_summary=f"Created topic {topic.slug}",
            snapshot={"topic_id": str(topic.id), "slug": topic.slug},
        )
    )
    record_audit_event(
        db,
        event_type="admin.dsa_topic_created",
        actor_user_id=admin_user_id,
        target_type="dsa_topic",
        target_id=str(topic.id),
        ip_address=ip_address,
        details={"slug": topic.slug},
    )
    db.commit()
    db.refresh(topic)
    return topic


def admin_update_topic(
    db: Session,
    topic_id: uuid.UUID,
    payload: AdminDsaTopicUpdate,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> DsaTopic:
    topic = db.scalar(select(DsaTopic).where(DsaTopic.id == topic_id))
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="DSA topic not found.")

    updates = payload.model_dump(exclude_unset=True)
    prereq_ids = updates.pop("prerequisite_ids", None)
    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(topic, field, value)

    if prereq_ids is not None:
        _validate_and_replace_prerequisites(db, topic.id, prereq_ids)

    topic.version += 1
    db.add(
        DsaCurriculumVersion(
            changed_by=admin_user_id,
            change_summary=f"Updated topic {topic.slug} (v{topic.version})",
            snapshot={"topic_id": str(topic.id), "version": topic.version},
        )
    )
    record_audit_event(
        db,
        event_type="admin.dsa_topic_updated",
        actor_user_id=admin_user_id,
        target_type="dsa_topic",
        target_id=str(topic.id),
        ip_address=ip_address,
        details={"version": topic.version},
    )
    db.commit()
    db.refresh(topic)
    return topic


def _get_or_create_progress(
    db: Session, user_id: uuid.UUID, topic_id: uuid.UUID
) -> StudentDsaProgress:
    progress = db.scalar(
        select(StudentDsaProgress).where(
            StudentDsaProgress.user_id == user_id,
            StudentDsaProgress.topic_id == topic_id,
        )
    )
    if progress is None:
        progress = StudentDsaProgress(
            user_id=user_id,
            topic_id=topic_id,
            mastery_state="NOT_STARTED",
            mastery_score=0,
        )
        db.add(progress)
        db.flush()
    return progress


def get_topic_lesson_and_problems(
    db: Session,
    user_id: uuid.UUID,
    topic_id: uuid.UUID,
) -> DsaLessonOut:
    lesson = db.scalar(select(DsaLesson).where(DsaLesson.topic_id == topic_id))
    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson content is not yet available for this topic.",
        )

    problems = db.scalars(select(DsaProblem).where(DsaProblem.topic_id == topic_id)).all()
    attempts = {
        a.problem_id: a
        for a in db.scalars(
            select(DsaProblemAttempt).where(DsaProblemAttempt.user_id == user_id)
        ).all()
    }

    safe_questions = [
        CheckpointQuestionOut(
            index=idx,
            prompt=str(q.get("prompt", "")),
            options=[str(o) for o in q.get("options", [])],  # type: ignore[union-attr]
        )
        for idx, q in enumerate(lesson.checkpoint_questions)
    ]

    return DsaLessonOut(
        id=lesson.id,
        topic_id=lesson.topic_id,
        title=lesson.title,
        learning_objectives=lesson.learning_objectives,
        analogy_md=lesson.analogy_md,
        explanation_md=lesson.explanation_md,
        visual_config=lesson.visual_config,
        walkthrough_md=lesson.walkthrough_md,
        pseudocode=lesson.pseudocode,
        cpp_code=lesson.cpp_code,
        time_complexity=lesson.time_complexity,
        space_complexity=lesson.space_complexity,
        edge_cases=lesson.edge_cases,
        common_mistakes=lesson.common_mistakes,
        checkpoint_questions=safe_questions,
        availability_status=lesson.availability_status,
        problems=[
            DsaProblemOut(
                id=p.id,
                slug=p.slug,
                title=p.title,
                difficulty=p.difficulty,
                pattern=p.pattern,
                learning_objective=p.learning_objective,
                source_platform=p.source_platform,
                external_url=p.external_url,
                verification_status=p.verification_status,
                user_status=attempts[p.id].status if p.id in attempts else None,
                user_notes=attempts[p.id].notes if p.id in attempts else "",
            )
            for p in problems
        ],
    )


def mark_lesson_progress(
    db: Session,
    user_id: uuid.UUID,
    lesson_id: uuid.UUID,
) -> dict[str, str]:
    """Record lesson completion. Never grants MASTERED from lesson clicks alone."""
    lesson = db.scalar(select(DsaLesson).where(DsaLesson.id == lesson_id))
    if lesson is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found.")

    progress = _get_or_create_progress(db, user_id, lesson.topic_id)
    if progress.mastery_state == "NOT_STARTED":
        progress.mastery_state = "LEARNING"
    progress.lesson_completed_at = datetime.now(UTC)
    db.commit()
    return {"mastery_state": progress.mastery_state}


def record_problem_attempt(
    db: Session,
    user_id: uuid.UUID,
    problem_id: uuid.UUID,
    payload: DsaProblemAttemptIn,
) -> dict[str, str]:
    problem = db.scalar(select(DsaProblem).where(DsaProblem.id == problem_id))
    if problem is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")

    attempt = db.scalar(
        select(DsaProblemAttempt).where(
            DsaProblemAttempt.user_id == user_id,
            DsaProblemAttempt.problem_id == problem_id,
        )
    )
    if attempt is None:
        attempt = DsaProblemAttempt(
            user_id=user_id,
            problem_id=problem_id,
            status=payload.status,
            notes=payload.notes.strip(),
        )
        db.add(attempt)
    else:
        attempt.status = payload.status
        attempt.notes = payload.notes.strip()

    progress = _get_or_create_progress(db, user_id, problem.topic_id)
    if progress.mastery_state in {"NOT_STARTED", "LEARNING"}:
        progress.mastery_state = "PRACTICING"
    progress.last_practiced_at = datetime.now(UTC)
    db.commit()
    return {"problem_status": attempt.status, "mastery_state": progress.mastery_state}


def submit_topic_checkpoint(
    db: Session,
    user_id: uuid.UUID,
    topic_id: uuid.UUID,
    payload: DsaCheckpointSubmitIn,
) -> DsaCheckpointResultOut:
    lesson = db.scalar(select(DsaLesson).where(DsaLesson.topic_id == topic_id))
    if lesson is None or not lesson.checkpoint_questions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Checkpoint assessment not available for this topic.",
        )

    questions = lesson.checkpoint_questions
    if len(payload.answers) != len(questions):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Expected {len(questions)} answers.",
        )

    correct_count = 0
    results: list[CheckpointQuestionResultOut] = []
    for idx, q in enumerate(questions):
        correct_idx = int(q["correct_index"])  # type: ignore[arg-type]
        selected_idx = payload.answers[idx]
        is_correct = selected_idx == correct_idx
        if is_correct:
            correct_count += 1
        results.append(
            CheckpointQuestionResultOut(
                index=idx,
                selected_index=selected_idx,
                correct_index=correct_idx,
                is_correct=is_correct,
                explanation=str(q.get("explanation", "")),
            )
        )

    score_percent = round((correct_count / len(questions)) * 100)
    solved_count = len(
        db.scalars(
            select(DsaProblemAttempt)
            .join(DsaProblem, DsaProblem.id == DsaProblemAttempt.problem_id)
            .where(
                DsaProblemAttempt.user_id == user_id,
                DsaProblem.topic_id == topic_id,
                DsaProblemAttempt.status == "SOLVED",
            )
        ).all()
    )

    progress = _get_or_create_progress(db, user_id, topic_id)
    progress.mastery_score = score_percent
    passed = score_percent >= 80

    if passed and solved_count >= 1:
        progress.mastery_state = "MASTERED"
        interval_days = 7
    elif passed:
        progress.mastery_state = "PRACTICING"
        interval_days = 3
    else:
        progress.mastery_state = "NEEDS_REVISION"
        interval_days = 1

    now = datetime.now(UTC)
    next_review = now + timedelta(days=interval_days)
    review = db.scalar(
        select(StudentDsaReview).where(
            StudentDsaReview.user_id == user_id,
            StudentDsaReview.topic_id == topic_id,
        )
    )
    if review is None:
        review = StudentDsaReview(
            user_id=user_id,
            topic_id=topic_id,
            due_at=next_review,
            interval_days=interval_days,
            last_reviewed_at=now,
            review_outcome=progress.mastery_state,
        )
        db.add(review)
    else:
        review.due_at = next_review
        review.interval_days = interval_days
        review.last_reviewed_at = now
        review.review_outcome = progress.mastery_state

    db.commit()
    return DsaCheckpointResultOut(
        score_percent=score_percent,
        passed=passed,
        mastery_state=progress.mastery_state,
        next_review_at=next_review,
        results=results,
    )


def list_revision_queue(db: Session, user_id: uuid.UUID) -> list[DsaRevisionItemOut]:
    rows = db.execute(
        select(StudentDsaReview, DsaTopic, StudentDsaProgress)
        .join(DsaTopic, DsaTopic.id == StudentDsaReview.topic_id)
        .outerjoin(
            StudentDsaProgress,
            (StudentDsaProgress.topic_id == DsaTopic.id) & (StudentDsaProgress.user_id == user_id),
        )
        .where(StudentDsaReview.user_id == user_id)
        .order_by(StudentDsaReview.due_at.asc())
    ).all()

    return [
        DsaRevisionItemOut(
            topic_id=topic.id,
            topic_title=topic.title,
            mastery_state=prog.mastery_state if prog else "NEEDS_REVISION",
            due_at=review.due_at,
            interval_days=review.interval_days,
            last_reviewed_at=review.last_reviewed_at,
        )
        for review, topic, prog in rows
    ]
