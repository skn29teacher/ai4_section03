# 48일차(1\~8교시) 교안: 분산 협업 노드 설계와 LangGraph 상태(State) 공유·병합(Reduce)

## 0. 오늘 수업 안내: 무엇을 배우고 어떤 흐름으로 진행할까요?

2026-12-18(48일차) 하루 8교시(각 50분) 과정에서는 \*\*실제 네이버 쇼핑 고객 리뷰(20만 건)\*\*와 **네이버 영화 리뷰(NSMC)** 공개 데이터를 여러 분석 노드에 동시에 나누어 처리한 뒤, **LangGraph 상태(State) 공유와 리듀서(Reducer) 병합 로직**으로 결과를 안전하게 하나로 합치는 분산 협업 구조를 완성합니다.

### 오늘 수업이 끝나면 할 수 있는 것

* 병렬 노드가 같은 상태 키를 동시에 갱신할 때 충돌(`InvalidUpdateError`)이 나는 이유를 이해하고, `Annotated[..., reducer]`로 안전하게 병합할 수 있습니다.
* 완료 순서가 매번 달라져도 결과가 일정하도록 중복 제거와 정렬을 지원하는 커스텀 리듀서를 설계할 수 있습니다.
* LangGraph `Send` API로 실행 시점 데이터 크기에 맞춰 병렬 노드를 동적으로 생성(Map)하고, `defer=True` 집계 노드(Reduce)에서 종합 보고서를 만들 수 있습니다.
* `max_concurrency`로 동시 실행 수를 조절하고, 일부 노드 실패 시에도 나머지 결과를 살리는 오류 격리 패턴과 API 비용 0원 리듀서 단위 테스트를 작성할 수 있습니다.

### 1\~8교시 전체 수업 흐름

```mermaid
flowchart LR
    P1["1교시: 병렬 덮어쓰기 충돌 재현"] --> P2["2교시: operator.add 기본 리듀서"]
    P2 --> P3["3교시: 중복 제거·정렬 커스텀 리듀서"]
    P3 --> P4["4교시: 정적 팬아웃과 defer 집계"]
    P4 --> P5["5교시: Send 동적 Map-Reduce"]
    P5 --> P6["6교시: LLM 병렬 분석과 종합 보고서"]
    P6 --> P7["7교시: 동시성 제어와 오류 격리"]
    P7 --> P8["8교시: 무료 단위 테스트와 종합 실습"]
```

| 교시 | 핵심 주제 | 오늘 손으로 만들 결과물 | 실습 파일 |
| --- | --- | --- | --- |
| **1교시** | 병렬 노드 상태 충돌 원인 분석 | 리듀서 없는 `State`에 병렬 노드가 쓸 때 발생하는 충돌 재현 | `01_parallel_overwrite_problem.py` |
| **2교시** | `operator.add` 기본 리듀서 적용 | `Annotated[list, operator.add]`로 병렬 분석 결과 누적 병합 | `02_builtin_reducer_add.py` |
| **3교시** | 커스텀 리듀서와 순서 불변성 | 완료 순서가 뒤바뀌어도 같은 결과를 만드는 중복 제거·정렬 리듀서 | `03_custom_reducer_dedup_sort.py` |
| **4교시** | 정적 팬아웃(Fan-out)과 `defer=True` | 배송·품질·CS 3개 노드를 동시 실행한 뒤 집계 노드에서 1회 병합 | `04_fanout_static_parallel.py` |
| **5교시** | `Send` API 동적 Map-Reduce | 실제 리뷰 묶음 개수에 맞춰 병렬 노드를 동적으로 생성·병합 | `05_dynamic_send_map_reduce.py` |
| **6교시** | LLM 병렬 분석과 결과물 통합 | 각 부서 AI 노드가 요약한 결과를 종합해 마크다운 보고서 생성 | `06_multi_agent_llm_reduce.py` |
| **7교시** | 동시성 제한과 부분 실패 격리 | `max_concurrency=2` 적용 및 1개 노드 실패 시 나머지 결과 보존 | `07_concurrency_and_error_isolation.py` |
| **8교시** | 리듀서 단위 테스트와 종합 CLI | API 비용 0원 불변성 검증(`--mode test`) + 공개 데이터 실전 통합(`--mode live`) | `08_reduce_unit_tests_and_capstone.py` |

### 오늘 사용할 공개 데이터와 환경 준비 (Windows + VS Code + `.venv` + Python 3.13)

* **네이버 쇼핑 고객 리뷰 (`bab2min/corpus`)**: `https://raw.githubusercontent.com/bab2min/corpus/master/sentiment/naver_shopping.txt`
* **네이버 영화 리뷰 (`e9t/nsmc`)**: `https://raw.githubusercontent.com/e9t/nsmc/master/ratings_test.txt`
* 새 프로젝트 폴더(`langgraph_reduce_lab`)를 만들고 VS Code 터미널(PowerShell)에서 가상환경과 패키지를 설치합니다.

```powershell
mkdir langgraph_reduce_lab
cd langgraph_reduce_lab
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
pip install "langchain-openai>=1.0,<2.0" "langchain-core>=1.0,<2.0" "langgraph>=1.0,<2.0" "pydantic>=2.0" "python-dotenv>=1.0"
python -c "import langgraph; from langgraph.types import Send; print('48일차 준비 완료:', langgraph.__version__)"
```

PowerShell 실행 정책으로 활성화가 막히면 CMD 터미널에서 `.venv\Scripts\activate.bat`을 씁니다. VS Code 우측 하단 인터프리터는 `.venv\Scripts\python.exe`로 맞추고, 프로젝트 루트에 `.env` 파일을 만듭니다.

```text
OPENAI_API_KEY=sk-여기에-본인-키-입력
OPENAI_MODEL=gpt-4o-mini
```

---

## 1교시: 병렬 노드 실행과 상태(State) 덮어쓰기 충돌 재현 (50분)

### 실무 상황 열기 (5분)

쇼핑몰 VoC 분석 시스템에서 **배송팀 노드**와 **품질팀 노드**가 동시에 실제 네이버 쇼핑 리뷰를 읽고 `findings` 리스트에 결과를 적으려고 합니다. 순차로 돌리면 잘 작동하던 코드가 병렬로 바꾸는 순간 오류를 내며 멈춥니다. 리듀서가 빠졌을 때 LangGraph가 어떤 오류로 우리를 막아 주는지 직접 확인합니다.

### 쉬운 이론 (10분): 왜 병렬 노드에서 충돌이 날까요?

