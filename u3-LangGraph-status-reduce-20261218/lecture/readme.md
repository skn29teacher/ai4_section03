# 48일차(1\~8교시) 교안: 분산 협업 노드 설계와 LangGraph 상태(State) 공유·병합(Reduce)

[전체 흐름](#lesson-0) · [1교시](#lesson-1) · [2교시](#lesson-2) · [3교시](#lesson-3) · [4교시](#lesson-4) · [5교시](#lesson-5) · [6교시](#lesson-6) · [7교시](#lesson-7) · [8교시](#lesson-8) · [그림 모아보기](images/README.md)

<a id="lesson-0"></a>

## 0. 오늘 수업 안내: 무엇을 배우고 어떤 흐름으로 진행할까요?

2026-12-18(48일차) 하루 8교시(각 50분) 과정에서는 **실제 네이버 쇼핑 고객 리뷰(20만 건)** 와 **네이버 영화 리뷰(NSMC)** 공개 데이터를 여러 분석 노드에 동시에 나누어 처리한 뒤, **LangGraph 상태(State) 공유와 리듀서(Reducer) 병합 로직** 으로 결과를 안전하게 하나로 합치는 분산 협업 구조를 완성합니다.

### 오늘 수업이 끝나면 할 수 있는 것

* 병렬 노드가 같은 상태 키를 동시에 갱신할 때 충돌(`InvalidUpdateError`)이 나는 이유를 이해하고, `Annotated[..., reducer]`로 안전하게 병합할 수 있습니다.
* 완료 순서가 매번 달라져도 결과가 일정하도록 중복 제거와 정렬을 지원하는 커스텀 리듀서를 설계할 수 있습니다.
* LangGraph `Send` API로 실행 시점 데이터 크기에 맞춰 병렬 노드를 동적으로 생성(Map)하고, `defer=True` 집계 노드(Reduce)에서 종합 보고서를 만들 수 있습니다.
* `max_concurrency`로 동시 실행 수를 조절하고, 일부 노드 실패 시에도 나머지 결과를 살리는 오류 격리 패턴과 API 비용 0원 리듀서 단위 테스트를 작성할 수 있습니다.

### 1\~8교시 전체 수업 흐름

#### 웹툰 · 한 리뷰를 여러 팀이 읽는 이유

![두 팀의 기록이 충돌한 뒤 중복을 정리하고 병렬로 분석해 통합 결과를 검증하는 네 장면](images/webtoon/00-overview.png)

**“배송이 늦고 상품도 불량이라 환불하고 싶어요.”** 이 리뷰 한 건에서 배송팀은 지연을, 품질팀은 불량을, 환불팀은 환불 요청을 발견합니다. 세 팀이 모두 자기 일을 마쳐도 어느 한 팀의 기록만 남으면 고객이 겪은 일을 온전히 파악하기 어렵습니다.

웹툰은 **왼쪽 위 → 오른쪽 위 → 왼쪽 아래 → 오른쪽 아래** 순서로 읽습니다. 장바구니와 영화 아이콘은 마지막 실습에서 비교할 두 데이터입니다. 팀원은 분석을 수행하는 **노드** , 함께 보는 기록은 **상태(State)** , 여러 쪽지를 한 목록으로 모으는 규칙은 **리듀서(Reducer)** 에 해당합니다.

* **①~②** 같은 칸에 결과가 몰리면서 충돌합니다. 우선 모든 메모를 이어 붙이고, 같은 문제를 두 번 기록한 경우에는 ID를 확인해 하나만 남깁니다.
* **③~④** 분석을 여러 작업으로 나누고, 결과가 모이면 보고서를 만듭니다. 마지막에는 일부 작업이 실패했을 때 남는 기록을 살펴보고, 쇼핑·영화 리뷰에 병합 규칙을 적용합니다.

#### 아키텍처 · 수업 순서와 프로그램 실행 순서

![1~4교시는 상태 충돌과 병합을 다루고 5~8교시는 작업 분배와 보고서 작성 및 검증을 다루는 수업 지도](images/architecture/00-overview.png)

**파란색 윗줄은 왼쪽에서 오른쪽으로** 읽습니다. 1교시에는 충돌을 일부러 만들고, 2교시에는 리스트를 연결합니다. 3교시에는 무엇을 중복으로 볼지 정하고, 4교시에는 세 팀의 결과가 모였을 때 집계표를 만듭니다.

**초록색 아랫줄은 오른쪽에서 왼쪽으로** 읽습니다. 5교시에는 입력량에 따라 작업 수를 바꾸고, 6교시에는 세 AI 분석가의 메모로 보고서를 씁니다. 7교시에는 동시 실행 수와 오류를 관리하고, 8교시에는 리듀서를 시험한 뒤 공개 데이터 두 종류를 비교합니다.

맨 아래 남색 띠는 프로그램의 실행 흐름입니다. 화살표가 갈라질 때는 **각 노드가 무엇을 받는지** , 다시 모일 때는 **어떤 키에 어떤 규칙으로 값을 합치는지** 확인하세요.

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

* **네이버 쇼핑 고객 리뷰 (`bab2min/corpus`)** : `https://raw.githubusercontent.com/bab2min/corpus/master/sentiment/naver_shopping.txt`
* **네이버 영화 리뷰 (`e9t/nsmc`)** : `https://raw.githubusercontent.com/e9t/nsmc/master/ratings_test.txt`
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

<a id="lesson-1"></a>

## 1교시: 병렬 노드 실행과 상태(State) 덮어쓰기 충돌 재현 (50분)

### 실무 상황 열기 (5분)

쇼핑몰 VoC 분석 시스템에서 **배송팀 노드** 와 **품질팀 노드** 가 동시에 실제 네이버 쇼핑 리뷰를 읽고 `findings` 리스트에 결과를 적으려고 합니다. 순차로 돌리면 잘 작동하던 코드가 병렬로 바꾸는 순간 오류를 내며 멈춥니다. 리듀서가 빠졌을 때 LangGraph가 어떤 오류로 우리를 막아 주는지 직접 확인합니다.

#### 웹툰 · 두 팀이 한꺼번에 보고하면 왜 멈출까요?

![같은 쇼핑 리뷰를 읽은 배송팀과 품질팀이 한 칸에 서로 다른 결과를 써서 충돌하는 장면](images/webtoon/01-state-conflict.png)

**①~②** 두 분석가 위의 트럭과 깨진 상자는 두 팀이 찾는 단서입니다. 두 팀 모두 쇼핑 리뷰 여섯 건을 읽습니다. 예를 들어 “배송은 빨랐지만 상품이 불량이에요”에는 ‘배송’과 ‘불량’이 모두 있으므로 두 팀의 검색 조건에 각각 걸립니다.

**③~④** 아래 왼쪽 컷에서 불꽃이 튄 투입구가 결과를 보관하는 `findings`입니다. 각 팀은 자기 결과를 하나씩 보냈지만, 한 실행 단계에서 이 칸에 도착한 값은 두 개입니다. 어느 방식으로 합칠지 정해 두지 않아 갱신이 멈춥니다.

### 쉬운 이론 (10분): 왜 병렬 노드에서 충돌이 날까요?

리듀서를 지정하지 않은 일반 `State` 필드는 **"마지막에 들어온 값으로 덮어쓰기"** 가 기본 동작입니다. 두 노드가 같은 단계(Superstep)에서 동시에 값을 쓰면 누가 먼저이고 누가 나중인지 정할 수 없기 때문에, LangGraph는 조용히 데이터를 잃어버리는 대신 **`InvalidUpdateError`** 를 발생시킵니다.

#### 아키텍처 · 빨간 화살표가 만나는 지점에서 충돌합니다

![같은 단계에서 두 개의 findings 갱신이 들어와 병합 규칙이 없는 필드에서 InvalidUpdateError가 발생하는 구조](images/architecture/01-state-conflict.png)

왼쪽의 `reviews`는 두 노드가 함께 읽는 입력입니다. 오른쪽의 `findings`는 두 노드가 결과를 쓰는 출력입니다. 둘 다 리스트지만 **리스트라는 타입만으로는 두 값을 어떻게 합칠지 정해지지 않습니다.** 

가령 배송팀이 `["배송 2건"]`, 품질팀이 `["품질 1건"]`을 반환하면 같은 단계에 두 번의 갱신이 들어옵니다. 이때 실습 코드의 `except InvalidUpdateError`가 실행되어 **[예상된 충돌 발생]** 이 출력됩니다. 품질팀으로 가는 시작 경로를 잠시 끊으면 갱신이 한 번만 들어오므로 두 경우를 비교할 수 있습니다.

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

#### 실제 실행 결과 · 같은 칸에 두 값이 도착했습니다

```text
=== [1교시] 리듀서 없는 병렬 상태 업데이트 충돌 테스트 ===

[예상된 충돌 발생]
오류 종류: InvalidUpdateError
상세 내용: At key 'findings': Can receive only one value per step. Use an Annotated key to handle multiple values.
For troubleshooting, visit: https://docs.langchain.com/oss/python/langgraph/errors/INVALID_CONCURRENT_GRAPH_UPDATE
```

**이 실습은 `InvalidUpdateError`가 보이면 충돌을 재현한 것입니다.** 오류 메시지의 `At key 'findings'`는 문제가 생긴 위치이고, `one value per step`은 현재 설정에서 한 단계에 한 번의 갱신만 받을 수 있다는 뜻입니다.

배송팀과 품질팀은 같은 리뷰 6건을 함께 읽었습니다. 문제는 두 팀이 각자 만든 리스트를 같은 단계에 `findings`로 보낼 때 생깁니다. 두 리스트를 합칠 규칙이 없어 LangGraph가 갱신을 멈췄고, 코드의 `except`가 그 이유를 출력했습니다. 다음 실습에서는 두 팀의 결과를 모두 남길 방법을 적용합니다.

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `builder.add_edge(START, "quality_node")`를 주석 처리해 `delivery_node`만 실행하면 오류가 사라지는지 확인하세요.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 배송팀만 실행하기</summary>

**수정 위치** — `01_parallel_overwrite_problem.py`의 `build_conflicting_graph()`에서 시작 경로 두 줄을 다음과 같이 설정합니다. 품질팀 노드의 등록과 종료 경로는 그대로 둡니다.

```python
    builder.add_edge(START, "delivery_node")
    # builder.add_edge(START, "quality_node")
```

**미션 실행 결과** 

```text
=== [1교시] 리듀서 없는 병렬 상태 업데이트 충돌 테스트 ===
결과: ['[배송팀] 관련 리뷰 3건 확인']
```

입력 리뷰 6건 중 배송팀 키워드에 맞는 리뷰가 3건입니다. 배송팀만 실행되므로 `findings`에는 **리스트 한 개** 가 도착합니다. 덕분에 병합 규칙이 없어도 이번 실행은 완료됩니다. 두 팀을 모두 실행하면서 결과를 보존하는 방법은 2교시에서 확인할 수 있습니다.

</details>

* **확인 퀴즈 1** : 두 노드가 같은 상태 키에 동시에 값을 쓸 때 LangGraph가 값을 덮어쓰지 않고 오류를 내는 이유는 무엇인가요?
* **확인 퀴즈 2** : `findings` 외에도 병렬 노드들이 각자 다른 이름의 키(예: `delivery_note`, `quality_note`)에 쓰면 충돌이 발생할까요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **같은 단계에 들어온 두 값을 어떻게 합칠지 정해지지 않았기 때문입니다.** 예를 들어 `findings`에 배송팀과 품질팀이 각각 한 줄을 보냈을 때 한쪽을 덮어쓰면 다른 팀의 분석이 사라집니다. 병합 규칙이 없는 키에는 한 단계에 값 하나만 허용하므로 LangGraph가 `InvalidUpdateError`로 충돌을 알려 줍니다.

**퀴즈 2** — **각자 다른 키에 한 번씩 쓰면 충돌하지 않습니다.** `State`에 `delivery_note`와 `quality_note`를 따로 선언하고 배송팀과 품질팀이 자기 키만 갱신하면 두 값 모두 보존됩니다. 이후 한 목록이 필요하면 집계 노드가 두 키를 읽어 합치면 됩니다.

</details>

---

<a id="lesson-2"></a>

## 2교시: `operator.add` 기본 리듀서로 병렬 결과 누적하기 (50분)

### 실무 상황 열기 (5분)

1교시에서 난 `InvalidUpdateError`를 해결하는 가장 간단한 방법은 상태 키에 **"두 리스트를 어떻게 합칠지"** 알려 주는 리듀서 함수를 달아 두는 것입니다. Python 표준 라이브러리의 `operator.add`를 붙이면 `existing + new` 규칙으로 병렬 결과가 하나도 유실되지 않고 누적됩니다.

#### 웹툰 · 세 팀의 카드가 모두 남는 방법

![배송·품질·환불 세 팀의 색깔 카드를 더하기 기호로 이어 한 목록에 보관하는 장면](images/webtoon/02-list-reducer.png)

**①~②** 파란 트럭은 배송팀, 보라색 상자는 품질팀, 초록색 동전은 환불팀입니다. 팀마다 자신이 찾은 리뷰의 건수를 **한 줄짜리 목록** 으로 보냅니다.

**③~④** 카드 사이의 더하기 기호는 리스트를 이어 붙인다는 뜻입니다. 마지막 기록판에서 색이 다른 세 줄이 그대로 보이는 이유는 팀별 기록을 각각 한 항목으로 보존했기 때문입니다.

### 쉬운 이론 (10분): `Annotated[list[str], operator.add]` 동작 원리

타입 힌트 `Annotated[타입, 리듀서]`를 쓰면 LangGraph는 상태 업데이트가 들어올 때마다 아래 식을 실행합니다.

$$
S_{\text{next}} = \text{reducer}(S_{\text{curr}},\; \Delta S) = S_{\text{curr}} + \Delta S
$$

이 방식은 코드가 짧아 빠르게 적용할 수 있지만, **같은 항목이 두 번 들어오면 중복으로 쌓이고 완료 순서가 바뀔 수 있다** 는 한계가 있습니다.

#### 아키텍처 · 건수를 더한 값과 목록의 길이는 어떻게 다를까요?

![각 팀의 한 줄짜리 리스트를 operator.add로 연결해 findings에 세 항목을 남기는 구조](images/architecture/02-list-reducer.png)

그림의 배송 3건, 품질 2건, 환불 1건은 동작을 설명하기 위한 예시입니다. `findings`를 빈 리스트로 시작해 다음과 같이 세 팀의 결과를 받았다고 가정해 보세요.

| 이번에 받은 값 | 병합한 뒤의 `findings` 예시 |
| --- | --- |
| `["배송 3건"]` | `["배송 3건"]` |
| `["품질 2건"]` | `["배송 3건", "품질 2건"]` |
| `["환불 1건"]` | `["배송 3건", "품질 2건", "환불 1건"]` |

`operator.add`가 연결하는 대상은 리스트입니다. 따라서 `len(out["findings"])`는 3입니다. 같은 리뷰가 여러 팀의 키워드에 걸릴 수 있으므로 3, 2, 1을 더한 6을 고유 리뷰 수로 해석하면 안 됩니다.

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

#### 실제 실행 결과 · 0건인 팀의 기록도 남았습니다

```text
=== [2교시] operator.add 병렬 병합 결과 ===
분석 대상 리뷰: 12건
  [배송팀] 3건
  [품질팀] 0건
  [환불팀] 0건
```

**12는 읽은 리뷰 수이고, 결과 세 줄은 보고한 팀 수입니다.** 이번에 읽은 12건 중 ‘배송’, ‘택배’, ‘포장’ 가운데 하나 이상을 포함한 리뷰는 3건이었습니다. 품질팀과 환불팀의 검색어에 일치하는 리뷰는 각각 0건이었습니다.

두 팀도 `["[품질팀] 0건"]`, `["[환불팀] 0건"]`이라는 한 줄짜리 리스트를 반환했습니다. 그래서 `operator.add`로 합친 `findings`에는 세 항목이 있습니다. 위 그림의 3·2·1건은 병합 방법을 보여 주는 예시이고, 여기의 3·0·0건은 실제 입력에서 센 값입니다.

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `SafeAddState`에 `total_hits: Annotated[int, operator.add]`를 추가해 3개 부서에서 발견된 전체 건수 합계를 출력해 보세요.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 일치 건수와 검토 횟수 합산하기</summary>

**수정 위치** — `02_builtin_reducer_add.py`에서 아래 세 부분을 바꿉니다. 실습 미션의 `total_hits`는 **키워드가 일치한 건수** 이고, 코드 주석의 `total_checked`는 **리뷰를 검토한 횟수** 입니다. 두 값을 함께 출력하면 차이가 보입니다.

**① 상태 정의** — 기존 `SafeAddState`를 교체합니다.

```python
class SafeAddState(TypedDict):
    reviews: list[str]
    findings: Annotated[list[str], operator.add]
    total_hits: Annotated[int, operator.add]
    total_checked: Annotated[int, operator.add]
```

**② 노드 정의** — `build_add_reducer_graph()` 안에서 `def delivery_node`부터 `builder = StateGraph(SafeAddState)` 직전까지 교체합니다. 아래쪽의 노드 등록과 연결 코드는 기존 이름을 그대로 사용합니다.

```python
    def make_counter(team: str, keywords: tuple[str, ...]):
        def count_reviews(state: SafeAddState) -> dict[str, object]:
            reviews = state["reviews"]
            hits = sum(any(k in review for k in keywords) for review in reviews)
            return {
                "findings": [f"[{team}] {hits}건"],
                "total_hits": hits,
                "total_checked": len(reviews),
            }

        return count_reviews

    delivery_node = make_counter("배송팀", ("배송", "택배", "포장"))
    quality_node = make_counter("품질팀", ("불량", "고장", "실망", "냄새"))
    refund_node = make_counter("환불팀", ("환불", "반품", "교환"))
```

**③ 실행과 출력** — `main()`의 `out = graph.invoke(...)`부터 마지막 출력문까지 교체합니다.

```python
    out = graph.invoke({
        "reviews": reviews, "findings": [], "total_hits": 0, "total_checked": 0,
    })
    print(f"입력 리뷰: {len(reviews)}건")
    for line in out["findings"]:
        print(line)
    print(f"부서별 일치 건수 합계: {out['total_hits']}건")
    print(f"세 팀의 검토 횟수 합계: {out['total_checked']}회")
```

**미션 실행 결과** 

```text
입력 리뷰: 12건
[배송팀] 3건
[품질팀] 0건
[환불팀] 0건
부서별 일치 건수 합계: 3건
세 팀의 검토 횟수 합계: 36회
```

세 팀이 각각 12건을 읽어 **12 × 3 = 36회** 검토했습니다. 이 중 키워드 일치 건수는 **3 + 0 + 0 = 3건** 입니다. `any()` 덕분에 한 리뷰에 ‘배송’과 ‘포장’이 함께 나와도 배송팀은 한 번만 셉니다. 같은 리뷰에 ‘환불’까지 들어 있으면 환불팀도 한 건을 추가합니다.

</details>

* **확인 퀴즈 1** : `operator.add`를 쓸 때 `findings`가 문자열 리스트(`list[str]`)가 아니라 일반 문자열(`str`)이면 어떤 일이 벌어질까요?
* **확인 퀴즈 2** : `operator.add`만으로 실무 병렬 병합을 끝내기 어려운 상황은 언제인가요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **문자열은 한 줄로 이어집니다.** 노드도 문자열을 반환하도록 바꾸면 `"배송 3건" + "품질 0건"`은 `"배송 3건품질 0건"`이 됩니다. 구분자가 자동으로 붙지 않습니다. 반면 `["배송 3건"] + ["품질 0건"]`은 항목 두 개를 가진 리스트여서 팀별로 하나씩 꺼낼 수 있습니다. 타입만 `str`로 바꾸고 노드가 계속 리스트를 반환하면 문자열과 리스트를 더할 수 없어 오류가 납니다.

**퀴즈 2** — **같은 결과를 한 번만 남기거나 표시 순서를 정해야 할 때입니다.** 두 팀이 같은 `ISSUE-DUP`을 보내면 리스트 덧셈은 두 항목을 모두 보존합니다. 이슈별로 한 건만 남기려면 ID로 묶고, 대표 항목을 고르는 기준과 정렬 기준을 정해야 합니다.

</details>

---

<a id="lesson-3"></a>

## 3교시: 중복 제거·정렬 커스텀 리듀서로 순서 불변성 확보하기 (50분)

### 실무 상황 열기 (5분)

실제 분산 환경에서는 네트워크 지연이나 LLM 응답 속도에 따라 **늦게 시작한 노드가 먼저 끝나고, 먼저 시작한 노드가 늦게 끝납니다.** `operator.add`는 입력된 리스트를 이어 붙입니다. 병합할 때 입력 순서가 바뀌면 목록의 순서도 바뀌며, 여러 노드가 같은 리뷰를 뽑으면 중복도 남습니다. 이번 교시에서는 **순서에 상관없이 항상 똑같은 결과를 내는 커스텀 리듀서** 를 직접 설계합니다.

#### 웹툰 · 가장 늦게 온 품질 문제가 맨 위에 있는 이유

![두 팀이 제출한 동일한 파손 이슈를 한 건으로 묶고 긴급한 품질 문제를 먼저 배치하는 장면](images/webtoon/03-dedup-sort.png)

**①~②** 배송팀은 0.05초, 품질팀은 0.15초를 기다린 뒤 결과를 냅니다. 두 팀의 메모를 비교하면 ‘포장 파손으로 인한 오염’이 두 번 보입니다. 돋보기 아래 물에 젖은 상자 두 장에 같은 ID인 `ISSUE-DUP`이 붙어 있습니다.

**③~④** 로봇이 젖은 상자 카드를 하나만 남기고, 분석가는 우선순위 숫자가 작은 항목부터 정리합니다. 최종 목록의 붉은 깃발은 품질팀의 ‘마감 불량 다수’입니다. 가장 늦게 도착해도 우선순위가 1이라 맨 위에 놓입니다.

### 쉬운 이론 (10분): 리듀서의 2가지 수학 성질

병렬 병합 결과가 매번 일정하려면 커스텀 리듀서 함수 `merge(left, right)`가 아래 두 성질을 만족하는 것이 안전합니다.

* **중복 제거(Idempotency)** : 같은 `id` 항목이 두 번 들어와도 한 건만 남깁니다.
* **교환 법칙과 정렬** : 두 입력을 바꾸어도 같은 내용이 남도록 병합 규칙을 정하고, 그 결과를 `(priority, id)` 기준으로 정렬해 표시 순서를 고정합니다.

```mermaid
flowchart LR
    A["배송팀 결과 (지연 0.05s, priority=2)"] --> M["merge_findings 리듀서 (id 기준 중복 제거 + 정렬)"]
    B["품질팀 결과 (지연 0.15s, priority=1)"] --> M
    M --> R["항상 동일한 순서: [품질팀(1), 배송팀(2)]"]
```

#### 아키텍처 · 다섯 장을 네 건으로 정리하는 두 단계

![세 노드가 낸 항목 5개에서 중복 ID를 제거하고 priority와 id 순으로 정렬해 4개를 반환하는 과정](images/architecture/03-dedup-sort.png)

1. **중복 제거** — 배송팀 2장, 일반안내팀 1장, 품질팀 2장을 합치면 5장입니다. `merge_findings()`는 `by_id` 사전에서 같은 키를 한 번만 보관해 4건을 남깁니다.
2. **표시 순서 결정** — `(priority, id)` 순으로 정렬하면 `ISSUE-Q1` → `ISSUE-D1` → `ISSUE-DUP` → `ISSUE-G1`이 됩니다. 가운데 두 항목은 우선순위가 2로 같아 ID 순서로 결정됩니다.

실습의 중복 카드 두 장은 내용까지 같습니다. 같은 ID에 서로 다른 메모가 들어오면 현재 함수는 나중에 대입한 내용을 남깁니다. 이 경우에는 입력 순서를 바꾸면 남는 내용도 달라질 수 있습니다.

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

#### 실제 실행 결과 · 다섯 장을 받아 네 건을 남겼습니다

```text
=== [3교시] 중복 제거·정렬 커스텀 리듀서 결과 ===
  [우선순위 1] (ISSUE-Q1) 상품품질팀: 마감 불량 다수
  [우선순위 2] (ISSUE-D1) 배송·포장팀: 송장 등록 후 지연
  [우선순위 2] (ISSUE-DUP) 공통: 포장 파손으로 인한 오염
  [우선순위 3] (ISSUE-G1) 일반안내팀: 재구매 감사 후기

검증 통과: 가장 늦게 끝난 quality_node가 1번에 배치되고, 중복 ID가 1건만 남았습니다.
```

**첫 줄의 품질 이슈와 중간의 공통 이슈를 보세요.** 두 항목이 각각 정렬과 중복 제거가 제대로 작동했는지 보여 줍니다.

* **왜 품질팀이 첫 번째일까요?** 품질팀은 0.15초를 기다려 배송팀보다 늦게 결과를 냈지만, `ISSUE-Q1`의 우선순위가 1로 가장 높습니다. 같은 2순위인 `ISSUE-D1`과 `ISSUE-DUP`은 ID 순으로 나옵니다.
* **왜 네 줄만 나올까요?** 배송팀 2건, 품질팀 2건, 일반안내팀 1건 중 두 팀이 같은 `ISSUE-DUP`을 제출했습니다. 같은 ID를 하나로 합쳐서 `5 − 1 = 4`건이 남았습니다.

마지막 ‘검증 통과’는 코드의 `assert`가 **네 ID의 개수와 순서** 를 모두 확인한 뒤에 출력됩니다.

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `merge_findings`에서 같은 `id`가 충돌할 때 `confidence` 점수가 더 높은 항목을 남기도록 수정해 보세요.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 확신도가 높은 이슈 남기기</summary>

**수정 위치** — `03_custom_reducer_dedup_sort.py`에서 리듀서, 중복 이슈 두 건, 검증 부분을 바꿉니다. 원래 데이터에는 확신도가 없어 비교용으로 품질팀에 0.95, 배송팀에 0.70을 부여합니다.

**① 병합 규칙** — `merge_findings()`를 다음 함수로 교체합니다. 같은 ID 안에서 대표 항목을 먼저 고른 뒤, 전체 목록을 기존 우선순위와 ID 순서로 정렬합니다.

```python
def merge_findings(
    left: list[dict[str, object]],
    right: list[dict[str, object]],
) -> list[dict[str, object]]:
    def rank(item):
        return (
            -float(item.get("confidence", 0.0)),
            int(item["priority"]),
            str(item["team"]),
            str(item["summary"]),
        )

    by_id = {}
    for item in left + right:
        key = item["id"]
        if key not in by_id or rank(item) < rank(by_id[key]):
            by_id[key] = item

    return sorted(by_id.values(), key=lambda item: (item["priority"], item["id"]))
```

`rank()`는 작은 값부터 선택합니다. 확신도 앞에 음수를 붙이면 `-0.95 < -0.70`이므로 확신도가 높은 항목을 선택합니다. 점수가 같으면 우선순위 숫자, 팀 이름, 요약문 순으로 비교합니다. 점수가 없는 항목의 기본값은 0입니다.

**② 비교할 데이터** — `quality_node()`의 `ISSUE-DUP` 딕셔너리 한 개를 아래 값으로 교체합니다.

```python
                {
                    "id": "ISSUE-DUP", "priority": 2, "team": "상품품질팀",
                    "summary": "포장 파손으로 인한 오염", "confidence": 0.95,
                },
```

`delivery_node()`의 `ISSUE-DUP` 딕셔너리도 아래 값으로 교체합니다.

```python
                {
                    "id": "ISSUE-DUP", "priority": 2, "team": "배송·포장팀",
                    "summary": "포장 파손으로 인한 오염", "confidence": 0.70,
                },
```

**③ 채택 결과 확인** — `main()`에서 `out = graph.invoke(...)` 아래의 출력문과 검증 코드를 교체합니다.

```python
    rows = out["findings"]
    ids = [row["id"] for row in rows]
    assert ids == ["ISSUE-Q1", "ISSUE-D1", "ISSUE-DUP", "ISSUE-G1"]
    chosen = next(row for row in rows if row["id"] == "ISSUE-DUP")
    assert chosen["confidence"] == 0.95
    print("정렬 결과:", ids)
    print(f"ISSUE-DUP 채택: {chosen['team']} / 확신도 {chosen['confidence']}")
```

**미션 실행 결과** 

```text
정렬 결과: ['ISSUE-Q1', 'ISSUE-D1', 'ISSUE-DUP', 'ISSUE-G1']
ISSUE-DUP 채택: 상품품질팀 / 확신도 0.95
```

품질팀의 0.95가 배송팀의 0.70보다 높아 공통 이슈의 대표 기록으로 남았습니다. 두 입력을 반대 순서로 넣어도 같은 항목이 선택되는지 확인했습니다.

**코드 속 추가 실험** — 마지막 `sorted()`에 `reverse=True`를 넣어 실행하면 `ISSUE-G1 → ISSUE-DUP → ISSUE-D1 → ISSUE-Q1` 순서가 됩니다. 우선순위가 같은 두 ID의 순서도 뒤집히므로 기존 오름차순 검증을 실행하기 전에는 원래 정렬로 돌려놓으세요.

</details>

* **확인 퀴즈 1** : 병렬 노드 3개가 동시에 끝났을 때, 리듀서가 `sorted()` 없이 `dict.values()`만 반환하면 어떤 위험이 있나요?
* **확인 퀴즈 2** : `ISSUE-DUP`가 두 노드에서 모두 반환되었는데 최종 리스트에 1건만 남은 이유는 무엇인가요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **사전에 처음 들어간 순서대로 표시돼 우선순위가 뒤섞일 수 있습니다.** `dict.values()`는 삽입 순서를 따릅니다. 배송 이슈를 먼저 넣으면 2순위가 1순위 품질 이슈보다 앞에 올 수 있습니다. `sorted()`에 `(priority, id)`를 지정하면 같은 우선순위끼리도 순서가 정해집니다.

**퀴즈 2** — **두 기록이 사전에서 같은 키를 사용하기 때문입니다.** `by_id["ISSUE-DUP"]`에는 값이 하나만 남습니다. 기본 실습에서는 뒤에 대입한 값이 남고, 미션 코드에서는 두 점수를 비교해 더 높은 0.95를 남깁니다. 중복을 없애는 기준은 ID이고, 어떤 내용을 보존할지 정하는 기준은 확신도입니다.

</details>

---

<a id="lesson-4"></a>

## 4교시: 정적 팬아웃(Fan-out)과 `defer=True` 집계 노드(Fan-in) 설계 (50분)

### 실무 상황 열기 (5분)

실제 업무에서는 병렬 결과를 모은 뒤 그대로 끝내지 않고, **하나의 집계 노드(`aggregate_node`)** 에서 부서별 건수, 위험도, 요약 표를 계산합니다. 이때 병렬 노드 3개의 끝나는 속도가 다르면 집계 노드가 불필요하게 여러 번 불릴 수 있습니다. LangGraph의 **`defer=True`** 옵션을 쓰면 **모든 앞선 병렬 노드가 끝날 때까지 기다렸다가 딱 한 번만** 집계 노드를 실행합니다.

#### 웹툰 · 같은 리뷰를 세 팀이 읽고 한 번만 집계합니다

![세 부서가 같은 리뷰를 분석하고 마지막 팀의 결과까지 기다려 한 장의 종합표를 만드는 장면](images/webtoon/04-static-fanout.png)

**①~②** 리뷰가 30건이면 세 팀이 각각 30건 전체를 읽습니다. 예를 들어 “제품 마감이 불량이라 환불 요청합니다”는 품질팀의 ‘불량’과 환불팀의 ‘환불’ 조건에 모두 걸립니다.

**③~④** 모래시계 옆에는 파란 배송팀과 초록 환불팀의 결과만 놓여 있습니다. 점선으로 표시된 빈칸에 품질팀의 분홍색 보고서까지 도착하면 집계 담당자가 세 팀의 건수와 대표 문장을 한 장에 정리합니다.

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

#### 아키텍처 · 결과를 합치는 규칙과 보고서를 쓰는 시점

![고정된 세 팀으로 분기한 뒤 부서별 기록을 병합하고 집계 노드를 한 번 실행하는 구조](images/architecture/04-static-fanout.png)

* **갈라지는 선을 따라가면** `START`에서 세 부서로 연결됩니다. 이처럼 미리 정한 여러 노드에 일을 보내는 동작이 정적 팬아웃입니다.
* **모이는 선을 따라가면** `merge_dept_stats`가 부서명으로 기록을 구분하고 정렬합니다. 각 행에는 부서명(`dept`), 관련 건수(`count`), 첫 번째 관련 리뷰의 앞 40자(`sample`)가 들어갑니다.
* **맨 오른쪽** 의 `aggregate_node`에는 `defer=True`가 지정되어 있습니다. 이 그래프에서는 나머지 작업이 끝나면 집계 노드가 한 번 실행되어 `summary_text`를 씁니다. 콘솔에서 `[aggregate_node]`가 몇 번 출력되는지 세어 보세요.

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

#### 실제 실행 결과 · 세 팀이 분석하고 한 번 집계했습니다

```text
[aggregate_node] 모든 병렬 노드 완료 확인 -> 집계 1회 실행

=== [4교시] 정적 팬아웃·팬인 집계 결과 ===
분석 대상 리뷰 총 30건
- 1_배송·포장팀: 5건 (예: 택배가 엉망이네용 저희집 밑에층에 말도없이 놔두고가고)
- 2_상품품질팀: 1건 (예: 채집통이 결착이 안됩니다. 채집통이 결착이 안되서 커터칼로 결착 부분과 )
- 3_교환·환불팀: 0건 (예: 없음)
```

**맨 위의 `[aggregate_node]`가 한 번만 찍혔습니다.** 세 팀의 결과가 모인 뒤 집계 노드가 종합표 한 장을 만들었다는 뜻입니다.

세 팀은 같은 30건을 읽었습니다. 배송·포장팀은 5건, 상품품질팀은 1건, 교환·환불팀은 0건에서 해당 키워드를 찾았습니다. 한 리뷰가 여러 팀에 해당할 수도 있고 어느 팀에도 해당하지 않을 수도 있어, 팀별 건수의 합이 30과 달라도 됩니다.

품질팀 예시가 ‘결착 부분과’에서 끊긴 이유는 `matched[0][:40]`이 첫 번째 관련 리뷰의 앞 40자만 보여 주기 때문입니다. 환불팀의 ‘없음’은 보여 줄 일치 사례가 없다는 뜻입니다.

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `4_긍정칭찬팀`(`"만족"`, `"추천"`, `"좋아"`, `"재구매"`) 노드를 추가해 `START` → 새 노드 → `aggregate_node`로 연결해 보세요.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 긍정칭찬팀 추가하기</summary>

**수정 위치** — `04_fanout_static_parallel.py`의 `build_fanout_graph()`에서 집계 노드 등록부터 기존 `for node` 반복문 끝까지 교체합니다. 그 아래 `builder.add_edge("aggregate_node", END)`와 컴파일 코드는 유지합니다.

```python
    builder.add_node(
        "praise_node",
        make_dept_node("4_긍정칭찬팀", ("만족", "추천", "좋아", "재구매")),
    )
    builder.add_node("aggregate_node", aggregate_node, defer=True)

    for node in ("delivery_node", "quality_node", "refund_node", "praise_node"):
        builder.add_edge(START, node)
        builder.add_edge(node, "aggregate_node")
```

**미션 실행 결과** 

```text
[aggregate_node] 모든 병렬 노드 완료 확인 -> 집계 1회 실행

=== [4교시] 정적 팬아웃·팬인 집계 결과 ===
분석 대상 리뷰 총 30건
- 1_배송·포장팀: 5건 (예: 택배가 엉망이네용 저희집 밑에층에 말도없이 놔두고가고)
- 2_상품품질팀: 1건 (예: 채집통이 결착이 안됩니다. 채집통이 결착이 안되서 커터칼로 결착 부분과 )
- 3_교환·환불팀: 0건 (예: 없음)
- 4_긍정칭찬팀: 8건 (예: 아주좋아요 바지 정말 좋아서2개 더 구매했어요 이가격에 대박입니다. 바느)
```

**네 번째 줄에 긍정칭찬팀 8건** 이 추가됐습니다. 반복문에 `praise_node`를 넣으면 `START → praise_node → aggregate_node` 경로가 생깁니다. ‘아주좋아요’는 ‘좋아’를 포함해 집계됩니다. ‘만족하지 못했어요’에도 ‘만족’이 들어 있으므로 8건은 해당 키워드를 포함한 리뷰 수로 읽어야 합니다.

**코드 속 추가 실험** — 위 코드의 집계 노드 등록에서 `defer=True`를 빼고 실행해도 이번에는 집계 로그가 한 번만 나왔습니다. 네 경로가 모두 한 단계씩이라 같은 실행 단계에서 끝났기 때문입니다. 노드별 처리 시간이 달라도 같은 단계의 작업은 함께 마무리됩니다.

</details>

* **확인 퀴즈 1** : `aggregate_node`에 `defer=True`를 붙이는 이유는 무엇인가요?
* **확인 퀴즈 2** : 집계할 부서가 고정 3개가 아니라 실행할 때마다 2개\~10개로 달라지면 정적 `add_edge`만으로 충분할까요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **다른 작업이 끝난 상태에서 최종 집계를 실행하려는 것입니다.** 예를 들어 품질팀 경로에 검수 노드를 하나 더 붙이면 품질 결과는 배송팀보다 한 단계 늦게 도착할 수 있습니다. `defer=True`는 남은 작업이 마무리될 때까지 집계를 미뤄 이 그래프에서 완성된 부서 통계를 한 번에 읽게 합니다.

**퀴즈 2** — **실행할 때마다 부서 수가 달라지면 `Send`가 편리합니다.** 단순한 고정 연결만으로는 매번 달라지는 대상과 개별 입력을 표현하기 어렵습니다. 공통 작업 노드 하나를 등록하고 부서마다 `Send`를 하나씩 만들면 부서가 2개인 날은 2건, 10개인 날은 10건의 작업을 요청할 수 있습니다.

</details>

---

<a id="lesson-5"></a>

## 5교시: `Send` API로 동적 Map-Reduce 분산 처리하기 (50분)

### 실무 상황 열기 (5분)

4교시까지는 부서가 3개로 고정되어 있었습니다. 그런데 실제 데이터 처리에서는 **오늘 들어온 리뷰 묶음(Chunk) 개수** 가 어제는 2개, 오늘은 7개처럼 매번 달라집니다. LangGraph의 **`Send(노드이름, 개별상태)`** API를 쓰면 실행 시점에 필요한 만큼 병렬 작업자를 동적으로 생성(Map)하고, 리듀서로 결과를 합칠(Reduce) 수 있습니다.

#### 웹툰 · 24건을 여섯 건씩 나누면 작업은 몇 개일까요?

![별점이 있는 24건의 리뷰를 여섯 건씩 네 묶음으로 나누고 각 묶음의 집계를 합치는 장면](images/webtoon/05-dynamic-send.png)

**①~②** 빨강·파랑·초록·보라 집게는 왼쪽부터 묶음 번호 `0`, `1`, `2`, `3`을 뜻합니다. 목록의 앞에서부터 여섯 건씩 자르면 빨간 집게에는 1~6번, 파란 집게에는 7~12번이 들어갑니다. 이렇게 서로 겹치지 않는 네 묶음이 생깁니다.

**③~④** 네 로봇은 각각 자신이 받은 여섯 건의 별점만 확인합니다. 파란 막대는 저평점, 노란 막대는 고평점 건수를 나타냅니다. 예를 들어 별점이 `[1, 2, 4, 5, 1, 4]`이면 전체 6건, 저평점 3건, 고평점 3건을 보고합니다. 마지막에 같은 항목끼리 더하면 전체 통계가 됩니다.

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

#### 아키텍처 · Send가 나누는 것은 묶음이고, 리듀서가 모으는 것은 집계 결과입니다

![dispatch_chunks가 만든 네 개의 Send 작업이 부분 집계를 반환하고 reduce_node가 최종 건수를 더하는 구조](images/architecture/05-dynamic-send.png)

왼쪽의 `dispatch_chunks`는 묶음 하나마다 `Send("chunk_worker", {"chunk_id": 번호, "items": 리뷰목록})`를 만듭니다. 보라색 상자 네 개는 **같은 함수가 서로 다른 입력을 받아 수행하는 네 작업** 입니다. `merge_chunk_reports`가 결과를 묶음 번호순으로 모으면 `reduce_node`가 전체·저평점·고평점 건수를 각각 더합니다.

| 리뷰 수 | `chunk_size` | 생성되는 작업 수 | 최종 전체 건수 |
| --- | --- | --- | --- |
| 24건 | 4 | 6개 | 24건 |
| 24건 | 6 | 4개 | 24건 |
| 24건 | 8 | 3개 | 24건 |

묶음 크기를 바꿔도 같은 24건을 한 번씩 처리하므로 저평점과 고평점의 총합도 각각 유지되어야 합니다.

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

#### 실제 실행 결과 · 네 묶음의 합계가 원본 24건과 일치합니다

```text
[dispatch_chunks] 리뷰 24건을 4개 묶음으로 동적 분배

=== [5교시] Send 동적 Map-Reduce 결과 ===
동적 병렬 집계 완료: 총 24건 (저평점 1~2점: 14건 / 고평점 4~5점: 10건)
  - Chunk #0: 6건 (저평점 4 / 고평점 2)
  - Chunk #1: 6건 (저평점 5 / 고평점 1)
  - Chunk #2: 6건 (저평점 2 / 고평점 4)
  - Chunk #3: 6건 (저평점 3 / 고평점 3)
```

**`Chunk #0`은 첫 번째 묶음입니다.** 이 묶음에서는 6건 가운데 4건이 1~2점, 2건이 4~5점이었습니다. 같은 방식으로 네 묶음의 열을 각각 더하면 맨 위 요약을 직접 확인할 수 있습니다.

| 확인할 값 | 네 묶음의 계산 | 결과 |
| --- | --- | --- |
| 전체 리뷰 | 6 + 6 + 6 + 6 | 24건 |
| 저평점 | 4 + 5 + 2 + 3 | 14건 |
| 고평점 | 2 + 1 + 4 + 3 | 10건 |

이번에는 저평점 14건과 고평점 10건을 더하면 24건입니다. 4교시의 부서별 집계와 달리 각 리뷰가 한 묶음에만 들어갑니다. 묶음 크기를 바꿔 볼 때도 같은 리뷰 24건을 쓰면 **저평점 14건, 고평점 10건** 이 유지되는지 확인하세요.

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `chunk_size=4`와 `chunk_size=8`로 각각 실행해 보세요. 묶음 개수는 달라도 최종 저평점·고평점 총합은 똑같이 나오는지 확인합니다.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 묶음 크기 4와 8 비교하기</summary>

**수정 위치** — `05_dynamic_send_map_reduce.py`의 `main()`을 교체합니다. 같은 리뷰 목록을 두 번 사용하고, 각 실행은 빈 `chunk_reports`로 시작합니다.

```python
def main() -> None:
    reviews = load_scored_reviews(limit=24)
    graph = build_map_reduce_graph()
    totals = {}

    for size in (4, 8):
        out = graph.invoke({
            "all_reviews": reviews, "chunk_size": size,
            "chunk_reports": [], "final_summary": "",
        })
        reports = out["chunk_reports"]
        total = sum(row["total"] for row in reports)
        low = sum(row["low_star"] for row in reports)
        high = sum(row["high_star"] for row in reports)
        totals[size] = (total, low, high)
        print(f"크기 {size} → {len(reports)}묶음, 총 {total}건, 저평점 {low}건, 고평점 {high}건")

    assert totals[4] == totals[8]
    assert totals[4][0] == len(reviews)
    print("검증 통과: 두 실행의 집계가 같습니다.")
```

**미션 실행 결과** 

```text
[dispatch_chunks] 리뷰 24건을 6개 묶음으로 동적 분배
크기 4 → 6묶음, 총 24건, 저평점 14건, 고평점 10건
[dispatch_chunks] 리뷰 24건을 3개 묶음으로 동적 분배
크기 8 → 3묶음, 총 24건, 저평점 14건, 고평점 10건
검증 통과: 두 실행의 집계가 같습니다.
```

묶음 크기가 4이면 **24 ÷ 4 = 6개** , 8이면 **24 ÷ 8 = 3개** 의 작업이 생깁니다. 각 리뷰는 어느 경우든 한 묶음에만 들어가므로 저평점 14건과 고평점 10건이 그대로입니다. 첫 번째 `assert`는 두 집계가 같은지, 두 번째는 처리한 총건수가 입력 건수와 같은지 검사합니다.

</details>

* **확인 퀴즈 1** : `Send("chunk_worker", {...})`에서 두 번째 인자의 딕셔너리는 어떤 상태 스키마를 따르나요?
* **확인 퀴즈 2** : `dispatch_chunks`가 `list[Send]`를 반환할 때 `add_conditional_edges(START, dispatch_chunks, ["chunk_worker"])`처럼 대상 노드 리스트를 적는 이유는 무엇인가요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **`chunk_worker`의 입력인 `ChunkInput`을 따릅니다.** `chunk_id`는 묶음 번호인 정수, `items`는 그 작업자가 읽을 리뷰 문자열 목록입니다. 예를 들어 `{"chunk_id": 0, "items": reviews[:4]}`를 보내면 첫 작업자는 앞의 네 건만 읽습니다.

**퀴즈 2** — **그래프가 어느 노드로 갈 수 있는지 명시합니다.** `["chunk_worker"]`는 가능한 목적지를 알려 주는 `path_map`입니다. 함수 반환형이 `list[Send]`이면 타입만으로 실제 목적지 이름을 알기 어려워, 이 목록이 그래프 시각화에 도움이 됩니다. 실제 작업 수는 `dispatch_chunks()`가 반환한 `Send`의 개수로 정해집니다. 목적지가 하나여도 네 묶음이면 네 번 실행됩니다.

</details>

---

<a id="lesson-6"></a>

## 6교시: LLM 병렬 분석과 종합 보고서 병합(Reduce) (50분)

### 실무 상황 열기 (5분)

이제 실제 **LLM 분석 노드** 를 분산 협업 구조에 태웁니다. 3개의 전문 분석 에이전트(배송·포장, 상품품질, 교환·환불)가 **동시에 실제 네이버 쇼핑 불만 리뷰를 읽고 각자 요약** 한 뒤, 마지막 **`synthesizer_node`** 가 커스텀 리듀서로 모인 3개의 분석 결과를 합쳐 **하나의 경영진용 마크다운 보고서** 로 완성합니다.

#### 웹툰 · 같은 불만을 세 관점에서 읽습니다

![세 AI 분석가가 저평점 리뷰를 읽고 팀별 메모를 모아 하나의 마크다운 보고서를 작성하는 장면](images/webtoon/06-llm-report.png)

**①~②** “배송이 늦고 제품 마감도 엉망이라 환불을 신청했어요.”라는 리뷰를 세 분석가에게 함께 보여 줍니다. 배송팀은 지연, 품질팀은 마감, 환불팀은 환불 신청을 각각 메모합니다.

**③~④** 서류철의 파란색·분홍색·초록색 탭은 각 팀의 메모입니다. 메모 세 장이 모이면 종합 담당 AI가 요약을 씁니다. 마지막 화면의 보라색 줄이 바로 이 요약입니다. 읽는 사람은 요약의 근거를 해당 팀의 메모에서 찾을 수 있습니다.

### 쉬운 이론 (10분): 순차 실행 vs 병렬 실행 지연 시간

세 에이전트의 LLM 응답 시간을 각각 $L_1, L_2, L_3$, 마지막 종합 보고서 작성 시간을 $L_{\text{reduce}}$라 하면 총 실행 시간은 다음과 같이 줄어듭니다.

$$
L_{\text{parallel}} \approx \max(L_1,\; L_2,\; L_3) + L_{\text{reduce}}
$$

#### 아키텍처 · 세 번의 병렬 분석과 한 번의 종합 호출

![세 LLM 노드의 결과를 order로 정렬한 후 synthesizer_node가 요약을 덧붙이는 구조](images/architecture/06-llm-report.png)

그림 가운데 `merge_agent_notes`는 팀 메모를 `order` 값에 따라 배송·품질·환불 순으로 정리합니다. 오른쪽 `synthesizer_node`는 이렇게 정리된 메모만 받아 4~5문장의 요약을 씁니다. **모델 호출은 분석 3회와 종합 1회로 총 4회** 입니다.

예를 들어 세 분석에 각각 2초, 4초, 3초가 걸리고 종합에 2초가 걸린다고 가정해 봅시다. 세 분석이 동시에 시작하면 가장 늦은 4초 뒤에 종합을 시작하므로 예상 시간은 약 6초입니다. 실습 후 `logs/06_integrated_report.md`에서 실제 소요 시간과 세 팀의 메모, 종합 요약을 확인하세요.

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

#### 실제 실행 결과 · 세 팀의 분석과 종합 요약

실제 저평점 리뷰 **15건** 을 세 팀이 함께 읽었습니다. 그래프 실행에는 **5.58초** 가 걸렸습니다. 아래는 실행 당시 저장된 보고서의 본문입니다.

> **배송·포장팀** 
> 택배가 말도 없이 집 아래층에 놓여 배송 지연과 누락이 발생했으며, 선물용 상품이 일부 누락되어 고객이 당황하는 상황이 있었습니다. 또한, 배송이 10일 이상 지연되고 회사와 연락이 되지 않아 불만이 제기되었습니다.
>
> **상품품질팀** 
> 제품 배송 누락과 지연이 빈번하며, 일부 제품은 코팅 벗겨짐이나 결착 불량 등 품질 문제가 보고되었습니다. 또한, 제품 크기나 색상이 기대와 달라 불편함을 호소하는 사례도 있습니다.
>
> **교환·환불팀** 
> 배송 과정에서 상품이 누락되거나 잘못 전달되어 고객이 당황하는 경우가 있었고, 배송 지연과 연락 두절로 인해 불만이 제기되었습니다. 또한, 배송기사와 판매 회사의 불친절한 태도와 서비스 문제로 고객들이 불쾌감을 호소하였습니다.
>
> **종합 요약** 
> 최근 고객 불만의 주요 원인은 배송 지연과 누락, 그리고 이에 따른 연락 두절 문제입니다. 특히 선물용 상품 누락과 장기간 배송 지연으로 고객 불편이 심화되고 있습니다. 제품 품질 면에서는 코팅 벗겨짐, 결착 불량 등 하자와 기대와 다른 크기·색상 문제도 빈번히 발생하고 있습니다. 아울러 배송기사와 회사 직원의 불친절한 태도가 고객 불만을 가중시키고 있어 서비스 개선이 시급합니다.

**보고서를 읽을 때는 같은 내용이 어디에서 반복되는지 살펴보세요.** 배송 누락은 배송·포장팀과 교환·환불팀 메모에 모두 등장합니다. 같은 리뷰를 여러 관점에서 읽었기 때문에 두 팀이 언급했다는 사실만으로 누락 사고가 두 건이라고 셀 수는 없습니다.

`merge_agent_notes`가 메모를 배송·품질·환불 순서로 정리하고, `synthesizer_node`가 그 세 메모를 읽어 마지막 네 문장을 작성했습니다. ‘빈번히’처럼 빈도를 나타내는 표현은 모델의 요약입니다. 실제 발생 건수가 필요하면 원문에서 해당 리뷰를 따로 세어야 합니다.

다시 실행하면 모델의 문장과 소요 시간은 달라질 수 있습니다. **팀별 메모 3개와 종합 요약 1개** 가 모두 저장됐는지 확인하세요. [실행 당시 마크다운 보고서](logs/06_integrated_report.md)

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `synthesizer_node`의 프롬프트에 `"마지막에 이번 주 우선 조치 TOP 2를 번호 목록으로 덧붙여라"`를 추가하고 `logs/06_integrated_report.md`를 VS Code 미리보기(`Ctrl+Shift+V`)로 열어 보세요.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 이번 주 우선 조치 두 가지 추가하기</summary>

**수정 위치** — `06_multi_agent_llm_reduce.py`에서 `synthesizer_node()` 안의 `reply = await llm.ainvoke(...)`만 교체합니다. 앞에서 만든 `notes_text`를 그대로 전달하고, 요약 뒤에 담당 팀과 조치 내용을 두 줄로 작성하도록 요청합니다.

```python
        reply = await llm.ainvoke(
            [
                SystemMessage(content=(
                    "세 팀의 분석 메모만 근거로 경영진용 핵심 요약을 한국어 4~5문장으로 써라. "
                    "마지막에 이번 주 우선 조치 TOP 2를 번호 목록으로 덧붙여라. "
                    "목록 앞에 '### 이번 주 우선 조치 TOP 2'를 별도 줄에 쓰고, "
                    "한 줄에 한 조치씩 1. 과 2. 로 시작하라. "
                    "각 조치에는 담당 팀과 이번 주에 할 일을 구체적으로 써라."
                )),
                HumanMessage(content=notes_text),
            ]
        )
```

**미션 실행 결과 · 실제 생성된 보고서의 마지막 부분** 

```text
### 이번 주 우선 조치 TOP 2
1. 배송·포장팀: 배송 누락 및 지연 문제 해결을 위해 배송 프로세스 점검 및 고객 연락 체계 강화 작업 진행
2. 상품품질팀: 품질 불량 제품에 대한 전수 점검 및 개선 방안 마련, 결착 및 세정력 문제 즉각 대응
```

이번에는 저평점 리뷰 15건을 분석해 **7.90초** 만에 보고서를 만들었습니다. 첫 조치는 배송 누락·지연, 두 번째 조치는 품질 문제와 연결됩니다. 두 항목은 모델이 제안한 이번 주 업무입니다.

실행 후 VS Code에서 `logs/06_integrated_report.md`를 열고 `Ctrl+Shift+V`를 누릅니다. 종합 요약 아래에 **이번 주 우선 조치 TOP 2** 제목과 1, 2번 목록이 보이면 됩니다. 다시 실행했을 때 문장이 달라져도 각 항목에 담당 팀과 구체적인 행동이 들어 있는지 확인하세요.

</details>

* **확인 퀴즈 1** : 3개 분석 노드가 모두 끝났을 때 `merge_agent_notes`가 `order` 기준으로 정렬하는 이유는 무엇인가요?
* **확인 퀴즈 2** : 병렬 노드가 3개에서 30개로 늘어나면 어떤 문제가 생길 수 있을까요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **보고서의 팀 순서와 종합 모델에 전달할 메모 순서를 일정하게 유지하기 위해서입니다.** 환불팀이 가장 먼저 답해도 `order`가 1인 배송팀, 2인 품질팀, 3인 환불팀 순으로 배치됩니다. 매번 같은 위치에서 지난 보고서의 팀별 내용을 비교할 수 있습니다.

**퀴즈 2** — **동시 요청이 몰리면 호출 한도에 걸리거나 대기·재시도가 늘 수 있습니다.** 예를 들어 30개 노드가 같은 리뷰를 모두 읽으면 입력 토큰 사용량도 늘어납니다. `max_concurrency`로 동시 실행 수를 제한하고, 워커가 예외를 기록하도록 하면 한 작업의 실패가 전체 보고서 생성을 방해할 위험을 줄일 수 있습니다.

</details>

---

<a id="lesson-7"></a>

## 7교시: 동시성 제어(`max_concurrency`)와 부분 실패 격리 (50분)

### 실무 상황 열기 (5분)

6교시에서 3개 노드를 동시에 돌릴 때는 괜찮았지만, 병렬 노드가 10개, 20개로 늘어나면 두 가지 운영 사고가 터집니다.

1. API 요청이 한꺼번에 몰려 **호출 제한(Rate Limit, 429)** 에 걸립니다.
2. 병렬 노드 중 **단 1개만 오류를 내도** 이미 성공한 나머지 노드의 결과까지 전부 날아갑니다.

#### 웹툰 · 다섯 건을 접수해도 두 건씩만 실행하는 이유

![다섯 작업을 두 자리에서 처리하고 시간 초과 한 건을 따로 보관해 성공 네 건을 남기는 장면](images/webtoon/07-error-isolation.png)

**①~②** 컨베이어 위의 카드 다섯 장이 대기 중인 작업입니다. 초록불이 켜진 처리 장치가 두 대여서 두 건이 처리되는 동안 세 건은 차단기 뒤에서 기다립니다. 한 자리가 비면 다음 작업이 시작됩니다.

**③~④** 사람 모양이 그려진 카드가 `TASK-3`입니다. 이 작업에서 시간 초과를 일부러 발생시킵니다. 로봇이 카드를 주황색 상자에 담는 모습은 워커가 예외를 잡아 `errors`에 기록하는 과정입니다. 마지막 보고서에는 성공 표시 네 개와 경고 한 개가 남습니다.

### 쉬운 이론 (10분): `max_concurrency`와 오류 상태 병합

* **`config={"max_concurrency": 2}`** : 동시에 실행되는 노드 수를 최대 2개로 제한해 API 과부하를 막습니다.
* **부분 실패 격리(Partial Failure Isolation)** : 각 노드가 예외를 `try/except`로 잡아 `errors` 리스트에 기록하고, 성공한 노드의 결과(`results`)는 그대로 리듀서로 병합합니다.

#### 아키텍처 · 동시 실행 수와 실패 처리는 서로 다른 설정입니다

![동시 실행 상한 두 개를 적용하고 워커 안에서 예외를 처리해 results와 errors를 각각 누적하는 흐름](images/architecture/07-error-isolation.png)

왼쪽의 `Send`는 작업을 5개 만듭니다. 가운데 두 자리는 `max_concurrency=2`로 지정한 **동시 실행 한도** 를 뜻합니다. 각 워커는 실행 결과에 따라 아래 두 키 중 하나를 갱신합니다.

| 워커에서 일어난 일 | 기록할 키 | 최종 보고서 |
| --- | --- | --- |
| `TASK-1`, `TASK-2`, `TASK-4`, `TASK-5` 완료 | `results` | `[OK]` 4줄 |
| `TASK-3`의 `ConnectionError`를 잡음 | `errors` | `[ERR]` 1줄 |

두 목록에는 각각 `operator.add`가 적용됩니다. `merge_summary`가 목록을 읽어 요약합니다. 동시 실행 한도를 5로 올리는 실습에서는 실행 시간과 함께 **성공 4건, 실패 1건이 유지되는지** 확인하세요.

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

#### 실제 실행 결과 · 한 작업이 실패해도 네 건의 결과가 남았습니다

```text
=== [7교시] max_concurrency=2 & 부분 실패 격리 테스트 ===
  [시작] TASK-1
  [시작] TASK-2
  [성공] TASK-1
  [시작] TASK-3
  [성공] TASK-2
  [시작] TASK-4
  [격리] TASK-3 실패 기록 -> 외부 API 응답 시간 초과
  [시작] TASK-5
  [성공] TASK-4
  [성공] TASK-5

총 소요 시간: 0.77초
부분 실패 격리 집계: 성공 4건 / 실패 1건
  - [OK] TASK-1: 정상 처리 완료
  - [OK] TASK-2: 정상 처리 완료
  - [OK] TASK-4: 정상 처리 완료
  - [OK] TASK-5: 정상 처리 완료
  - [ERR] TASK-3: 외부 API 응답 시간 초과
```

**`[격리] TASK-3` 다음에도 `TASK-5`가 시작됐습니다.** 세 번째 작업에서 코드가 의도적으로 시간 초과 예외를 일으켰고, 워커가 이를 잡아 `errors`에 기록했습니다. 다른 네 작업은 `results`에 남아서 마지막 보고서에 `[OK]` 4줄과 `[ERR]` 1줄이 표시됩니다.

처음 두 작업이 시작된 뒤 `TASK-1`이 끝나자 `TASK-3`이 시작됩니다. 동시에 두 건까지만 실행하므로 0.25초짜리 다섯 작업은 대략 `2건 + 2건 + 1건`으로 진행됩니다. 예상 시간은 `0.25 × 3 = 0.75초`이고, 이번에는 0.77초가 걸렸습니다. 실행할 때마다 로그 순서와 시간은 조금 달라질 수 있습니다.

### 손으로 직접 해 보기 & 확인 퀴즈 (5분)

* **실습 미션** : `config={"max_concurrency": 2}`를 `5`로 바꾸어 다시 실행해 보세요. 총 소요 시간이 약 `0.75초`에서 `0.25초`로 줄어드는지 확인합니다.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 동시 실행 한도 2와 5 비교하기</summary>

**수정 위치** — `07_concurrency_and_error_isolation.py`의 `main()`을 교체합니다. 다섯 작업에 같은 조건을 적용하고, 동시 실행 한도만 2와 5로 바꿔 시간을 비교합니다.

```python
def main() -> None:
    graph = build_resilient_graph()
    tasks = [f"TASK-{i}" for i in range(1, 6)]

    for limit in (2, 5):
        print(f"=== max_concurrency={limit} ===")
        started = time.perf_counter()
        out = graph.invoke(
            {"task_ids": tasks, "results": [], "errors": [], "report": ""},
            config={"max_concurrency": limit},
        )
        elapsed = time.perf_counter() - started
        print(f"총 소요 시간: {elapsed:.2f}초")
        print(out["report"])
```

**미션 실행 결과 · 두 실행의 시간과 집계만 발췌** 

```text
=== max_concurrency=2 ===
총 소요 시간: 0.77초
부분 실패 격리 집계: 성공 4건 / 실패 1건
=== max_concurrency=5 ===
총 소요 시간: 0.27초
부분 실패 격리 집계: 성공 4건 / 실패 1건
```

한도를 2로 두면 0.25초짜리 대기 작업이 대략 **2개 → 2개 → 1개** 로 진행됩니다. 5로 올리면 다섯 작업이 한꺼번에 대기할 수 있어 이번에는 0.50초가 줄었습니다. 두 번 모두 `TASK-3`의 예외를 잡았으므로 성공·실패 건수는 같습니다. 소요 시간은 실행 환경에 따라 조금씩 달라집니다.

</details>

* **확인 퀴즈 1** : `TASK-3`에서 `try/except`로 오류를 잡지 않으면 `TASK-1`, `TASK-2`, `TASK-4`, `TASK-5`의 결과는 어떻게 되나요?
* **확인 퀴즈 2** : 실무에서 LLM 노드에 `max_concurrency`를 거는 가장 큰 이유는 무엇인가요?

<details>
<summary>확인 퀴즈 정답과 해설</summary>

**퀴즈 1** — **처리되지 않은 예외가 그래프 호출까지 전달돼 정상적인 최종 보고서를 받기 어렵습니다.** 이미 끝난 작업이 있어도 이 실습의 `graph.invoke()`는 예외를 발생시키고 `merge_summary`까지 진행하지 못합니다. 워커가 예외를 잡아 `{"errors": [...]}`를 반환하면 실패도 하나의 기록으로 합칠 수 있습니다.

**퀴즈 2** — **외부 API에 동시에 보내는 요청 수를 조절해 과부하와 호출 제한 오류를 줄이기 위해서입니다.** 한도가 5라면 실행 중인 작업 한 개가 끝나야 대기 중인 다음 작업이 시작됩니다. 분당 요청 수나 토큰 한도도 있다면 해당 기준에 맞춰 호출 간격을 따로 조절해야 합니다.

</details>

---

<a id="lesson-8"></a>

## 8교시: 리듀서 단위 테스트와 공개 데이터 통합 CLI (50분)

### 실무 상황 열기 (5분)

마지막 8교시에는 지금까지 만든 **커스텀 리듀서 병합 로직이 정말 믿을 만한지** API 비용 0원으로 검증하는 단위 테스트 스위트(`--mode test`)를 돌리고, **네이버 쇼핑 리뷰 + 네이버 영화 리뷰(NSMC)** 두 실제 공개 데이터를 동시에 병합하는 통합 리포트 CLI(`--mode live`)까지 완성합니다.

#### 웹툰 · 가짜 숫자로 검증한 뒤 실제 리뷰를 비교합니다

![작은 예시로 순서와 중복 처리를 검사한 뒤 쇼핑과 영화 리뷰의 부정 비율을 비교하는 장면](images/webtoon/08-test-and-live.png)

**①~②** 양방향 화살표는 두 입력의 순서를 바꿔 보는 검사입니다. 돋보기로 겹친 카드를 확인하는 장면은 중복 검사를, 빈 쟁반은 한쪽에 입력이 없는 경우를 뜻합니다. 빈 목록과 기존 통계를 합치면 기존 통계가 그대로 남아야 합니다.

**③~④** 장바구니는 네이버 쇼핑 리뷰, 영화 표시는 네이버 영화 리뷰(NSMC)입니다. 쇼핑에서는 별점 1~2점, 영화에서는 감성 라벨 `0`을 부정으로 셉니다. 마지막 화면에서 빨간 막대는 쇼핑, 보라색 막대는 영화의 **부정 리뷰 비율** 을 나타냅니다. 막대 길이는 비교 방법을 보여 주는 예시입니다. 실제 프로그램은 계산한 비율이 높은 데이터부터 출력합니다.

### 쉬운 이론 (10분): 리듀서 단위 테스트에서 꼭 확인할 4가지

1. **교환 법칙(순서 불변성)** : `reduce(A, B) == reduce(B, A)`인가?
2. **중복 제거(멱등성)** : 같은 `id`를 여러 번 넣어도 1건만 남는가?
3. **빈 입력 처리** : `reduce([], A)` 또는 `reduce(A, [])`가 오류 없이 동작하는가?
4. **부분 실패 격리** : `errors`가 섞여 들어와도 정상 결과가 보존되는가?

#### 아키텍처 · 위쪽은 테스트 결과, 아래쪽은 공개 데이터 분석입니다

![단위 테스트 세 항목과 공개 데이터 두 종류의 병렬 분석 및 JSON 저장을 나란히 보여 주는 실행 경로](images/architecture/08-test-and-live.png)

**위쪽 `--mode test`** 에서는 영화 100건 중 55건, 쇼핑 100건 중 40건을 부정으로 설정해 둡니다. 내림차순으로 정렬하면 영화 55%가 쇼핑 40%보다 앞섭니다. 기본 코드의 세 검사는 입력 순서, 중복 ID, 빈 목록입니다. 정렬된 첫 항목이 영화인지 확인하는 검사는 직접 추가하는 미션입니다.

**아래쪽 `--mode live`** 에서는 두 데이터에서 각각 최대 200건을 읽습니다. `부정 건수 ÷ 분석 건수 × 100`을 계산하고, `merge_dataset_stats`가 부정 비율이 높은 데이터부터 배치합니다. 실제 수치는 `logs/08_combined_reduce_report.json`에서 확인하세요. 위에서 사용한 55%와 40%는 테스트용 숫자입니다.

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

#### 실제 실행 결과 · 단위 테스트와 공개 데이터 분석

##### ① `--mode test`로 확인한 병합 규칙

```text
=== [8교시] 커스텀 리듀서 무료 단위 테스트 ===
  [PASS] 테스트 1: 순서 불변성 (교환 법칙) 통과
  [PASS] 테스트 2: 중복 제거 및 최신 큰 값 유지 통과
  [PASS] 테스트 3: 빈 입력 안전 처리 통과
```

**세 줄의 `[PASS]`는 서로 다른 조건을 확인합니다.** 

| 검사 | 실제로 넣어 본 값 | 통과한 이유 |
| --- | --- | --- |
| 순서 불변성 | 쇼핑과 영화의 입력 순서를 서로 바꿈 | 두 번의 병합 결과가 같았습니다. |
| 중복 제거 | 같은 쇼핑 ID로 100건과 200건 통계를 넣음 | 분석 건수가 큰 200건짜리 통계 한 개가 남았습니다. |
| 빈 입력 | 기존 통계의 왼쪽과 오른쪽에 각각 빈 리스트를 넣음 | 어느 쪽에 빈 목록을 넣어도 기존 통계가 보존됐습니다. |

##### ② `--mode live`로 확인한 실제 리뷰 통계

```text
=== [실전 공개 데이터 2종 분산 병합 결과] ===
통합 분석 완료: 총 400건 중 부정 190건
  - [naver-shopping-200] 총 200건 | 부정 96건 (48.0%)
  - [nsmc-movie-200] 총 200건 | 부정 94건 (47.0%)
```

**쇼핑과 영화에서 각각 200건을 읽었고, 총 400건 중 190건이 부정으로 집계됐습니다.** 

| 데이터 | 부정 판정 기준 | 부정 건수 / 분석 건수 | 부정 비율 |
| --- | --- | ---: | ---: |
| 네이버 쇼핑 | 별점 1~2점 | 96 / 200 | 48.0% |
| 네이버 영화 | 감성 라벨 `0` | 94 / 200 | 47.0% |
| 전체 | 각 데이터의 판정 기준 적용 | 190 / 400 | 47.5% |

쇼핑이 영화보다 **2건, 1.0%포인트** 높아서 첫 줄에 나옵니다. 앞에서 테스트용으로 정한 영화 55%, 쇼핑 40%와 출력 순서가 달라진 이유는 실제로 읽은 표본의 비율을 기준으로 내림차순 정렬했기 때문입니다. 전체 47.5%는 출력된 건수로 계산한 값입니다. [실행 당시 JSON 결과](logs/08_combined_reduce_report.json)

### 손으로 직접 해 보기 & 48일차 최종 점검 (5분)

* **실습 미션** : `run_unit_tests()` 맨 아래에 `merge_dataset_stats(a, b)`의 첫 번째 항목이 `"movie"`(부정 비율 55.0%)인지 확인하는 테스트 4를 추가해 통과시켜 보세요.

<details>
<summary>실습 미션 정답 코드와 실행 결과 · 부정 비율 내림차순 검증하기</summary>

**수정 위치** — `08_reduce_unit_tests_and_capstone.py`의 `run_unit_tests()`에서 세 번째 테스트 아래에 추가합니다. 첫 번째 항목이 영화인지 확인하면서 두 항목의 비율과 순서도 함께 검사합니다.

```python
    ordered = merge_dataset_stats(a, b)
    assert [(row["dataset_id"], row["negative_ratio"]) for row in ordered] == [
        ("movie", 55.0),
        ("shopping", 40.0),
    ]
    print("  [PASS] 테스트 4: movie 55.0% → shopping 40.0% 순서 확인")
```

**실행 명령** 

```powershell
python 08_reduce_unit_tests_and_capstone.py --mode test
```

**미션 실행 결과** 

```text
=== [8교시] 커스텀 리듀서 무료 단위 테스트 ===
  [PASS] 테스트 1: 순서 불변성 (교환 법칙) 통과
  [PASS] 테스트 2: 중복 제거 및 최신 큰 값 유지 통과
  [PASS] 테스트 3: 빈 입력 안전 처리 통과
  [PASS] 테스트 4: movie 55.0% → shopping 40.0% 순서 확인
```

`a`에는 쇼핑 40%, `b`에는 영화 55%가 들어 있습니다. 쇼핑을 먼저 넣어도 `merge_dataset_stats()`는 부정 비율이 큰 영화부터 돌려줍니다. 이 순서를 확인하는 네 번째 검사까지 통과했습니다.

첫 번째 테스트는 **입력을 바꿔도 결과가 같은지** , 네 번째 테스트는 **그 결과가 원하는 순서인지** 확인합니다. 예를 들어 매번 오름차순으로 정렬하면 첫 번째 검사는 통과해도 네 번째 검사에서 잘못된 순서를 잡아낼 수 있습니다.

</details>

* \[ \] 1\~3교시: `InvalidUpdateError`를 직접 재현한 뒤 `operator.add`와 중복 제거·정렬 커스텀 리듀서로 해결했는가?
* \[ \] 4\~6교시: `defer=True` 집계와 `Send` 동적 Map-Reduce로 실제 네이버 쇼핑 리뷰 종합 보고서를 생성했는가?
* \[ \] 7\~8교시: `max_concurrency=2`와 오류 격리를 확인하고, `--mode test` / `--mode live`를 모두 통과했는가?

<details>
<summary>48일차 최종 점검 · 통과 기준과 해설</summary>

| 점검 범위 | 확인할 결과 | 무엇을 확인했나요? |
| --- | --- | --- |
| 1~3교시 | 1교시의 `InvalidUpdateError`, 2교시의 팀별 세 줄, 3교시의 이슈 네 건 | 병렬 갱신이 충돌하는 이유를 확인하고, 결과 누적과 중복 제거에 각각 맞는 규칙을 적용했습니다. |
| 4~6교시 | 네 팀 집계 로그 1회, 묶음 크기를 바꿔도 저평점 14건·고평점 10건, 보고서의 우선 조치 두 줄 | 고정된 부서와 동적으로 나눈 작업을 각각 병합하고, 팀 메모로 실행할 일을 정리했습니다. |
| 7~8교시 | 두 한도 모두 성공 4건·오류 1건, `--mode test`에서 `[PASS]` 4개, `--mode live`에서 두 데이터의 통계 | 오류가 다른 작업의 결과와 구분되는지, 병합 규칙이 예시와 실제 입력에 모두 적용되는지 확인했습니다. |

테스트에서는 영화 55%가 앞서고, 위 실전 출력에서는 쇼핑 48%가 앞섭니다. 두 경우 모두 가장 높은 비율이 첫 번째에 있으면 내림차순 정렬이 맞습니다.

</details>
