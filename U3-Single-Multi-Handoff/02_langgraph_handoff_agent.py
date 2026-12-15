import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.messages import AIMessage, ToolMessage
from langchain.tools import ToolRuntime, tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from typing_extensions import NotRequired

AgentName = Literal["triage_agent", "sales_agent", "support_agent"]
MAX_HANDOFFS_PER_RUN = 4

# 1. 공유 상태 스키마 정의 (AgentState 확장)
class MultiAgentState(AgentState):
    active_agent: NotRequired[str]
    handoff_summary: NotRequired[str]
    handoff_count: NotRequired[int]

# 2. 도메인 전용 도구 정의 (최소 권한 분리)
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


# 3. Handoff 도구 정의 (Command.PARENT + AIMessage/ToolMessage 쌍 보존)
def _build_handoff_command(
    target_agent: AgentName,
    reason: str,
    runtime: ToolRuntime,
) -> Command:
    """상위 StateGraph의 대상 에이전트 노드로 제어권을 이관하는 Command를 생성합니다."""
    current_count = int(runtime.state.get("handoff_count", 0))
    if current_count >= MAX_HANDOFFS_PER_RUN:
        return Command(
            update={
                "messages": [
                    ToolMessage(
                        content="최대 이관 횟수에 도달했습니다. 현재 에이전트가 직접 안내를 마무리하세요.",
                        tool_call_id=runtime.tool_call_id,
                    )
                ]
            }
        )

    last_ai_message = next(
        msg for msg in reversed(runtime.state["messages"]) if isinstance(msg, AIMessage)
    )
    transfer_message = ToolMessage(
        content=f"[{target_agent}]로 상담을 이관했습니다. 이관 사유: {reason}",
        tool_call_id=runtime.tool_call_id,
    )
    return Command(
        goto=target_agent,
        update={
            "active_agent": target_agent,
            "handoff_summary": reason,
            "handoff_count": current_count + 1,
            "messages": [last_ai_message, transfer_message],
        },
        graph=Command.PARENT,
    )


@tool
def transfer_to_sales(reason: str, runtime: ToolRuntime) -> Command:
    """요금제, 가격, 구매, 업그레이드 등 영업 문의일 때 sales_agent로 제어권을 이관합니다."""
    return _build_handoff_command("sales_agent", reason, runtime)


@tool
def transfer_to_support(reason: str, runtime: ToolRuntime) -> Command:
    """로그인 오류, 버그, 장애 진단, 기술 티켓 발급 문의일 때 support_agent로 제어권을 이관합니다."""
    return _build_handoff_command("support_agent", reason, runtime)