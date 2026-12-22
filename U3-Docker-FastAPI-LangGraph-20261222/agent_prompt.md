# 프로젝트 개발 지시서
## LangGraph 기반 고객문의 답변 자동 검수 서비스 개발 및 Docker 배포

## 1. 역할

너는 Python, FastAPI, LangGraph, Docker 기반의 AI 서비스 개발 및 배포 전문가이다.

기존 수업에서 사용한 소스코드를 분석하고, 해당 수업에서 학습한 기술을 활용하여 하나의 독립적인 프로그램을 개발한다.

설계에만 그치지 말고 실제 실행 가능한 소스코드, 테스트 코드, Dockerfile 및 실행 문서를 작성한다.


## 2. 개발 목적

이번 프로젝트의 목적은 기존 수업에서 학습한 기술을 종합적으로 적용하여 하나의 프로그램을 개발하고, Docker 이미지로 패키징하여 배포 및 관리하는 전체 과정을 실습하는 것이다.

다음 기술의 활용과 연계 과정을 확인할 수 있도록 구성한다.

- Python 기반 비즈니스 로직 구현
- LangGraph 기반 워크플로 구현
- 조건부 분기 및 반복 처리
- 상태 관리(State)
- 규칙 기반 검수 및 자동 수정
- Human-in-the-Loop 개념 적용
- FastAPI 기반 REST API 서비스
- Pydantic 기반 데이터 검증
- Swagger UI 기반 API 테스트
- Dockerfile 작성
- Docker 이미지 빌드
- Docker 컨테이너 생성 및 관리
- Docker Hub 이미지 배포
- 배포된 이미지 다운로드 및 재실행

전체 프로그램의 흐름은 학습자가 쉽게 이해할 수 있도록 최대한 단순하게 구성한다.


## 3. 작업 디렉터리 및 기존 소스 분석

### 3.1 작업 디렉터리

현재 프로젝트의 루트 디렉터리를 기준으로 다음 폴더를 확인한다.

참조 폴더
- U3-Docker-FastAPI-LangGraph-20261222/

개발 폴더
- dev/

dev 폴더가 존재하지 않으면 생성한다.

모든 신규 소스코드와 관련 문서는 dev 폴더 내부에 작성한다.

기존 수업 폴더 및 원본 소스코드는 수정하거나 삭제하지 않는다.

dev 폴더에 기존 파일이 있다면 먼저 내용을 확인하고 관련 없는 파일을 보존한다.


### 3.2 기존 소스코드 분석

개발을 시작하기 전에 다음 폴더 내부의 소스코드와 관련 파일을 분석한다.

U3-Docker-FastAPI-LangGraph-20261222/

다음 항목을 확인한다.

- 디렉터리 구조
- Python 소스코드
- 사용 라이브러리 및 버전
- FastAPI 구현 방식
- Pydantic 모델 정의 방식
- LangGraph State 정의 방식
- Node 및 Edge 구성 방식
- 조건부 분기 처리 방식
- 반복 처리 방식
- Dockerfile 구성 방식
- Docker 이미지 빌드 및 실행 방식
- 기타 학습에 사용된 기술

분석 결과를 간략하게 정리하고 이번 프로젝트에 적용할 기술을 선정한다.

기존 수업에서 사용한 기술과 코드 작성 방식을 우선적으로 적용한다.

필요한 경우 추가적인 기술을 사용할 수 있으나, 프로젝트의 복잡도를 불필요하게 증가시키지 않는다.

참조 폴더를 찾을 수 없다면 분석 결과를 임의로 작성하지 말고 해당 사실을 보고한다.


## 4. 개발 프로젝트

### 프로젝트명

Customer Response Review Service

### 프로젝트 개요

고객센터에 접수된 고객문의에 대해 답변을 작성하고, 리뷰어가 사전에 정의된 규칙에 따라 답변을 검수한다.

검수 결과 규칙을 위반한 경우 답변을 자동으로 수정하고 다시 검수한다.

최대 검수 횟수에 도달하거나 자동으로 처리할 수 없는 문제가 발견되면 사용자에게 최종 판단을 요청한다.

모든 처리 과정은 LangGraph를 이용하여 구현하고 FastAPI를 통해 서비스를 제공한다.


## 5. 개발 환경 및 기술 스택

기본 기술 스택은 다음과 같다.

