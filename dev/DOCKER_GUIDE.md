# 고객문의 검수 API 1.1 · Docker 빌드부터 Docker Hub 재실행까지

**이미지는 공유하고, OpenAI API 키는 실행하는 사람이 자신의 PC에서 준비합니다.** `docker build`와 `docker push`에는 키가 필요 없습니다. 답변 작성과 검수에 사용할 키는 컨테이너를 만들 때 `--env-file .env`로 전달합니다.

Windows 10/11에서 Docker Desktop을 Linux 컨테이너 모드로 시작하고 **명령 프롬프트(CMD)**에서 한 줄씩 실행하세요.

| 사용자 | 시작 위치 | 준비할 것 |
|---|---|---|
| 배포자 | 1~7단계에서 빌드, 로컬 검증, 업로드, 로컬 정리 | `C:\AIO_P4_S3\dev`의 소스와 기존 `.env`, Docker Hub 쓰기 권한 |
| 같은 PC에서 다시 받는 배포자 | 7단계 완료 후 8~9단계 | 기존 `dev\.env`를 그대로 사용 |
| 외부 협력자 또는 공개 이미지 사용자 | **8단계부터** 시작 | Docker Desktop과 본인의 OpenAI API 키. Python과 소스 코드는 필요 없음 |

| 설정 | 용도 | 적용 범위 |
|---|---|---|
| `DOCKER_USERNAME` | Docker Hub 업로드 계정 `leeky0502` | 배포자의 CMD 창에서만 설정 |
| `OPENAI_API_KEY` | 문의 작성·검수에 사용하는 비밀 키 | 실행하는 사람의 `.env`에만 저장 |
| `OPENAI_MODEL` | 모델 선택. 기본값은 `gpt-4.1-mini` | 실행하는 사람의 `.env`에서 지정 가능 |

