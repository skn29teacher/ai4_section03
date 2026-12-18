from __future__ import annotations

import time
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


def merge_findings(
    left: list[dict[str, object]],
    right: list[dict[str, object]],
) -> list[dict[str, object]]:
    """같은 id에서는 확신도가 가장 높은 항목을 남기고 priority, id 순으로 정렬한다."""
    def rank(item: dict[str, object]) -> tuple[float, int, str, str]:
        # 작은 튜플을 선택하므로 확신도에만 음수를 붙인다.
        return (
            -float(item.get("confidence", 0.0)),
            int(item["priority"]),
            str(item.get("team", "")),
            str(item.get("summary", "")),
        )

    by_id: dict[str, dict[str, object]] = {}
    for item in left + right:
        key = str(item["id"])
        if key not in by_id or rank(item) < rank(by_id[key]):
            by_id[key] = item

    # [참여 미션] 정렬 기준에 reverse=True를 넣어 우선순위가 뒤집히는지 확인해 보세요.
    return sorted(by_id.values(), key=lambda x: (int(x["priority"]), str(x["id"])))

import operator
class OrderedState(TypedDict):
    findings: Annotated[list[dict[str, object]],merge_findings ]


def build_ordered_graph():
    def quality_node(state: OrderedState) -> dict[str, list[dict[str, object]]]:
        time.sleep(0.15)  # 가장 늦게 끝나지만 priority=1이라 맨 앞에 와야 합니다.
        return {
            "findings": [
                {"id": "ISSUE-Q1", "priority": 1, "team": "상품품질팀", "summary": "마감 불량 다수"},
                {
                    "id": "ISSUE-DUP", "priority": 2, "team": "상품품질팀",
                    "summary": "포장 파손으로 인한 오염", "confidence": 0.95,
                },
            ]
        }

    def delivery_node(state: OrderedState) -> dict[str, list[dict[str, object]]]:
        time.sleep(0.05)  # 가장 빨리 끝납니다.
        return {
            "findings": [
                {"id": "ISSUE-D1", "priority": 2, "team": "배송·포장팀", "summary": "송장 등록 후 지연"},
                {
                    "id": "ISSUE-DUP", "priority": 2, "team": "배송·포장팀",
                    "summary": "포장 파손으로 인한 오염", "confidence": 0.70,
                },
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

    ids = [row["id"] for row in out["findings"]]
    assert ids == ["ISSUE-Q1", "ISSUE-D1", "ISSUE-DUP", "ISSUE-G1"], f"예상과 다른 순서: {ids}"
    chosen = next(row for row in out["findings"] if row["id"] == "ISSUE-DUP")
    assert chosen["confidence"] == 0.95
    print(f"ISSUE-DUP 채택: {chosen['team']} / 확신도 {chosen['confidence']}")


if __name__ == "__main__":
    main()