| 구분 | 기술 |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| API Server | Uvicorn |
| Data Validation | Pydantic |
| Workflow | LangGraph |
| State | TypedDict |
| API Test | Swagger UI |
| Unit Test | pytest |
| Container | Docker |
| Image Registry | Docker Hub |

기존 수업에서 사용한 라이브러리 버전과 호환성을 우선적으로 고려한다.


## 6. LLM 사용 정책

이번 프로젝트에서는 실제 LLM을 사용하지 않는다.

다음 서비스를 호출하지 않는다.

- OpenAI API
- Gemini API
- Groq API
- 기타 외부 LLM API
- 로컬 LLM

LLM이 수행하는 답변 생성 및 수정 기능은 Python 함수 기반의 Mock으로 구현한다.

예시 함수

- mock_writer()
- rule_reviewer()
- mock_rewriter()

Mock 함수는 입력된 고객문의와 검수 결과에 따라 서로 다른 답변을 생성해야 한다.

모든 입력에 동일한 답변을 반환하거나, 미리 정해진 실행 순서에 따라 무조건 성공하도록 구현하지 않는다.

실제 규칙 검사와 상태 변경에 의해 프로그램의 실행 경로가 결정되어야 한다.

추후 Mock 함수를 실제 LLM 호출 함수로 교체할 수 있도록 답변 생성 로직과 LangGraph 워크플로를 분리한다.

API Key 및 외부 모델 설치 없이 실행할 수 있어야 한다.


## 7. 비즈니스 요구사항

### 7.1 고객문의 접수

사용자가 Swagger UI를 이용하여 고객문의를 입력한다.

입력 예시

{
    "inquiry": "주문한 상품이 아직 도착하지 않았습니다. 언제 받을 수 있나요?"
}

고객문의 유형은 다음과 같이 구성할 수 있다.

- 배송 문의
- 환불 문의
- 교환 문의
- 상품 불량 문의
- 일반 문의

키워드 기반으로 문의 유형을 간단하게 분류한다.


### 7.2 답변 작성자(Writer)

고객문의 내용을 기반으로 최초 답변을 작성한다.

답변 생성은 Mock 함수로 구현한다.

일부 문의에 대해서는 최초 답변에 규칙 위반 사항이 포함되도록 구성하여 자동 검수 및 수정 과정을 확인할 수 있도록 한다.

최초 답변 예시

"배송 중입니다. 조금만 기다리세요."


### 7.3 답변 검수자(Reviewer)

작성된 답변을 사전에 정의된 규칙에 따라 검수한다.

검수 규칙 예시

| 규칙 ID | 검수 항목 | 처리 방식 |
|---|---|---|
| R001 | 인사말 포함 여부 | 자동 수정 |
| R002 | 고객에 대한 공감 또는 사과 표현 | 자동 수정 |
| R003 | 존댓말 사용 여부 | 자동 수정 |
| R004 | 고객에게 필요한 후속 조치 안내 | 자동 수정 |
| R005 | 부적절한 표현 포함 여부 | 자동 수정 |
| R006 | 확인되지 않은 보상 및 환불 확약 | 사용자 판단 |
| R007 | 담당자의 별도 판단이 필요한 요청 | 사용자 판단 |

각 규칙은 Python 코드로 명확하게 구현한다.

검수 결과에는 다음 정보를 포함한다.

- 검수 통과 여부
- 위반 규칙 ID
- 위반 사유
- 자동 수정 가능 여부
- 현재 검수 횟수

규칙은 별도의 모듈에서 관리하여 추가 및 수정이 가능하도록 한다.


### 7.4 답변 수정자(Rewriter)

Reviewer가 발견한 위반 사항을 바탕으로 답변을 수정한다.

검수 결과를 활용하여 실제로 문제가 발견된 부분을 수정한다.

수정 예시

수정 전

"배송 중입니다. 조금만 기다리세요."

수정 후

"안녕하세요, 고객님. 배송 지연으로 불편을 드려 죄송합니다.
주문번호를 알려주시면 배송 현황을 확인하여 안내해 드리겠습니다."

수정된 답변은 반드시 Reviewer에게 다시 전달하여 재검수한다.


### 7.5 최대 반복 횟수

최대 검수 횟수는 3회로 제한한다.

최초 검수를 1회로 계산한다.

