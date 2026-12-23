# 51일차 실행 기록

[교안으로 돌아가기](../../readme.md)

AWS 계정을 사용하지 않았습니다. 모의 EC2 결과와 로컬 Docker·SSH 결과를 구분했습니다. 5교시는 이미지 생성 로그의 마지막 부분을 발췌했습니다.

## 1교시 · PC·EC2·컨테이너의 주소 구분

기본 실습 · 로컬 환경 확인 · [01_route.py](../01_route.py)

```text
PC: Windows 3.13.17
Docker: linux/amd64 29.9.2
PC 127.0.0.1:18551 -> SSH -> EC2 127.0.0.1:18550 -> API 8000
```

미션 정답 · 주소 조합 검사 · [answer_01.py](../answer_01.py)

```text
http://127.0.0.1:18551/health | -L 127.0.0.1:18551:127.0.0.1:18550 | -p 127.0.0.1:18550:8000
http://127.0.0.1:18552/health | -L 127.0.0.1:18552:127.0.0.1:18550 | -p 127.0.0.1:18550:8000
```

## 2교시 · 모의 EC2 한 대 생성과 태그 조회

기본 실습 · Moto 모의 EC2 · [mock_ec2.py](../mock_ec2.py)

```text
Moto ap-northeast-2 t3.micro running
태그 ['day51', 'day51-review']
```

미션 정답 · Moto 모의 EC2 · [answer_02.py](../answer_02.py)

```text
Lab day51 조회 1 대상 일치 True
Lab day50 조회 0 대상 일치 False
```

## 3교시 · 보안 그룹 인바운드 규칙 검사

기본 실습 · Moto 모의 보안 그룹 · [security_group.py](../security_group.py)

```text
Moto 인바운드 1 개 | TCP 22 | 203.0.113.10/32 | PASS
```

미션 정답 · 가상 규칙 5개 검사 · [answer_03.py](../answer_03.py)

```text
내 IP만 True
전체 공개 False
다른 IP False
앱 포트 추가 False
IPv6 전체 추가 False
```

## 4교시 · 배포 묶음 만들기와 파일 검수

기본 실습 · 로컬 압축 · [package_app.py](../package_app.py)

```text
day51-service.tar.gz 5 개
.dockerignore Dockerfile api.py requirements.txt review_graph.py
```

미션 정답 · 로컬 압축 · [answer_04.py](../answer_04.py)

```text
폴더 8 개 | 묶음 5 개
추가 파일 포함 []
```

## 5교시 · Docker 설치 절차와 이미지 빌드

기본 실습 · 로컬 Docker · 빌드 발췌 · [05_build.py](../05_build.py)

```text
#10 naming to docker.io/library/day51-review:1.0 done
#10 unpacking to docker.io/library/day51-review:1.0 1.3s done
linux/amd64 | /app | 10001:10001
```

미션 정답 · 컨테이너 내부 확인 · [answer_05.py](../answer_05.py)

```text
작업 폴더 /app | UID 10001
API ['/health', '/review']
```

## 6교시 · 서버 내부의 컨테이너 실행과 API 점검

기본 실습 · 로컬 Docker · [06_health.py](../06_health.py)

```text
200 {'service': 'day50-review', 'ok': True}
200 approved 2 []
```

미션 정답 · 로컬 Docker · [answer_06.py](../answer_06.py)

```text
경로 404
입력 422 ['body', 'draft']
```

## 7교시 · SSH 로컬 포트 포워딩

기본 실습 · 로컬 SSH + Docker · [07_tunnel.py](../07_tunnel.py)

```text
SSH 18551 -> 18550 -> 8000 200 {'service': 'day50-review', 'ok': True}
```

미션 정답 · 로컬 SSH + Docker · [answer_07.py](../answer_07.py)

```text
입구 18552 200 escalated ['사과', '문의 경로']
```

## 8교시 · 응답 비교와 자원 정리

기본 실습 · 직접·터널 응답 비교 · [08_verify.py](../08_verify.py)

```text
PASS 즉시 승인 200 approved
PASS 재작성 200 approved
PASS 이관 200 escalated
PASS 입력 오류 422 draft
4/4 일치 · 터널과 컨테이너 종료
```

미션 정답 · Moto 모의 종료 · [answer_08.py](../answer_08.py)

```text
Moto 종료 전 running
Moto 종료 후 terminated
```