리듀서를 지정하지 않은 일반 `State` 필드는 \*\*"마지막에 들어온 값으로 덮어쓰기"\*\*가 기본 동작입니다. 두 노드가 같은 단계(Superstep)에서 동시에 값을 쓰면 누가 먼저이고 누가 나중인지 정할 수 없기 때문에, LangGraph는 조용히 데이터를 잃어버리는 대신 \*\*`InvalidUpdateError`\*\*를 발생시킵니다.

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `urllib.request`, `pathlib.Path` | 실제 네이버 쇼핑 리뷰(`naver_shopping.txt`)를 `data/` 폴더에 한 번만 받아 저장하고 UTF-8로 읽습니다. |
| `typing_extensions.TypedDict` | 리듀서가 없는 기본 상태 구조(`BrokenState`)를 정의해 충돌 상황을 재현합니다. |
| `langgraph.graph` (`StateGraph`, `START`, `END`) | `START`에서 두 분석 노드로 동시에 분기하는 병렬 그래프를 구성합니다. |
| `langgraph.errors.InvalidUpdateError` | 병렬 덮어쓰기 충돌이 발생했을 때 오류를 잡아 원인을 콘솔에 출력합니다. |

### 참여형 실습 (30분): `01_parallel_overwrite_problem.py`

```python
from __future__ import annotations

import urllib.request
from pathlib import Path
from typing_extensions import TypedDict

from langgraph.errors import InvalidUpdateError
from langgraph.graph import END, START, StateGraph

SHOPPING_URL = "https://raw.githubusercontent.com/bab2min/corpus/master/sentiment/naver_shopping.txt"


def load_shopping_reviews(limit: int = 6) -> list[str]:
    """실제 네이버 쇼핑 공개 데이터에서 한글 리뷰 본문을 가져옵니다."""
    data_path = Path(__file__).parent / "data" / "naver_shopping.txt"
    data_path.parent.mkdir(parents=True, exist_ok=True)
    if not data_path.exists():
        print("네이버 쇼핑 공개 데이터를 내려받는 중입니다 (최초 1회)...")
        urllib.request.urlretrieve(SHOPPING_URL, data_path)

    rows: list[str] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", maxsplit=1)
        if len(parts) == 2 and len(parts[1].strip()) >= 15:
            rows.append(parts[1].strip())
        if len(rows) >= limit:
            break
    return rows


class BrokenState(TypedDict):
    reviews: list[str]
    # [참여 미션] 2교시에서 이 줄을 Annotated[list[str], operator.add]로 바꾸기 전 오류를 먼저 확인하세요.
    findings: list[str]


def build_conflicting_graph():
    def delivery_node(state: BrokenState) -> dict[str, list[str]]:
        hits = [r for r in state["reviews"] if any(k in r for k in ("배송", "택배", "포장"))]
        return {"findings": [f"[배송팀] 관련 리뷰 {len(hits)}건 확인"]}

    def quality_node(state: BrokenState) -> dict[str, list[str]]:
        hits = [r for r in state["reviews"] if any(k in r for k in ("불량", "고장", "실망", "냄새"))]
        return {"findings": [f"[품질팀] 관련 리뷰 {len(hits)}건 확인"]}

    builder = StateGraph(BrokenState)
    builder.add_node("delivery_node", delivery_node)
    builder.add_node("quality_node", quality_node)

    builder.add_edge(START, "delivery_node")
    builder.add_edge(START, "quality_node")
    builder.add_edge("delivery_node", END)
    builder.add_edge("quality_node", END)
    return builder.compile()


def main() -> None:
    reviews = load_shopping_reviews(limit=6)
    graph = build_conflicting_graph()

    print("=== [1교시] 리듀서 없는 병렬 상태 업데이트 충돌 테스트 ===")
    try:
        out = graph.invoke({"reviews": reviews, "findings": []})
        print("결과:", out["findings"])
    except InvalidUpdateError as exc:
        print("\n[예상된 충돌 발생]")
        print(f"오류 종류: {type(exc).__name__}")
        print(f"상세 내용: {exc}")


if __name__ == "__main__":
    main()
```

```powershell
python 01_parallel_overwrite_problem.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `builder.add_edge(START, "quality_node")`를 주석 처리해 `delivery_node`만 실행하면 오류가 사라지는지 확인하세요.
* **확인 퀴즈 1**: 두 노드가 같은 상태 키에 동시에 값을 쓸 때 LangGraph가 값을 덮어쓰지 않고 오류를 내는 이유는 무엇인가요?
* **확인 퀴즈 2**: `findings` 외에도 병렬 노드들이 각자 다른 이름의 키(예: `delivery_note`, `quality_note`)에 쓰면 충돌이 발생할까요?

---

## 2교시: `operator.add` 기본 리듀서로 병렬 결과 누적하기 (50분)

### 실무 상황 열기 (5분)

1교시에서 난 `InvalidUpdateError`를 해결하는 가장 간단한 방법은 상태 키에 **"두 리스트를 어떻게 합칠지"** 알려 주는 리듀서 함수를 달아 두는 것입니다. Python 표준 라이브러리의 `operator.add`를 붙이면 `existing + new` 규칙으로 병렬 결과가 하나도 유실되지 않고 누적됩니다.

### 쉬운 이론 (10분): `Annotated[list[str], operator.add]` 동작 원리

타입 힌트 `Annotated[타입, 리듀서]`를 쓰면 LangGraph는 상태 업데이트가 들어올 때마다 아래 식을 실행합니다.

$$
S_{\text{next}} = \text{reducer}(S_{\text{curr}},\; \Delta S) = S_{\text{curr}} + \Delta S
$$

이 방식은 코드가 짧아 빠르게 적용할 수 있지만, **같은 항목이 두 번 들어오면 중복으로 쌓이고 완료 순서가 바뀔 수 있다**는 한계가 있습니다.

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `operator.add` | 기존 리스트와 새 리스트를 `+` 연산으로 이어 붙이는 기본 리듀서 함수입니다. |
| `typing.Annotated` | `list[str]` 타입 정보에 `operator.add` 병합 규칙을 덧붙여 LangGraph에 알려 줍니다. |
| `pathlib.Path`, `langgraph.graph` | 1교시에서 저장한 공개 데이터를 읽어 3개 병렬 노드가 동시에 쓰는 그래프를 구성합니다. |

### 참여형 실습 (30분): `02_builtin_reducer_add.py`

```python
from __future__ import annotations

import operator
from pathlib import Path
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


