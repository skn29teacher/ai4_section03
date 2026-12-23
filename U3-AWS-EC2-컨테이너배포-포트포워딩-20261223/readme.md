# 51일차 | AWS EC2에 리뷰 서비스 배포하기 · Docker와 SSH 포트 포워딩

**2026년 12월 23일 · 서비스 배포 및 자동화 운영 · 8교시 × 50분**

50일차에는 내 PC에서 리뷰 API를 실행했습니다. 오늘은 그 앱을 원격 서버에 둔다고 가정합니다. **인터넷에 앱 포트를 직접 열지 않고 내 PC에서 검토를 요청하려면 어떻게 연결해야 할까요?**

> **기본 과정은 AWS 계정 없이 끝까지 실행할 수 있습니다.** EC2와 보안 그룹은 Moto로 모의 실행했고, Docker 컨테이너와 SSH 통신은 실제로 한 PC 안에서 실행했습니다. AWS에 서버를 만들거나 실제 계정으로 접속하지 않았습니다.

![전체 흐름 웹툰 · 내 PC의 리뷰 서비스를 EC2로 옮기려면?](images/webtoon/00-overview.png)

**웹툰 읽기**  노트북의 리뷰 앱을 옮길 서버를 고르고 접속할 사람을 제한합니다. 세 번째 컷의 초록색 통로는 SSH 터널입니다. 마지막에는 같은 문의가 같은 답변을 받는지 대조합니다.

## 0. 하루 학습 지도

![전체 흐름 아키텍처 · 내 PC의 리뷰 서비스를 EC2로 옮기려면?](images/architecture/00-overview.png)

**구조도 읽기**  위쪽 왼쪽부터 1~4교시를 읽고 아래쪽 오른쪽부터 5~8교시를 따라오세요. 그림 속 EC2는 배포할 때의 목표 구조입니다. 실제 실행 범위는 표와 각 교시 출력에 표시했습니다.

[그림 18장 모아 보기](images/README.md) · [실습 및 정답 코드](ec2_review_lab/) · [실행 기록](ec2_review_lab/logs/results.md)