- 1차 검수 실패 → 답변 수정
- 2차 검수 실패 → 답변 수정
- 3차 검수 실패 → 사용자 판단 요청

3차 검수에서 통과하면 정상 완료 처리한다.

4차 검수는 실행하지 않는다.

반복 횟수는 LangGraph State에서 관리한다.

MAX_REVIEW_COUNT = 3

무한 반복이 발생하지 않도록 구현한다.


### 7.6 사용자 판단(Human-in-the-Loop)

다음 조건 중 하나라도 만족하면 자동 처리를 중단하고 사용자 판단을 요청한다.

- 최대 검수 횟수 도달 후 검수 실패
- 자동 수정이 불가능한 규칙 위반
- 등록되지 않은 위반 코드가 검수 결과에 포함된 경우
- 판단 기준이 명확하지 않은 문의
- 별도의 담당자 승인이 필요한 경우

정의되지 않은 모든 위반 사항을 규칙 기반 프로그램이 스스로 탐지할 수 있다고 가정하지 않는다.

지원하지 않는 문의 유형, 미등록 위반 코드 또는 명시적인 예외 조건을 이용하여 해당 상황을 재현한다.

사용자가 선택할 수 있는 기능은 다음과 같다.

- approve : 현재 답변 승인
- edit : 직접 수정한 답변 승인
- reject : 답변 반려

사용자 판단 역시 Swagger UI를 통해 수행할 수 있어야 한다.

사용자 판단을 기다리는 동안 HTTP 요청을 계속 유지하거나 터미널의 input()을 사용하지 않는다.

처리 상태를 저장하고 별도의 API 요청을 통해 사용자 판단을 반영한다.

가능하면 LangGraph의 interrupt(), Command(resume=...), InMemorySaver를 활용한다.

수업에서 사용한 방식과 호환성을 고려하여 단순하게 구현한다.


## 8. LangGraph 설계

하나의 LangGraph 워크플로를 구성한다.

필수 구성 요소

- StateGraph
- START
- END
- add_node()
- add_edge()
- add_conditional_edges()
- compile()
- invoke()

### 8.1 Node 구성

| Node | 역할 |
|---|---|
| writer | 최초 답변 작성 |
| reviewer | 규칙 기반 답변 검수 |
| rewriter | 위반 사항 수정 |
| human_review | 사용자 판단 요청 및 반영 |
| finalize | 최종 결과 정리 |

### 8.2 실행 흐름

START
  → Writer
  → Reviewer
      ├─ 검수 통과 → Finalize → END
      ├─ 수정 가능 및 검수 3회 미만 → Rewriter → Reviewer
      ├─ 자동 수정 불가 → Human Review
      ├─ 미등록 위반 코드 → Human Review
      └─ 3차 검수 실패 → Human Review

Human Review
  → 사용자 승인 / 직접 수정 / 반려
  → Finalize
  → END

조건부 분기는 LangGraph의 Conditional Edge를 사용하여 구현한다.

단순한 Python while문으로 전체 워크플로를 대체하지 않는다.


### 8.3 State 설계

다음 상태 정보를 참고하여 설계한다.

- request_id
- inquiry
- category
- original_answer
- current_answer
- review_count
- violations
- review_history
- status
- human_decision
- final_answer

필요에 따라 항목을 추가하거나 조정할 수 있다.

각 검수 단계에서 다음 이력을 저장한다.

- 검수 차수
- 검수 대상 답변
- 위반 규칙
- 검수 결과
- 수정된 답변
- 다음 실행 노드

사용자가 Swagger UI의 응답 결과를 통해 LangGraph의 실행 과정을 확인할 수 있도록 한다.


## 9. FastAPI 구현

다음 REST API를 구현한다.

### 9.1 서비스 상태 확인

GET /health

응답 예시

{
    "status": "ok"
}


### 9.2 고객문의 등록 및 검수 실행

POST /reviews

요청 예시

{
    "inquiry": "주문한 상품이 아직 도착하지 않았습니다."
}

응답 예시

{
    "request_id": "생성된 UUID",
    "category": "delivery",
    "status": "completed",
    "review_count": 2,
    "original_answer": "배송 중입니다. 조금만 기다리세요.",
    "final_answer": "안녕하세요, 고객님. 배송 지연으로 불편을 드려 죄송합니다. 주문번호를 알려주시면 배송 현황을 확인하여 안내해 드리겠습니다.",
    "review_history": []
}

