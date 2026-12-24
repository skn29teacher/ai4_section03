# AWS EC2·RDS 실습 후 리소스 삭제 가이드

서울 리전(`ap-northeast-2`)에서 EC2와 RDS PostgreSQL을 연결한 실습 기준입니다. 다음 실습에서는 **1절의 순서**를 따르고, 보안 그룹 삭제가 막히면 **2절**부터 확인하세요. 이번 작업 기록은 4절에 있습니다.

> **가장 자주 놓치는 부분**  
> EC2와 RDS가 사라져도 두 보안 그룹이 서로를 참조하는 규칙은 남을 수 있습니다. **EC2 쪽 아웃바운드의 대상**과 **RDS 쪽 인바운드의 소스**를 각각 확인하고, 해당 규칙을 지운 뒤 두 화면에서 각각 저장하세요.

**보존 대상**은 키 페어 `ai-camp-key`, VPC의 `default` 보안 그룹, 실습과 무관한 리소스입니다. 아래 콘솔 링크는 서울 리전을 엽니다. 다른 리전에서 실습했다면 화면 오른쪽 위에서 해당 리전으로 변경하세요.

## 1. 다음 실습이 끝났을 때 따라 할 순서

| 순서 | 작업 | 완료 기준 |
| --- | --- | --- |
| ① | 실습 대상과 백업 계획 확인 | 계정·리전·VPC와 실습 리소스 ID를 대조하고 보관할 데이터를 결정함 |
| ② | EC2 종료 및 RDS DB 삭제 | EC2는 `Terminated`, RDS는 목록에서 해당 DB가 사라짐 |
| ③ | 네트워크 인터페이스 확인 | 삭제할 보안 그룹을 사용하는 인터페이스가 없음 |
| ④ | 보안 그룹의 상호 참조 해제 | 상대 그룹 ID를 가리키는 양쪽 규칙을 각각 삭제하고 저장함 |
| ⑤ | 실습 보안 그룹과 DB 서브넷 그룹 삭제 | 새로고침 후 대상 그룹이 목록에서 사라짐 |
| ⑥ | 백업과 기타 잔여 리소스 점검 | 필요한 백업과 키 페어는 남고 불필요한 실습 리소스는 없음 |

### ① 삭제 전에 대상 기록하기

- [ ] AWS 계정과 리전을 확인합니다. 실습 생성 시각, `Name` 태그, VPC ID를 함께 대조합니다.
- [ ] EC2와 DB를 삭제하기 **전에** 아래 표를 채웁니다. 삭제 후에는 연결 정보를 찾기 어려울 수 있습니다.
- [ ] 다른 실습이나 운영 환경과 공유하는 그룹은 그대로 둡니다. 필요한 데이터의 복구 수단이 있는지 확인합니다.

| 기록할 항목 | 이번 실습 예시 | 다음 실습 기록 |
| --- | --- | --- |
| 리전 / VPC ID | `ap-northeast-2` / `vpc-08e839dd41c3bed61` | |
| EC2 / RDS DB | `my-ec2-server` / `ai-campus-database-1` | |
| EC2 쪽 보안 그룹 | `ec2-rds-1` · `sg-0da217445848efc2a` | |
| RDS 쪽 보안 그룹 | `rds-ec2-1` · `sg-00666dfab533815dd` | |
| DB 서브넷 그룹 | `rds-ec2-db-subnet-group-1` | |
| 보존할 키 페어 / 백업 | `ai-camp-key` / 수동 백업 삭제 결정 | |

### ② EC2와 RDS 정리하기

이미 종료되거나 삭제된 항목은 건너뜁니다. EC2에서 DB를 사용하는 애플리케이션이 있다면 먼저 쓰기 작업을 끝냅니다.

