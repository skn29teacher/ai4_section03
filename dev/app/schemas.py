from typing import Literal, TypedDict

from pydantic import BaseModel, ConfigDict, Field, model_validator

Category = Literal["delivery", "refund", "exchange", "defect", "general", "unsupported"]
Decision = Literal["approve", "edit", "reject"]
Status = Literal["completed", "pending_human", "approved", "edited", "rejected"]
NextNode = Literal["rewriter", "human_review", "finalize"]


class InputModel(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class Inquiry(InputModel):
    inquiry: str = Field(min_length=1, max_length=500, description="고객문의 본문")


class HumanDecision(InputModel):
    decision: Decision = Field(description="현재 답변 승인, 직접 수정 후 승인 또는 반려")
    answer: str | None = Field(default=None, min_length=1, max_length=2000,
                               description="edit일 때만 입력하는 최종 답변")

    @model_validator(mode="after")
    def check_answer(self):
        if self.decision == "edit" and self.answer is None:
            raise ValueError("직접 수정 시 답변이 필요합니다.")
        if self.decision != "edit" and self.answer is not None:
            raise ValueError("answer는 edit에서만 사용합니다.")
        return self


class Violation(TypedDict):
    rule_id: str
    reason: str
    auto_fixable: bool


class ReviewStep(TypedDict):
    review_count: int
    answer: str
    passed: bool
    violations: list[Violation]
    revised_answer: str | None
    next_node: NextNode


class ReviewResult(BaseModel):
    request_id: str = Field(description="조회 및 판단에 사용하는 요청 UUID")
    inquiry: str = Field(description="접수된 고객문의")
    category: Category = Field(description="작성자가 고객문의에서 분류한 문의 유형")
    status: Status = Field(description="자동 완료, 판단 대기, 승인, 직접 수정 승인 또는 반려")
    original_answer: str = Field(description="최초 초안")
    current_answer: str = Field(description="마지막 자동 검수 대상")
    review_count: int = Field(ge=1, le=3, description="최초 검수를 포함한 검수 횟수")
    violations: list[Violation] = Field(description="마지막 검수의 위반 코드, 사유 및 자동 수정 가능 여부")
    review_history: list[ReviewStep] = Field(description="차수별 검사 대상, 통과 여부, 위반, 수정본과 다음 노드")
    human_decision: Decision | None = Field(description="사용자가 내린 결정")
    final_answer: str | None = Field(description="확정한 답변. 대기 또는 반려 시 null")


class Health(BaseModel):
    status: Literal["ok"] = Field(description="서비스 응답 가능")
