# 선택 실습 | 실제 EC2에서 동일한 묶음 실행하기

[계정 없이 진행하는 기본 교안](readme.md)과 구분되는 실습입니다. **아래 절차는 AWS 실계정에서 실행하지 않았습니다.** 계정이 없다면 건너뛰어도 8교시까지 실습할 수 있습니다. 아래 명령의 위치는 PC PowerShell과 원격 Linux 셸로 나뉩니다.

## 1. 실습 자원 한 대 준비

계정 관리자가 허용한 학습용 계정과 리전에서만 진행합니다. 인스턴스, EBS, 공인 IPv4 등에 요금이 발생할 수 있으므로 [EC2 요금](https://aws.amazon.com/ec2/pricing/)과 [공인 IPv4 요금](https://aws.amazon.com/vpc/pricing/)을 확인하고 종료할 시간을 정하세요.

1. [EC2 시작 안내](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/EC2_GetStarted.html)를 참고해 서울 리전에서 Amazon Linux 2023 x86_64 AMI와 호환되는 인스턴스 한 대를 선택합니다. 모의 예제의 인스턴스 유형은 예시입니다. Docker 빌드에 필요한 메모리와 디스크를 고려합니다.
2. 태그 `Name=day51-review`, `Lab=day51`을 붙이고 생성할 인스턴스의 키 페어를 지정합니다. 개인 키는 PC의 저장소 밖에 보관합니다.
3. 이 직접 접속 실습은 인터넷 게이트웨이 경로가 있는 퍼블릭 서브넷과 공인 IPv4를 전제로 합니다. 보안 그룹 인바운드는 현재 학습자 공인 IPv4 한 개에서 TCP 22번만 허용합니다. 8000·18550·18551번은 추가하지 않습니다. 패키지와 기본 이미지를 내려받을 수 있는 아웃바운드 가용성도 확인합니다.
4. 생성 전 스토리지 종료 시 삭제 설정을 확인하고, 생성 후 인스턴스 ID와 공인 주소를 기록합니다. 인스턴스 상태 검사를 통과했는지 확인합니다. Moto 파일의 ID와 예시 IP를 사용하지 마세요.

## 2. PC에서 접속과 전송

[SSH 연결 준비](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connection-prereqs.html)와 [Linux 인스턴스 SSH 접속](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-linux-inst-ssh.html)을 참고합니다. 로컬 `ec2_review_lab` 폴더에서 4교시 묶음을 만든 뒤 진행하세요. 서버가 제시하는 호스트 키 지문을 AWS의 신뢰할 수 있는 인스턴스 정보와 대조합니다. 불일치하면 중단하고 대상 주소와 지문을 확인합니다.

```powershell
Get-Command ssh, scp
$ip = Read-Host '실습 EC2 공인 IPv4'
$key = Read-Host '개인 키 파일 전체 경로'
$target = "ec2-user@$ip"
ssh -i $key $target 'uname -m'
scp -i $key .\day51-service.tar.gz "${target}:~/day51-service.tar.gz"
Get-FileHash .\day51-service.tar.gz -Algorithm SHA256
ssh -i $key $target
```

## 3. EC2 터미널에서 Docker 준비와 앱 시작

전송한 파일의 체크섬과 목록을 대조합니다. PC에서 확인한 값과 동일하고 4교시의 다섯 파일만 있을 때 진행합니다.

```bash
sha256sum day51-service.tar.gz
tar -tzf day51-service.tar.gz
```

[Amazon Linux 2023 Docker 설치 지침](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/install-docker.html)을 참고합니다. 실습 전용 서버에서 실행하며 기존 서비스와 이름·포트가 충돌할 때는 먼저 대상을 확인합니다.

```bash
sudo yum install -y docker
sudo systemctl start docker
sudo docker version
sudo docker build -t day51-review:1.0 - < day51-service.tar.gz
sudo docker run -d --name day51-review-lab --label lab=day51-review -p 127.0.0.1:18550:8000 day51-review:1.0
sudo docker ps --filter name=day51-review-lab
curl -fsS --retry 10 --retry-connrefused --retry-delay 2 http://127.0.0.1:18550/health
```

서비스 이름 `day50-review`와 `ok` 값을 확인합니다. 실패하면 `sudo docker logs --tail 30 day51-review-lab`을 먼저 확인하세요. `exit`로 원격 셸을 나갑니다.

## 4. PC에서 SSH 터널 열기

위의 변수가 있는 첫 PowerShell 창에 다음 명령을 실행합니다. [OpenSSH -L 옵션](https://man.openbsd.org/ssh)은 PC의 지정 포트로 받은 연결을 SSH 서버 쪽 목적지로 전달합니다. `-N`으로 실행하면 셸이 열리지 않고 대기합니다.

```powershell
ssh -i $key -o ExitOnForwardFailure=yes -N -L 127.0.0.1:18551:127.0.0.1:18550 $target
```

두 번째 PowerShell 창에서 실행합니다.

```powershell
Invoke-RestMethod 'http://127.0.0.1:18551/health'
$body = @{review='상품 파손'; draft='무조건 환불'; limit=2} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:18551/review' -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
```

**확인 기준**  동일한 50일차 앱이라면 두 번째 검사 후 `approved`를 기대합니다. 이 값은 로컬에서 확인했으며 실제 원격 결과는 직접 기록합니다.

## 5. 정리

1. PC의 첫 창에서 Ctrl+C로 터널을 닫습니다. 이 동작만으로 EC2는 종료되지 않습니다.
2. 본인이 만든 실습 전용 컨테이너만 대상으로 이름과 ID를 확인합니다. 서버를 유지할 때는 해당 컨테이너를 중지하고 정리합니다.
3. [인스턴스 종료 안내](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html)를 따라 본인이 생성한 실습 서버의 ID와 태그를 대조합니다. 종료하면 복원할 수 없는 데이터가 있으므로 필요한 파일을 보존하고, 해당 실습용 인스턴스만 종료합니다.
4. 남은 EBS 볼륨과 별도 할당한 탄력적 IP, 실습용 보안 그룹 및 비용 내역을 확인합니다. 공용 자원은 건드리지 않습니다.