> **키 보호** · 현재 `.gitignore`와 `.dockerignore`는 `.env`를 제외합니다. Dockerfile이나 빌드 인수에 키를 넣지 마세요. 컨테이너 관리 권한이 있으면 환경변수를 읽을 수 있으므로 `docker inspect` 전체 출력이나 `.env`를 공유하지 마세요. [Docker 환경변수 안내](https://docs.docker.com/reference/cli/docker/container/run/#env) · [OpenAI API 키 관리 원칙](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety)

## 1. 배포자 작업 폴더와 .env 확인

```cmd
cd /d C:\AIO_P4_S3\dev
docker version
docker info
dir /a /b .env*
```

Docker의 Client와 Server가 모두 표시되고 파일 이름이 정확히 `.env`인지 확인합니다. `.env.txt`로 저장되어 있으면 확장자를 수정하세요. 이미 키를 설정했다면 기존 파일을 유지합니다.

처음 설정하는 경우에만 아래 명령으로 파일을 엽니다.

```cmd
notepad .env
```

아래 예시의 `본인의_OpenAI_API_키`를 실제 키로 교체합니다. UTF-8 일반 텍스트로 저장하고, 값에 따옴표를 붙이거나 등호 앞뒤에 공백을 넣지 마세요.

```dotenv
OPENAI_API_KEY=본인의_OpenAI_API_키
OPENAI_MODEL=gpt-4.1-mini
```

`--env-file`은 파일의 변수들을 컨테이너에 전달합니다. 이 서비스에 필요한 두 항목만 넣고 다른 서비스의 비밀값은 분리하세요.

## 2. 로컬 이미지 빌드와 실행

기존 규칙 기반 버전 `1.0`을 보존하기 위해 OpenAI 연동 버전은 `1.1`로 빌드합니다.

```cmd
docker build -t customer-review-api:1.1 .
docker image ls customer-review-api:1.1
docker ps -a
```

`-t`는 이미지 이름과 태그를 지정합니다. 마지막 점(`.`)은 현재 폴더를 빌드에 사용한다는 뜻입니다. 이미지 목록에 `customer-review-api`와 `1.1`이 표시되는지 확인하세요. 기존 컨테이너나 로컬 Uvicorn이 8000번 포트를 사용 중이면 먼저 중지합니다.

```cmd
docker run -d --name customer-review-llm --env-file .env -p 127.0.0.1:8000:8000 customer-review-api:1.1
docker ps
docker logs customer-review-llm
```

| 옵션 | 의미 |
|---|---|
| `-d` | 백그라운드로 실행합니다. |
| `--name customer-review-llm` | 로컬 검증용 컨테이너에 이름을 붙입니다. |
| `--env-file .env` | 현재 CMD 폴더의 파일을 읽어 컨테이너에 환경변수를 전달합니다. |
| `-p 127.0.0.1:8000:8000` | 인증 기능이 없는 실습용 API를 내 PC의 8000번 포트에서만 엽니다. |

컨테이너가 **Up**이고 로그에 Uvicorn 시작 메시지가 보이면 다음으로 진행합니다.

## 3. 서버와 OpenAI 연동을 따로 확인

### 서버 상태

```cmd
curl.exe -i http://localhost:8000/health
```

HTTP 200과 `{"status":"ok"}`가 나오면 서버가 응답하는 상태입니다. **키가 없어도 이 요청은 성공할 수 있습니다.** 실제 연동은 아래 문의 등록으로 확인하세요.

### 답변 작성과 검수

[Swagger UI](http://localhost:8000/docs)에서 **POST /reviews → Try it out**을 선택합니다. 아래 JSON을 붙여 넣고 **Execute**를 누릅니다. 실제 문의가 OpenAI로 전송되고 API 사용료가 발생할 수 있으므로 개인정보가 없는 예시를 사용하세요.

```json
{"inquiry":"주문한 상품이 아직 도착하지 않았습니다. 배송 상태를 어떻게 확인하나요?"}
```

**Server response**에서 HTTP 200과 `original_answer`, `review_count`, `review_history`를 확인합니다. 답변과 검수 횟수는 실행마다 달라질 수 있습니다. 검수는 1~3회이며, `completed`이면 `final_answer`에 확정 답변이 있습니다. `pending_human`이면 이력의 위반 사유를 확인하세요.

### 사용자 판단과 조회

**POST /reviews**에 다음 문의를 새로 등록합니다. 전액 환불 요청은 담당자 판단 대상으로 지정되어 있습니다.

```json
{"inquiry":"전액 환불해 주세요."}
```

1. `status`가 `pending_human`이고 `final_answer`가 `null`인지 확인합니다. 응답에서 `request_id` 값만 복사합니다.
2. **POST /reviews/{request_id}/decision**의 경로 입력란에 복사한 UUID를 넣고 아래 본문을 실행합니다.

```json
{"decision":"edit","answer":"안녕하세요, 고객님. 불편을 드려 죄송합니다. 주문번호를 알려주시면 담당자가 전액 환불 가능 여부를 확인한 뒤 안내해 드리겠습니다."}
```

3. **GET /reviews/{request_id}**에 같은 UUID를 넣습니다. `status`가 `edited`이고 `final_answer`가 입력한 문구와 일치하면 됩니다.

컨테이너를 중지하면 메모리에 저장한 문의와 판단 이력이 사라집니다. 필요한 결과는 중지 전에 기록하세요. **배포자는 로컬 검증을 마친 후 4단계로 진행합니다. 외부 사용자는 9단계의 확인 목록으로 돌아가세요.**

## 4. Docker Hub 저장소 준비

[Docker Hub](https://hub.docker.com/)에서 **My Hub → Repositories**를 엽니다. `leeky0502/customer-review-api`가 있으면 기존 저장소를 사용하고 **Tags**에서 `1.1`이 이미 있는지 확인합니다. 기존 태그를 보존해야 한다면 새 버전을 정해 빌드부터 다운로드까지 일관되게 사용하세요.

저장소가 없다면 **Create repository**를 선택합니다.

| 항목 | 입력하거나 선택할 값 |
|---|---|
| Namespace | `leeky0502` |
| Repository Name | `customer-review-api` |
| Visibility | 누구나 다운로드할 수 있는 Public 또는 허가한 계정만 접근하는 Private |

이미지에는 앱 소스가 포함됩니다. 공개 범위를 확인하고 **Create**를 누릅니다. [Docker 저장소 생성 안내](https://docs.docker.com/docker-hub/repos/create/)

## 5. 배포자 CMD에서 Docker Hub 계정 설정과 로그인

```cmd
set "DOCKER_USERNAME=leeky0502"
echo %DOCKER_USERNAME%
echo %DOCKER_USERNAME%/customer-review-api:1.1
```

아래처럼 실제 이름이 표시되어야 합니다.

```text
leeky0502
leeky0502/customer-review-api:1.1
```

출력에 `%DOCKER_USERNAME%`이 그대로 보이면 같은 CMD 창에서 `set`을 다시 실행하세요. 새 창을 열면 이 설정을 다시 해야 합니다. 이 변수는 이미지 이름에만 사용하며 `.env`에 넣을 필요가 없습니다.

```cmd
docker login
```

브라우저 인증 안내에 따라 저장소에 쓰기 권한이 있는 계정으로 로그인하고 **Login Succeeded**를 확인합니다. [CMD 환경변수 설정](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/set_1) · [Docker 로그인 안내](https://docs.docker.com/reference/cli/docker/login/)

## 6. 태그 지정과 업로드

```cmd
docker tag customer-review-api:1.1 %DOCKER_USERNAME%/customer-review-api:1.1
docker image ls
```

`customer-review-api:1.1`과 `leeky0502/customer-review-api:1.1`의 **IMAGE ID**가 같은지 확인합니다. 태그를 지정하면 로컬 이미지에 이름이 하나 더 붙습니다. 실제 업로드는 다음 명령으로 진행합니다.

```cmd
docker push %DOCKER_USERNAME%/customer-review-api:1.1
```

**아래 두 가지를 확인하기 전에는 로컬 이미지를 삭제하지 마세요.**

- 업로드가 성공했고 마지막 출력에 `digest: sha256:...`가 보입니다. 다운로드 후 비교할 수 있도록 값을 기록합니다.
- Docker Hub의 **leeky0502/customer-review-api → Tags**에서 버전 `1.1`과 갱신 시간을 확인했습니다.

협력자에게는 이미지 이름 `leeky0502/customer-review-api:1.1`과 필요하면 digest를 전달하세요. 배포자의 `.env`나 API 키는 전달하지 않습니다.

## 7. 배포자 PC에서 로컬 컨테이너와 이미지 정리

같은 PC에서 Docker Hub에 올린 이미지를 다시 받아 검증할 때 진행합니다. 외부 협력자는 이 단계를 건너뜁니다.

```cmd
docker ps -a --filter ancestor=customer-review-api:1.1
```

목록에서 2단계의 `customer-review-llm`을 확인한 뒤 중지하고 삭제합니다. 이미 중지했다면 `stop`을 건너뜁니다.

```cmd
docker stop customer-review-llm
docker rm customer-review-llm
docker ps -a --filter ancestor=customer-review-api:1.1
docker ps -a --filter ancestor=%DOCKER_USERNAME%/customer-review-api:1.1
```

두 목록에 참조 중인 컨테이너가 없고 6단계에서 업로드를 확인한 경우에만 아래 두 로컬 태그를 제거합니다. 다른 작업의 컨테이너가 남아 있으면 강제로 삭제하지 마세요.

```cmd
docker rmi %DOCKER_USERNAME%/customer-review-api:1.1
docker rmi customer-review-api:1.1
docker image ls customer-review-api:1.1
docker image ls %DOCKER_USERNAME%/customer-review-api:1.1
```

두 목록에서 태그가 모두 사라졌는지 확인합니다. 공유 레이어나 빌드 캐시는 남을 수 있습니다. Docker Hub의 이미지와 PC의 `.env` 파일은 유지됩니다. [Docker 이미지 삭제 안내](https://docs.docker.com/reference/cli/docker/image/rm/)

## 8. 실행할 PC에서 .env 준비와 이미지 다운로드

배포자가 Docker Hub에 **1.1**을 올린 후 진행합니다. 두 경우 중 해당하는 방법으로 폴더를 준비하세요.

### A. 외부 협력자 또는 공개 이미지 사용자

Docker Desktop을 시작하고 CMD에서 본인이 쓸 폴더를 만듭니다.

```cmd
if not exist "%USERPROFILE%\customer-review" mkdir "%USERPROFILE%\customer-review"
cd /d "%USERPROFILE%\customer-review"
notepad .env
```

본인의 [OpenAI API 키](https://platform.openai.com/api-keys)를 사용합니다. 아래 첫 줄의 예시 값을 교체하고 파일 이름을 정확히 `.env`로 저장하세요. 메모장의 다른 이름으로 저장에서 파일 형식을 **모든 파일**로 선택하면 `.txt`가 붙는 것을 막을 수 있습니다.

```dotenv
OPENAI_API_KEY=본인의_OpenAI_API_키
OPENAI_MODEL=gpt-4.1-mini
```

### B. 같은 PC에서 다시 받는 배포자

기존 파일이 있는 폴더로 이동합니다. 키를 다시 입력할 필요가 없습니다.

```cmd
cd /d C:\AIO_P4_S3\dev
```

### 공통 다운로드

아래 명령의 `leeky0502`는 **이미지를 올린 계정**입니다. 그대로 복사하세요. Public 저장소는 아래 명령부터 실행하고, Private 저장소는 먼저 `docker login`으로 읽기 권한이 있는 본인 계정에 로그인합니다.

```cmd
dir /a /b .env*
docker pull leeky0502/customer-review-api:1.1
docker image ls --digests leeky0502/customer-review-api:1.1
```

파일 목록에 `.env`가 있고 이미지 태그가 `1.1`인지 확인합니다. 업로드한 digest를 알고 있다면 다운로드 결과의 **Digest**와 비교하세요. [Docker 이미지 다운로드 안내](https://docs.docker.com/reference/cli/docker/image/pull/)

## 9. 내려받은 이미지로 실행하고 검증

8단계에서 선택한 **`.env`가 있는 폴더**에서 실행합니다. 다른 프로그램이 8000번 포트를 사용 중이면 먼저 중지하세요.

```cmd
docker run -d --name customer-review-hub-llm --env-file .env -p 127.0.0.1:8000:8000 leeky0502/customer-review-api:1.1
docker ps
docker logs customer-review-hub-llm
```

로그에 Uvicorn 시작 메시지가 보이면 다음 명령을 실행합니다.

```cmd
curl.exe -i http://localhost:8000/health
```

[Swagger UI](http://localhost:8000/docs)에서 **3단계의 배송 문의와 전액 환불 요청**을 실행합니다. 이전 컨테이너의 UUID는 사용할 수 없습니다. 새 응답에서 받은 `request_id`로 판단과 조회를 진행하세요.

- [ ] `docker ps`의 IMAGE 열에 `leeky0502/customer-review-api:1.1`이 보입니다.
- [ ] `GET /health`가 HTTP 200과 `{"status":"ok"}`를 반환합니다.
- [ ] `POST /reviews`에서 새 답변과 1~3회의 검수 이력이 반환됩니다.
- [ ] 전액 환불 요청이 `pending_human`으로 이관되고 직접 수정 후 `edited`로 조회됩니다.

### 실행을 마친 후 선택 사항

계속 사용하려면 실행 상태로 둡니다. 실습을 끝내고 컨테이너를 정리할 때만 아래 명령을 실행합니다. 내려받은 이미지와 PC의 `.env`는 유지됩니다.

```cmd
docker stop customer-review-hub-llm
docker rm customer-review-hub-llm
docker ps -a
```

## API 키나 모델을 변경한 경우

`.env`를 수정한 뒤 기존 컨테이너를 단순히 재시작하면 생성 당시의 환경변수가 유지됩니다. **이미지 재빌드 없이 컨테이너를 다시 생성**하면 새 설정이 적용됩니다. 기존 검수 이력은 사라지므로 먼저 필요한 결과를 기록하세요.

- 로컬 빌드 이미지를 쓴 경우 `docker stop customer-review-llm`과 `docker rm customer-review-llm`을 실행한 뒤 2단계의 `docker run`을 다시 실행합니다.
- Hub에서 받은 이미지를 쓴 경우 9단계의 정리 명령을 실행하고, 변경한 `.env`가 있는 폴더에서 9단계의 `docker run`을 다시 실행합니다.

## 자주 발생하는 오류

| 증상 | 확인 및 해결 방법 |
|---|---|
| `.env` 파일을 찾을 수 없음 | `cd`로 현재 경로를, `dir /a /b .env*`로 파일 이름을 확인합니다. 파일이 있는 폴더에서 실행하세요. |
| `/health`는 성공하지만 `/reviews`가 503 | Swagger 응답의 `detail`을 확인합니다. 키 누락은 `--env-file .env`와 변수 이름을 확인한 뒤 컨테이너를 다시 만듭니다. 인증 실패, 모델 접근 권한, 한도 오류는 해당 OpenAI 프로젝트에서 확인합니다. |
| `invalid reference format` | 배포자는 5단계의 두 `echo` 결과를 확인합니다. 다운로드와 실행에는 `leeky0502/customer-review-api:1.1`을 그대로 사용하세요. |
| `manifest unknown` 또는 `No such image` | Hub의 Tags에서 `1.1` 업로드 여부를 확인합니다. 로컬 빌드 이미지는 2단계, Hub 이미지는 8단계에서 확인하세요. |
| `denied` 또는 `unauthorized` | Docker Hub 로그인 계정과 저장소 권한을 확인합니다. 업로드에는 쓰기 권한, 비공개 이미지 다운로드에는 읽기 권한이 필요합니다. |
| `port is already allocated` | `docker ps`로 포트를 사용하는 컨테이너를 확인합니다. 로컬 Uvicorn이 사용 중이면 해당 창에서 Ctrl+C로 종료합니다. |
| `container name ... is already in use` | `docker ps -a`로 기존 컨테이너를 확인합니다. 설정이 같으면 중지된 컨테이너를 `docker start`로 시작할 수 있습니다. 이미지나 키를 변경했다면 해당 실습 컨테이너만 정리하고 새로 만드세요. |
| `image is being used` 또는 `conflict` | 7단계에서 중지된 컨테이너까지 확인합니다. 다른 작업의 컨테이너나 이미지는 유지하세요. |