실제 응답에는 검수 이력을 포함한다.


### 9.3 검수 결과 조회

GET /reviews/{request_id}

저장된 요청의 현재 상태와 검수 이력을 반환한다.


### 9.4 사용자 판단 처리

POST /reviews/{request_id}/decision

승인 예시

{
    "decision": "approve"
}

직접 수정 예시

{
    "decision": "edit",
    "answer": "안녕하세요, 고객님. 담당 부서 확인 후 다시 안내해 드리겠습니다."
}

반려 예시

{
    "decision": "reject"
}


### 9.5 상태값 정의

다음 상태값을 일관되게 사용한다.

- completed : 자동 검수 완료
- pending_human : 사용자 판단 대기
- approved : 사용자 승인
- edited : 사용자 직접 수정 후 승인
- rejected : 사용자 반려

사용자 판단 대기 상태에서는 승인되지 않은 답변을 최종 확정 답변으로 반환하지 않는다.


### 9.6 예외 처리

다음 예외 상황을 처리한다.

- 빈 고객문의
- 공백으로만 구성된 고객문의
- 존재하지 않는 request_id
- 잘못된 decision 값
- edit 요청 시 수정 답변 누락
- 이미 완료된 요청에 대한 중복 승인
- 사용자 판단 대상이 아닌 요청에 대한 승인

HTTP 상태 코드는 상황에 맞게 404, 409, 422 등을 사용한다.


## 10. Swagger UI

별도의 프론트엔드는 구현하지 않는다.

모든 기능은 FastAPI에서 제공하는 Swagger UI를 이용하여 실행하고 테스트한다.

접속 주소

http://localhost:8000/docs

각 API에 다음 내용을 작성한다.

- 한글 API 제목
- API 기능 설명
- 요청 데이터 설명
- 응답 데이터 설명
- 실행 가능한 요청 예시
- 예상 처리 결과

Swagger UI에서 Example Value를 선택하여 다양한 실행 경로를 쉽게 테스트할 수 있도록 구성한다.


## 11. 테스트 시나리오

다음 시나리오를 실제로 재현할 수 있도록 구현한다.

| 번호 | 테스트 내용 | 예상 결과 |
|---|---|---|
| TC01 | 서비스 상태 확인 | 정상 응답 |
| TC02 | 최초 답변 검수 통과 | 1회 검수 완료 |
| TC03 | 인사말 누락 | 자동 수정 후 통과 |
| TC04 | 복수 규칙 위반 | 수정 및 재검수 |
| TC05 | 3차 검수에서 통과 | 정상 완료 |
| TC06 | 3차 검수까지 실패 | 사용자 판단 대기 |
| TC07 | 자동 수정 불가능한 위반 | 즉시 사용자 판단 대기 |
| TC08 | 미등록 위반 코드 | 사용자 판단 대기 |
| TC09 | 사용자 승인 | approved |
| TC10 | 사용자 직접 수정 | edited |
| TC11 | 사용자 반려 | rejected |
| TC12 | 존재하지 않는 요청 조회 | 404 |
| TC13 | 잘못된 입력 데이터 | 422 |
| TC14 | 중복 승인 요청 | 409 |
| TC15 | 서로 다른 요청의 상태 분리 | 독립적인 처리 |

각 시나리오에 대해 다음 내용을 제공한다.

- 테스트 목적
- Swagger에서 사용할 요청 JSON
- 예상 실행 경로
- 예상 검수 횟수
- 예상 응답 상태
- 결과 확인 방법

검수 결과를 강제로 지정하는 테스트용 API 파라미터는 사용하지 않는다.

Mock 답변 생성 정책과 실제 검수 규칙을 활용하여 테스트 상황을 재현한다.

미등록 위반 코드처럼 일반적인 고객문의만으로 재현하기 어려운 경우에는 별도의 단위테스트로 검증할 수 있다.

pytest와 FastAPI TestClient를 활용한 자동화 테스트도 작성한다.


## 12. 프로젝트 디렉터리 구조

다음 구조를 참고하여 구현한다.

