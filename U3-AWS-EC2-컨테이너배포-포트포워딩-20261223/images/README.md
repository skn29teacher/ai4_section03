# 51일차 그림 모음

[교안으로 돌아가기](../readme.md) · 그림을 누르면 원본을 볼 수 있습니다.

## 전체 흐름 · 내 PC의 리뷰 서비스를 EC2로 옮기려면?

| 웹툰 | 아키텍처 |
| --- | --- |
| [![전체 흐름 웹툰](webtoon/00-overview.png)](webtoon/00-overview.png) | [![전체 흐름 구조도](architecture/00-overview.png)](architecture/00-overview.png) |

모의 EC2에서 설정을 확인하고 로컬 Docker에서 SSH 요청을 실제로 비교합니다.

## 1교시 · 주소가 세 번이나 나오는 이유

| 웹툰 | 아키텍처 |
| --- | --- |
| [![1교시 웹툰](webtoon/01-route.png)](webtoon/01-route.png) | [![1교시 구조도](architecture/01-route.png)](architecture/01-route.png) |

같은 127.0.0.1도 어느 컴퓨터에서 쓰는지에 따라 대상이 달라집니다.

## 2교시 · 어떤 서버를 만들었는지 기억하려면?

| 웹툰 | 아키텍처 |
| --- | --- |
| [![2교시 웹툰](webtoon/02-instance.png)](webtoon/02-instance.png) | [![2교시 구조도](architecture/02-instance.png)](architecture/02-instance.png) |

running은 인스턴스의 상태입니다. API 준비 여부는 별도로 확인합니다.

## 3교시 · 누구에게 어느 문을 열어 줄까요?

| 웹툰 | 아키텍처 |
| --- | --- |
| [![3교시 웹툰](webtoon/03-security.png)](webtoon/03-security.png) | [![3교시 구조도](architecture/03-security.png)](architecture/03-security.png) |

실습 규칙은 내 IP 한 개에서 들어오는 TCP 22만 허용합니다.

## 4교시 · 배포 상자에 개인 키가 들어가면 안 돼요

| 웹툰 | 아키텍처 |
| --- | --- |
| [![4교시 웹툰](webtoon/04-package.png)](webtoon/04-package.png) | [![4교시 구조도](architecture/04-package.png)](architecture/04-package.png) |

원본 폴더의 항목이 8개라도 전송 묶음에는 지정한 5개만 들어갑니다.

## 5교시 · 서버에서 실행 이미지를 만들어요

| 웹툰 | 아키텍처 |
| --- | --- |
| [![5교시 웹툰](webtoon/05-image.png)](webtoon/05-image.png) | [![5교시 구조도](architecture/05-image.png)](architecture/05-image.png) |

같은 배포 묶음을 Docker에 전달해 로컬 이미지 빌드를 확인했습니다.

## 6교시 · 서버 안에서 먼저 확인할 것

| 웹툰 | 아키텍처 |
| --- | --- |
| [![6교시 웹툰](webtoon/06-health.png)](webtoon/06-health.png) | [![6교시 구조도](architecture/06-health.png)](architecture/06-health.png) |

서버 안에서 상태 확인과 검토 요청을 모두 시험한 뒤 터널을 연결합니다.

## 7교시 · 앱 포트를 공개하지 않고 접속하는 방법

| 웹툰 | 아키텍처 |
| --- | --- |
| [![7교시 웹툰](webtoon/07-tunnel.png)](webtoon/07-tunnel.png) | [![7교시 구조도](architecture/07-tunnel.png)](architecture/07-tunnel.png) |

-L 127.0.0.1:18551:127.0.0.1:18550  에서 앞은 PC, 뒤는 서버입니다.

## 8교시 · 결과를 확인한 뒤 무엇을 정리할까요?

| 웹툰 | 아키텍처 |
| --- | --- |
| [![8교시 웹툰](webtoon/08-verify.png)](webtoon/08-verify.png) | [![8교시 구조도](architecture/08-verify.png)](architecture/08-verify.png) |

로컬 테스트가 끝나도 실제 AWS에서 만든 자원은 별도로 확인해야 합니다.
