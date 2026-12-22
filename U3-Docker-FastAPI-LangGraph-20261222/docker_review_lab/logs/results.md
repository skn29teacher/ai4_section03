# 50일차 실습 실행 기록

[교안으로 돌아가기](../../readme.md)

Windows PowerShell과 Linux 컨테이너에서 실행한 표준 출력입니다. 빌드와 이미지 다운로드는 결과를 확인하는 줄만 발췌했습니다.

## 1교시 · Docker 실행 환경과 이미지·컨테이너 구분

기본 실습 · [01_engine.py](../01_engine.py)

```text
Python 3.13.17
context desktop-linux
client / server 29.9.2 / 29.9.2
engine linux / x86_64
```

미션 정답 · [answer_01.py](../answer_01.py)

```text
3.13-slim: Pulling from library/python
Digest: sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534
Status: Image is up to date for python:3.13-slim
docker.io/library/python:3.13-slim
linux/amd64
Python 3.13.18
```

## 2교시 · LangGraph로 리뷰 검토 로직 분리

기본 실습 · [review_graph.py](../review_graph.py)

```text
1 escalated 1 ['사과', '문의 경로']
2 approved 2 []
```

미션 정답 · [answer_02.py](../answer_02.py)

```text
배송 지연 approved 2 []
결제 오류 escalated 1 ['사과', '문의 경로', '담당자 확인']
```

## 3교시 · FastAPI로 검토 요청과 응답 만들기

기본 실습 · [api.py](../api.py)

```text
{'service': 'day50-review', 'ok': True}
200 {'status': 'approved', 'attempt': 2, 'issues': [], 'draft': '배송 문제로 불편을 드려 죄송합니다. 고객센터로 주문번호를 보내 주시면 확인하겠습니다.'}
```

미션 정답 · [answer_03.py](../answer_03.py)

```text
limit 0 422 greater_than_equal
limit '2' 422 int_type
review '  ' 422 string_too_short
debug True 422 extra_forbidden
```

## 4교시 · 로컬에서 네 가지 응답을 기준으로 기록하기

기본 실습 · [local_checks.py](../local_checks.py)

```text
PASS 즉시 승인 200 approved
PASS 수정 후 승인 200 approved
PASS 한도 소진 200 escalated
PASS 입력 오류 422 validation_error
```

미션 정답 · [answer_04.py](../answer_04.py)

```text
1 200 escalated ['보상 단정']
2 200 approved []
```

## 5교시 · Dockerfile 작성과 빌드 입력 선별

기본 실습 · [05_context.py](../05_context.py)

```text
빌드 입력 .dockerignore, Dockerfile, api.py, requirements.txt, review_graph.py
의존성 fastapi==0.168.1
의존성 langgraph==1.3.3
의존성 pydantic==2.14.4
의존성 uvicorn==0.57.0
```

미션 정답 · [answer_05.py](../answer_05.py)

```text
줄 번호 4 5 6
.env 제외
answer_05.py 제외
api.py 포함
```

## 6교시 · 리뷰 서비스 이미지 빌드와 내부 검증

기본 실습 · [06_build.py](../06_build.py)

```text
#10 naming to docker.io/library/day50-review:1.0 done
#10 unpacking to docker.io/library/day50-review:1.0 2.1s done
day50-review:1.0 | linux/amd64 | /app | 10001:10001
```

미션 정답 · [answer_06.py](../answer_06.py)

```text
UID 10001 GID 10001
앱 폴더 ['api.py', 'requirements.txt', 'review_graph.py']
```

## 7교시 · 컨테이너 실행과 호스트 포트 연결

기본 실습 · [serve.py](../serve.py)

```text
127.0.0.1:18550 -> 8000 {'service': 'day50-review', 'ok': True}
200 {'status': 'approved', 'attempt': 2, 'issues': [], 'draft': '파손 문제로 불편을 드려 죄송합니다. 고객센터로 주문번호를 보내 주시면 확인하겠습니다.'}
실습 컨테이너 종료
```

미션 정답 · [answer_07.py](../answer_07.py)

```text
호스트 18551 -> 컨테이너 8000
/health 200
/missing 404
/review 422
```

## 8교시 · 로컬·컨테이너 응답 대조와 재실행

기본 실습 · [08_compare.py](../08_compare.py)

```text
1 즉시 승인 200 일치
1 수정 후 승인 200 일치
1 한도 소진 200 일치
1 입력 오류 422 일치
1번째 컨테이너 종료
2 즉시 승인 200 일치
2 수정 후 승인 200 일치
2 한도 소진 200 일치
2 입력 오류 422 일치
2번째 컨테이너 종료
PASS 8/8
```

미션 정답 · [answer_08.py](../answer_08.py)

```text
1 200 escalated ['담당자 확인'] 일치
2 200 escalated ['담당자 확인'] 일치
```