dev/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── state.py
│   ├── graph.py
│   ├── nodes.py
│   ├── rules.py
│   └── mock_llm.py
├── tests/
│   ├── test_rules.py
│   ├── test_graph.py
│   └── test_api.py
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── README.md
├── SOURCE_ANALYSIS.md
├── TEST_SCENARIOS.md
└── DOCKER_GUIDE.md

각 파일의 역할을 명확하게 분리한다.

프로젝트 규모에 맞게 구조를 조정할 수 있으나 모든 기능을 main.py 하나에 작성하지 않는다.


## 13. Docker 이미지 개발

### 13.1 Dockerfile 작성

FastAPI 서비스를 Docker 컨테이너 내부에서 실행할 수 있도록 Dockerfile을 작성한다.

다음 항목을 포함한다.

- Python slim 기반 이미지
- WORKDIR 설정
- requirements.txt 복사
- 라이브러리 설치
- 애플리케이션 소스 복사
- 8000 포트 설정
- Uvicorn 실행
- 0.0.0.0 호스트 설정

불필요한 파일이 이미지에 포함되지 않도록 .dockerignore를 작성한다.

컨테이너는 하나만 사용한다.

메모리 기반 상태 관리를 사용하므로 Uvicorn은 단일 워커로 실행한다.

컨테이너 재시작 시 저장된 상태가 초기화된다는 점을 문서에 명시한다.


### 13.2 실행 환경

사용자의 실행 환경은 다음과 같다.

- Windows 10 또는 Windows 11
- Docker Desktop
- Windows CMD
- 프로젝트 루트의 dev 폴더

Docker Desktop이 실행된 상태에서 사용자가 직접 명령어를 입력하여 실습한다.

모든 Docker 명령어는 Windows CMD에서 복사하여 바로 실행할 수 있도록 한 줄로 작성한다.

다음과 같은 Linux 전용 문법은 사용하지 않는다.

- 역슬래시를 이용한 여러 줄 명령
- 2>/dev/null
- || true
- export
- sudo


## 14. 1단계 — 로컬 Docker 이미지 빌드 및 테스트

사용자가 직접 다음 과정을 수행할 수 있도록 DOCKER_GUIDE.md를 작성한다.

### STEP 1. Docker 실행 확인

docker version

docker info


### STEP 2. 개발 폴더 이동

cd dev


### STEP 3. Docker 이미지 빌드

docker build -t customer-review-api:1.0 .


### STEP 4. 생성된 이미지 확인

docker images


### STEP 5. 컨테이너 생성 및 실행

docker run -d --name customer-review-container -p 8000:8000 customer-review-api:1.0


### STEP 6. 실행 중인 컨테이너 확인

docker ps


### STEP 7. 컨테이너 로그 확인

docker logs customer-review-container

docker logs -f customer-review-container


### STEP 8. Swagger UI 테스트

http://localhost:8000/docs

http://localhost:8000/health

작성된 테스트 시나리오를 이용하여 전체 기능을 확인한다.


### STEP 9. 컨테이너 중지

docker stop customer-review-container


### STEP 10. 컨테이너 재시작

docker start customer-review-container


### STEP 11. 컨테이너 삭제

docker stop customer-review-container

docker rm customer-review-container


### STEP 12. 삭제 결과 확인

docker ps -a

각 단계에 다음 내용을 간략하게 설명한다.

- 명령어의 목적
- 주요 옵션의 의미
- 실행 결과 확인 방법
- 대표적인 오류 및 해결 방법

컨테이너 삭제 후에도 Docker 이미지가 남아 있다는 점을 설명한다.

Docker Hub 배포에 사용할 로컬 이미지는 이 단계에서 삭제하지 않는다.


## 15. 2단계 — Docker Hub 배포 및 재실행

1단계 로컬 테스트를 사용자가 완료하고 정상 동작을 확인한 후 진행하도록 구성한다.

배포 명령어는 미리 문서에 작성하되 사용자의 검증과 명시적인 승인 전에는 실제 Docker Hub 배포를 수행하지 않는다.

Docker Hub 사용자 ID는 임의로 추측하지 않는다.

Windows CMD 환경변수를 사용하여 실제 계정으로 변경할 수 있도록 한다.


### STEP 1. Docker Hub 사용자 ID 설정

set DOCKER_USERNAME=본인의DockerHub아이디


### STEP 2. Docker Hub 로그인

docker login


### STEP 3. Docker Hub Repository 준비

Docker Hub에서 다음 이름의 Repository를 생성하는 방법을 설명한다.

