# Docker 실습 | DB와 앱이 제대로 작동하는지 확인하기

```mermaid
flowchart LR
    PC["터미널"] -->|"GET 또는 POST"| API["FastAPI"]
    Docker["Docker 상태 검사"] -->|"GET 요청"| API
    API -->|"DB 연결 확인 · 5교시는 티켓 번호 저장"| DB["PostgreSQL"]
```

| 교시 | 오늘 할 일 | 어떻게 할까? |
| --- | --- | --- |
| [1교시](01_상태확인.md) | DB를 끄고 503을 확인한 뒤 DB만 다시 켠다. | 직접 `docker compose start db` 입력 |
| [2교시](02_자동재시작.md) | 앱을 오류로 끝내고 다시 켜진 횟수를 확인한다. | Docker의 `restart` 설정 |
| [3교시](03_오류원인찾기.md) | 입력한 번호, DB, 앱 중 어디에 문제가 생겼는지 찾는다. | HTTP 코드와 `docker compose ps -a`를 함께 본다. |
| [4교시](04_재시작횟수.md) | 앱이 계속 꺼질 때 몇 번까지 다시 켜지는지 센다. | 로그에 찍힌 `START`와 `RestartCount`를 비교한다. |
| [5교시](05_저장하기전에꺼지면.md) | 501번을 저장하기 전에 앱이 꺼지면 어떻게 될까? | 앱 로그와 PostgreSQL에 남은 번호를 비교한다. |

1·2교시에는 `/health`를 연다. 3교시에는 `/tickets/101`을 열고 101을 0으로 바꿔 본다. 4교시에는 DB 이름을 고친 뒤 102번으로 확인한다.

5교시에는 `/health`로 앱이 돌아왔는지 보고, PostgreSQL에서 501번을 직접 찾는다.

[설치 안내와 처음 입력할 명령](00_설치안내.md) · [1교시 폴더](lab/01_db/) · [2교시 폴더](lab/02_panic/) · [3교시 폴더](lab/03_check/) · [4교시 폴더](lab/04_retry/) · [5교시 폴더](lab/05_before_save/)
