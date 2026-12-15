# Bento로 Python 프로젝트 구조 읽기

**실습 환경** Windows 10·11 64비트, Bento 0.3.14, `U3-Single-Multi-Handoff` 실습 폴더

이 실습에서는 Bento를 설치하고 로컬 폴더를 연 뒤, 고객 문의 한 건이 **FastAPI → Supervisor → 담당 팀**으로 넘어가는 과정을 소스와 저장된 로그에서 확인합니다. 이 실습에 필요한 것은 Windows용 Bento와 실습 폴더입니다. Python 패키지 설치, 서버 실행, API 키 입력 없이 따라갈 수 있습니다.

## 1. Windows용 Bento 다운로드 및 설치

1. [Bento 공식 홈페이지](https://takeitapart.app/)에서 **Download for Windows (early)**를 누릅니다. Windows 링크가 작게 보이면 페이지 하단의 **Windows**를 찾습니다.

   ![공식 홈페이지의 Download for Windows (early) 버튼](bento-guide-images/01-windows-download.jpg)

2. 실습에서 검증한 파일은 `Bento-0.3.14-x64.exe`입니다. 같은 버전이 필요하면 공식 릴리스의 **Assets**에서 해당 `.exe`를 받습니다. `SHA256SUMS-windows.txt`에서 배포처가 공개한 파일 해시를 확인할 수 있습니다. [Bento 0.3.14 공식 릴리스](https://github.com/lhz56/bento-releases/releases/tag/v0.3.14)

   ![공식 릴리스의 Windows 설치 파일과 SHA256SUMS-windows.txt](bento-guide-images/02-release-assets.jpg)

3. 다운로드한 설치 파일을 확인합니다. 이 Windows 배포본은 서명되지 않은 초기 버전입니다. 실행 전 공식 릴리스에서 받은 파일인지 확인하고, 아래 명령으로 출력된 `Hash`를 `SHA256SUMS-windows.txt`의 `.exe` 항목과 비교합니다. 파일을 다른 위치에 받았다면 명령의 경로를 그 위치로 바꿉니다. [Bento Windows 배포 안내](https://github.com/lhz56/bento/blob/main/docs/RELEASING.md#windows-early-unsigned)

   ```powershell
   Get-FileHash -Algorithm SHA256 -LiteralPath "$env:USERPROFILE\Downloads\Bento-0.3.14-x64.exe"
   ```

   0.3.14 x64에서 확인한 SHA-256은 `E7D1CC7E2E24DAE03C460E052B8B3F21320D43B5BC822B90A96A3F0C5FCB1324`입니다. 다른 버전은 해당 릴리스의 값을 사용합니다.

4. 해시가 일치하면 설치 파일을 실행하고, 설치 후 Windows 시작 메뉴에서 **Bento**를 엽니다. 이 교안을 준비한 PC에서는 설치를 무인 모드로 진행했습니다. 아래 첫 실행 화면에서 설치 완료를 확인할 수 있습니다.

## 2. Bento 첫 실행 설정

1. 시작 화면에서 **Get started**를 누릅니다.

   ![Bento 첫 실행 화면과 Get started 버튼](bento-guide-images/03a-first-launch.jpg)

2. AI 선택 화면에서는 **Continue without AI**를 누릅니다. 이 실습에서는 Bento가 로컬에서 만든 구조도와 소스 파일을 사용합니다.

   ![AI 선택 화면 아래쪽의 Continue without AI 버튼](bento-guide-images/03b-continue-without-ai.jpg)

3. 학습 화면에서 설명 언어는 **한국어**, 첫 프로그래밍 언어는 **Python**으로 두고 **Continue**를 누릅니다. 코딩 수준은 본인에게 맞춰 선택합니다. 캡처에서는 **I know a little**을 사용했습니다.

   ![학습 수준, 설명 언어 한국어, Python을 선택하는 화면](bento-guide-images/03c-learning-preferences.jpg)

4. **Take apart a real app**을 선택합니다. 이미 첫 실행 설정을 끝냈다면 왼쪽 메뉴에서 **Explore**로 바로 이동할 수 있습니다.

   ![첫 활동 선택 화면의 Take apart a real app 카드](bento-guide-images/03d-take-apart.jpg)

## 3. 실습 폴더 열기

1. **Explore → Code** 화면 오른쪽 아래의 **Your own code**에서 **Open a folder on this PC…**를 누릅니다. 창 높이에 따라 아래로 조금 내려야 보일 수 있습니다.

   ![Explore 화면 오른쪽 아래의 Open a folder on this PC 버튼](bento-guide-images/04-explore-local-folder.jpg)

2. Windows 폴더 선택 창의 아래 **폴더** 칸에 다음 경로를 입력하고 Enter를 누릅니다. 프로젝트 폴더 이름이 보이면 **폴더 선택**을 누릅니다. 실습 소스를 다른 곳에 풀었다면 `01`부터 `08`까지의 `.py` 파일이 들어 있는 폴더를 선택합니다.

   ```text
   C:\자연스러운한국어학습\U3-Single-Multi-Handoff
   ```

   ![U3-Single-Multi-Handoff 폴더와 폴더 선택 버튼](bento-guide-images/05-folder-picker.png)

3. 파일 분석이 끝나면 **Overview**가 열립니다. 첫 방문 안내가 그림을 가리면 **Skip**을 누릅니다. 이후 왼쪽 **Recent**에서도 같은 프로젝트를 다시 열 수 있습니다.

   ![U3-Single-Multi-Handoff 파일을 읽는 중인 화면](bento-guide-images/05b-project-reading.jpg)

## 4. 구조도와 파일 지도 읽기

**Overview**의 **The big picture**에서 중앙 열의 주요 파일과 오른쪽의 외부 도구를 살펴봅니다. 이번 폴더에서 Bento는 코드 파일 **8개**와 외부 도구 **4개**를 표시합니다. 아래 **Built with**에서 FastAPI, LangChain, OpenAI, Pydantic도 확인할 수 있습니다. 상단에 **Explanations failed · retry**가 표시되어도 구조도와 **Files**가 열리면 실습을 계속할 수 있습니다. 이 환경에서는 AI 설명만 생성되지 않았습니다.

![Bento가 실습 프로젝트에서 생성한 전체 구조도](bento-guide-images/06-project-overview.jpg)

**Files → Map**은 파일을 사각형으로 표시합니다. 사각형이 클수록 코드가 많습니다. 중앙 오른쪽의 `05_supervisor_router_graph.py`와 그 오른쪽의 `06_fastapi_supervisor_api.py`를 찾습니다. 오른쪽 `logs/`에는 실행 결과 파일이 모여 있습니다. [Bento Files 기능 안내](https://github.com/lhz56/bento/blob/main/docs/FEATURES.md)

![Files Map에 표시된 05번 라우터와 06번 API 파일](bento-guide-images/07-file-map.jpg)

**Files → List**를 누르면 파일명을 읽기 편합니다. **Find a file or a job…** 검색창에 `06_fastapi`를 입력하거나 왼쪽 목록에서 `06_fastapi_supervisor_api.py`를 바로 누릅니다. 검색을 했다면 다음 파일로 넘어갈 때 검색어를 바꾸거나 지웁니다.

![전체 파일 이름과 검색창이 보이는 Files List 화면](bento-guide-images/08-file-list.jpg)

## 5. 요청 한 건을 소스에서 따라가기

### 5.1. 06번 파일에서 요청이 들어오는 곳 찾기

파일을 열면 오른쪽에 읽기용 코드 패널이 뜹니다. **오른쪽 패널 안에서** 스크롤해 80줄의 `@dispatch_router.post("/route", ...)`와 81줄의 `route_single_task()`를 찾습니다. 72줄의 접두어 `/api/v1/dispatch`와 합치면 전체 경로는 **`POST /api/v1/dispatch/route`**입니다.

84줄의 `graph.ainvoke()`는 요청을 처리할 그래프를 호출합니다. 86~87줄의 `request_id`와 `user_query`가 그래프에 넘기는 입력입니다. 처리 결과는 98줄부터 `DispatchResponse`로 묶어서 돌려줍니다. [06번 소스 파일](U3-Single-Multi-Handoff/06_fastapi_supervisor_api.py)

![06번 코드 패널에서 API 경로, route_single_task와 graph.ainvoke를 읽는 화면](bento-guide-images/09a-fastapi-handler.jpg)

### 5.2. 06번과 05번이 연결되는 곳 찾기

같은 파일의 19줄 `def _load_graph_builder()`로 올라갑니다. 이 함수는 파일 경로로 `05_supervisor_router_graph.py`를 동적으로 불러오고 30줄에서 `module.build_supervisor_router_graph`를 반환합니다. 서버가 시작될 때 `lifespan()`이 이 빌더를 호출해 `app.state.dispatch_graph`를 저장합니다. 전체 구조도에서 두 파일의 연결이 보이지 않으면 이 부분을 열어 관계를 직접 확인합니다. [06번 소스 파일](U3-Single-Multi-Handoff/06_fastapi_supervisor_api.py)

![06번 코드의 동적 파일 로딩 함수 _load_graph_builder](bento-guide-images/09b-dynamic-load.jpg)

### 5.3. 05번 파일에서 담당자가 정해지는 조건 읽기

코드 패널 바깥을 눌러 닫고, **Files → List**에서 `05_supervisor_router_graph.py`를 엽니다. 오른쪽 패널에서 `supervisor_router()` 안의 56~72줄을 확인합니다. [05번 소스 파일](U3-Single-Multi-Handoff/05_supervisor_router_graph.py)

| 코드 위치 | 무엇을 확인하는가 |
| --- | --- |
| 18줄 | `CONFIDENCE_THRESHOLD = 0.6`이 분류 확신도의 기준입니다. |
| 56줄 | `router_llm.ainvoke()`에서 후보 담당자, 확신도, 선택 이유를 받습니다. |
| 58~59줄 | 확신도가 `0.6` 미만이면 `general_worker`로 보냅니다. `0.6` 이상이면 모델이 선택한 담당자로 보냅니다. |
| 66~72줄 | `Command(goto=target, ...)`가 다음 노드를 지정하고, 배정 담당자와 이유를 상태에 기록합니다. |

![05번 코드 패널의 확신도 비교와 다음 노드 선택](bento-guide-images/10-supervisor-routing.jpg)

코드 패널에 **Explain it line by line**이 있지만 이번 실습에서는 줄 번호와 함수 이름을 기준으로 직접 읽습니다. 한 줄이 잘리면 오른쪽으로 가로 스크롤하거나 위의 소스 파일 링크에서 같은 줄을 확인하세요.

## 6. 저장된 로그로 확인하기

코드 패널을 닫고 **Files → List → logs/**의 `05_router_simulation.json`을 엽니다. 화면에 `Project settings`라고 표시되지만 파일 내용은 이 실습의 라우팅 결과입니다. 예제 문의는 Pro 요금제의 월 비용을 묻습니다. `selected_worker`는 `sales_worker`, `confidence`는 `0.95`, `fallback_triggered`는 `false`입니다. 기존 로그를 열어 읽었으므로 서버나 모델을 새로 실행할 필요가 없습니다. [05번 실행 로그](U3-Single-Multi-Handoff/logs/05_router_simulation.json)

![저장된 로그에서 sales_worker, 0.95, false를 확인하는 화면](bento-guide-images/11-saved-routing-log.jpg)

### 스스로 확인하기

1. `POST /api/v1/dispatch/route`에 요청이 들어오면 가장 먼저 읽을 함수는 무엇인가요?
2. 모델이 `sales_worker`를 제안했지만 확신도가 `0.59`라면 어느 노드로 이동하나요? `0.60`이라면 어떻게 달라지나요?
3. `06`에서 `05`를 불러오는 함수와, `05`에서 다음 노드를 지정하는 표현은 무엇인가요?

**정답** ① `route_single_task()` ② `0.59`는 `general_worker`, `0.60`은 `sales_worker` ③ `_load_graph_builder()`, `Command(goto=target, …)`

> 교안을 옮길 때는 이 Markdown 파일과 `bento-guide-images` 폴더를 같은 위치에 둡니다. 소스와 로그 링크도 사용하려면 `U3-Single-Multi-Handoff` 폴더를 함께 둡니다.