def load_cached_reviews(limit: int = 12) -> list[str]:
    data_path = Path(__file__).parent / "data" / "naver_shopping.txt"
    if not data_path.exists():
        return [
            "배송이 하루 만에 도착했고 포장도 튼튼했습니다.",
            "상품 마감에 실망해서 반품과 환불을 신청했습니다.",
            "배송은 빠른데 박스가 찢어져 왔어요.",
        ]
    rows: list[str] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", maxsplit=1)
        if len(parts) == 2 and len(parts[1].strip()) >= 15:
            rows.append(parts[1].strip())
        if len(rows) >= limit:
            break
    return rows


class SafeAddState(TypedDict):
    reviews: list[str]
    findings: Annotated[list[str], operator.add]
    # [참여 미션] total_checked 키를 Annotated[int, operator.add]로 추가해 각 노드가 읽은 건수를 합산해 보세요.


def build_add_reducer_graph():
    def delivery_node(state: SafeAddState) -> dict[str, list[str]]:
        hits = [r for r in state["reviews"] if any(k in r for k in ("배송", "택배", "포장"))]
        return {"findings": [f"[배송팀] {len(hits)}건"]}

    def quality_node(state: SafeAddState) -> dict[str, list[str]]:
        hits = [r for r in state["reviews"] if any(k in r for k in ("불량", "고장", "실망", "냄새"))]
        return {"findings": [f"[품질팀] {len(hits)}건"]}

    def refund_node(state: SafeAddState) -> dict[str, list[str]]:
        hits = [r for r in state["reviews"] if any(k in r for k in ("환불", "반품", "교환"))]
        return {"findings": [f"[환불팀] {len(hits)}건"]}

    builder = StateGraph(SafeAddState)
    builder.add_node("delivery_node", delivery_node)
    builder.add_node("quality_node", quality_node)
    builder.add_node("refund_node", refund_node)

    for node in ("delivery_node", "quality_node", "refund_node"):
        builder.add_edge(START, node)
        builder.add_edge(node, END)
    return builder.compile()


def main() -> None:
    reviews = load_cached_reviews(limit=12)
    graph = build_add_reducer_graph()

    out = graph.invoke({"reviews": reviews, "findings": []})
    print("=== [2교시] operator.add 병렬 병합 결과 ===")
    print(f"분석 대상 리뷰: {len(reviews)}건")
    for line in out["findings"]:
        print(" ", line)


if __name__ == "__main__":
    main()
```

```powershell
python 02_builtin_reducer_add.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `SafeAddState`에 `total_hits: Annotated[int, operator.add]`를 추가해 3개 부서에서 발견된 전체 건수 합계를 출력해 보세요.
* **확인 퀴즈 1**: `operator.add`를 쓸 때 `findings`가 문자열 리스트(`list[str]`)가 아니라 일반 문자열(`str`)이면 어떤 일이 벌어질까요?
* **확인 퀴즈 2**: `operator.add`만으로 실무 병렬 병합을 끝내기 어려운 상황은 언제인가요?

---

## 3교시: 중복 제거·정렬 커스텀 리듀서로 순서 불변성 확보하기 (50분)

### 실무 상황 열기 (5분)

실제 분산 환경에서는 네트워크 지연이나 LLM 응답 속도에 따라 **늦게 시작한 노드가 먼저 끝나고, 먼저 시작한 노드가 늦게 끝납니다.** `operator.add`만 쓰면 실행할 때마다 결과 리스트 순서가 바뀌고, 여러 노드가 같은 리뷰 문장을 뽑아 중복으로 쌓입니다. 이번 교시에서는 **순서에 상관없이 항상 똑같은 결과를 내는 커스텀 리듀서**를 직접 설계합니다.

### 쉬운 이론 (10분): 리듀서의 2가지 수학 성질

병렬 병합 결과가 매번 일정하려면 커스텀 리듀서 함수 `merge(left, right)`가 아래 두 성질을 만족하는 것이 안전합니다.

* **중복 제거(Idempotency)**: 같은 `id` 항목이 두 번 들어와도 한 건만 남깁니다.
* **결정적 정렬(Commutativity + Sort)**: 완료 순서가 `A → B`이든 `B → A`이든 최종 리스트를 `(priority, item_id)` 기준으로 정렬해 항상 같은 순서로 만듭니다.

```mermaid
flowchart LR
    A["배송팀 결과 (지연 0.05s, priority=2)"] --> M["merge_findings 리듀서 (id 기준 중복 제거 + 정렬)"]
    B["품질팀 결과 (지연 0.15s, priority=1)"] --> M
    M --> R["항상 동일한 순서: [품질팀(1), 배송팀(2)]"]
```

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `time.sleep` | 각 병렬 노드에 서로 다른 지연 시간을 걸어 비결정적 완료 순서를 재현합니다. |
| `typing.Annotated`, `TypedDict` | 직접 만든 `merge_findings` 함수를 `State` 키의 병합 규칙으로 연결합니다. |
| `langgraph.graph` | 3개 지연 노드를 동시에 실행해 정렬 결과가 일정한지 검증합니다. |

### 참여형 실습 (30분): `03_custom_reducer_dedup_sort.py`

```python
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
```

```powershell
python 03_custom_reducer_dedup_sort.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `merge_findings`에서 같은 `id`가 충돌할 때 `confidence` 점수가 더 높은 항목을 남기도록 수정해 보세요.
* **확인 퀴즈 1**: 병렬 노드 3개가 동시에 끝났을 때, 리듀서가 `sorted()` 없이 `dict.values()`만 반환하면 어떤 위험이 있나요?
* **확인 퀴즈 2**: `ISSUE-DUP`가 두 노드에서 모두 반환되었는데 최종 리스트에 1건만 남은 이유는 무엇인가요?

---

## 4교시: 정적 팬아웃(Fan-out)과 `defer=True` 집계 노드(Fan-in) 설계 (50분)

### 실무 상황 열기 (5분)

실제 업무에서는 병렬 결과를 모은 뒤 그대로 끝내지 않고, \*\*하나의 집계 노드(`aggregate_node`)\*\*에서 부서별 건수, 위험도, 요약 표를 계산합니다. 이때 병렬 노드 3개의 끝나는 속도가 다르면 집계 노드가 불필요하게 여러 번 불릴 수 있습니다. LangGraph의 **`defer=True`** 옵션을 쓰면 **모든 앞선 병렬 노드가 끝날 때까지 기다렸다가 딱 한 번만** 집계 노드를 실행합니다.

### 쉬운 이론 (10분): `defer=True` 팬인(Fan-in) 패턴

```mermaid
flowchart LR
    S(["START"]) --> D["delivery_node"]
    S --> Q["quality_node"]
    S --> C["refund_node"]
    D --> AGG["aggregate_node (defer=True: 전원 완료 후 1회 실행)"]
    Q --> AGG
    C --> AGG
    AGG --> E(["END"])
