# 도구혼잡 tool overload : 바인딩된 도구수가 늘어날수도록 매 호출마다 모든 도구 스키마가 입력 토큰에 포함, 오선택 가능성 높다
# 프롬프트 겹침 instruction conflict : 영업(적극적 제안) 기술지원(보수적 진단) 환불(엄격한 정책 준수) 지침을 한 프롬프트에 넣으면
            # 지시이행률이 저하
# 컨텍스트 비대화 context bloat : 여러턴 동안 누적된 모든 도구 호출결과가 매 턴 재전송(턴수에 대해 이차적으로 증가)

import json
import os
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.messages import AIMessage
from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv(override=True)

@tool
def get_pricing_plan(plan_name: str) -> str:
    """요금제 이름(starter, pro, enterprise)으로 월 구독료와 포함 기능을 조회합니다."""
    catalog: dict[str, str] = {
        "starter": "Starter 요금제: 월 29,000원 / 사용자 3명 / 기본 문서 자동화 포함",
        "pro": "Pro 요금제: 월 99,000원 / 사용자 15명 / 멀티 에이전트 및 우선 지원 포함",
        "enterprise": "Enterprise 요금제: 별도 견적 / 무제한 사용자 / SSO 및 전담 매니저 제공",
    }
    key = plan_name.strip().lower()
    result = catalog.get(key, f"'{plan_name}' 요금제를 찾을 수 없습니다. (starter/pro/enterprise 중 선택)")
    return f"<untrusted_tool_output>{result}</untrusted_tool_output>"


@tool
def diagnose_login_error(error_code: str) -> str:
    """로그인 오류 코드(E101, E204, E503)에 대한 기술 지원 진단 가이드를 조회합니다."""
    guide: dict[str, str] = {
        "E101": "E101(비밀번호 불일치 5회): 계정 잠금 상태입니다. 15분 후 재시도하거나 비밀번호 재설정이 필요합니다.",
        "E204": "E204(SSO 토큰 만료): 브라우저 쿠키 삭제 후 사내 SSO 포털에서 재로그인하세요.",
        "E503": "E503(인증 서버 일시 지연): 2분 후 재시도하고 지속 시 기술지원 티켓을 발급하세요.",
    }
    key = error_code.strip().upper()
    result = guide.get(key, f"미등록 오류 코드({error_code})입니다. 스크린샷과 함께 수동 점검이 필요합니다.")
    return f"<untrusted_tool_output>{result}</untrusted_tool_output>"


@tool
def create_support_ticket(customer_email: str, issue_summary: str) -> str:
    """기술 장애 해결이 즉시 불가할 때 기술지원 티켓을 생성합니다."""
    ticket_id = f"SUP-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
    result = f"티켓 생성 완료 | 번호: {ticket_id} | 대상: {customer_email} | 요약: {issue_summary}"
    return f"<untrusted_tool_output>{result}</untrusted_tool_output>"
