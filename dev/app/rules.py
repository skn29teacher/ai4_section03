"""한국어 예문에서 확인하는 표현과 문의 유형별 필수 안내."""

import re

from .schemas import Category, Violation

RULES = {
    "R001": ("인사말이 없습니다.", True),
    "R002": ("공감 또는 사과 표현이 없습니다.", True),
    "R003": ("존댓말로 끝나지 않는 문장이 있습니다.", True),
    "R004": ("필요한 후속 안내가 빠졌습니다.", True),
    "R005": ("고객에게 책임을 떠넘기는 표현이 있습니다.", True),
    "R006": ("확인되지 않은 보상 또는 환불을 약속했습니다.", False),
    "R007": ("지원 범위가 불명확하거나 별도의 담당자 판단이 필요합니다.", False),
}

ORDER = ("주문번호", "주문번호를 알려주세요.")
GUIDANCE = {
    "delivery": [ORDER],
    "refund": [ORDER],
    "exchange": [ORDER, ("희망 옵션", "교환하실 상품의 희망 옵션도 알려주세요.")],
    "defect": [ORDER, ("사진", "상품 사진을 첨부해 주세요."), ("증상", "증상을 설명해 주세요.")],
    "general": [("고객센터", "고객센터로 연락해 주세요.")],
    "unsupported": [("고객센터", "고객센터로 연락해 주세요.")],
}


def missing_guidance(category: Category, answer: str) -> list[str]:
    return [sentence for key, sentence in GUIDANCE[category] if key not in answer]


def rule_reviewer(inquiry: str, category: Category, answer: str) -> list[Violation]:
    issues = []

    def flag(code: str, detail: str = ""):
        reason, auto = RULES[code]
        issues.append(Violation(rule_id=code, reason=reason + detail, auto_fixable=auto))

    if not answer.startswith(("안녕하세요", "안녕하십니까")):
        flag("R001")
    if not any(word in answer for word in ("죄송", "사과", "이해합니다", "셨군요")):
        flag("R002")
    sentences = [s.strip() for s in re.split(r"[.!?]+", answer) if s.strip()]
    if not sentences or any(
        s not in ("안녕하세요, 고객님", "안녕하십니까, 고객님")
        and not s.endswith(("요", "니다", "니까", "시오")) for s in sentences
    ):
        flag("R003")
    missing = missing_guidance(category, answer)
    if missing:
        flag("R004", " " + " ".join(missing))
    if any(word in answer for word in ("알아서", "그냥", "네 탓")):
        flag("R005")
    if re.search(r"(무조건|반드시|100%)\s*(전액\s*)?(보상|환불|배상)|"
                 r"(보상|환불|배상)(을)?\s*(보장|확약|해\s*드리겠습니다)", answer):
        flag("R006")
    if category == "unsupported" or any(
        word in inquiry for word in (
            "담당자", "책임자", "승인", "예외", "법적", "판단 불가", "모르겠", "불분명", "애매"
        )
    ):
        flag("R007")
    return issues