customer-review-api

Public과 Private의 차이를 간략하게 설명한다.


### STEP 4. Docker 이미지 태그 설정

docker tag customer-review-api:1.0 %DOCKER_USERNAME%/customer-review-api:1.0


### STEP 5. 태그 확인

docker images


### STEP 6. Docker Hub 이미지 업로드

docker push %DOCKER_USERNAME%/customer-review-api:1.0


### STEP 7. Docker Hub 업로드 결과 확인

Docker Hub 웹사이트에서 Repository와 Tag를 확인하는 방법을 설명한다.


### STEP 8. 로컬 이미지 삭제

업로드 성공을 확인하고 해당 이미지를 사용하는 컨테이너가 없는 상태에서 실행한다.

docker rmi %DOCKER_USERNAME%/customer-review-api:1.0

docker rmi customer-review-api:1.0


### STEP 9. Docker Hub 이미지 다운로드

docker pull %DOCKER_USERNAME%/customer-review-api:1.0


### STEP 10. 다운로드한 이미지로 컨테이너 실행

docker run -d --name customer-review-hub-container -p 8000:8000 %DOCKER_USERNAME%/customer-review-api:1.0


### STEP 11. 서비스 재검증

docker ps

docker logs customer-review-hub-container

http://localhost:8000/docs

기존 로컬 이미지로 실행했을 때와 동일하게 동작하는지 확인한다.

소스코드와 Python 개발 환경이 없는 다른 PC에서도 Docker Desktop과 이미지 다운로드만으로 실행할 수 있다는 점을 확인할 수 있도록 한다.


### STEP 12. 컨테이너 정리

docker stop customer-review-hub-container

docker rm customer-review-hub-container


### STEP 13. 이미지 버전 관리

기능을 수정한 후 1.1 버전으로 다시 빌드하고 배포하는 명령어도 간략하게 제공한다.

- 1.0 버전 유지
- 1.1 버전 빌드
- 1.1 버전 태그 설정
- 1.1 버전 Push
- 특정 버전 Pull
- 이전 버전으로 복구


## 16. 문서 작성 기준

### README.md

- 프로젝트 개요
- 사용 기술 스택
- 디렉터리 구조
- 프로그램 실행 흐름
- LangGraph 워크플로 다이어그램
- 로컬 실행 방법
- Swagger 접속 방법
- Docker 실행 방법
- 관련 문서 링크

### SOURCE_ANALYSIS.md

- 기존 수업 소스코드 분석
- 기존 기술 스택
- 이번 프로젝트에 적용한 기술
- 기존 코드와 신규 프로젝트의 연결 관계
- 추가로 적용한 기술 및 적용 이유

### TEST_SCENARIOS.md

- Swagger 테스트 시나리오
- 복사 가능한 요청 JSON
- 예상 응답
- 검수 차수별 상태 변화
- 사용자 판단 처리 방법
- 자동화 테스트 실행 방법
- 실제 테스트 결과

### DOCKER_GUIDE.md

- Docker Desktop 실행 확인
- Dockerfile 주요 명령어 설명
- 이미지 빌드
- 컨테이너 생성
- 컨테이너 실행 및 테스트
- 로그 확인
- 중지 및 재시작
- 컨테이너 삭제
- Docker Hub 배포
- 이미지 다운로드
- 컨테이너 재생성
- 이미지 버전 관리
- 주요 오류 해결 방법

모든 문서는 자연스러운 한국어로 작성한다.

워크플로 다이어그램은 Mermaid 문법을 사용한다.


## 17. 개발 범위 제한

이번 프로젝트에서는 다음 기능을 추가하지 않는다.

- 실제 LLM API 연동
- 벡터 데이터베이스
- RAG
- PostgreSQL
- Redis
- 별도의 데이터베이스 서버
- 사용자 회원가입 및 로그인
- JWT 인증
- React
- Streamlit
- 별도의 프론트엔드
- Docker Compose
- Kubernetes
- CI/CD
- 클라우드 서버 구축
- 불필요한 마이크로서비스 구조

프로그램 하나, LangGraph 하나, FastAPI 서비스 하나, Docker 이미지 하나를 기본 구조로 한다.


## 18. 개발 및 검증 순서

다음 순서대로 실제 작업을 수행한다.

