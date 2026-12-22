from langgraph.types import interrupt

from .llm import review_answer, rewrite_answer, write_answer
from .rules import RULES
from .schemas import NextNode, ReviewStep, Violation
from .state import MAX_REVIEW_COUNT, ReviewState


def writer(state: ReviewState):
    draft = write_answer(state["inquiry"])
    return {
        "category": draft.category, "original_answer": draft.answer, "current_answer": draft.answer,
        "review_count": 0, "review_history": [], "human_decision": None, "final_answer": None,
    }


def next_node(violations: list[Violation], count: int) -> NextNode:
    if not violations:
        return "finalize"
    if count >= MAX_REVIEW_COUNT:
        return "human_review"
    for issue in violations:
        code = issue["rule_id"]
        if code not in RULES or not RULES[code][1] or not issue["auto_fixable"]:
            return "human_review"
    return "rewriter"


def reviewer(state: ReviewState):
    count = state["review_count"] + 1
    answer = state["current_answer"]
    issues = review_answer(state["inquiry"], state["category"], answer)
    target = next_node(issues, count)
    step = ReviewStep(review_count=count, answer=answer, passed=not issues,
                      violations=issues, revised_answer=None, next_node=target)
    changes = {"review_count": count, "violations": issues,
               "review_history": [*state["review_history"], step]}
    # interrupt가 호출되기 전에 대기 상태를 체크포인트에 기록한다.
    if target == "human_review":
        changes["status"] = "pending_human"
    return changes


def rewriter(state: ReviewState):
    answer = rewrite_answer(
        state["inquiry"], state["category"], state["current_answer"], state["violations"]
    )
    history = state["review_history"]
    updated = {**history[-1], "revised_answer": answer}
    return {"current_answer": answer, "review_history": [*history[:-1], updated]}


def human_review(state: ReviewState):
    choice = interrupt({"request_id": state["request_id"], "answer": state["current_answer"],
                        "violations": state["violations"]})
    decision = choice["decision"]
    status = {"approve": "approved", "edit": "edited", "reject": "rejected"}[decision]
    return {"human_decision": decision, "status": status, "final_answer": choice.get("answer")}


def finalize(state: ReviewState):
    if state["human_decision"] is None:
        return {"status": "completed", "final_answer": state["current_answer"]}
    if state["human_decision"] == "approve":
        return {"final_answer": state["current_answer"]}
    # 직접 수정한 답변은 그대로 확정하고 반려 시에는 답변을 남기지 않는다.
    return {"final_answer": state["final_answer"] if state["human_decision"] == "edit" else None}