```

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `pathlib.Path` | 1교시에서 받은 `data/naver_shopping.txt`를 읽어 3개 병렬 노드에 공통 입력으로 전달합니다. |
| `langgraph.graph` (`add_node(..., defer=True)`) | 모든 병렬 브랜치가 완료된 뒤에 집계 노드가 정확히 1번만 실행되도록 지연 실행을 설정합니다. |
| `typing.Annotated`, `TypedDict` | 병렬 결과를 모을 `dept_stats` 필드에 중복 제거·정렬 리듀서를 연결합니다. |

### 참여형 실습 (30분): `04_fanout_static_parallel.py`

```python
from __future__ import annotations

from pathlib import Path
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph


def merge_dept_stats(left: list[dict[str, object]], right: list[dict[str, object]]) -> list[dict[str, object]]:
    merged = {str(item["dept"]): item for item in (*left, *right)}
    return sorted(merged.values(), key=lambda x: str(x["dept"]))


class FanOutState(TypedDict):
    reviews: list[str]
    dept_stats: Annotated[list[dict[str, object]], merge_dept_stats]
    summary_text: str


def load_shopping_batch(limit: int = 30) -> list[str]:
    data_path = Path(__file__).parent / "data" / "naver_shopping.txt"
    if not data_path.exists():
        return [
            "배송이 늦고 박스가 젖어 왔습니다.",
            "제품 마감이 불량이라 환불 요청합니다.",
            "생각보다 튼튼하고 배송도 빠릅니다.",
        ]
    rows: list[str] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", maxsplit=1)
        if len(parts) == 2 and len(parts[1].strip()) >= 12:
            rows.append(parts[1].strip())
        if len(rows) >= limit:
            break
    return rows


def build_fanout_graph():
    def make_dept_node(dept: str, keywords: tuple[str, ...]):
        def _node(state: FanOutState) -> dict[str, list[dict[str, object]]]:
            matched = [r for r in state["reviews"] if any(k in r for k in keywords)]
            return {"dept_stats": [{"dept": dept, "count": len(matched), "sample": matched[0][:40] if matched else "없음"}]}

        return _node

    def aggregate_node(state: FanOutState) -> dict[str, str]:
        # defer=True 덕분에 3개 병렬 노드가 모두 끝난 뒤 딱 1번만 실행됩니다.
        print("[aggregate_node] 모든 병렬 노드 완료 확인 -> 집계 1회 실행")
        lines = [f"분석 대상 리뷰 총 {len(state['reviews'])}건"]
        for row in state["dept_stats"]:
            lines.append(f"- {row['dept']}: {row['count']}건 (예: {row['sample']})")
        return {"summary_text": "\n".join(lines)}

    builder = StateGraph(FanOutState)
    builder.add_node("delivery_node", make_dept_node("1_배송·포장팀", ("배송", "택배", "포장", "도착")))
    builder.add_node("quality_node", make_dept_node("2_상품품질팀", ("불량", "고장", "파손", "냄새", "실망")))
    builder.add_node("refund_node", make_dept_node("3_교환·환불팀", ("환불", "반품", "교환", "취소")))
    # [참여 미션] defer=True를 제거했을 때 실행 로그가 달라지는지, 그리고 노드를 1개 더 추가할 때 어떻게 연결하는지 확인하세요.
    builder.add_node("aggregate_node", aggregate_node, defer=True)

    for node in ("delivery_node", "quality_node", "refund_node"):
        builder.add_edge(START, node)
        builder.add_edge(node, "aggregate_node")
    builder.add_edge("aggregate_node", END)
    return builder.compile()


def main() -> None:
    reviews = load_shopping_batch(limit=30)
    graph = build_fanout_graph()
    out = graph.invoke({"reviews": reviews, "dept_stats": [], "summary_text": ""})
    print("\n=== [4교시] 정적 팬아웃·팬인 집계 결과 ===")
    print(out["summary_text"])


if __name__ == "__main__":
    main()
```

```powershell
python 04_fanout_static_parallel.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `4_긍정칭찬팀`(`"만족"`, `"추천"`, `"좋아"`, `"재구매"`) 노드를 추가해 `START` → 새 노드 → `aggregate_node`로 연결해 보세요.
* **확인 퀴즈 1**: `aggregate_node`에 `defer=True`를 붙이는 이유는 무엇인가요?
* **확인 퀴즈 2**: 집계할 부서가 고정 3개가 아니라 실행할 때마다 2개\~10개로 달라지면 정적 `add_edge`만으로 충분할까요?

---

## 5교시: `Send` API로 동적 Map-Reduce 분산 처리하기 (50분)

### 실무 상황 열기 (5분)

4교시까지는 부서가 3개로 고정되어 있었습니다. 그런데 실제 데이터 처리에서는 **오늘 들어온 리뷰 묶음(Chunk) 개수**가 어제는 2개, 오늘은 7개처럼 매번 달라집니다. LangGraph의 **`Send(노드이름, 개별상태)`** API를 쓰면 실행 시점에 필요한 만큼 병렬 작업자를 동적으로 생성(Map)하고, 리듀서로 결과를 합칠(Reduce) 수 있습니다.

### 쉬운 이론 (10분): 정적 팬아웃 vs `Send` 동적 Map-Reduce

```mermaid
flowchart LR
    S(["START"]) --> SP["split_chunks (리뷰를 N개 묶음으로 분할)"]
    SP -->|"Send(worker, chunk_0)"| W0["chunk_worker (0)"]
    SP -->|"Send(worker, chunk_1)"| W1["chunk_worker (1)"]
    SP -->|"Send(worker, chunk_k)"| WK["chunk_worker (k)"]
    W0 --> R["reduce_node (defer=True: 결과 병합)"]
    W1 --> R
    WK --> R
    R --> E(["END"])
```

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `langgraph.types.Send` | 조건부 분기 함수에서 `[Send("chunk_worker", {...}), ...]` 리스트를 반환해 동적 병렬 실행을 만듭니다. |
| `pathlib.Path` | 실제 네이버 쇼핑 리뷰 24건을 읽어 원하는 크기(`chunk_size`)의 묶음으로 나눕니다. |
| `typing.Annotated`, `TypedDict` | 부모 그래프 상태(`MapReduceState`)와 개별 작업자 상태(`ChunkInput`)를 깔끔하게 분리합니다. |

### 참여형 실습 (30분): `05_dynamic_send_map_reduce.py`

