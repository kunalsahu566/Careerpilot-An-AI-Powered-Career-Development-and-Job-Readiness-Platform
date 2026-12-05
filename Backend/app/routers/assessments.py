"""
Skill assessments. A student starts an attempt for a skill, answers the
questions in the browser, and submits. Grading happens here on the server
from the stored question bank, so correct answers are never sent to the
browser until an attempt is submitted.

Every route only touches the logged-in student's own attempts (user_id always
comes from the verified token).
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.database import db
from app.models.assessments import (
    AssessmentsOverview,
    AttemptDetail,
    StartRequest,
    SubmitRequest,
)
from app.utils.assessments import (
    build_history,
    build_skill_summaries,
    grade_attempt,
    new_attempt,
    public_question,
    shuffled_question_ids,
)
from app.utils.deps import get_current_user

router = APIRouter(prefix="/assessments", tags=["assessments"])


async def load_questions() -> list:
    return await db.questions.find({}, {"_id": 0}).to_list(length=1000)


def attempt_to_detail(attempt: dict, questions_by_id: dict) -> AttemptDetail:
    if attempt["status"] == "completed":
        return AttemptDetail(
            attempt_id=attempt["attempt_id"],
            skill=attempt["skill"],
            status="completed",
            started_at=attempt["started_at"],
            completed_at=attempt["completed_at"],
            questions=[],
            result=attempt["result"],
        )

    questions = [
        public_question(questions_by_id[qid])
        for qid in attempt["question_ids"]
        if qid in questions_by_id
    ]
    return AttemptDetail(
        attempt_id=attempt["attempt_id"],
        skill=attempt["skill"],
        status="in_progress",
        started_at=attempt["started_at"],
        completed_at=None,
        questions=questions,
        result=None,
    )


@router.get("/me", response_model=AssessmentsOverview)
async def get_overview(user_id: str = Depends(get_current_user)):
    questions = await load_questions()
    attempts = await db.assessment_attempts.find({"user_id": user_id}, {"_id": 0}).to_list(length=1000)
    return AssessmentsOverview(
        skills=build_skill_summaries(questions, attempts),
        history=build_history(attempts),
    )


@router.post("/me/start", response_model=AttemptDetail)
async def start_attempt(payload: StartRequest, user_id: str = Depends(get_current_user)):
    questions = await load_questions()
    wanted = payload.skill.strip().lower()
    skill_questions = [q for q in questions if q["skill"].lower() == wanted]
    if not skill_questions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No assessment is available for that skill.",
        )

    skill = skill_questions[0]["skill"]
    questions_by_id = {q["question_id"]: q for q in questions}

    # Resume an unfinished attempt instead of piling up abandoned ones.
    existing = await db.assessment_attempts.find_one(
        {"user_id": user_id, "skill": skill, "status": "in_progress"}, {"_id": 0}
    )
    if existing:
        return attempt_to_detail(existing, questions_by_id)

    attempt = new_attempt(user_id, skill, shuffled_question_ids(skill_questions))
    await db.assessment_attempts.insert_one(dict(attempt))
    return attempt_to_detail(attempt, questions_by_id)


@router.get("/me/attempts/{attempt_id}", response_model=AttemptDetail)
async def get_attempt(attempt_id: str, user_id: str = Depends(get_current_user)):
    attempt = await db.assessment_attempts.find_one(
        {"user_id": user_id, "attempt_id": attempt_id}, {"_id": 0}
    )
    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found.")

    questions = await load_questions()
    return attempt_to_detail(attempt, {q["question_id"]: q for q in questions})


@router.post("/me/attempts/{attempt_id}/submit", response_model=AttemptDetail)
async def submit_attempt(
    attempt_id: str,
    payload: SubmitRequest,
    user_id: str = Depends(get_current_user),
):
    key = {"user_id": user_id, "attempt_id": attempt_id}
    attempt = await db.assessment_attempts.find_one(key, {"_id": 0})
    if not attempt:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attempt not found.")
    if attempt["status"] == "completed":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This attempt has already been submitted.",
        )

    all_questions = await load_questions()
    questions_by_id = {q["question_id"]: q for q in all_questions}
    questions = [questions_by_id[qid] for qid in attempt["question_ids"] if qid in questions_by_id]
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The questions for this attempt are no longer available. Please start a new attempt.",
        )

    valid_ids = {q["question_id"] for q in questions}
    unknown = [qid for qid in payload.answers if qid not in valid_ids]
    if unknown:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Your answers include questions that are not part of this attempt.",
        )

    for question in questions:
        selected = payload.answers.get(question["question_id"])
        if selected is not None and not (0 <= selected < len(question["options"])):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="One of your answers selects an option that does not exist.",
            )

    attempt["result"] = grade_attempt(questions, payload.answers)
    attempt["status"] = "completed"
    attempt["completed_at"] = datetime.now(timezone.utc).isoformat()

    await db.assessment_attempts.replace_one(key, attempt)
    return attempt_to_detail(attempt, questions_by_id)
