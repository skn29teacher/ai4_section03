from __future__ import annotations

import time
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


def merge_findings(
    left: list[dict[str, object]],
    right: list[dict[str, object]],
) -> list[dict[str, object]]:
    """id 기준으로 중복을 제거하고 priority 오름차순으로 정렬하는 커스텀 리듀서."""
    by_id: dict[str, dict[str, object]] = {}
    for item in left:
        by_id[str(item["id"])] = item
    for item in right:
        by_id[str(item["id"])] = item

    # [참여 미션] 정렬 기준에 reverse=True를 넣어 우선순위가 뒤집히는지 확인해 보세요.
    return sorted(by_id.values(), key=lambda x: (int(x["priority"]), str(x["id"])))


class OrderedState(TypedDict):
    findings: Annotated[list[dict[str, object]], merge_findings]


def build_ordered_graph():
    def quality_node(state: OrderedState) -> dict[str, list[dict[str, object]]]:
        time.sleep(0.15)  # 가장 늦게 끝나지만 priority=1이라 맨 앞에 와야 합니다.
        return {
            "findings": [
                {"id": "ISSUE-Q1", "priority": 1, "team": "상품품질팀", "summary": "마감 불량 다수"},
                {"id": "ISSUE-DUP", "priority": 2, "team": "공통", "summary": "포장 파손으로 인한 오염"},
            ]
        }

    def delivery_node(state: OrderedState) -> dict[str, list[dict[str, object]]]:
        time.sleep(0.05)  # 가장 빨리 끝납니다.
        return {
            "findings": [
                {"id": "ISSUE-D1", "priority": 2, "team": "배송·포장팀", "summary": "송장 등록 후 지연"},
                {"id": "ISSUE-DUP", "priority": 2, "team": "공통", "summary": "포장 파손으로 인한 오염"},
            ]
        }

    def general_node(state: OrderedState) -> dict[str, list[dict[str, object]]]:
        time.sleep(0.08)
        return {
            "findings": [
                {"id": "ISSUE-G1", "priority": 3, "team": "일반안내팀", "summary": "재구매 감사 후기"},
            ]
        }

    builder = StateGraph(OrderedState)
    builder.add_node("quality_node", quality_node)
    builder.add_node("delivery_node", delivery_node)
    builder.add_node("general_node", general_node)

    for name in ("quality_node", "delivery_node", "general_node"):
        builder.add_edge(START, name)
        builder.add_edge(name, END)
    return builder.compile()


def main() -> None:
    graph = build_ordered_graph()
    out = graph.invoke({"findings": []})

    print("=== [3교시] 중복 제거·정렬 커스텀 리듀서 결과 ===")
    for row in out["findings"]:
        print(f"  [우선순위 {row['priority']}] ({row['id']}) {row['team']}: {row['summary']}")

    ids = [str(r["id"]) for r in out["findings"]]
    assert ids == ["ISSUE-Q1", "ISSUE-D1", "ISSUE-DUP", "ISSUE-G1"], f"예상과 다른 순서: {ids}"
    print("\n검증 통과: 가장 늦게 끝난 quality_node가 1번에 배치되고, 중복 ID가 1건만 남았습니다.")


if __name__ == "__main__":
    main()