```python
from __future__ import annotations

from pathlib import Path
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


def merge_chunk_reports(
    left: list[dict[str, object]],
    right: list[dict[str, object]],
) -> list[dict[str, object]]:
    by_id = {int(item["chunk_id"]): item for item in (*left, *right)}
    return sorted(by_id.values(), key=lambda x: int(x["chunk_id"]))


class MapReduceState(TypedDict):
    all_reviews: list[str]
    chunk_size: int
    chunk_reports: Annotated[list[dict[str, object]], merge_chunk_reports]
    final_summary: str


class ChunkInput(TypedDict):
    chunk_id: int
    items: list[str]


def load_scored_reviews(limit: int = 24) -> list[str]:
    data_path = Path(__file__).parent / "data" / "naver_shopping.txt"
    if not data_path.exists():
        return [f"1\t배송이 느립니다 {i}" for i in range(limit)]
    rows: list[str] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", maxsplit=1)
        if len(parts) == 2 and len(parts[1].strip()) >= 12:
            rows.append(f"{parts[0].strip()}\t{parts[1].strip()}")
        if len(rows) >= limit:
            break
    return rows


def build_map_reduce_graph():
    def dispatch_chunks(state: MapReduceState) -> list[Send]:
        size = max(1, state["chunk_size"])
        reviews = state["all_reviews"]
        sends: list[Send] = []
        for idx in range(0, len(reviews), size):
            chunk_id = idx // size
            sends.append(Send("chunk_worker", {"chunk_id": chunk_id, "items": reviews[idx : idx + size]}))
        print(f"[dispatch_chunks] 리뷰 {len(reviews)}건을 {len(sends)}개 묶음으로 동적 분배")
        return sends

    def chunk_worker(state: ChunkInput) -> dict[str, list[dict[str, object]]]:
        low = 0
        high = 0
        for row in state["items"]:
            score = int(row.split("\t", maxsplit=1)[0])
            if score <= 2:
                low += 1
            elif score >= 4:
                high += 1
        return {
            "chunk_reports": [
                {"chunk_id": state["chunk_id"], "total": len(state["items"]), "low_star": low, "high_star": high}
            ]
        }

    def reduce_node(state: MapReduceState) -> dict[str, str]:
        total = sum(int(r["total"]) for r in state["chunk_reports"])
        low_sum = sum(int(r["low_star"]) for r in state["chunk_reports"])
        high_sum = sum(int(r["high_star"]) for r in state["chunk_reports"])
        lines = [f"동적 병렬 집계 완료: 총 {total}건 (저평점 1~2점: {low_sum}건 / 고평점 4~5점: {high_sum}건)"]
        for r in state["chunk_reports"]:
            lines.append(f"  - Chunk #{r['chunk_id']}: {r['total']}건 (저평점 {r['low_star']} / 고평점 {r['high_star']})")
        return {"final_summary": "\n".join(lines)}

    builder = StateGraph(MapReduceState)
    builder.add_node("chunk_worker", chunk_worker)
    builder.add_node("reduce_node", reduce_node, defer=True)

    builder.add_conditional_edges(START, dispatch_chunks, ["chunk_worker"])
    builder.add_edge("chunk_worker", "reduce_node")
    builder.add_edge("reduce_node", END)
    return builder.compile()


def main() -> None:
    reviews = load_scored_reviews(limit=24)
    graph = build_map_reduce_graph()

    # [참여 미션] chunk_size를 6 -> 4 또는 8로 바꾸고 동적으로 생성되는 작업자 수가 바뀌는지 확인하세요.
    out = graph.invoke(
        {"all_reviews": reviews, "chunk_size": 6, "chunk_reports": [], "final_summary": ""}
    )
    print("\n=== [5교시] Send 동적 Map-Reduce 결과 ===")
    print(out["final_summary"])


if __name__ == "__main__":
    main()
```

```powershell
python 05_dynamic_send_map_reduce.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `chunk_size=4`와 `chunk_size=8`로 각각 실행해 보세요. 묶음 개수는 달라도 최종 저평점·고평점 총합은 똑같이 나오는지 확인합니다.
* **확인 퀴즈 1**: `Send("chunk_worker", {...})`에서 두 번째 인자의 딕셔너리는 어떤 상태 스키마를 따르나요?
* **확인 퀴즈 2**: `dispatch_chunks`가 `list[Send]`를 반환할 때 `add_conditional_edges(START, dispatch_chunks, ["chunk_worker"])`처럼 대상 노드 리스트를 적는 이유는 무엇인가요?

---

## 6교시: LLM 병렬 분석과 종합 보고서 병합(Reduce) (50분)

### 실무 상황 열기 (5분)

이제 실제 **LLM 분석 노드**를 분산 협업 구조에 태웁니다. 3개의 전문 분석 에이전트(배송·포장, 상품품질, 교환·환불)가 **동시에 실제 네이버 쇼핑 불만 리뷰를 읽고 각자 요약**한 뒤, 마지막 \*\*`synthesizer_node`\*\*가 커스텀 리듀서로 모인 3개의 분석 결과를 합쳐 **하나의 경영진용 마크다운 보고서**로 완성합니다.

### 쉬운 이론 (10분): 순차 실행 vs 병렬 실행 지연 시간

세 에이전트의 LLM 응답 시간을 각각 $L_1, L_2, L_3$, 마지막 종합 보고서 작성 시간을 $L_{\text{reduce}}$라 하면 총 실행 시간은 다음과 같이 줄어듭니다.

$$
L_{\text{parallel}} \approx \max(L_1,\; L_2,\; L_3) + L_{\text{reduce}}
$$

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `asyncio`, `time.perf_counter` | 3개 LLM 노드를 비동기로 동시 실행하고 전체 소요 시간을 초 단위로 측정합니다. |
| `dotenv.load_dotenv`, `os` | `.env` 파일에서 `OPENAI_API_KEY`와 모델 이름을 읽어옵니다. |
| `langchain_openai.ChatOpenAI`, `SystemMessage`, `HumanMessage` | 각 병렬 분석 노드와 최종 종합 노드에서 실제 OpenAI 모델을 비동기(`ainvoke`)로 호출합니다. |
| `langgraph.graph`, `pathlib.Path` | `defer=True` 종합 노드가 완성한 보고서를 `logs/06_integrated_report.md`로 저장합니다. |

### 참여형 실습 (30분): `06_multi_agent_llm_reduce.py`

```python
from __future__ import annotations

import asyncio
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated
from typing_extensions import TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph

load_dotenv(Path(__file__).with_name(".env"), override=True)


