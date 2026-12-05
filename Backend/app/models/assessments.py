from typing import Optional

from pydantic import BaseModel, Field


class StartRequest(BaseModel):
    skill: str = Field(..., min_length=1, max_length=100)


class SubmitRequest(BaseModel):
    # {question_id: index of the selected option}. Missing questions count as unanswered.
    answers: dict[str, int]


class QuestionOut(BaseModel):
    question_id: str
    topic: str
    question: str
    options: list[str]


class ReviewItem(BaseModel):
    question_id: str
    topic: str
    question: str
    options: list[str]
    selected_index: Optional[int]
    correct_index: int
    is_correct: bool
    explanation: str


class TopicScore(BaseModel):
    correct: int
    total: int
    percent: float


class ResultOut(BaseModel):
    score_percent: float
    correct_count: int
    total: int
    level: str
    by_topic: dict[str, TopicScore]
    strengths: list[str]
    needs_work: list[str]
    review: list[ReviewItem]


class AttemptDetail(BaseModel):
    attempt_id: str
    skill: str
    status: str
    started_at: str
    completed_at: Optional[str] = None
    # Only filled while the attempt is in progress (no answers included).
    questions: list[QuestionOut] = []
    # Only filled once the attempt has been submitted.
    result: Optional[ResultOut] = None


class SkillSummary(BaseModel):
    skill: str
    question_count: int
    attempts: int
    best_score: Optional[float]
    best_level: Optional[str]
    last_score: Optional[float]
    in_progress_attempt_id: Optional[str]


class HistoryItem(BaseModel):
    attempt_id: str
    skill: str
    score_percent: float
    level: str
    completed_at: str


class AssessmentsOverview(BaseModel):
    skills: list[SkillSummary]
    history: list[HistoryItem]
