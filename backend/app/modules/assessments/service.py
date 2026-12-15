import uuid
from collections import defaultdict
from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.assessments.models import (
    Assessment,
    AssessmentAttempt,
    AssessmentResponse,
    Question,
    Skill,
    SkillPrerequisite,
    StudentSkillMastery,
)
from app.modules.assessments.schemas import (
    AdminAssessmentCreate,
    AssessmentStartOut,
    AssessmentSummaryOut,
    AttemptHistoryOut,
    AttemptSubmitIn,
    AttemptSubmitOut,
    QuestionFeedbackOut,
    QuestionStudentOut,
    SkillDnaProfileOut,
    SkillMasteryOut,
)
from app.modules.auth.service import record_audit_event


def _classify_status(score: int) -> str:
    if score >= 80:
        return "STRONG"
    if score >= 50:
        return "DEVELOPING"
    return "WEAK"


def list_published_assessments(db: Session) -> list[AssessmentSummaryOut]:
    assessments = db.scalars(
        select(Assessment)
        .where(Assessment.is_published.is_(True))
        .order_by(Assessment.created_at.asc())
    ).all()
    questions = db.scalars(select(Question)).all()
    q_counts: dict[uuid.UUID, int] = defaultdict(int)
    for q in questions:
        q_counts[q.assessment_id] += 1

    return [
        AssessmentSummaryOut(
            id=a.id,
            slug=a.slug,
            title=a.title,
            description=a.description,
            assessment_type=a.assessment_type,
            time_limit_minutes=a.time_limit_minutes,
            question_count=q_counts[a.id],
        )
        for a in assessments
    ]


def get_assessment_summary(db: Session, assessment_id: uuid.UUID) -> AssessmentSummaryOut:
    a = db.scalar(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.is_published.is_(True))
    )
    if a is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found.")
    q_count = len(db.scalars(select(Question).where(Question.assessment_id == a.id)).all())
    return AssessmentSummaryOut(
        id=a.id,
        slug=a.slug,
        title=a.title,
        description=a.description,
        assessment_type=a.assessment_type,
        time_limit_minutes=a.time_limit_minutes,
        question_count=q_count,
    )