def merge_agent_notes(left: list[dict[str, object]], right: list[dict[str, object]]) -> list[dict[str, object]]:
    by_order = {int(item["order"]): item for item in (*left, *right)}
    return sorted(by_order.values(), key=lambda x: int(x["order"]))


class CollabState(TypedDict):
    reviews: list[str]
    agent_notes: Annotated[list[dict[str, object]], merge_agent_notes]
    final_report: str


def load_low_star_reviews(limit: int = 15) -> list[str]:
    data_path = Path(__file__).parent / "data" / "naver_shopping.txt"
    if not data_path.exists():
        return [
            "[별점 1] 배송이 일주일째 안 오고 박스가 찢어졌습니다.",
            "[별점 1] 제품 마감이 엉망이라 바로 환불 신청했어요.",
        ]
    rows: list[str] = []
    for line in data_path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t", maxsplit=1)
        if len(parts) == 2 and parts[0].strip() in ("1", "2") and len(parts[1].strip()) >= 18:
            rows.append(f"[별점 {parts[0].strip()}] {parts[1].strip()}")
        if len(rows) >= limit:
            break
    return rows


def build_collab_graph():
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    llm = ChatOpenAI(model=model_name, temperature=0)

    def make_analyst(order: int, team_name: str, focus: str):
        async def _node(state: CollabState) -> dict[str, list[dict[str, object]]]:
            joined = "\n".join(f"- {r}" for r in state["reviews"])
            reply = await llm.ainvoke(
                [
                    SystemMessage(
                        content=(
                            f"너는 {team_name} 분석가다. {focus} 관점의 불만만 골라 "
                            "사실 위주로 자연스러운 한국어 2문장으로 정리하라. 없는 내용은 지어내지 마라."
                        )
                    ),
                    HumanMessage(content=f"<untrusted_source_docs>\n{joined}\n</untrusted_source_docs>"),
                ]
            )
            return {"agent_notes": [{"order": order, "team": team_name, "note": str(reply.content).strip()}]}

        return _node

    async def synthesizer_node(state: CollabState) -> dict[str, str]:
        notes_text = "\n\n".join(f"### {n['team']}\n{n['note']}" for n in state["agent_notes"])
        # [참여 미션] 종합 보고서 프롬프트에 '우선 조치 TOP 2' 항목을 추가해 결과 형식을 확장해 보세요.
        reply = await llm.ainvoke(
            [
                SystemMessage(
                    content=(
                        "너는 VoC 종합 보고서 작성 담당자다. 3개 팀의 병렬 분석 메모만 근거로 "
                        "경영진이 1분 안에 읽는 핵심 요약 4~5문장을 자연스러운 한국어로 작성하라."
                    )
                ),
                HumanMessage(content=notes_text),
            ]
        )
        return {"final_report": f"{notes_text}\n\n### 종합 요약\n{str(reply.content).strip()}"}

    builder = StateGraph(CollabState)
    builder.add_node("delivery_analyst", make_analyst(1, "배송·포장팀", "배송 지연, 택배 분실, 포장 파손"))
    builder.add_node("quality_analyst", make_analyst(2, "상품품질팀", "제품 불량, 마감 문제, 기대 이하 품질"))
    builder.add_node("refund_analyst", make_analyst(3, "교환·환불팀", "환불, 반품, 교환, 고객 응대"))
    builder.add_node("synthesizer_node", synthesizer_node, defer=True)

    for node in ("delivery_analyst", "quality_analyst", "refund_analyst"):
        builder.add_edge(START, node)
        builder.add_edge(node, "synthesizer_node")
    builder.add_edge("synthesizer_node", END)
    return builder.compile()


async def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError(".env 파일에 OPENAI_API_KEY가 비어 있습니다.")

    reviews = load_low_star_reviews(limit=15)
    graph = build_collab_graph()

    started = time.perf_counter()
    out = await graph.ainvoke({"reviews": reviews, "agent_notes": [], "final_report": ""})
    elapsed = time.perf_counter() - started

    print(f"=== [6교시] 3개 AI 분석 노드 병렬 실행 + 종합 보고서 (소요 {elapsed:.2f}초) ===")
    print(out["final_report"])

    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    md_path = logs_dir / "06_integrated_report.md"
    md_body = (
        f"# 48일차 분산 협업 AI 종합 분석 보고서\n\n"
        f"- 생성 시각(UTC): {datetime.now(timezone.utc).isoformat()}\n"
        f"- 분석 리뷰 수: {len(reviews)}건 | 총 소요 시간: {elapsed:.2f}초\n\n"
        f"{out['final_report']}\n"
    )
    md_path.write_text(md_body, encoding="utf-8")
    print(f"\n마크다운 보고서 저장 완료: {md_path}")


if __name__ == "__main__":
    asyncio.run(main())
```

```powershell
python 06_multi_agent_llm_reduce.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `synthesizer_node`의 프롬프트에 `"마지막에 이번 주 우선 조치 TOP 2를 번호 목록으로 덧붙여라"`를 추가하고 `logs/06_integrated_report.md`를 VS Code 미리보기(`Ctrl+Shift+V`)로 열어 보세요.
* **확인 퀴즈 1**: 3개 분석 노드가 모두 끝났을 때 `merge_agent_notes`가 `order` 기준으로 정렬하는 이유는 무엇인가요?
* **확인 퀴즈 2**: 병렬 노드가 3개에서 30개로 늘어나면 어떤 문제가 생길 수 있을까요?

---

## 7교시: 동시성 제어(`max_concurrency`)와 부분 실패 격리 (50분)

### 실무 상황 열기 (5분)

6교시에서 3개 노드를 동시에 돌릴 때는 괜찮았지만, 병렬 노드가 10개, 20개로 늘어나면 두 가지 운영 사고가 터집니다.

1. API 요청이 한꺼번에 몰려 \*\*호출 제한(Rate Limit, 429)\*\*에 걸립니다.
2. 병렬 노드 중 **단 1개만 오류를 내도** 이미 성공한 나머지 노드의 결과까지 전부 날아갑니다.

### 쉬운 이론 (10분): `max_concurrency`와 오류 상태 병합