1. [EC2 → Instances](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#Instances:)에서 대상 인스턴스를 선택합니다. **Instance state → Terminate (delete) instance**를 선택하고 확인합니다. `Stopped`는 중지 상태입니다. `Terminated`가 표시되면 목록에 잠시 남아 있어도 종료된 상태입니다.
2. [Aurora and RDS → Databases](https://ap-northeast-2.console.aws.amazon.com/rds/home?region=ap-northeast-2#databases:)에서 대상 DB 인스턴스를 선택하고 **Actions → Delete**를 엽니다. 삭제 방지가 켜져 있으면 대상 DB의 **Modify → Deletion protection** 설정을 확인합니다.
3. 삭제 창에서 **Create final snapshot**과 **Retain automated backups**를 각각 결정합니다. 복구할 가능성이 있으면 최종 스냅샷을 만들고 보관합니다. 폐기해도 되는 실습 데이터에 한해 두 옵션을 해제합니다. 기존 수동 스냅샷은 별도로 남습니다.
4. AWS가 요구하는 확인 문구를 입력하고 삭제합니다. DB가 `Deleting`이면 완료될 때까지 기다렸다가 목록을 새로고침합니다.

참고 문서 · [EC2 종료와 데이터 손실](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/terminating-instances.html) · [RDS 삭제와 백업 옵션](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DeleteInstance.html)

### ③ 네트워크 인터페이스 확인하기

[EC2 → Network Interfaces](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#NIC:)에서 두 보안 그룹 ID를 **하나씩** 조회합니다. 결과가 있으면 **Description**, **Instance ID**, **Requester managed**로 어떤 서비스가 사용 중인지 확인합니다.

- RDS 등 AWS 서비스가 관리하는 인터페이스라면 해당 서비스에서 원본 리소스의 삭제 상태를 확인합니다. 관리형 인터페이스를 강제로 분리하지 마세요.
- 대상 그룹을 쓰는 인터페이스가 0개여도 규칙 참조가 남을 수 있습니다. 2절에서 확인합니다.

참고 문서 · [AWS 서비스가 관리하는 네트워크 인터페이스](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/requester-managed-eni.html)

## 2. 보안 그룹이 서로를 참조할 때 해결하는 방법

EC2와 RDS의 자동 연결 기능은 `ec2-rds-숫자`와 `rds-ec2-숫자` 형식의 보안 그룹을 만들거나 재사용할 수 있습니다. 다음 실습에서는 이름의 숫자와 ID가 달라질 수 있으므로 **현재 그룹 ID**로 대조합니다.

| 삭제가 막힌 그룹 | 규칙을 편집할 상대 그룹 | 확인할 탭과 값 |
| --- | --- | --- |
| `rds-ec2-1` | `ec2-rds-1` | **Outbound rules → Destination**이 RDS 쪽 그룹 ID |
| `ec2-rds-1` | `rds-ec2-1` | **Inbound rules → Source**가 EC2 쪽 그룹 ID |

이번 실습에서는 두 규칙 모두 **PostgreSQL / TCP / 5432**였습니다. 같은 포트의 다른 규칙을 지우지 않도록 소스 또는 대상의 그룹 ID까지 확인합니다.

### ④ 상호 참조 규칙 두 개 지우기

1. [EC2 → Security Groups](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#SecurityGroups:)에서 **EC2 쪽** `ec2-rds-1`을 선택합니다.
2. **Outbound rules → Edit outbound rules**에서 `Destination`이 `rds-ec2-1`의 ID인 행을 찾습니다. 해당 행의 **Delete → Save rules**를 누르고 저장 성공 메시지를 확인합니다.
3. 목록으로 돌아와 **RDS 쪽** `rds-ec2-1`을 선택합니다.
4. **Inbound rules → Edit inbound rules**에서 `Source`가 `ec2-rds-1`의 ID인 행을 찾습니다. 해당 행의 **Delete → Save rules**를 누르고 저장 성공 메시지를 확인합니다.
5. 두 그룹을 다시 열어 상대 ID가 사라졌는지 확인합니다. 이번에는 각 그룹의 유일한 규칙이어서 양쪽 모두 규칙이 0개가 됐습니다. 다른 실습에서 모든 규칙을 비울 필요는 없습니다.

> **한쪽만 지웠는데 계속 실패한다면**  
> 예를 들어 EC2 쪽 아웃바운드 규칙을 지워도 RDS 쪽 인바운드 규칙에는 EC2 그룹 ID가 남아 있습니다. 이때 EC2 그룹을 삭제하려면 RDS 쪽 규칙까지 정리해야 합니다. 다른 그룹에서도 같은 ID를 참조하면 5절의 조회 방법을 사용하세요.

### ⑤ 실습 보안 그룹과 DB 서브넷 그룹 삭제하기

1. **Security Groups** 목록에서 두 실습 그룹만 체크합니다. `default`는 선택하지 않습니다.
2. **Actions → Delete security groups**를 열고 삭제 창에 표시된 그룹 이름과 ID를 대조합니다. 확인 문구는 화면의 대소문자 그대로 입력한 뒤 **Delete**를 누릅니다. 이번에는 `delete`였습니다.
3. 성공 메시지가 떠도 목록에 이전 항목이 남을 수 있습니다. **목록 오른쪽 위 새로고침(↻)** 을 눌러 두 그룹이 사라졌는지 확인합니다.
4. [Aurora and RDS → Subnet groups](https://ap-northeast-2.console.aws.amazon.com/rds/home?region=ap-northeast-2#db-subnet-groups-list:)에서 실습용 DB 서브넷 그룹을 선택하고 **Delete**를 누릅니다. 다른 DB가 사용 중이면 먼저 연결을 확인합니다. VPC의 실제 서브넷은 그대로 둡니다.

참고 문서 · [EC2와 RDS의 자동 연결 규칙](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/ec2-rds-connect.html) · [보안 그룹 삭제 조건](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/deleting-security-group.html) · [DB 서브넷 그룹 삭제 조건](https://docs.aws.amazon.com/AmazonRDS/latest/APIReference/API_DeleteDBSubnetGroup.html)

## 3. 백업과 잔여 리소스 최종 점검

### ⑥ 복구 필요 여부를 결정한 뒤 확인하기

> **마지막 복구본은 삭제 전에 한 번 더 확인하세요.** DB와 모든 복구본을 지우면 해당 백업으로 데이터를 복구할 수 없습니다. 수동 스냅샷과 보존된 자동 백업은 별도 목록에서 확인하며 저장 비용이 발생할 수 있습니다.

- [ ] [RDS → Snapshots → Manual](https://ap-northeast-2.console.aws.amazon.com/rds/home?region=ap-northeast-2#snapshots-list:)에서 원본 DB 이름과 생성 시각을 대조합니다. 폐기할 스냅샷만 **Actions → Delete snapshot → Delete**로 삭제합니다.
- [ ] **RDS → Automated backups → Retained**에서 보존된 자동 백업을 확인합니다. 복구가 필요 없는 해당 실습 백업만 **Actions → Delete**로 삭제합니다.
- [ ] [EC2 → Volumes](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#Volumes:)와 [Snapshots](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#Snapshots:)에서 실습 디스크와 백업이 남았는지 확인합니다. EC2 종료 시 볼륨 보존 여부는 각 볼륨의 `Delete on termination` 설정에 따라 달라집니다.
- [ ] [EC2 → Elastic IPs](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#Addresses:)에서 불필요한 실습 IP가 남았다면 연결 해제 후 **Actions → Release Elastic IP addresses**로 반납합니다. 연결을 해제해도 IP를 반납할 때까지 할당 비용이 발생합니다.
- [ ] [EC2 → Key Pairs](https://ap-northeast-2.console.aws.amazon.com/ec2/home?region=ap-northeast-2#KeyPairs:)에서 보존할 키 페어가 남았는지 확인합니다. 로컬의 개인 키 파일도 보관합니다.
- [ ] 다른 리전에서 실습했다면 해당 리전도 확인합니다. 권한이 있으면 **Billing and Cost Management → Bills**에서 서비스별·리전별 비용을 살펴봅니다. 이미 발생한 비용은 리소스를 삭제해도 청구 내역에 남습니다.

참고 문서 · [RDS 스냅샷 삭제](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DeleteSnapshot.html) · [보존된 자동 백업 삭제](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups-Deleting.html) · [EBS 볼륨 보존](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-termination-works.html) · [탄력적 IP 반납](https://docs.aws.amazon.com/vpc/latest/userguide/WorkWithEIPs.html) · [AWS 청구서 확인](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/getting-viewing-bill.html)

## 4. 이번 실습에서 실제로 처리한 순서

**2026년 12월 24일 · 서울 리전**  
작업을 시작할 때 EC2 `my-ec2-server`는 이미 `Terminated`였고 RDS 데이터베이스와 네트워크 인터페이스는 각각 0개였습니다. EC2 종료와 DB 삭제 자체는 이번에 실행하지 않았습니다. EBS 볼륨, EBS 스냅샷, 탄력적 IP도 각각 0개였습니다.

| 순서 | 실행한 작업 | 확인 결과 |
| --- | --- | --- |
| 1 | `ec2-rds-1`에서 RDS 쪽 아웃바운드 규칙 `sgr-0741ae6e25ec76831` 삭제 | 저장 성공 |
| 2 | `rds-ec2-1`에서 EC2 쪽 인바운드 규칙 `sgr-02b4350e9bce92c3d` 삭제 | 저장 성공, 두 그룹의 규칙 0개 |
| 3 | `rds-ec2-1`과 `ec2-rds-1`을 함께 삭제 | 2개 삭제 성공, 새로고침 후 `default`만 남음 |
| 4 | `rds-ec2-db-subnet-group-1` 삭제 | DB 서브넷 그룹 0개 |
| 5 | `ai-campus-database-1-snapshot` 수동 백업 삭제 | 전체 스냅샷 크기 2.71 GiB, 삭제 후 수동 스냅샷 0개 |
| 6 | 키 페어 목록에서 이름과 ID 재확인 | `ai-camp-key` 1개 유지, 기존 ID와 일치 |

이번 기록의 범위는 서울 리전에서 확인한 EC2·RDS 항목입니다. 보존된 RDS 자동 백업, 다른 리전, 계정 전체의 청구 내역은 별도로 확인하지 않았습니다.

## 5. 삭제 오류가 날 때 확인할 곳

| 증상 또는 오류 | 확인 및 조치 |
| --- | --- |
| `DependencyViolation` 또는 다른 그룹이 참조 중이라는 메시지 | 2절의 표에 따라 **다른 그룹**의 인바운드 소스와 아웃바운드 대상을 모두 확인합니다. 참조를 찾지 못하면 아래 조회 명령을 사용합니다. |
| `in use` 또는 네트워크 인터페이스에 연결됨 | 1절 ③에서 대상 그룹 ID로 인터페이스를 찾습니다. 원본 서비스의 삭제가 끝났는지 확인합니다. |
| 규칙과 인터페이스가 없는데도 `DependencyViolation` 발생 | 보안 그룹의 **VPC associations**에서 추가 VPC 연결이 있는지 확인합니다. 공유 환경이면 소유자와 연결 용도를 확인한 후 처리합니다. |
| `default` 삭제 실패 또는 `Client.CannotDelete` | 기본 보안 그룹은 삭제할 수 없습니다. 그룹과 기존 규칙을 그대로 둡니다. |
| `InvalidDBSubnetGroupStateFault` | 해당 DB 서브넷 그룹을 쓰는 DB가 남아 있는지 확인합니다. DB 삭제가 끝난 후 다시 시도합니다. |
| EC2 종료 또는 RDS 삭제가 비활성화됨 | 올바른 대상을 선택했는지 확인하고 EC2 종료 방지와 RDS 삭제 방지 설정을 각각 확인합니다. |
| `AccessDenied` / `UnauthorizedOperation` | 현재 계정·역할과 리전을 확인합니다. 실습 권한이 제한된 경우 오류 메시지의 작업명과 리소스 ID를 관리자에게 전달합니다. |
| 삭제 성공 메시지 뒤에도 항목이 보임 | 해당 서비스의 목록 새로고침을 누릅니다. EC2의 `Terminated`는 종료 완료, RDS의 `Deleting`은 처리 중입니다. |

### 선택 사항 · 참조하는 그룹을 찾는 읽기 전용 명령

그룹이 많을 때는 AWS 콘솔의 **CloudShell(Bash)** 에서 다음 명령을 사용합니다. 첫 두 줄에 **이번에 조회할** 리전과 보안 그룹 ID를 넣습니다. 두 그룹을 확인하려면 `SG` 값을 바꿔 각각 실행합니다. 아래 명령은 리소스를 변경하지 않습니다.

```bash
REGION='ap-northeast-2'
SG='여기에_sg-로_시작하는_전체_ID_입력'

# 1. 이 보안 그룹을 사용하는 네트워크 인터페이스
aws ec2 describe-network-interfaces --region "$REGION" \
  --filters "Name=group-id,Values=$SG" \
  --query 'NetworkInterfaces[].{ID:NetworkInterfaceId,Status:Status,Description:Description}' \
  --output table

# 2. 이 그룹을 인바운드 소스로 참조하는 보안 그룹
aws ec2 describe-security-groups --region "$REGION" \
  --filters "Name=ip-permission.group-id,Values=$SG" \
  --query 'SecurityGroups[].{ID:GroupId,Name:GroupName,VPC:VpcId}' --output table

# 3. 이 그룹을 아웃바운드 대상으로 참조하는 보안 그룹
aws ec2 describe-security-groups --region "$REGION" \
  --filters "Name=egress.ip-permission.group-id,Values=$SG" \
  --query 'SecurityGroups[].{ID:GroupId,Name:GroupName,VPC:VpcId}' --output table
```

**결과 읽기** · 1번에 결과가 나오면 연결된 서비스부터 확인합니다. 2번과 3번에 나온 ID는 규칙을 가진 그룹입니다. 해당 그룹에서 삭제할 ID를 참조하는 행을 찾습니다. 명령이 권한 오류로 실패했다면 결과가 0개라는 뜻이 아닙니다.

참고 문서 · [보안 그룹 삭제 오류](https://docs.aws.amazon.com/AWSEC2/latest/APIReference/API_DeleteSecurityGroup.html) · [기본 보안 그룹](https://docs.aws.amazon.com/vpc/latest/userguide/default-security-group.html) · [네트워크 인터페이스 필터](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-interfaces.html) · [보안 그룹 참조 필터](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-security-groups.html)
