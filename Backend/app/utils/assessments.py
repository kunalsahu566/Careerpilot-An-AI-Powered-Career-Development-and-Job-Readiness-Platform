cat > app/utils/assessments.py << 'EOF'
"""
Assessment logic. Pure functions (no database, no HTTP) so grading and
summaries can be tested on their own.

Key rule: grading happens on the server from the stored question bank. The
browser is never sent the correct answers until an attempt has been submitted.
"""

import random
import uuid
from datetime import datetime, timezone
from typing import Optional

ADVANCED_FROM = 80
INTERMEDIATE_FROM = 60

# Topic breakdown thresholds
STRENGTH_FROM = 80   # topic score at or above this is a strength
NEEDS_WORK_BELOW = 60  # topic score below this needs work


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def level_for(score_percent: float) -> str:
    if score_percent >= ADVANCED_FROM:
        return "Advanced"
    if score_percent >= INTERMEDIATE_FROM:
        return "Intermediate"
    return "Beginner"


def public_question(question: dict) -> dict:
    """What the browser may see while an attempt is in progress: no answer, no explanation."""
    return {
        "question_id": question["question_id"],
        "topic": question["topic"],
        "question": question["question"],
        "options": list(question["options"]),
    }


def shuffled_question_ids(questions: list, rng=None) -> list:
    ids = [q["question_id"] for q in questions]
    (rng or random).shuffle(ids)
    return ids


def new_attempt(user_id: str, skill: str, question_ids: list, now: Optional[str] = None) -> dict:
    return {
        "attempt_id": uuid.uuid4().hex,
        "user_id": user_id,
        "skill": skill,
        "question_ids": list(question_ids),
        "status": "in_progress",
        "started_at": now or _now(),
        "completed_at": None,
        "result": None,
    }


def grade_attempt(questions: list, answers: dict) -> dict:
    """
    questions: the attempt's questions, in the order they were presented.
    answers:   {question_id: selected option index}. A missing answer counts as wrong.
    """
    review = []
    by_topic = {}

    for question in questions:
        selected = answers.get(question["question_id"])
        is_correct = selected is not None and selected == question["correct_index"]

        review.append({
            "question_id": question["question_id"],
            "topic": question["topic"],
            "question": question["question"],
            "options": list(question["options"]),
            "selected_index": selected,
            "correct_index": question["correct_index"],
            "is_correct": is_correct,
            "explanation": question["explanation"],
        })

        topic = by_topic.setdefault(question["topic"], {"correct": 0, "total": 0})
        topic["total"] += 1
        if is_correct:
            topic["correct"] += 1

    for topic in by_topic.values():
        topic["percent"] = round(topic["correct"] / topic["total"] * 100, 1)

    total = len(questions)
    correct_count = sum(1 for item in review if item["is_correct"])
    score_percent = round(correct_count / total * 100, 1) if total else 0.0

    return {
        "score_percent": score_percent,
        "correct_count": correct_count,
        "total": total,
        "level": level_for(score_percent),
        "by_topic": by_topic,
        "strengths": [name for name, t in by_topic.items() if t["percent"] >= STRENGTH_FROM],
        "needs_work": [name for name, t in by_topic.items() if t["percent"] < NEEDS_WORK_BELOW],
        "review": review,
    }


def _completed(attempts: list) -> list:
    return [a for a in attempts if a.get("status") == "completed" and a.get("result")]


def best_scores_by_skill(attempts: list) -> dict:
    """{lowercase skill name: best score percent} across completed attempts."""
    best = {}
    for attempt in _completed(attempts):
        key = attempt["skill"].lower().strip()
        score = attempt["result"]["score_percent"]
        if key not in best or score > best[key]:
            best[key] = score
    return best


def build_skill_summaries(questions: list, attempts: list) -> list:
    """One summary per skill that has questions, including skills never attempted."""
    counts = {}
    for question in questions:
        counts[question["skill"]] = counts.get(question["skill"], 0) + 1

    summaries = []
    for skill in sorted(counts):
        mine = [a for a in attempts if a["skill"] == skill]
        completed = sorted(_completed(mine), key=lambda a: a["completed_at"])
        in_progress = [a for a in mine if a["status"] == "in_progress"]

        best = max((a["result"]["score_percent"] for a in completed), default=None)
        summaries.append({
            "skill": skill,
            "question_count": counts[skill],
            "attempts": len(completed),
            "best_score": best,
            "best_level": level_for(best) if best is not None else None,
            "last_score": completed[-1]["result"]["score_percent"] if completed else None,
            "in_progress_attempt_id": in_progress[0]["attempt_id"] if in_progress else None,
        })
    return summaries


def build_history(attempts: list, limit: int = 10) -> list:
    """Most recent completed attempts first."""
    completed = sorted(_completed(attempts), key=lambda a: a["completed_at"], reverse=True)
    return [
        {
            "attempt_id": a["attempt_id"],
            "skill": a["skill"],
            "score_percent": a["result"]["score_percent"],
            "level": a["result"]["level"],
            "completed_at": a["completed_at"],
        }
        for a in completed[:limit]
    ]
EOF