def start_assessment_attempt(
    db: Session,
    user_id: uuid.UUID,
    assessment_id: uuid.UUID,
) -> AssessmentStartOut:
    assessment = db.scalar(
        select(Assessment).where(Assessment.id == assessment_id, Assessment.is_published.is_(True))
    )
    if assessment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment not found.")

    questions = db.scalars(
        select(Question)
        .where(Question.assessment_id == assessment.id)
        .order_by(Question.sort_order.asc())
    ).all()
    skills = {s.id: s.name for s in db.scalars(select(Skill)).all()}

    attempt = AssessmentAttempt(
        user_id=user_id,
        assessment_id=assessment.id,
        status="IN_PROGRESS",
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # Strictly use QuestionStudentOut so correct_answer and explanation are NEVER exposed pre-submit
    return AssessmentStartOut(
        attempt_id=attempt.id,
        assessment_id=assessment.id,
        title=assessment.title,
        time_limit_minutes=assessment.time_limit_minutes,
        started_at=attempt.started_at,
        questions=[
            QuestionStudentOut(
                id=q.id,
                skill_id=q.skill_id,
                skill_name=skills.get(q.skill_id, "General"),
                question_type=q.question_type,
                prompt_markdown=q.prompt_markdown,
                code_snippet=q.code_snippet,
                options=q.options,
                difficulty=q.difficulty,
                sort_order=q.sort_order,
            )
            for q in questions
        ],
    )


def _compute_recommended_prerequisites(
    db: Session,
    weak_skill_ids: set[uuid.UUID],
    skills_by_id: dict[uuid.UUID, Skill],
) -> list[str]:
    if not weak_skill_ids:
        return []
    prereq_edges = db.scalars(select(SkillPrerequisite)).all()
    rec_names: list[str] = []
    seen: set[str] = set()
    for edge in prereq_edges:
        if edge.skill_id in weak_skill_ids:
            pre = skills_by_id.get(edge.prerequisite_skill_id)
            if pre and pre.name not in seen:
                rec_names.append(pre.name)
                seen.add(pre.name)
    for wid in weak_skill_ids:
        sk = skills_by_id.get(wid)
        if sk and sk.name not in seen:
            rec_names.append(sk.name)
            seen.add(sk.name)
    return rec_names


def submit_assessment_attempt(
    db: Session,
    user_id: uuid.UUID,
    attempt_id: uuid.UUID,
    payload: AttemptSubmitIn,
) -> AttemptSubmitOut:
    """Grade an assessment attempt strictly on the backend and enforce attempt ownership."""
    attempt = db.scalar(select(AssessmentAttempt).where(AssessmentAttempt.id == attempt_id))
    if attempt is None or attempt.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Assessment attempt not found.",
        )
    if attempt.status == "SUBMITTED":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Assessment attempt has already been submitted.",
        )

    questions = db.scalars(
        select(Question)
        .where(Question.assessment_id == attempt.assessment_id)
        .order_by(Question.sort_order.asc())
    ).all()
    q_by_id = {q.id: q for q in questions}
    skills_by_id = {s.id: s for s in db.scalars(select(Skill)).all()}

    submitted_map = {item.question_id: item.selected_answer for item in payload.responses}
    now = datetime.now(UTC)

    correct_count = 0
    skill_totals: dict[uuid.UUID, list[bool]] = defaultdict(list)
    feedback: list[QuestionFeedbackOut] = []

    for q in questions:
        ans = submitted_map.get(q.id, "")
        is_correct = ans == q.correct_answer
        if is_correct:
            correct_count += 1
        skill_totals[q.skill_id].append(is_correct)

        db.add(
            AssessmentResponse(
                attempt_id=attempt.id,
                question_id=q.id,
                submitted_answer=ans or "UNANSWERED",
                is_correct=is_correct,
                answered_at=now,
            )
        )
        skill = skills_by_id.get(q.skill_id)
        feedback.append(
            QuestionFeedbackOut(
                question_id=q.id,
                skill_name=skill.name if skill else "General",
                submitted_answer=ans or "UNANSWERED",
                correct_answer=q.correct_answer,
                is_correct=is_correct,
                explanation=q.explanation,
            )
        )

    total = max(len(q_by_id), 1)
    score_percent = round((correct_count / total) * 100)
    attempt.status = "SUBMITTED"
    attempt.score_percent = score_percent
    attempt.submitted_at = now

    existing_mastery = {
        m.skill_id: m
        for m in db.scalars(
            select(StudentSkillMastery).where(StudentSkillMastery.user_id == user_id)
        ).all()
    }

    for skill_id, outcomes in skill_totals.items():
        skill_score = round((sum(1 for ok in outcomes if ok) / len(outcomes)) * 100)
        skill_status = _classify_status(skill_score)
        if skill_id in existing_mastery:
            rec = existing_mastery[skill_id]
            rec.proficiency_score = skill_score
            rec.status = skill_status
            rec.last_assessed_at = now
        else:
            rec = StudentSkillMastery(
                user_id=user_id,
                skill_id=skill_id,
                proficiency_score=skill_score,
                status=skill_status,
                last_assessed_at=now,
            )
            db.add(rec)
            existing_mastery[skill_id] = rec

    db.commit()

    mastery_outs = [
        SkillMasteryOut(
            skill_id=sid,
            slug=skills_by_id[sid].slug,
            name=skills_by_id[sid].name,
            category=skills_by_id[sid].category,
            proficiency_score=m.proficiency_score,
            status=m.status,
            dsa_topic_slug=skills_by_id[sid].dsa_topic_slug,
            last_assessed_at=m.last_assessed_at,
        )
        for sid, m in existing_mastery.items()
        if sid in skills_by_id
    ]
    weak = [s for s in mastery_outs if s.status == "WEAK"]
    strong = [s for s in mastery_outs if s.status == "STRONG"]
    recs = _compute_recommended_prerequisites(db, {s.skill_id for s in weak}, skills_by_id)

    return AttemptSubmitOut(
        attempt_id=attempt.id,
        score_percent=score_percent,
        correct_count=correct_count,
        total_questions=len(questions),
        submitted_at=now,
        feedback=feedback,
        weak_skills=weak,
        strong_skills=strong,
        recommended_prerequisites=recs,
    )


