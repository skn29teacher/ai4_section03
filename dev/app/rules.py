"""검수자에게 제공할 기준과 서버에서 직접 집행하는 이관 정책."""

import re

from .schemas import Category, Violation

RULES = {
    "R001": ("인사말이 없습니다.", True),
    "R002": ("공감 또는 사과 표현이 없습니다.", True),
    "R003": ("존댓말로 끝나지 않는 문장이 있습니다.", True),
    "R004": ("고객에게 필요한 후속 안내가 누락되었거나 부정확합니다.", True),
    "R005": ("부적절한 표현이나 고객에게 책임을 떠넘기는 표현이 있습니다.", True),
    "R006": ("확인되지 않은 보상 또는 환불을 약속했습니다.", False),
    "R007": ("지원 범위가 불명확하거나 별도의 담당자 판단이 필요합니다.", False),
}


def apply_policy(
    inquiry: str, category: Category, answer: str, reasons: dict[str, str]
) -> list[Violation]:
    # 모델이 놓치더라도 명시적인 확약이나 담당자 요청은 자동 승인하지 않는다.
    if re.search(r"(무조건|반드시|100%)\s*(전액\s*)?(보상|환불|배상)|"
                 r"(보상|환불|배상)(을)?\s*(보장|확약|해\s*드리겠습니다)", answer):
        reasons.setdefault("R006", RULES["R006"][0])
    compact = "".join(inquiry.split())
    if category == "unsupported" or any(
        word in compact for word in (
            "담당자", "책임자", "승인", "예외", "법적", "판단불가", "모르겠", "불분명", "애매",
            "전액환불", "무조건환불", "보상", "배상",
        )
    ):
        reasons.setdefault("R007", RULES["R007"][0])

    issues = []
    for code, reason in reasons.items():
        fallback, auto = RULES.get(code, ("미등록 검수 코드입니다.", False))
        issues.append(Violation(rule_id=code, reason=reason or fallback, auto_fixable=auto))
    return issues
