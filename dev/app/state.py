from typing import TypedDict

from .schemas import Category, Decision, ReviewStep, Status, Violation

MAX_REVIEW_COUNT = 3


class ReviewState(TypedDict, total=False):
    request_id: str
    inquiry: str
    category: Category
    original_answer: str
    current_answer: str
    review_count: int
    violations: list[Violation]
    review_history: list[ReviewStep]
    status: Status
    human_decision: Decision | None
    final_answer: str | None
