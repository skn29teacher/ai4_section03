# 고객문의 검수 API를 Docker Hub에 올리고 다시 실행하기

Windows **명령 프롬프트(CMD)**에서 로컬 이미지와 Docker Hub에서 다시 받은 이미지가 같은 응답을 내는지 확인합니다. Docker Desktop을 Linux 컨테이너 모드로 시작하고, 명령은 한 줄씩 실행하세요. 앞에 표시되는 `(.venv) C:\AIO_P4_S3\dev>`는 입력하지 않습니다.

- **배포자(1~7단계)**는 이미지를 빌드하고 로컬에서 검증한 뒤 환경변수로 태그를 지정해 Docker Hub에 올립니다. 업로드를 확인한 후 로컬 이미지를 정리합니다.
- **외부 협력자와 공개 이미지 사용자(8~9단계)**는 Docker Desktop을 실행하고 **8단계부터** 시작하세요. 환경변수 설정이나 소스 코드 없이 배포자가 올린 이미지를 그대로 실행할 수 있습니다.

| 구분 | 이 가이드에서 사용하는 값 |
|---|---|
| 빌드 폴더 | `C:\AIO_P4_S3\dev` |
| 로컬 이미지 | `customer-review-api:1.0` |
| 배포자가 태그 지정·업로드에 쓰는 이름 | `%DOCKER_USERNAME%/customer-review-api:1.0` |
| 외부 사용자가 다운로드·실행할 이미지 | `leeky0502/customer-review-api:1.0` |
| 로컬 검증용 컨테이너 | `customer-review-container` |
| 다운로드 후 검증용 컨테이너 | `customer-review-hub-container` |
| 서비스 주소 | [Swagger UI](http://localhost:8000/docs) · [상태 확인](http://localhost:8000/health) |

이미 로컬 테스트를 마쳤고 `customer-review-api:1.0`이 있다면 **4단계**부터 진행하세요. 앞서 `invalid reference format` 오류가 났다면 **5단계**에서 환경변수를 다시 설정하세요.

## 1. Docker와 작업 폴더 확인

```cmd
cd /d C:\AIO_P4_S3\dev
dir /a
docker version
docker info
```

폴더에 `Dockerfile`, `.dockerignore`, `requirements.txt`, `app`이 있고 Docker의 **Client와 Server**가 모두 표시되는지 확인합니다. Server 연결에 실패하면 Docker Desktop의 엔진이 시작된 뒤 다시 시도하세요. Python 가상환경 활성화는 필요 없습니다.

## 2. 로컬 이미지 빌드와 컨테이너 실행

```cmd
docker build -t customer-review-api:1.0 .
docker image ls customer-review-api:1.0
docker ps -a
```

`-t`로 이름과 버전을 지정합니다. 마지막 점(`.`)은 현재 폴더를 빌드에 사용한다는 뜻입니다. 목록에 `customer-review-api`와 태그 `1.0`이 보이는지 확인하세요.

로컬에서 Uvicorn이 8000번 포트를 쓰고 있다면 해당 터미널에서 **Ctrl+C**로 먼저 종료합니다. 같은 이름의 컨테이너가 이미 있다면 아래 오류 해결 표를 확인하세요.

```cmd
docker run -d --name customer-review-container -p 127.0.0.1:8000:8000 customer-review-api:1.0
docker ps
docker logs customer-review-container
```

`-d`는 백그라운드 실행, `--name`은 컨테이너 이름입니다. 이 API에는 인증 기능이 없어 실습용 포트는 내 PC에서만 접속하도록 지정했습니다. `127.0.0.1:8000:8000`은 내 PC의 8000번 포트를 컨테이너의 8000번 포트에 연결합니다.

컨테이너가 **Up**이고 로그에 Uvicorn 시작 메시지가 보이면 다음 단계로 진행하세요.

## 3. 로컬에서 API 테스트

### 서버 응답 확인

```cmd
curl.exe -i http://localhost:8000/health
```

예상 결과는 HTTP 200과 `{"status":"ok"}`입니다. 브라우저에서 [상태 확인](http://localhost:8000/health)을 열어도 됩니다.

### Swagger에서 자동 검수와 사용자 판단 확인

[Swagger UI](http://localhost:8000/docs)에서 **POST /reviews → Try it out**을 누릅니다. 아래 JSON을 한 번에 하나씩 붙여 넣고 **Execute**를 누르세요. **Server response**에서 결과를 확인합니다.

**배송 문의**는 자동 수정을 거쳐 2차에 통과합니다.

```json
{"inquiry":"주문한 상품이 아직 도착하지 않았습니다."}
```

**파손 문의**는 3차 검수 후 사용자 판단을 기다립니다.

```json
{"inquiry":"상품이 파손됐어요."}
```

파손 문의 응답의 `request_id` 값을 복사합니다. **POST /reviews/{request_id}/decision → Try it out**에서 경로 입력란에 복사한 UUID를 넣고 다음 본문을 실행하세요.

```json
{"decision":"edit","answer":"안녕하세요, 고객님. 상품이 파손되어 불편을 드려 죄송합니다. 주문번호와 상품 사진, 파손 부위를 알려주시면 확인 후 안내해 드리겠습니다."}
```

마지막으로 **GET /reviews/{request_id}**에 같은 UUID를 넣어 결과가 저장됐는지 확인하세요. 아래 표는 9단계에서도 그대로 사용합니다.

| 확인 대상 | 예상 HTTP | 예상 상태 | 검수 횟수 | 확인할 값 |
|---|---:|---|---:|---|
| 배송 문의 | 200 | `completed` | 2 | `review_history`에 두 번의 검수와 수정본이 있음 |
| 파손 문의 | 200 | `pending_human` | 3 | `final_answer`가 `null` |
| 직접 수정 후 조회 | 200 | `edited` | 3 | `final_answer`가 입력한 수정본과 일치 |

**세 결과가 예상과 일치하면 배포를 진행합니다.** 검수 이력은 서버 메모리에만 저장됩니다. 컨테이너를 중지하면 이력이 사라지므로 필요한 응답은 미리 기록하세요.

## 4. Docker Hub에 저장소 만들기

1. [Docker Hub](https://hub.docker.com/)에 로그인해 **My Hub → Repositories → Create repository**를 선택합니다.
2. **Namespace**에서 이번 이미지를 배포할 계정 `leeky0502`를 선택합니다. 이 사용자 ID를 5단계에서 사용합니다.
3. **Repository Name**에 `customer-review-api`를 입력합니다. 버전 `1.0`은 6단계에서 태그로 붙입니다.
4. **Visibility**를 정하고 **Create**를 누릅니다. Public은 누구나 내려받을 수 있고 Private은 권한이 있는 사용자만 접근할 수 있습니다. 이미지에 앱 소스가 포함되므로 공개 범위를 확인하세요.

저장소가 이미 있다면 해당 저장소의 **Tags**를 확인합니다. 기존 `1.0`을 보존하려면 새 버전을 정하고 빌드부터 다운로드까지 동일한 버전을 사용하세요. [Docker 공식 저장소 생성 안내](https://docs.docker.com/docker-hub/repos/create/)

## 5. CMD 환경변수 설정과 로그인

### 5-1. Docker Hub 사용자 ID 입력

이번 배포에 사용할 Docker Hub 사용자 ID를 현재 CMD 창에 설정합니다.

```cmd
set "DOCKER_USERNAME=leeky0502"
```

### 5-2. 태그를 붙이기 전에 값 확인

```cmd
echo %DOCKER_USERNAME%
echo %DOCKER_USERNAME%/customer-review-api:1.0
```

다음 두 줄이 출력되는지 확인합니다.

```text
leeky0502
leeky0502/customer-review-api:1.0
```

**출력에 `%DOCKER_USERNAME%`이 그대로 보이면 여기서 멈추세요.** 이 상태에서 태그를 지정하면 `invalid reference format` 오류가 발생합니다. 같은 CMD 창에서 5-1을 다시 실행하고 실제 ID가 표시되는지 확인하세요.

- `set`은 현재 CMD 창에 적용됩니다. 배포자가 5~7단계 도중 새 창을 열면 다시 설정하세요. 8~9단계에는 환경변수가 필요 없습니다.
- `=` 앞뒤에 공백을 넣지 마세요. `%DOCKER_USERNAME%`은 CMD에서 사용하는 문법입니다.
- 명령 끝에 역슬래시(`\`)를 붙이지 마세요. Python 가상환경과 Docker Hub 계정 설정은 서로 독립적입니다.

### 5-3. Docker CLI 로그인

```cmd
docker login
```

화면 안내에 따라 브라우저에서 인증하고 **Login Succeeded**를 확인합니다. 저장소를 만든 계정으로 인증하세요. 환경변수는 이미지 이름에 사용할 문자열만 설정하며 로그인은 별도로 필요합니다. [CMD 환경변수 설정](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/set_1) · [Docker 로그인 안내](https://docs.docker.com/reference/cli/docker/login/)

## 6. 이미지에 태그를 붙이고 업로드

```cmd
docker tag customer-review-api:1.0 %DOCKER_USERNAME%/customer-review-api:1.0
docker image ls
```

두 이름의 **IMAGE ID**가 같은지 확인합니다. `docker tag`는 이미 빌드한 이미지에 Hub에서 사용할 이름을 하나 더 붙입니다. 아직 업로드되지는 않았습니다.

```cmd
docker push %DOCKER_USERNAME%/customer-review-api:1.0
```

**로컬 이미지를 삭제하기 전에 두 가지를 확인하세요.**

1. 업로드가 오류 없이 끝났고 마지막 출력에 `digest: sha256:...`가 표시됩니다. 이 값을 복사해 둡니다.
2. Docker Hub에서 본인 계정의 **customer-review-api → Tags**를 열고 `1.0` 태그와 갱신 시간을 확인합니다.

업로드에 실패했거나 원격 태그가 보이지 않으면 로컬 이미지를 유지하고 문제를 먼저 해결하세요. **IMAGE ID**는 로컬 태그끼리 비교하고, **digest**는 업로드와 다운로드 결과끼리 비교합니다.

## 7. 로컬 컨테이너와 이미지 삭제

먼저 실습에서 사용한 컨테이너를 확인합니다. 중지된 컨테이너도 이미지를 참조할 수 있습니다.

```cmd
docker ps -a --filter ancestor=customer-review-api:1.0
```

목록에 `customer-review-container`가 있으면 다음 명령으로 정리합니다. 이미 중지했다면 `stop`을, 이미 삭제했다면 두 명령을 모두 건너뜁니다.

```cmd
docker stop customer-review-container
docker rm customer-review-container
```

아래 두 명령의 결과에 컨테이너가 남아 있으면 어떤 작업에서 사용하는지 확인하세요. 다른 작업의 컨테이너는 삭제하지 않습니다.

```cmd
docker ps -a --filter ancestor=customer-review-api:1.0
docker ps -a --filter ancestor=%DOCKER_USERNAME%/customer-review-api:1.0
```

**원격 업로드가 확인되고 참조 중인 컨테이너가 없을 때만** 다음 두 태그를 로컬에서 삭제합니다.

```cmd
docker rmi %DOCKER_USERNAME%/customer-review-api:1.0
docker rmi customer-review-api:1.0
docker image ls customer-review-api:1.0
docker image ls %DOCKER_USERNAME%/customer-review-api:1.0
```

두 목록에서 해당 태그가 모두 사라졌는지 확인합니다. 다른 이미지가 공유하는 레이어나 빌드 캐시는 남을 수 있습니다. `docker rmi`는 Docker Hub에 올라간 이미지를 삭제하지 않습니다. [Docker 이미지 삭제 안내](https://docs.docker.com/reference/cli/docker/image/rm/)

## 8. 외부 사용자가 Docker Hub에서 이미지 다운로드

Docker Desktop을 실행한 뒤 아무 폴더에서나 CMD를 엽니다. 아래 명령의 `leeky0502`는 **이미지를 올린 계정**이므로 그대로 사용하세요. 배포자가 로컬 이미지를 삭제한 뒤 같은 PC에서 다시 받을 때도 명령은 같습니다.

- **Public**으로 공개된 경우 아래 다운로드 명령부터 실행합니다.
- **Private**인 경우 배포자에게 읽기 권한을 받은 뒤 `docker login`으로 **협력자 본인 계정**에 로그인합니다. 이미지 이름은 그대로 유지합니다.

```cmd
docker pull leeky0502/customer-review-api:1.0
docker image ls --digests leeky0502/customer-review-api:1.0
```

목록에서 저장소 `leeky0502/customer-review-api`와 태그 `1.0`을 확인하세요. 배포자가 6단계에서 기록한 **digest**를 공유했다면 다운로드 결과의 **Digest**와 비교합니다. 값이 다르면 저장소와 태그가 맞는지, 업로드 후 태그가 변경됐는지 확인하세요. [Docker 이미지 다운로드 안내](https://docs.docker.com/reference/cli/docker/image/pull/)

## 9. 내려받은 이미지로 컨테이너 실행 및 재검증

내 PC의 8000번 포트가 비어 있는지 확인하고, 8단계에서 내려받은 이미지를 실행합니다. Python 설치나 이미지 빌드는 필요 없습니다.

```cmd
docker run -d --name customer-review-hub-container -p 127.0.0.1:8000:8000 leeky0502/customer-review-api:1.0
docker ps
docker logs customer-review-hub-container
curl.exe -i http://localhost:8000/health
```

서버가 시작되면 [Swagger UI](http://localhost:8000/docs)를 열고 **3단계의 배송·파손 문의 예시**를 실행합니다. 파손 문의를 수정하고 조회할 때는 현재 컨테이너에서 발급된 `request_id`를 사용하세요. 배포자의 로컬 검수 이력은 이미지에 포함되지 않습니다.

다음 항목이 모두 확인되면 배포와 재실행 검증이 끝납니다.

- [ ] 배포자가 digest를 공유한 경우 다운로드한 이미지의 digest와 일치합니다.
- [ ] `docker ps`의 IMAGE 열에 `leeky0502/customer-review-api:1.0`이 보입니다.
- [ ] `/health`가 HTTP 200과 `{"status":"ok"}`를 반환합니다.
- [ ] 배송 문의는 2회 후 `completed`, 파손 문의는 3회 후 `pending_human`입니다.
- [ ] 파손 문의를 수정하고 조회하면 `edited`와 입력한 답변이 표시됩니다.

### 실습을 마친 후에만 실행

계속 사용할 경우 컨테이너를 실행 상태로 두세요. 종료하고 정리하려면 아래 명령을 사용합니다. 내려받은 이미지와 Hub 저장소는 유지됩니다.

```cmd
docker stop customer-review-hub-container
docker rm customer-review-hub-container
docker ps -a
```

## 자주 발생하는 오류

| 증상 | 확인 및 해결 방법 |
|---|---|
| `invalid reference format` | 배포자는 5단계의 두 `echo` 결과를 확인합니다. 외부 사용자는 이미지 이름이 `leeky0502/customer-review-api:1.0`인지 확인하세요. 버전 앞에 공백 없이 콜론을 씁니다. |
| `No such image` | `docker image ls`로 이름과 태그를 확인합니다. 업로드 전이라면 2단계, 로컬 삭제 후라면 8단계에서 다시 시작합니다. |
| `denied` 또는 `unauthorized` | 브라우저에서 인증한 계정, 저장소 Namespace, 쓰기 또는 읽기 권한을 확인하고 `docker login`을 다시 실행합니다. |
| `port is already allocated` | `docker ps`와 `netstat -ano \| findstr :8000`으로 포트 사용자를 확인합니다. 기존 실습 서버를 종료한 뒤 생성된 컨테이너가 있다면 `docker start`로 시작합니다. |
| `container name ... is already in use` | `docker ps -a`로 이름을 확인합니다. 중지된 컨테이너를 재사용하려면 2단계에서는 `docker start customer-review-container`, 9단계에서는 `docker start customer-review-hub-container`를 실행합니다. 새 이미지를 반영하려면 기존 실습 컨테이너만 중지·삭제하고 다시 생성합니다. |
| `image is being used` 또는 `conflict` | 7단계에서 중지된 컨테이너까지 확인합니다. 강제 삭제나 전체 정리 명령은 사용하지 않습니다. |
| 실행 직후 접속 실패 | `docker ps -a`와 해당 컨테이너의 `docker logs`를 확인합니다. Uvicorn 시작이 끝난 뒤 상태 확인을 다시 실행합니다. |
