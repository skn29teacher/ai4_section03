from threading import Lock
from typing import Annotated
from uuid import uuid4

from fastapi import Body, FastAPI, HTTPException, Path
from langgraph.types import Command

from .graph import config_for, graph
from .llm import LLMError
from .schemas import Health, HumanDecision, Inquiry, ReviewResult

app = FastAPI(
    title="Customer Response Review Service",
    version="1.1",
    description=(
        "POST /reviews에서 Try it out을 누르고 Examples를 고른 뒤 Execute를 누르세요. "
        "답변 작성과 검수를 위해 문의가 OpenAI로 전송됩니다. 개인정보를 제외한 예시를 사용하세요. "
        "응답의 request_id를 조회와 판단 경로에 복사하세요. "
        "pending_human 상태에서만 판단할 수 있습니다. 서버가 재시작되면 이력은 사라집니다."
    ),
)
# 같은 요청에 두 결정이 동시에 반영되지 않도록 상태 확인부터 재개까지 보호한다.
decision_lock = Lock()
RequestId = Annotated[str, Path(description="등록 응답에서 복사한 request_id",
                                examples=["00000000-0000-0000-0000-000000000000"])]

INQUIRIES = {
    "general": ("일반 상담", "고객센터 상담 방법을 알려주세요."),
    "refund": ("환불 절차", "환불 절차가 궁금합니다."),
    "delivery": ("배송 지연", "주문한 상품이 아직 도착하지 않았습니다."),
    "exchange": ("상품 교환", "다른 색상으로 교환하고 싶어요."),
    "defect": ("상품 파손", "상품이 파손됐어요."),
    "promise": ("전액 환불 요청 (pending_human)", "전액 환불해 주세요."),
    "approval": ("담당자 승인 필요 (pending_human, 1회)", "배송 담당자를 연결해 주세요."),
    "unknown": ("지원 범위 확인", "제휴 계약 조건을 알려주세요."),
    "blank": ("공백 입력 (422)", "   "),
}
REVIEW_EXAMPLES = {
    key: {"summary": summary, "value": {"inquiry": inquiry}}
    for key, (summary, inquiry) in INQUIRIES.items()
}
DECISION_EXAMPLES = {
    "approve": {"summary": "현재 답변 승인 (approved)", "value": {"decision": "approve"}},
    "edit": {"summary": "수정 후 승인 (edited)", "value": {
        "decision": "edit", "answer": "안녕하세요, 고객님. 담당 부서 확인 후 다시 안내해 드리겠습니다."
    }},
    "reject": {"summary": "반려 (rejected)", "value": {"decision": "reject"}},
    "missing": {"summary": "수정 답변 누락 (422)", "value": {"decision": "edit"}},
}
NOT_FOUND = {404: {"description": "해당 요청이 없거나 서버가 재시작되었습니다."}}


@app.get("/health", summary="서비스 상태 확인", response_model=Health,
         response_description="정상 응답 시 status는 ok입니다.")
def health():
    """별도 입력 없이 실행해 서버가 응답하는지 확인합니다."""
    return {"status": "ok"}


@app.post("/reviews", summary="고객문의 접수 및 답변 검수", response_model=ReviewResult,
          responses={503: {"description": "OpenAI 설정 또는 응답 오류"}},
          response_description="요청 UUID, 초안과 차수별 이력, 자동 완료 또는 사용자 판단 대기 상태")
def create_review(body: Annotated[Inquiry, Body(openapi_examples=REVIEW_EXAMPLES)]):
    """LLM이 답변을 작성하고 최대 3회 검수합니다. 검수 횟수는 달라질 수 있으며 대기 중에는 final_answer가 null입니다."""
    request_id = str(uuid4())
    try:
        return graph.invoke({"request_id": request_id, "inquiry": body.inquiry}, config_for(request_id))
    except LLMError as exc:
        raise HTTPException(503, str(exc)) from None


def load_review(request_id: str):
    values = graph.get_state(config_for(request_id)).values
    if not values:
        raise HTTPException(404, "요청을 찾을 수 없습니다.")
    return values


@app.get("/reviews/{request_id}", summary="검수 결과와 이력 조회", response_model=ReviewResult,
         responses=NOT_FOUND, response_description="저장된 최신 상태, 검수 이력과 최종 답변")
def get_review(request_id: RequestId):
    """등록한 요청의 UUID를 입력하세요. 0으로 된 예시는 404 확인용입니다. 재검수하지 않습니다."""
    with decision_lock:
        return load_review(request_id)


@app.post("/reviews/{request_id}/decision", summary="대기 중인 답변 승인·수정·반려",
          response_model=ReviewResult, response_description="approved 또는 edited이면 확정 답변, rejected이면 null",
          responses={**NOT_FOUND, 409: {"description": "이미 처리했거나 판단 대상이 아닙니다."}})
def decide(request_id: RequestId, body: Annotated[HumanDecision, Body(openapi_examples=DECISION_EXAMPLES)]):
    """pending_human 요청 ID와 결정을 입력하세요. edit은 answer가 필요합니다. 검수 횟수는 유지됩니다."""
    with decision_lock:
        state = load_review(request_id)
        if state["status"] != "pending_human":
            raise HTTPException(409, "사용자 판단 대기 중인 요청만 처리할 수 있습니다.")
        return graph.invoke(Command(resume=body.model_dump()), config_for(request_id))
