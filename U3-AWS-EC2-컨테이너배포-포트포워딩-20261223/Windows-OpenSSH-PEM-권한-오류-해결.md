# Windows OpenSSH에서 EC2 PEM 키 권한 오류 해결하기

FastAPI 시작 중 `UNPROTECTED PRIVATE KEY FILE!` 경고가 나오면 **Windows PC에 있는 PEM 파일의 접근 권한**부터 확인합니다. 이 프로젝트에서는 다른 Windows 사용자에게도 개인 키를 읽거나 수정할 권한이 있어 OpenSSH가 키 사용을 거부했습니다.

이 문서의 명령은 **로컬 Windows 명령 프롬프트(CMD)** 에서 실행합니다. MobaXterm의 EC2 터미널은 SSH 연결에 성공한 뒤에만 사용합니다.

## 1. 오류가 발생한 지점

[main.py](./main.py)의 `lifespan()`은 서버를 시작할 때 `create_ssh_tunnel()`을 호출합니다. 터널이 열리면 로컬 `127.0.0.1:15432`를 통해 RDS PostgreSQL에 접속하고 `public.inquiries` 테이블을 확인합니다.

이번 실행에서는 OpenSSH가 종료 코드 `255`로 끝났습니다. FastAPI에 표시된 마지막 예외는 다음과 같습니다.

```text
RuntimeError: SSH 연결 실패. EC2 주소, PEM 파일, 사용자명 및 호스트 키를 확인하세요.
ERROR:    Application startup failed. Exiting.
```

원인을 알려 준 부분은 **이 예외 앞에 출력된 OpenSSH 경고**입니다. 아래는 파일 경로와 접속 주소를 생략한 발췌입니다.

```text
Bad permissions. Try removing permissions for user: BUILTIN\Users
WARNING: UNPROTECTED PRIVATE KEY FILE!
Permissions for '[PEM 파일]' are too open.
This private key will be ignored.
Load key "[PEM 파일]": bad permissions
Permission denied (publickey).
```

### Windows에서 확인한 권한

PEM 파일 소유자는 현재 Windows 계정이었습니다. 상위 폴더에서 다음 권한을 물려받아 다른 계정도 파일에 접근할 수 있었습니다.

| 권한을 받은 그룹 | 상속된 권한 | 영향 |
| --- | --- | --- |
| `BUILTIN\Users` | 읽기 및 실행 | 다른 일반 사용자가 키를 읽을 수 있음 |
| `NT AUTHORITY\Authenticated Users` | 수정 | 다른 인증된 사용자가 키를 변경할 수 있음 |

OpenSSH가 이 키를 무시해 EC2 인증이 실패했고, 앱은 RDS 연결 단계까지 진행하지 못했습니다. 이 로그만으로 RDS 계정이나 데이터베이스의 정상 여부를 판단할 수 없습니다.

## 2. 수정할 PEM 파일 확인

Uvicorn이 실행 중이면 해당 CMD에서 `Ctrl+C`로 중지합니다. 아래 명령은 프로젝트의 가상환경을 활성화하고 앱이 실제로 사용하는 `SSH_KEY_PATH`만 읽습니다.

```cmd
cd /d "C:\AIO_P4_S3\U3-AWS-EC2-컨테이너배포-포트포워딩-20261223"
call ..\.venv\Scripts\activate.bat
set "KEY="
for /f "delims=" %I in ('python -B -c "import main; print(main.SSH_KEY_PATH)"') do set "KEY=%I"
whoami
echo "%KEY%"
icacls "%KEY%"
```

- 출력된 경로가 본인의 EC2 접속용 `.pem` 파일 하나를 가리키는지 확인합니다. 경로가 비거나 다른 파일이면 다음 단계로 넘어가지 말고 `.env`의 `SSH_KEY_PATH`를 확인합니다.
- `icacls` 결과에서 `(I)`는 상위 폴더에서 상속한 권한입니다. 이번 사례에서는 위 두 그룹 모두 `(I)`가 표시됐습니다.
- CMD에 직접 붙여 넣을 때는 `%I`를 사용합니다. 배치 파일에 저장할 때는 두 곳 모두 `%%I`로 바꿉니다. [Microsoft for 명령 문서](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/for)

## 3. 현재 사용자에게 읽기 권한을 남기고 상속 제거

