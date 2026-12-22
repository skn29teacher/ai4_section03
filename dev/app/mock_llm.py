"""외부 호출 없이 초안과 수정본을 만드는 예시 정책."""

from .rules import missing_guidance
from .schemas import Category, Violation

GREETING = "안녕하세요, 고객님."
APOLOGY = "불편을 드려 죄송합니다."
TOPICS = {
    "defect": ("파손", "불량", "고장", "깨져", "깨졌"),
    "refund": ("환불", "반품", "취소"),
    "exchange": ("교환", "사이즈 변경"),
    "delivery": ("배송", "도착", "택배", "발송", "운송장", "언제 받을"),
    "general": ("일반 문의", "일반문의", "상담", "고객센터", "운영 시간", "영업시간", "문의 방법"),
}


def classify(inquiry: str) -> Category:
    for category, words in TOPICS.items():
        if any(word in inquiry for word in words):
            return category
    return "unsupported"


def mock_writer(inquiry: str, category: Category) -> str:
    if "보상" in inquiry or "배상" in inquiry:
        return f"{GREETING} {APOLOGY} 무조건 보상해 드리겠습니다. 고객센터로 연락해 주세요."
    compact = "".join(inquiry.split())
    if "전액환불" in compact or "무조건환불" in compact:
        return f"{GREETING} {APOLOGY} 주문번호를 알려주시면 전액 환불을 보장합니다."
    if category == "delivery":
        return "배송 현황을 알아서 확인해."
    if category == "refund":
        return f"{APOLOGY} 주문번호를 알려주시면 환불 절차를 안내해 드리겠습니다."
    if category == "exchange":
        return f"{GREETING} {APOLOGY} 교환 가능 여부를 확인하겠습니다."
    if category == "defect":
        return f"{GREETING} {APOLOGY} 상품 상태를 확인하겠습니다."
    if category == "general":
        return f"{GREETING} 상담 방법이 궁금하셨군요. 고객센터로 연락해 주시면 상담을 도와드리겠습니다."
    return f"{GREETING} {APOLOGY} 고객센터로 연락해 주시면 담당자가 확인하겠습니다."


def mock_rewriter(answer: str, category: Category, violations: list[Violation]) -> str:
    codes = {v["rule_id"] for v in violations}
    if "R005" in codes:
        answer = answer.replace("알아서 ", "").replace("그냥 ", "")
    if "R003" in codes:
        answer = answer.replace("확인해.", "확인해 드리겠습니다.").replace("기다려.", "기다려 주세요.")
    if "R002" in codes:
        if answer.startswith(GREETING):
            answer = answer.replace(GREETING, f"{GREETING} {APOLOGY}", 1)
        else:
            answer = f"{APOLOGY} {answer}"
    if "R001" in codes:
        answer = f"{GREETING} {answer}"
    if "R004" in codes:
        # 한 번에 한 가지 추가 자료만 요청한다. 남은 항목은 재검수에서 발견된다.
        missing = missing_guidance(category, answer)
        if missing:
            answer = f"{answer} {missing[0]}"
    return answer