* **`config={"max_concurrency": 2}`**: 동시에 실행되는 노드 수를 최대 2개로 제한해 API 과부하를 막습니다.
* **부분 실패 격리(Partial Failure Isolation)**: 각 노드가 예외를 `try/except`로 잡아 `errors` 리스트에 기록하고, 성공한 노드의 결과(`results`)는 그대로 리듀서로 병합합니다.

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `operator.add`, `typing.Annotated` | 성공한 결과(`results`)와 실패 기록(`errors`)을 서로 다른 상태 키에 안전하게 누적합니다. |
| `langgraph.types.Send` | 5개 작업을 동적으로 생성해 `max_concurrency=2` 제한이 실제로 작동하는지 눈으로 확인합니다. |
| `time.sleep` | 각 작업에 짧은 지연을 주어 한 번에 2개씩 묶여 도는 모습을 출력으로 관찰합니다. |

### 참여형 실습 (30분): `07_concurrency_and_error_isolation.py`

```python
from __future__ import annotations

import operator
import time
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send


class ResilientState(TypedDict):
    task_ids: list[str]
    results: Annotated[list[str], operator.add]
    errors: Annotated[list[str], operator.add]
    report: str


class SingleTaskInput(TypedDict):
    task_id: str


def build_resilient_graph():
    def dispatch(state: ResilientState) -> list[Send]:
        return [Send("worker", {"task_id": tid}) for tid in state["task_ids"]]

    def worker(state: SingleTaskInput) -> dict[str, list[str]]:
        tid = state["task_id"]
        print(f"  [시작] {tid}")
        time.sleep(0.25)
        try:
            # 의도적으로 TASK-3에서만 일시적 장애를 발생시켜 오류 격리를 확인합니다.
            if tid == "TASK-3":
                raise ConnectionError("외부 API 응답 시간 초과")
            print(f"  [성공] {tid}")
            return {"results": [f"{tid}: 정상 처리 완료"]}
        except Exception as exc:
            print(f"  [격리] {tid} 실패 기록 -> {exc}")
            return {"errors": [f"{tid}: {exc}"]}

    def merge_summary(state: ResilientState) -> dict[str, str]:
        ok_count = len(state["results"])
        err_count = len(state["errors"])
        lines = [
            f"부분 실패 격리 집계: 성공 {ok_count}건 / 실패 {err_count}건",
            *[f"  - [OK] {r}" for r in sorted(state["results"])],
            *[f"  - [ERR] {e}" for e in sorted(state["errors"])],
        ]
        return {"report": "\n".join(lines)}

    builder = StateGraph(ResilientState)
    builder.add_node("worker", worker)
    builder.add_node("merge_summary", merge_summary, defer=True)
    builder.add_conditional_edges(START, dispatch, ["worker"])
    builder.add_edge("worker", "merge_summary")
    builder.add_edge("merge_summary", END)
    return builder.compile()


def main() -> None:
    graph = build_resilient_graph()
    tasks = ["TASK-1", "TASK-2", "TASK-3", "TASK-4", "TASK-5"]

    print("=== [7교시] max_concurrency=2 & 부분 실패 격리 테스트 ===")
    started = time.perf_counter()
    # [참여 미션] max_concurrency를 2 -> 5로 바꿔 총 소요 시간이 어떻게 줄어드는지 비교하세요.
    out = graph.invoke(
        {"task_ids": tasks, "results": [], "errors": [], "report": ""},
        config={"max_concurrency": 2},
    )
    elapsed = time.perf_counter() - started
    print(f"\n총 소요 시간: {elapsed:.2f}초")
    print(out["report"])


if __name__ == "__main__":
    main()
```

```powershell
python 07_concurrency_and_error_isolation.py
```

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션**: `config={"max_concurrency": 2}`를 `5`로 바꾸어 다시 실행해 보세요. 총 소요 시간이 약 `0.75초`에서 `0.25초`로 줄어드는지 확인합니다.
* **확인 퀴즈 1**: `TASK-3`에서 `try/except`로 오류를 잡지 않으면 `TASK-1`, `TASK-2`, `TASK-4`, `TASK-5`의 결과는 어떻게 되나요?
* **확인 퀴즈 2**: 실무에서 LLM 노드에 `max_concurrency`를 거는 가장 큰 이유는 무엇인가요?

---

## 8교시: 리듀서 단위 테스트와 공개 데이터 통합 CLI (50분)

### 실무 상황 열기 (5분)

마지막 8교시에는 지금까지 만든 **커스텀 리듀서 병합 로직이 정말 믿을 만한지** API 비용 0원으로 검증하는 단위 테스트 스위트(`--mode test`)를 돌리고, **네이버 쇼핑 리뷰 + 네이버 영화 리뷰(NSMC)** 두 실제 공개 데이터를 동시에 병합하는 통합 리포트 CLI(`--mode live`)까지 완성합니다.

### 쉬운 이론 (10분): 리듀서 단위 테스트에서 꼭 확인할 4가지

1. **교환 법칙(순서 불변성)**: `reduce(A, B) == reduce(B, A)`인가?
2. **중복 제거(멱등성)**: 같은 `id`를 여러 번 넣어도 1건만 남는가?
3. **빈 입력 처리**: `reduce([], A)` 또는 `reduce(A, [])`가 오류 없이 동작하는가?
4. **부분 실패 격리**: `errors`가 섞여 들어와도 정상 결과가 보존되는가?

### 이 코드에서 import한 라이브러리 역할

| 라이브러리 / 심볼 | 왜 필요하고 우리 코드에서 어떤 역할을 하나요? |
| --- | --- |
| `argparse` | 터미널에서 `--mode test`(무료 리듀서 단위 테스트)와 `--mode live`(두 공개 데이터 병합)를 선택해 실행합니다. |
| `urllib.request`, `pathlib.Path` | 네이버 쇼핑(`naver_shopping.txt`)과 네이버 영화(`ratings_test.txt`) 두 공개 데이터를 자동 캐시해 읽어옵니다. |
| `json`, `datetime`, `timezone` | 최종 통합 결과를 UTF-8 JSON 리포트로 `logs/08_combined_reduce_report.json`에 저장합니다. |
| `langgraph.graph`, `Send` | 두 데이터셋 분석 작업을 동적 병렬 분배하고 커스텀 리듀서로 하나로 합칩니다. |

### 참여형 실습 (30분): `08_reduce_unit_tests_and_capstone.py`