**같은 CMD 창에서 실행합니다.** 현재 사용자에게 읽기 권한을 먼저 부여합니다. 첫 명령이 성공해야 `&&` 뒤의 상속 제거 명령이 실행됩니다.

```cmd
icacls "%KEY%" /grant:r "%USERDOMAIN%\%USERNAME%:R" && icacls "%KEY%" /inheritance:r
icacls "%KEY%"
```

| 옵션 | 동작 |
| --- | --- |
| `/grant:r` | 현재 사용자에게 명시적으로 부여한 허용 권한을 읽기(`R`)로 설정합니다. |
| `/inheritance:r` | 이 파일의 상속을 끄고 상속받은 권한을 제거합니다. 다른 계정에 직접 부여된 권한은 남습니다. |

**완료 기준**은 현재 사용자에게 읽기 권한이 있고 다른 일반 사용자나 그룹이 키를 읽거나 수정할 수 없는 상태입니다. 다른 계정의 명시적 권한이 남아 있다면 파일 탐색기에서 해당 PEM 파일의 **속성 → 보안 → 고급**을 열어 각 항목을 확인합니다. 이 계정 전용 키라면 현재 사용자만 접근하도록 설정합니다.

이 작업은 지정한 PEM 파일 하나에만 적용합니다. 상위 폴더에 재귀 적용하지 마세요. 개인 키 내용과 `.env`는 로그나 공개 저장소에 올리지 않습니다.

참고 자료는 [AWS의 Windows 개인 키 권한 설정](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connection-prereqs-general.html)과 [Microsoft의 icacls 옵션 설명](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls)입니다.

## 4. SSH 인증과 FastAPI 시작을 순서대로 확인

### SSH 인증만 먼저 확인

아래 명령은 앱과 같은 접속 정보와 호스트 키 검증 옵션을 사용합니다. 인증에 성공하면 EC2에서 `echo SSH_OK`를 실행하고 연결을 종료합니다.

```cmd
python -B -c "import main as m, subprocess; subprocess.run([r'C:\Windows\System32\OpenSSH\ssh.exe', '-i', m.SSH_KEY_PATH, '-p', str(m.SSH_PORT), '-o', 'IdentitiesOnly=yes', '-o', 'BatchMode=yes', '-o', 'StrictHostKeyChecking=yes', m.SSH_USER+'@'+m.SSH_HOST, 'echo SSH_OK'], check=True)"
```

`SSH_OK`가 출력되면 EC2 인증을 통과한 것입니다. 이 단계에서는 아직 RDS에 접속하지 않습니다.

### FastAPI와 RDS 연결 확인

```cmd
python -m uvicorn main:app --reload
```

다음은 성공했을 때 기대하는 로그입니다. 실제 실행 결과와 대조합니다.

```text
SSH 터널 생성 완료
로컬 포트: 15432
AWS RDS 연결 성공
public.inquiries 테이블 확인 완료
INFO:     Application startup complete.
```

마지막 줄까지 나오면 [로컬 Swagger 문서](http://127.0.0.1:8000/docs)를 엽니다. `Uvicorn running`만 표시된 상태에서는 앱 시작 절차가 아직 진행 중일 수 있습니다.

## 5. 다른 오류가 이어질 때

| 표시된 메시지 | 다음 확인 사항 |
| --- | --- |
| `[WinError 2]`가 `subprocess.Popen`에서 발생 | CMD에서 `C:\Windows\System32\OpenSSH\ssh.exe -V`를 실행해 프로그램 경로를 확인합니다. |
| `UNPROTECTED PRIVATE KEY FILE!` | `icacls "%KEY%"`로 다른 계정에 직접 부여된 권한이 남아 있는지 확인합니다. |
| 권한 경고 없이 `Permission denied (publickey)`만 발생 | EC2의 로그인 사용자명과 인스턴스에 등록한 키 페어가 맞는지 확인합니다. |
| `Host key verification failed` | EC2의 호스트 키 지문을 신뢰할 수 있는 경로로 대조합니다. 호스트 키 검증은 유지합니다. |
| `15432 포트가 이미 사용 중입니다` | `netstat -ano \| findstr :15432`로 기존 터널이나 프로세스의 PID를 확인합니다. |
| 터널 생성 후 `psycopg.OperationalError` | 오류 세부 내용에 따라 RDS 주소, 포트, EC2에서 RDS로의 접근 허용 여부와 DB 인증 정보를 확인합니다. |