| 교시 | 주제 | 실습 파일 | 실행 환경 | 미션 |
| --- | --- | --- | --- | --- |
| [1교시](#lesson-1) | PC·EC2·컨테이너의 주소 구분 | [01_route.py](ec2_review_lab/01_route.py) | 로컬 환경 확인 | [정답](#answer-1) |
| [2교시](#lesson-2) | 모의 EC2 한 대 생성과 태그 조회 | [mock_ec2.py](ec2_review_lab/mock_ec2.py) | Moto 모의 EC2 | [정답](#answer-2) |
| [3교시](#lesson-3) | 보안 그룹 인바운드 규칙 검사 | [security_group.py](ec2_review_lab/security_group.py) | Moto 모의 보안 그룹 | [정답](#answer-3) |
| [4교시](#lesson-4) | 배포 묶음 만들기와 파일 검수 | [package_app.py](ec2_review_lab/package_app.py) | 로컬 압축 | [정답](#answer-4) |
| [5교시](#lesson-5) | Docker 설치 절차와 이미지 빌드 | [05_build.py](ec2_review_lab/05_build.py) | 로컬 Docker · 빌드 발췌 | [정답](#answer-5) |
| [6교시](#lesson-6) | 서버 내부의 컨테이너 실행과 API 점검 | [06_health.py](ec2_review_lab/06_health.py) | 로컬 Docker | [정답](#answer-6) |
| [7교시](#lesson-7) | SSH 로컬 포트 포워딩 | [07_tunnel.py](ec2_review_lab/07_tunnel.py) | 로컬 SSH + Docker | [정답](#answer-7) |
| [8교시](#lesson-8) | 응답 비교와 자원 정리 | [08_verify.py](ec2_review_lab/08_verify.py) | 직접·터널 응답 비교 | [정답](#answer-8) |

### 수업 전 준비

**계정 없이 실행할 범위**  Windows PowerShell, Python 3.13, Docker Desktop의 Linux 엔진을 사용합니다. 기본 과정에는 AWS CLI, AWS 액세스 키, PEM 파일, OpenAI API 키가 필요 없습니다. 최초 패키지 설치와 Docker 빌드에는 인터넷이 필요합니다. 이 교안 폴더에서 시작하세요.

```powershell
Set-Location .\ec2_review_lab
py -3.13 -m venv .venv
& .\.venv\Scripts\Activate.ps1
$env:PYTHONUTF8 = '1'
python -m pip install -r requirements.txt
docker version
```

| 무엇을 확인하는가 | 도구 | 이 수업에서 확인한 범위 |
| --- | --- | --- |
| 인스턴스 생성·태그·종료 | Boto3 + Moto | 메모리에 만든 AWS 형식의 응답과 분기 |
| 접속 허용 조건 | Moto + Python | 예시 보안 그룹의 규칙 목록 |
| 묶음과 이미지 | tarfile + Docker | 실제 소스 압축, 빌드, 컨테이너 내부와 앱 실행 |
| 포트 포워딩 | AsyncSSH + HTTPX | 같은 PC에서 SSH 인증·전달·응답 비교 |
| 실제 클라우드 | [별도 AWS 실습 안내](aws-lab.md) | 계정 권한, 과금, 외부 라우팅, AMI 부팅 및 원격 접속은 미검증 |

**진행 순서**  4교시에서 묶음을 만들고 5교시에서 이미지를 빌드한 뒤 6~8교시를 한 번에 하나씩 실행합니다. 18550~18552번은 다른 프로그램과 겹치지 않게 준비하세요. 각 미션은 먼저 직접 풀고 정답을 펼쳐 볼 수 있습니다. 자동 실행은 실습에서 시작한 컨테이너만 종료합니다.

---

<a id="lesson-1"></a>

## 1교시 · PC·EC2·컨테이너의 주소 구분 (50분)

**학습 목표**  내 PC의 주소와 원격 서버의 주소를 구분하고 요청 경로를 그립니다.

### 실무 상황 열기 (5분)

50일차에는 PC가 컨테이너를 직접 실행했습니다. 그 컨테이너를 클라우드 컴퓨터로 옮겼다면 브라우저에서 어제와 같은 주소로 열 수 있을까요?

![1교시 웹툰 · 주소가 세 번이나 나오는 이유](images/webtoon/01-route.png)

**웹툰 읽기**  그림의 노트북은 접속하는 곳이고 구름 위 컴퓨터는 앱을 실행하는 곳입니다. 케이블이 이어진 세 지점의 숫자가 다른 이유는 담당하는 프로그램이 다르기 때문입니다.

### 쉬운 이론 (10분)

**EC2 인스턴스**는 AWS에서 빌려 쓰는 가상 컴퓨터입니다. **Docker 이미지**는 그 컴퓨터에서 앱을 실행하는 데 쓰는 파일과 설정입니다. **컨테이너**는 이미지로 시작한 실행 단위입니다. 오늘은 한 PC가 사용자와 서버 역할을 모두 합니다.

![1교시 아키텍처 · 주소가 세 번이나 나오는 이유](images/architecture/01-route.png)

**구조도 읽기**  앞쪽 `127.0.0.1:18551`은 브라우저가 접속할 PC의 입구입니다. 뒤쪽 `127.0.0.1:18550`은 SSH 서버가 연결할 목적지입니다. 마지막 8000번은 컨테이너 안의 Uvicorn이 받습니다. 실제 EC2에 연결할 때만 공인 주소와 SSH 22번이 필요합니다.

### 참여형 실습 (30분) · [01_route.py](ec2_review_lab/01_route.py)

`platform`으로 호스트를 확인하고 `subprocess`로 Docker 엔진 버전을 읽습니다. 마지막 줄은 앞으로 만들 경로의 설계도입니다.

```python
import platform
import subprocess

if __name__ == "__main__":
    print("PC:", platform.system(), platform.python_version())
    cmd = ["docker", "version", "--format", "{{.Server.Os}}/{{.Server.Arch}} {{.Server.Version}}"]
    print("Docker:", subprocess.check_output(cmd, encoding="utf-8").strip())
    print("PC 127.0.0.1:18551 -> SSH -> EC2 127.0.0.1:18550 -> API 8000")
```

**실행 명령**

```powershell
python 01_route.py
```

**실제 실행 결과 · 로컬 환경 확인**

```text
PC: Windows 3.13.17
Docker: linux/amd64 29.9.2
PC 127.0.0.1:18551 -> SSH -> EC2 127.0.0.1:18550 -> API 8000
```

Windows PC에서 Linux 컨테이너 엔진을 사용했습니다. 출력 마지막 줄의 EC2는 개념상 위치입니다. 이 코드에는 EC2로 접속하는 명령이 없습니다.

<a id="answer-1"></a>

#### 실습 미션

내 PC의 입구만 18551에서 18552로 바꿔 URL과 `-L`, `-p` 옵션을 출력하세요. 서버 쪽 두 포트는 유지해야 합니다.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_01.py](ec2_review_lab/answer_01.py)

```python
from urllib.parse import urlsplit

server_port, container_port = 18550, 8000
for pc_port in (18551, 18552):
    url = f"http://127.0.0.1:{pc_port}/health"
    forward = f"127.0.0.1:{pc_port}:127.0.0.1:{server_port}"
    publish = f"127.0.0.1:{server_port}:{container_port}"
    assert urlsplit(url).port == pc_port
    print(url, "| -L", forward, "| -p", publish)
```

```powershell
python answer_01.py
```

**정답 실행 결과 · 주소 조합 검사**

```text
http://127.0.0.1:18551/health | -L 127.0.0.1:18551:127.0.0.1:18550 | -p 127.0.0.1:18550:8000
http://127.0.0.1:18552/health | -L 127.0.0.1:18552:127.0.0.1:18550 | -p 127.0.0.1:18550:8000
```

**풀이**  브라우저 URL과 `-L`의 첫 번째 포트만 달라집니다. 서버가 이미 사용 중인 `-p 127.0.0.1:18550:8000`은 그대로입니다. 이 코드는 문자열을 검사하며 7교시에서 실제로 두 포트를 사용합니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. `127.0.0.1`은 항상 수강생 PC인가요?**

**정답**  주소를 해석하는 컴퓨터 자신입니다.

**해설**  PC에서 쓰면 PC이고 EC2에서 쓰면 EC2입니다. 이 수업에서는 같은 PC 위에 두 역할을 둡니다.

**확인 퀴즈 2. `docker version`이 성공하면 AWS도 준비된 건가요?**

**정답**  현재 Docker 엔진에 연결됐다는 사실만 확인했습니다.

**해설**  실제 EC2의 상태나 AWS 권한을 확인하는 요청은 보내지 않았습니다.

---

<a id="lesson-2"></a>

## 2교시 · 모의 EC2 한 대 생성과 태그 조회 (50분)

**학습 목표**  서버의 유형과 ID, 이름표를 구분하고 생성 결과를 다시 조회합니다.

### 실무 상황 열기 (5분)

팀원들이 모두 같은 이름으로 연습 서버를 만들었습니다. 내가 방금 만든 서버를 다시 찾으려면 무엇을 기록해야 할까요?

![2교시 웹툰 · 어떤 서버를 만들었는지 기억하려면?](images/webtoon/02-instance.png)

**웹툰 읽기**  첫 두 컷은 컴퓨터 크기와 운영체제를 고르는 단계입니다. 세 번째 컷에서 붙인 태그는 검색용이고 마지막 컷의 상태는 컴퓨터가 어떤 단계에 있는지 알려 줍니다.

### 쉬운 이론 (10분)

`boto3`는 Python에서 AWS 형식의 요청을 만드는 도구입니다. `@mock_aws`를 붙인 함수 안에서는 Moto가 그 요청에 응답합니다. 예제의 `testing` 값은 모의 실행용입니다. **실제 계정 키를 입력하거나 데코레이터를 제거하지 마세요.**

* `ap-northeast-2`는 서울 리전을 뜻합니다.
* `register_image()`로 만든 연습용 AMI는 모의 데이터입니다. 실제 운영체제가 설치되지는 않습니다.
* `MinCount=1`, `MaxCount=1`로 한 대를 요청합니다. `InstanceId`는 그 응답에서 직접 읽습니다.

![2교시 아키텍처 · 어떤 서버를 만들었는지 기억하려면?](images/architecture/02-instance.png)

**구조도 읽기**  `launch()`가 반환한 ID를 `lookup()`에 전달해 동일한 대상을 조회합니다. `Name`은 용도를, `Lab`은 수업을 나타냅니다. 별도 파일을 실행하면 새로운 모의 환경에서 시작합니다.

### 참여형 실습 (30분) · [mock_ec2.py](ec2_review_lab/mock_ec2.py)

`mock_ec2.py`의 `client`, `launch`, `lookup`을 읽은 뒤 `main()`에서 세 함수의 실행 순서를 따라가세요.

```python
import boto3
from moto import mock_aws

REGION = "ap-northeast-2"


def client():
    return boto3.client("ec2", region_name=REGION,
                        aws_access_key_id="testing", aws_secret_access_key="testing")


def launch(ec2):
    # Moto 안에서만 유효한 연습용 이미지와 인스턴스입니다.
    image = ec2.register_image(Name="day51-practice", Architecture="x86_64")["ImageId"]
    tags = [{"Key": "Name", "Value": "day51-review"}, {"Key": "Lab", "Value": "day51"}]
    result = ec2.run_instances(ImageId=image, InstanceType="t3.micro", MinCount=1, MaxCount=1,
                               TagSpecifications=[{"ResourceType": "instance", "Tags": tags}])
    return result["Instances"][0]["InstanceId"]


def lookup(ec2, instance_id):
    result = ec2.describe_instances(InstanceIds=[instance_id])
    return result["Reservations"][0]["Instances"][0]


@mock_aws
def main():
    ec2 = client()
    item = lookup(ec2, launch(ec2))
    print("Moto", REGION, item["InstanceType"], item["State"]["Name"])
    print("태그", sorted(t["Value"] for t in item["Tags"]))
    assert item["State"]["Name"] == "running"


if __name__ == "__main__":
    main()
```

**실행 명령**

```powershell
python mock_ec2.py
```

**실제 실행 결과 · Moto 모의 EC2**

```text
Moto ap-northeast-2 t3.micro running
태그 ['day51', 'day51-review']
```

Moto가 만든 인스턴스 자료가 `running`이라고 응답했습니다. AWS에서 리눅스가 부팅됐다는 증거는 아닙니다. 실제 API 준비 여부도 이 값으로 판단할 수 없습니다.

<a id="answer-2"></a>

#### 실습 미션

`Lab=day51`과 `Lab=day50`으로 각각 검색하고 처음 받은 ID와 결과를 대조하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_02.py](ec2_review_lab/answer_02.py)

```python
from moto import mock_aws
from mock_ec2 import client, launch, lookup


@mock_aws
def main():
    ec2 = client()
    instance_id = launch(ec2)
    for value in ("day51", "day50"):
        data = ec2.describe_instances(Filters=[{"Name": "tag:Lab", "Values": [value]}])
        ids = [i["InstanceId"] for group in data["Reservations"] for i in group["Instances"]]
        print("Lab", value, "조회", len(ids), "대상 일치", ids == [instance_id])
        assert ids == ([instance_id] if value == "day51" else [])
    assert lookup(ec2, instance_id)["InstanceType"] == "t3.micro"


if __name__ == "__main__":
    main()
```

```powershell
python answer_02.py
```

**정답 실행 결과 · Moto 모의 EC2**

```text
Lab day51 조회 1 대상 일치 True
Lab day50 조회 0 대상 일치 False
```

**풀이**  태그가 일치한 경우에만 한 대를 찾았습니다. 두 번째 조회의 `False`는 조건에 맞는 서버가 없다는 올바른 결과입니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. Name이 같으면 같은 인스턴스일까요?**

**정답**  이름이 같을 수 있으므로 ID를 대조합니다.

**해설**  태그는 검색과 분류에 편리하지만 같은 이름을 여러 서버에 붙일 수 있습니다.

**확인 퀴즈 2. 모의 서버가 다음 파일에서 보이지 않는 이유는 무엇인가요?**

**정답**  각 예제의 모의 환경은 함수 실행이 끝나면 정리됩니다.

**해설**  정답에서도 `launch()`부터 실행하므로 이전 ID를 복사할 필요가 없습니다.

---

<a id="lesson-3"></a>

## 3교시 · 보안 그룹 인바운드 규칙 검사 (50분)

**학습 목표**  SSH 하나만 허용하는 실습 정책을 만들고 과도한 허용을 찾아냅니다.

### 실무 상황 열기 (5분)

앱을 쓰려면 8000번과 18550번도 인터넷에 열어야 할까요? 오늘 목표는 SSH 안으로만 요청을 전달하는 것입니다.

![3교시 웹툰 · 누구에게 어느 문을 열어 줄까요?](images/webtoon/03-security.png)

**웹툰 읽기**  출입증은 사용자를 확인하기 위한 단서이고 출입문은 네트워크 규칙입니다. IP와 포트가 허용돼도 SSH에서 사용자 인증은 따로 진행됩니다.

### 쉬운 이론 (10분)

인바운드는 들어오는 연결입니다. 이 실습은 출발지 IPv4 하나(`/32`)와 TCP 22번만 허용합니다. `203.0.113.10`은 문서용 예시입니다. 실제 외부 접속 주소로 사용하지 않습니다. [AWS 보안 그룹 규칙 안내](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/security-group-rules-reference.html)에서 SSH와 출발지를 확인할 수 있습니다.

![3교시 아키텍처 · 누구에게 어느 문을 열어 줄까요?](images/architecture/03-security.png)

**구조도 읽기**  왼쪽 아래는 출발지 조건을 위반한 예, 오른쪽 아래는 허용할 필요가 없는 앱 포트를 추가한 예입니다. 코드는 이 수업의 한 가지 정책만 검사합니다.

### 참여형 실습 (30분) · [security_group.py](ec2_review_lab/security_group.py)

Moto에서 별도의 VPC와 보안 그룹을 만들고 `IpPermissions`를 다시 읽습니다. 2교시 인스턴스에 연결하는 작업은 없습니다.

```python
from ipaddress import IPv4Network
from moto import mock_aws
from mock_ec2 import client

# 문서 예시용 주소입니다. 실습자 PC의 실제 주소가 아닙니다.
MY_IP = "203.0.113.10/32"


def permission(cidr, port=22):
    return {"IpProtocol": "tcp", "FromPort": port, "ToPort": port,
            "IpRanges": [{"CidrIp": cidr}]}


def allowed(rules, expected=MY_IP):
    if len(rules) != 1 or IPv4Network(expected).prefixlen != 32:
        return False
    rule = rules[0]
    sources = [r["CidrIp"] for r in rule.get("IpRanges", [])]
    other = any(rule.get(k) for k in ("Ipv6Ranges", "UserIdGroupPairs", "PrefixListIds"))
    return (rule.get("IpProtocol") == "tcp" and rule.get("FromPort") == 22
            and rule.get("ToPort") == 22 and sources == [expected] and not other)


@mock_aws
def main():
    ec2 = client()
    vpc = ec2.create_vpc(CidrBlock="10.51.0.0/16")["Vpc"]["VpcId"]
    group = ec2.create_security_group(GroupName="day51-ssh", Description="Lab SSH", VpcId=vpc)
    gid = group["GroupId"]
    ec2.authorize_security_group_ingress(GroupId=gid, IpPermissions=[permission(MY_IP)])
    rules = ec2.describe_security_groups(GroupIds=[gid])["SecurityGroups"][0]["IpPermissions"]
    assert allowed(rules)
    print("Moto 인바운드", len(rules), "개 | TCP 22 |", MY_IP, "| PASS")


if __name__ == "__main__":
    main()
```

**실행 명령**

```powershell
python security_group.py
```

**실제 실행 결과 · Moto 모의 보안 그룹**

```text
Moto 인바운드 1 개 | TCP 22 | 203.0.113.10/32 | PASS
```

모의 응답의 규칙이 하나이고 출발지와 TCP 포트가 예상과 맞았습니다. 실제 인터넷에서 22번이 열렸는지 검사하지 않았습니다.

<a id="answer-3"></a>

#### 실습 미션

내 IP만 허용, 전체 공개, 다른 IP, 앱 포트 추가, IPv6 전체 추가의 다섯 규칙을 만들고 첫 번째만 참인지 확인하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_03.py](ec2_review_lab/answer_03.py)

```python
from security_group import allowed, permission, MY_IP

ssh = permission(MY_IP)
cases = [
    ("내 IP만", [ssh], True),
    ("전체 공개", [permission("0.0.0.0/0")], False),
    ("다른 IP", [permission("203.0.113.11/32")], False),
    ("앱 포트 추가", [ssh, permission(MY_IP, 18550)], False),
    ("IPv6 전체 추가", [ssh | {"Ipv6Ranges": [{"CidrIpv6": "::/0"}]}], False),
]
for label, rules, expected in cases:
    print(label, allowed(rules))
    assert allowed(rules) == expected
```

```powershell
python answer_03.py
```

**정답 실행 결과 · 가상 규칙 5개 검사**

```text
내 IP만 True
전체 공개 False
다른 IP False
앱 포트 추가 False
IPv6 전체 추가 False
```

**풀이**  `allowed()`는 규칙 수뿐 아니라 추가 출발지까지 확인합니다. IPv4 한 개가 맞아도 IPv6 전체를 추가하면 거짓입니다. 잘못된 규칙은 Python 자료로만 비교합니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. 왜 18550번을 별도 허용하지 않나요?**

**정답**  SSH 서버가 자기 컴퓨터의 18550번으로 연결하기 때문입니다.

**해설**  공인 인터넷에서 18550번으로 직접 접속할 필요가 없습니다.

**확인 퀴즈 2. `/32`를 지정하면 키 없이 로그인할 수 있나요?**

**정답**  로그인에는 별도의 인증이 필요합니다.

**해설**  보안 그룹은 네트워크 경로를 제어하고 SSH는 접속 사용자를 인증합니다.

---

<a id="lesson-4"></a>

## 4교시 · 배포 묶음 만들기와 파일 검수 (50분)

**학습 목표**  필요한 다섯 파일만 묶어 전송 전 내용을 확인합니다.

### 실무 상황 열기 (5분)

강의 자료와 코드, 키가 한 폴더에 섞여 있다면 폴더 전체를 서버에 전송해도 될까요?

![4교시 웹툰 · 배포 상자에 개인 키가 들어가면 안 돼요](images/webtoon/04-package.png)

**웹툰 읽기**  개인 키는 PC에 남겨 두고 선택한 파일만 포장합니다. 마지막의 체크리스트는 압축을 마친 뒤 다시 읽은 파일 목록입니다.

### 쉬운 이론 (10분)

[서비스 폴더](ec2_review_lab/service/)에는 50일차 앱의 수업용 복사본이 있습니다. `api.py`와 `review_graph.py`가 동작을 정의합니다. `requirements.txt`, `Dockerfile`, `.dockerignore`는 설치와 빌드에 쓰입니다. 별도의 `.env`나 API 키는 쓰지 않습니다.

![4교시 아키텍처 · 배포 상자에 개인 키가 들어가면 안 돼요](images/architecture/04-package.png)

**구조도 읽기**  `FILES`로 먼저 파일을 선택하고 압축 안에는 파일 이름만 저장합니다. `.dockerignore`는 Docker의 규칙입니다. 일반 압축 명령에는 자동 적용되지 않으므로 여기서 파일을 별도로 선별합니다.

### 참여형 실습 (30분) · [package_app.py](ec2_review_lab/package_app.py)

`tarfile`로 `day51-service.tar.gz`를 만들고 내부 파일 이름과 순서를 확인합니다. 본인이 만든 묶음으로만 다음 빌드를 진행하세요.

```python
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = (".dockerignore", "Dockerfile", "api.py", "requirements.txt", "review_graph.py")
BUNDLE = ROOT / "day51-service.tar.gz"


def pack(source, target):
    with tarfile.open(target, "w:gz") as archive:
        for name in FILES:
            path = source / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(name)
            archive.add(path, arcname=name, recursive=False)


def inventory(target):
    with tarfile.open(target, "r:gz") as archive:
        return [m.name for m in archive if m.isfile()]


if __name__ == "__main__":
    pack(ROOT / "service", BUNDLE)
    names = inventory(BUNDLE)
    assert names == list(FILES)
    print(BUNDLE.name, len(names), "개")
    print(*names)
```

**실행 명령**

```powershell
python package_app.py
```

**실제 실행 결과 · 로컬 압축**

```text
day51-service.tar.gz 5 개
.dockerignore Dockerfile api.py requirements.txt review_graph.py
```

다섯 항목이 들어갔습니다. 이 단계는 [배포 묶음](ec2_review_lab/day51-service.tar.gz)을 PC에 생성하는 단계입니다. 외부로 보내지 않았습니다.

<a id="answer-4"></a>

#### 실습 미션

임시 복사본에 가짜 `.env`, `demo.pem`, `notes.txt`를 더해도 압축 결과가 같은지 확인하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_04.py](ec2_review_lab/answer_04.py)

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
from package_app import ROOT, FILES, inventory, pack

with TemporaryDirectory() as tmp:
    source = copytree(ROOT / "service", Path(tmp) / "copy")
    for name in (".env", "demo.pem", "notes.txt"):
        (source / name).write_text("FAKE DATA ONLY", encoding="utf-8")
    target = Path(tmp) / "test.tar.gz"
    pack(source, target)
    names = inventory(target)
    assert names == list(FILES)
    print("폴더", len(list(source.iterdir())), "개 | 묶음", len(names), "개")
    print("추가 파일 포함", sorted(set(names) - set(FILES)))
```

```powershell
python answer_04.py
```

**정답 실행 결과 · 로컬 압축**

```text
폴더 8 개 | 묶음 5 개
추가 파일 포함 []
```

**풀이**  폴더에는 여덟 개가 있었지만 묶음에는 다섯 개만 들어갔습니다. 빈 목록 `[]`는 추가로 포함된 이름이 없다는 뜻입니다. 이름 검사만으로 파일 내용 속 비밀정보까지 판별할 수는 없습니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. 개인 키를 서버에 복사해야 하나요?**

**정답**  접속할 때 PC에서 사용하므로 서버로 보내지 않습니다.

**해설**  배포 파일에 섞이면 키 파일이 다른 사람에게 전달될 수 있습니다.

**확인 퀴즈 2. 이 압축 파일을 `docker load`에 넣으면 될까요?**

**정답**  이 파일은 `docker build`의 입력입니다.

**해설**  실행 이미지 내보내기 파일이 아니라 Dockerfile과 앱 소스를 묶은 자료입니다.

---

<a id="lesson-5"></a>

## 5교시 · Docker 설치 절차와 이미지 빌드 (50분)

**학습 목표**  같은 배포 묶음에서 이미지를 만들고 실행 설정을 확인합니다.

### 실무 상황 열기 (5분)

서버에 압축 파일을 복사했습니다. 지금 웹 요청을 보낼 수 있을까요?

![5교시 웹툰 · 서버에서 실행 이미지를 만들어요](images/webtoon/05-image.png)

**웹툰 읽기**  첫 장면의 상자는 소스, 마지막의 파란 큐브는 빌드가 끝난 이미지입니다. 앱을 실행하려면 다음 단계가 필요합니다.

### 쉬운 이론 (10분)

실제 EC2에서는 먼저 운영체제와 Docker를 준비합니다. 계정 없는 실습에서는 이미 실행 중인 Docker Desktop을 사용합니다. `docker build -t day51-review:1.0 -`의 마지막 `-`는 표준 입력에서 압축 묶음을 받으라는 뜻입니다.

![5교시 아키텍처 · 서버에서 실행 이미지를 만들어요](images/architecture/05-image.png)

**구조도 읽기**  빌드가 끝나면 이미지의 OS와 CPU, 작업 위치, 실행 사용자를 읽습니다. Python 검사 명령으로 앱이 정상적으로 불러와지는지도 점검합니다.

### 참여형 실습 (30분) · [05_build.py](ec2_review_lab/05_build.py)

4교시의 압축 파일이 필요합니다. `stdin=source`는 텍스트 변환 없이 묶음의 바이트를 Docker로 전달합니다.

```python
import subprocess
from package_app import BUNDLE, FILES, inventory

assert inventory(BUNDLE) == list(FILES)
with BUNDLE.open("rb") as source:
    subprocess.run(["docker", "build", "-t", "day51-review:1.0", "-"],
                   stdin=source, check=True)
subprocess.run(["docker", "image", "inspect", "day51-review:1.0", "--format",
                "{{.Os}}/{{.Architecture}} | {{.Config.WorkingDir}} | {{.Config.User}}"],
               check=True)
```

**실행 명령**

```powershell
python 05_build.py
```

**실제 실행 결과 · 로컬 Docker · 빌드 발췌**

```text
#10 naming to docker.io/library/day51-review:1.0 done
#10 unpacking to docker.io/library/day51-review:1.0 1.3s done
linux/amd64 | /app | 10001:10001
```

로컬 Docker에서 Linux amd64용 이미지가 만들어졌습니다. 앱 작업 경로는 `/app`이며 UID와 GID는 10001입니다. AWS에 업로드된 결과는 아닙니다.

<a id="answer-5"></a>

#### 실습 미션

이미지의 기본 실행 명령을 Python 검사로 바꿔 작업 경로와 UID를 확인하고 `/health`, `/review`가 등록됐는지 검사하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_05.py](ec2_review_lab/answer_05.py)

```python
import subprocess

probe = """
from pathlib import Path
import os
from api import app
print('작업 폴더', Path.cwd(), '| UID', os.getuid())
print('API', sorted(r.path for r in app.routes if r.path in ['/health', '/review']))
assert Path.cwd() == Path('/app') and os.getuid() == 10001
assert {'/health', '/review'} <= {r.path for r in app.routes}
"""
subprocess.run(["docker", "run", "--rm", "--network", "none",
                "day51-review:1.0", "python", "-c", probe], check=True)
```

```powershell
python answer_05.py
```

**정답 실행 결과 · 컨테이너 내부 확인**

```text
작업 폴더 /app | UID 10001
API ['/health', '/review']
```

**풀이**  두 경로가 앱에 등록돼 있습니다. 이 단계는 앱을 불러와 경로를 읽는 검사입니다. HTTP 호출은 6교시에 합니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. Docker 태그 `1.0`을 붙이면 EC2에도 자동 전송될까요?**

**정답**  태그는 로컬 이미지에 붙인 이름입니다.

**해설**  다른 호스트에서 빌드하거나 이미지 저장소를 거쳐 가져오는 별도 과정이 필요합니다.

**확인 퀴즈 2. 빌드에 성공해도 API가 응답하지 않을 수 있나요?**

**정답**  네. 실행 명령이나 포트 연결을 별도로 확인해야 합니다.

**해설**  이미지를 만드는 단계와 컨테이너를 시작하는 단계는 다릅니다.

---

<a id="lesson-6"></a>

## 6교시 · 서버 내부의 컨테이너 실행과 API 점검 (50분)

**학습 목표**  터널을 열기 전에 서버 역할을 하는 PC에서 앱을 직접 호출합니다.

### 실무 상황 열기 (5분)

내 PC에서 접속이 안 된다는 연락을 받았습니다. 앱과 네트워크 중 어디에 문제가 있는지 먼저 나눠 봅시다.

![6교시 웹툰 · 서버 안에서 먼저 확인할 것](images/webtoon/06-health.png)

**웹툰 읽기**  상자 안쪽 8000번과 같은 컴퓨터의 18550번이 연결됩니다. 초록색 신호는 서비스가 응답했다는 뜻입니다. 마지막에는 검토 요청도 따로 보냅니다.

### 쉬운 이론 (10분)

`-p 127.0.0.1:18550:8000`은 호스트의 루프백 포트만 앱으로 전달합니다. `GET /health`는 준비 상태를, `POST /review`는 실제 업무 동작을 확인합니다. [50일차 앱 코드](ec2_review_lab/service/api.py)를 사용합니다.

![6교시 아키텍처 · 서버 안에서 먼저 확인할 것](images/architecture/06-health.png)

**구조도 읽기**  작동 여부는 서버에서 컨테이너 쪽으로 먼저 확인합니다. 이 직접 경로가 실패하면 7교시 SSH 설정을 바꾸기 전에 Docker 로그와 포트를 살핍니다.

### 참여형 실습 (30분) · [06_health.py](ec2_review_lab/06_health.py)

[runtime.py](ec2_review_lab/runtime.py)의 `running()`은 컨테이너 시작, 준비 대기, 요청 전달, 종료를 처리합니다. 이 실습이 만든 ID만 중지합니다.

```python
from runtime import running

with running() as api:
    health = api.get("/health")
    print(health.status_code, health.json())
    response = api.post("/review", json={"review": "상품 파손", "draft": "무조건 환불"})
    data = response.json()
    print(response.status_code, data["status"], data["attempt"], data["issues"])
    assert health.json()["ok"] and response.status_code == 200
    assert data["status"] == "approved" and data["attempt"] == 2
```

**실행 명령**

```powershell
python 06_health.py
```

**실제 실행 결과 · 로컬 Docker**

```text
200 {'service': 'day50-review', 'ok': True}
200 approved 2 []
```

서비스 이름이 `day50-review`인 이유는 이전 수업 앱을 그대로 사용했기 때문입니다. ‘무조건 환불’ 문안이 수정된 뒤 두 번째 검사에서 승인됐습니다.

<a id="answer-6"></a>

#### 실습 미션

없는 경로와 공백 초안을 각각 요청하고 404와 422를 구분하세요. 공백 오류의 위치도 확인하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_06.py](ec2_review_lab/answer_06.py)

```python
from runtime import running

with running() as api:
    missing = api.get("/missing")
    invalid = api.post("/review", json={"review": "배송 지연", "draft": " "})
    print("경로", missing.status_code)
    print("입력", invalid.status_code, invalid.json()["detail"][0]["loc"])
    assert (missing.status_code, invalid.status_code) == (404, 422)
    assert invalid.json()["detail"][0]["loc"][-1] == "draft"
```

```powershell
python answer_06.py
```

**정답 실행 결과 · 로컬 Docker**

```text
경로 404
입력 422 ['body', 'draft']
```

**풀이**  404는 경로를 못 찾았다는 뜻입니다. 422의 `body`, `draft`는 요청 본문 안의 초안 값을 고쳐야 한다는 뜻입니다. 서버는 두 요청 모두에 응답했습니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. 호스트 18550번을 연결하면 앱 내부 포트도 바뀌나요?**

**정답**  앱은 계속 8000번에서 수신합니다.

**해설**  호스트에서 들어온 요청이 그 포트로 전달됩니다.

**확인 퀴즈 2. 상태 확인만으로 검토 기능까지 정상이라고 할 수 있나요?**

**정답**  검토 요청도 보내야 합니다.

**해설**  상태 확인 함수는 LangGraph를 실행하지 않습니다.

---

<a id="lesson-7"></a>

## 7교시 · SSH 로컬 포트 포워딩 (50분)

**학습 목표**  로컬 SSH 연결을 통해 API를 호출하고 직접 접속 결과와 비교합니다.

### 실무 상황 열기 (5분)

앱을 인터넷에 직접 공개하지 않으면서 내 브라우저에서만 보고 싶습니다. 이미 인증한 SSH 연결을 활용할 수 있습니다.

![7교시 웹툰 · 앱 포트를 공개하지 않고 접속하는 방법](images/webtoon/07-tunnel.png)

**웹툰 읽기**  노트북에 들어온 요청이 초록색 통로를 지나 서버에서 다시 연결됩니다. API의 외부 인바운드 규칙을 추가하지 않는 방식입니다.

### 쉬운 이론 (10분)

`-L 127.0.0.1:18551:127.0.0.1:18550`의 첫 두 값은 **PC가 기다릴 주소와 포트**, 뒤 두 값은 **SSH 서버 쪽에서 연결할 주소와 포트**입니다. 실제 원격 실습은 SSH 22번을 사용합니다. [OpenSSH 옵션 설명](https://man.openbsd.org/ssh)을 참고하세요.

![7교시 아키텍처 · 앱 포트를 공개하지 않고 접속하는 방법](images/architecture/07-tunnel.png)

**구조도 읽기**  계정 없는 실습에서는 클라이언트와 SSH 서버가 같은 PC에 있습니다. SSH 서버 자체는 임시 포트를 쓰므로 PC의 22번을 열지 않습니다. 터널을 통과한 뒤의 목적지는 18550번입니다.

### 참여형 실습 (30분) · [07_tunnel.py](ec2_review_lab/07_tunnel.py)

[tunnel.py](ec2_review_lab/tunnel.py)는 일회용 호스트 키와 사용자 키를 메모리에서 만들고 서버 키를 대조합니다. 포워딩 목적지는 이 앱의 루프백 18550번 하나입니다. `async with`가 끝나면 연결을 닫습니다.

```python
import asyncio
from runtime import running
from tunnel import tunnel


async def main():
    with running() as direct:
        expected = direct.get("/health").json()
        async with tunnel(18551) as remote:
            response = await remote.get("/health")
            assert response.status_code == 200 and response.json() == expected
            print("SSH 18551 -> 18550 -> 8000", response.status_code, response.json())


if __name__ == "__main__":
    asyncio.run(main())
```

**실행 명령**

```powershell
python 07_tunnel.py
```

**실제 실행 결과 · 로컬 SSH + Docker**

```text
SSH 18551 -> 18550 -> 8000 200 {'service': 'day50-review', 'ok': True}
```

SSH로 전달한 요청과 직접 보낸 요청에서 같은 상태 응답을 받았습니다. 로컬 SSH 프로토콜과 포워딩은 실제 실행했고 AWS 원격망은 사용하지 않았습니다.

<a id="answer-7"></a>

#### 실습 미션

입구를 18552로 바꿔 짧은 초안과 검사 한도 1을 보내세요. 직접 접속 결과와 비교하고 이관 여부를 확인하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_07.py](ec2_review_lab/answer_07.py)

```python
import asyncio
from runtime import running
from tunnel import tunnel


async def main():
    payload = {"review": "배송 지연", "draft": "확인 중", "limit": 1}
    with running() as direct:
        expected = direct.post("/review", json=payload)
        async with tunnel(18552) as remote:
            response = await remote.post("/review", json=payload)
            assert response.status_code == expected.status_code == 200
            assert response.json() == expected.json()
            data = response.json()
            assert data["status"] == "escalated"
            print("입구 18552", response.status_code, data["status"], data["issues"])


if __name__ == "__main__":
    asyncio.run(main())
```

```powershell
python answer_07.py
```

**정답 실행 결과 · 로컬 SSH + Docker**

```text
입구 18552 200 escalated ['사과', '문의 경로']
```

**풀이**  HTTP 200은 검토 요청 처리가 끝났다는 뜻입니다. 사과와 문의 안내가 없고 고칠 기회도 없어 업무 판정은 `escalated`입니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. SSH 서버 포트와 앱 포트는 어떻게 다른가요?**

**정답**  SSH 포트는 전송 경로를 열고 앱 포트는 검토 요청을 받습니다.

**해설**  실제 원격 경로는 SSH 22번을 통해 서버 내부의 18550번으로 이어집니다.

**확인 퀴즈 2. PC 입구만 바꾸면 이미지를 다시 빌드해야 하나요?**

**정답**  아니요. PC의 리스너와 접속 URL만 변경합니다.

**해설**  앱 코드와 서버의 Docker 연결 규칙이 그대로이기 때문입니다.

---

<a id="lesson-8"></a>

## 8교시 · 응답 비교와 자원 정리 (50분)

**학습 목표**  네 사례를 두 경로로 보내 검증하고 모의 인스턴스 종료를 구분합니다.

### 실무 상황 열기 (5분)

터널을 통해 첫 요청이 성공했습니다. 잘못된 요청과 담당자 검토가 필요한 경우도 똑같이 처리될까요?

![8교시 웹툰 · 결과를 확인한 뒤 무엇을 정리할까요?](images/webtoon/08-verify.png)

**웹툰 읽기**  두 결과표는 같은 입력을 직접 보낸 경우와 SSH를 통과시킨 경우입니다. 거절해야 할 요청까지 확인한 뒤 실습에 쓴 자원을 점검합니다.

### 쉬운 이론 (10분)

서버 직접 호출과 SSH 터널 호출의 HTTP 코드, JSON 전체를 비교합니다. 양쪽이 같은 방식으로 틀릴 수도 있으므로 기대한 승인 상태와 횟수도 확인합니다.

![8교시 아키텍처 · 결과를 확인한 뒤 무엇을 정리할까요?](images/architecture/08-verify.png)

**구조도 읽기**  4/4는 네 종류의 비교가 모두 통과했다는 뜻입니다. 실제 검토 요청은 두 경로에 각각 네 번, 모두 여덟 번 보냅니다. 준비 상태 요청은 별도입니다.

### 참여형 실습 (30분) · [08_verify.py](ec2_review_lab/08_verify.py)

문제 발생 시 어느 입력에서 달라졌는지 찾도록 사례 이름을 출력합니다. 이관은 업무 결과이고 입력 오류는 호출 형식 문제입니다.

```python
import asyncio
from runtime import running
from tunnel import tunnel

cases = [
    ("즉시 승인", {"review": "배송 지연", "draft": "죄송합니다. 고객센터로 문의 주세요."}, 200, "approved", 1),
    ("재작성", {"review": "파손", "draft": "무조건 환불"}, 200, "approved", 2),
    ("이관", {"review": "결제 오류", "draft": "문의"}, 200, "escalated", 1),
    ("입력 오류", {"review": "배송 지연", "draft": ""}, 422, None, None),
]


async def main():
    with running() as direct:
        async with tunnel() as remote:
            for name, payload, code, status, count in cases:
                a = direct.post("/review", json=payload)
                b = await remote.post("/review", json=payload)
                assert a.status_code == b.status_code == code and a.json() == b.json()
                result = b.json()
                assert (result.get("status"), result.get("attempt")) == (status, count)
                if code == 422:
                    assert result["detail"][0]["loc"][-1] == "draft"
                print("PASS", name, code, status or "draft")
    print("4/4 일치 · 터널과 컨테이너 종료")


if __name__ == "__main__":
    asyncio.run(main())
```

**실행 명령**

```powershell
python 08_verify.py
```

**실제 실행 결과 · 직접·터널 응답 비교**

```text
PASS 즉시 승인 200 approved
PASS 재작성 200 approved
PASS 이관 200 escalated
PASS 입력 오류 422 draft
4/4 일치 · 터널과 컨테이너 종료
```

네 사례가 모두 일치했습니다. 422도 거절해야 하는 초안이 올바르게 거절돼 통과했습니다. `with`를 빠져나오면 테스트용 터널과 컨테이너가 종료됩니다.

<a id="answer-8"></a>

#### 실습 미션

별도 Moto 환경에서 직접 생성한 인스턴스 한 대의 태그와 ID를 대조한 뒤 종료 전후 상태를 읽으세요. 모의 실행 범위를 유지하세요.

<details>
<summary>정답 코드와 실행 결과 펼치기</summary>

**정답 파일**  [answer_08.py](ec2_review_lab/answer_08.py)

```python
from moto import mock_aws
from mock_ec2 import client, launch, lookup


@mock_aws
def main():
    ec2 = client()
    instance_id = launch(ec2)
    before = lookup(ec2, instance_id)
    tags = {t["Key"]: t["Value"] for t in before["Tags"]}
    if tags.get("Lab") != "day51" or tags.get("Name") != "day51-review":
        raise ValueError("실습 대상 불일치")
    print("Moto 종료 전", before["State"]["Name"])
    ec2.terminate_instances(InstanceIds=[instance_id])
    after = lookup(ec2, instance_id)
    print("Moto 종료 후", after["State"]["Name"])
    assert after["State"]["Name"] == "terminated"


if __name__ == "__main__":
    main()
```

```powershell
python answer_08.py
```

**정답 실행 결과 · Moto 모의 종료**

```text
Moto 종료 전 running
Moto 종료 후 terminated
```

**풀이**  `running → terminated`는 Moto 안에서 바뀐 자료입니다. 예제는 실제 계정의 자원을 조회하거나 종료하지 않습니다. 실제 EC2를 별도로 생성한 사람만 실계정 정리 절차를 확인합니다.

</details>

### 확인 퀴즈와 해설 (5분)

**확인 퀴즈 1. 두 경로의 HTTP 코드만 같으면 충분할까요?**

**정답**  본문과 업무 판정도 확인합니다.

**해설**  승인과 이관 모두 HTTP 200일 수 있습니다. 검토 횟수와 문안까지 비교해야 차이를 알 수 있습니다.

**확인 퀴즈 2. SSH 창을 닫으면 EC2도 종료되나요?**

**정답**  접속 종료와 서버 종료는 별개입니다.

**해설**  실제 계정에서 만든 서버가 있다면 콘솔에서 해당 ID와 남은 볼륨 등을 확인해야 합니다. 이번 기본 실습은 AWS 리소스를 생성하지 않습니다.

---

## 최종 점검

- [ ] `running`이라는 모의 응답과 실제 서버 부팅의 차이를 말할 수 있습니다.
- [ ] PC의 18551번, 서버의 18550번, 컨테이너의 8000번을 순서대로 설명할 수 있습니다.
- [ ] 앱 포트를 인터넷에 추가로 열지 않고 HTTP 응답을 확인했습니다.
- [ ] 네 가지 비교를 통과하고 실습용 컨테이너가 남지 않았는지 확인했습니다.

```powershell
docker ps -a --filter label=lab=day51-review
docker image ls day51-review:1.0
```

| 증상 | 먼저 확인할 것 |
| --- | --- |
| 엔진 연결 실패 | Docker Desktop을 시작하고 1교시에서 서버 버전을 확인합니다. |
| 묶음이나 이미지를 찾을 수 없음 | 4교시 묶음 생성 → 5교시 빌드 순서로 진행합니다. |
| 직접 요청 실패 | 18550번 충돌 여부와 6교시 상태 응답부터 확인합니다. |
| 직접 요청은 성공하고 터널 요청만 실패 | 18551·18552번 사용 여부와 포워딩 목적지 18550번을 확인합니다. |

[실제 AWS 배포 절차 보기](aws-lab.md) · 다음 시간은 이 과정을 자동화하는 **GitHub Actions CI/CD**입니다.