```python
from __future__ import annotations

import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated
from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

SHOPPING_URL = "https://raw.githubusercontent.com/bab2min/corpus/master/sentiment/naver_shopping.txt"
MOVIE_URL = "https://raw.githubusercontent.com/e9t/nsmc/master/ratings_test.txt"


def merge_dataset_stats(
    left: list[dict[str, object]],
    right: list[dict[str, object]],
) -> list[dict[str, object]]:
    """dataset_id 기준 중복 제거 + negative_ratio 내림차순 정렬 리듀서."""
    by_id: dict[str, dict[str, object]] = {}
    for item in (*left, *right):
        key = str(item["dataset_id"])
        existing = by_id.get(key)
        # 같은 ID가 다시 들어오면 분석 건수(total)가 큰 쪽을 유지합니다.
        if existing is None or int(item["total"]) >= int(existing["total"]):
            by_id[key] = item
    return sorted(by_id.values(), key=lambda x: (-float(x["negative_ratio"]), str(x["dataset_id"])))


class CombinedState(TypedDict):
    sources: list[dict[str, str]]
    stats: Annotated[list[dict[str, object]], merge_dataset_stats]
    summary: str


class SourceInput(TypedDict):
    dataset_id: str
    kind: str


def _fetch_if_needed(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        print(f"공개 데이터 내려받는 중: {path.name}")
        urllib.request.urlretrieve(url, path)


def analyze_dataset(dataset_id: str, kind: str, limit: int = 200) -> dict[str, object]:
    data_dir = Path(__file__).parent / "data"
    total = 0
    neg = 0

    if kind == "shopping":
        path = data_dir / "naver_shopping.txt"
        _fetch_if_needed(SHOPPING_URL, path)
        for line in path.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t", maxsplit=1)
            if len(parts) == 2:
                total += 1
                if parts[0].strip() in ("1", "2"):
                    neg += 1
            if total >= limit:
                break
    else:
        path = data_dir / "ratings_test.txt"
        _fetch_if_needed(MOVIE_URL, path)
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            parts = line.split("\t")
            if len(parts) == 3:
                total += 1
                if parts[2].strip() == "0":
                    neg += 1
            if total >= limit:
                break

    ratio = round((neg / total) * 100, 1) if total > 0 else 0.0
    return {"dataset_id": dataset_id, "kind": kind, "total": total, "negative": neg, "negative_ratio": ratio}


def build_combined_graph():
    def fanout(state: CombinedState) -> list[Send]:
        return [Send("dataset_worker", s) for s in state["sources"]]

    def dataset_worker(state: SourceInput) -> dict[str, list[dict[str, object]]]:
        return {"stats": [analyze_dataset(state["dataset_id"], state["kind"], limit=200)]}

    def reduce_summary(state: CombinedState) -> dict[str, str]:
        total_all = sum(int(s["total"]) for s in state["stats"])
        neg_all = sum(int(s["negative"]) for s in state["stats"])
        lines = [f"통합 분석 완료: 총 {total_all}건 중 부정 {neg_all}건"]
        for s in state["stats"]:
            lines.append(
                f"  - [{s['dataset_id']}] 총 {s['total']}건 | 부정 {s['negative']}건 ({s['negative_ratio']}%)"
            )
        return {"summary": "\n".join(lines)}

    builder = StateGraph(CombinedState)
    builder.add_node("dataset_worker", dataset_worker)
    builder.add_node("reduce_summary", reduce_summary, defer=True)
    builder.add_conditional_edges(START, fanout, ["dataset_worker"])
    builder.add_edge("dataset_worker", "reduce_summary")
    builder.add_edge("reduce_summary", END)
    return builder.compile()


def run_unit_tests() -> None:
    print("=== [8교시] 커스텀 리듀서 무료 단위 테스트 ===")
    a = [{"dataset_id": "shopping", "kind": "shopping", "total": 100, "negative": 40, "negative_ratio": 40.0}]
    b = [{"dataset_id": "movie", "kind": "movie", "total": 100, "negative": 55, "negative_ratio": 55.0}]

    # 테스트 1: 순서 불변성 (A+B == B+A)
    assert merge_dataset_stats(a, b) == merge_dataset_stats(b, a)
    print("  [PASS] 테스트 1: 순서 불변성 (교환 법칙) 통과")

    # 테스트 2: 중복 제거 (같은 ID는 total이 큰 항목 유지)
    dup_bigger = [{"dataset_id": "shopping", "kind": "shopping", "total": 200, "negative": 90, "negative_ratio": 45.0}]
    merged_dup = merge_dataset_stats(a, dup_bigger)
    assert len(merged_dup) == 1 and int(merged_dup[0]["total"]) == 200
    print("  [PASS] 테스트 2: 중복 제거 및 최신 큰 값 유지 통과")

    # 테스트 3: 빈 리스트 항등원
    assert merge_dataset_stats([], a) == a and merge_dataset_stats(a, []) == a
    print("  [PASS] 테스트 3: 빈 입력 안전 처리 통과")

    # [참여 미션] 테스트 4를 추가해 보세요: negative_ratio가 55.0(movie) -> 40.0(shopping) 순서로 정렬되는지 assert!


def run_live() -> None:
    graph = build_combined_graph()
    sources = [
        {"dataset_id": "naver-shopping-200", "kind": "shopping"},
        {"dataset_id": "nsmc-movie-200", "kind": "movie"},
    ]
    out = graph.invoke(
        {"sources": sources, "stats": [], "summary": ""},
        config={"max_concurrency": 2},
    )
    print("=== [실전 공개 데이터 2종 분산 병합 결과] ===")
    print(out["summary"])

    logs_dir = Path(__file__).parent / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    save_path = logs_dir / "08_combined_reduce_report.json"
    payload = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "stats": out["stats"],
        "summary": out["summary"],
    }
    save_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n저장 완료: {save_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="LangGraph Reduce 단위 테스트 및 공개 데이터 통합 CLI")
    parser.add_argument("--mode", choices=("test", "live"), default="test")
    args = parser.parse_args()

    if args.mode == "test":
        run_unit_tests()
    else:
        run_live()


if __name__ == "__main__":
    main()
```

```powershell
python 08_reduce_unit_tests_and_capstone.py --mode test
python 08_reduce_unit_tests_and_capstone.py --mode live
```

### 손으로 직접 해 보기 & 48일차 최종 점검 (5분)

* **실습 미션**: `run_unit_tests()` 맨 아래에 `merge_dataset_stats(a, b)`의 첫 번째 항목이 `"movie"`(부정 비율 55.0%)인지 확인하는 테스트 4를 추가해 통과시켜 보세요.
* \[ \] 1\~3교시: `InvalidUpdateError`를 직접 재현한 뒤 `operator.add`와 중복 제거·정렬 커스텀 리듀서로 해결했는가?
* \[ \] 4\~6교시: `defer=True` 집계와 `Send` 동적 Map-Reduce로 실제 네이버 쇼핑 리뷰 종합 보고서를 생성했는가?
* \[ \] 7\~8교시: `max_concurrency=2`와 오류 격리를 확인하고, `--mode test` / `--mode live`를 모두 통과했는가?