1. 기존 수업 폴더 확인
2. 기존 소스코드 분석 및 요약
3. dev 폴더 생성 또는 확인
4. 프로젝트 구조 설계
5. Pydantic 모델 작성
6. LangGraph State 작성
7. Mock 답변 생성 함수 작성
8. 검수 규칙 작성
9. LangGraph Node 작성
10. Conditional Edge 및 반복 처리 구현
11. 사용자 판단 기능 구현
12. FastAPI 구현
13. Swagger 예시 구성
14. 단위테스트 및 API 테스트 작성
15. 실행 가능한 환경에서 자동화 테스트 수행
16. 발견된 오류 수정 및 재검증
17. Dockerfile 및 .dockerignore 작성
18. Docker 실행 및 배포 문서 작성
19. 최종 소스코드 및 문서 검토
20. 작업 결과 보고

Docker 이미지 빌드, 컨테이너 생성 및 삭제, Docker Hub 로그인 및 배포는 사용자가 직접 수행할 수 있도록 명령어를 제공한다.

사용자 대신 임의로 실행하지 않는다.


## 19. 최종 완료 조건

다음 조건을 모두 만족하도록 구현한다.

- [ ] 기존 수업 소스코드 분석 완료
- [ ] dev 폴더 내부에 독립적인 프로젝트 구성
- [ ] 실제 LLM 없이 실행 가능
- [ ] LangGraph 기반 워크플로 구현
- [ ] 규칙 기반 검수 구현
- [ ] 검수 실패에 따른 자동 수정 구현
- [ ] 최대 3회 검수 제한 구현
- [ ] 사용자 판단 기능 구현
- [ ] 요청별 독립적인 상태 관리
- [ ] FastAPI 서비스 구현
- [ ] Swagger UI에서 전체 기능 테스트 가능
- [ ] 검수 이력 확인 가능
- [ ] 자동화 테스트 코드 작성
- [ ] Dockerfile 작성
- [ ] Docker 이미지 빌드 명령어 제공
- [ ] 컨테이너 생성 및 관리 명령어 제공
- [ ] Docker Hub 배포 명령어 제공
- [ ] Docker Hub 이미지 다운로드 및 재실행 명령어 제공
- [ ] Windows CMD 호환 명령어 제공
- [ ] 실행 및 테스트 문서 작성


## 20. 최종 결과 보고

개발 완료 후 다음 내용을 간결하게 보고한다.

1. 기존 수업 소스코드 분석 결과
2. 적용한 기술 스택
3. 생성한 파일 및 디렉터리 구조
4. LangGraph 실행 흐름
5. 구현된 API 목록
6. 자동화 테스트 실행 결과
7. 사용자가 최초로 실행할 Docker 명령어
8. Swagger 접속 주소
9. 사용자가 직접 확인해야 하는 항목
10. Docker Hub 배포 진행 방법

직접 실행하여 검증한 항목과 사용자의 로컬 환경에서 검증해야 하는 항목을 명확하게 구분한다.

실행하지 않은 테스트를 성공으로 보고하지 않는다.


## 21. 핵심 지시사항

이번 작업은 교시별 교안 제작이 아니다.

1차시, 2차시 등의 수업 단위로 구성하지 않는다.
학습 목표, 형성평가, 교육 시간표 등은 작성하지 않는다.

기존 수업에서 학습한 기술을 활용하여 실제 동작하는 하나의 프로그램을 개발하고, Docker 이미지로 패키징하여 배포하고 관리하는 전체 과정을 경험하는 것이 핵심 목적이다.

지나치게 복잡한 설계나 고급 기술의 추가를 지양한다.

학습자가 소스코드를 읽고 다음 흐름을 명확하게 이해할 수 있도록 작성한다.

고객문의 접수
→ 답변 작성
→ 규칙 기반 검수
→ 자동 수정 및 재검수
→ 최종 승인 또는 사용자 판단
→ FastAPI 서비스 제공
→ Docker 이미지 빌드
→ 컨테이너 실행
→ Swagger 테스트
→ Docker Hub 배포
→ 이미지 다운로드
→ 컨테이너 재실행

계획만 작성하고 작업을 종료하지 않는다.

위 요구사항에 따라 기존 소스코드 분석부터 실제 프로그램 개발, 테스트, Dockerfile 작성 및 배포 문서 작성까지 완료하라.