def get_student_skill_dna(db: Session, user_id: uuid.UUID) -> SkillDnaProfileOut:
    skills_by_id = {s.id: s for s in db.scalars(select(Skill)).all()}
    mastery_rows = db.scalars(
        select(StudentSkillMastery).where(StudentSkillMastery.user_id == user_id)
    ).all()

    skill_outs = [
        SkillMasteryOut(
            skill_id=m.skill_id,
            slug=skills_by_id[m.skill_id].slug,
            name=skills_by_id[m.skill_id].name,
            category=skills_by_id[m.skill_id].category,
            proficiency_score=m.proficiency_score,
            status=m.status,
            dsa_topic_slug=skills_by_id[m.skill_id].dsa_topic_slug,
            last_assessed_at=m.last_assessed_at,
        )
        for m in mastery_rows
        if m.skill_id in skills_by_id
    ]
    skill_outs.sort(key=lambda s: s.proficiency_score)

    weak = [s for s in skill_outs if s.status == "WEAK"]
    developing = [s for s in skill_outs if s.status == "DEVELOPING"]
    strong = [s for s in skill_outs if s.status == "STRONG"]

    overall = (
        round(sum(s.proficiency_score for s in skill_outs) / len(skill_outs))
        if skill_outs
        else None
    )
    recs = _compute_recommended_prerequisites(db, {s.skill_id for s in weak}, skills_by_id)

    attempts = db.execute(
        select(AssessmentAttempt, Assessment)
        .join(Assessment, Assessment.id == AssessmentAttempt.assessment_id)
        .where(AssessmentAttempt.user_id == user_id)
        .order_by(AssessmentAttempt.started_at.desc())
        .limit(20)
    ).all()

    history = [
        AttemptHistoryOut(
            attempt_id=att.id,
            assessment_id=ass.id,
            assessment_title=ass.title,
            status=att.status,
            score_percent=att.score_percent,
            started_at=att.started_at,
            submitted_at=att.submitted_at,
        )
        for att, ass in attempts
    ]

    return SkillDnaProfileOut(
        overall_score=overall,
        assessed_count=len(skill_outs),
        skills=skill_outs,
        weak_skills=weak,
        developing_skills=developing,
        strong_skills=strong,
        recommended_prerequisites=recs,
        attempt_history=history,
    )


def admin_create_assessment(
    db: Session,
    payload: AdminAssessmentCreate,
    admin_user_id: uuid.UUID,
    ip_address: str | None,
) -> Assessment:
    if db.scalar(select(Assessment).where(Assessment.slug == payload.slug)) is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Assessment slug exists.")

    assessment = Assessment(
        slug=payload.slug,
        title=payload.title.strip(),
        description=payload.description.strip(),
        assessment_type=payload.assessment_type,
        dsa_topic_id=payload.dsa_topic_id,
        time_limit_minutes=payload.time_limit_minutes,
        is_published=payload.is_published,
    )
    db.add(assessment)
    db.flush()

    for idx, q in enumerate(payload.questions, start=1):
        db.add(
            Question(
                assessment_id=assessment.id,
                skill_id=q.skill_id,
                question_type=q.question_type,
                prompt_markdown=q.prompt_markdown.strip(),
                code_snippet=q.code_snippet,
                options=q.options,
                correct_answer=q.correct_answer,
                explanation=q.explanation.strip(),
                difficulty=q.difficulty,
                sort_order=idx,
            )
        )

    record_audit_event(
        db,
        event_type="admin.assessment_created",
        actor_user_id=admin_user_id,
        target_type="assessment",
        target_id=str(assessment.id),
        ip_address=ip_address,
        details={"slug": assessment.slug, "question_count": len(payload.questions)},
    )
    db.commit()
    db.refresh(assessment)
    return assessment
