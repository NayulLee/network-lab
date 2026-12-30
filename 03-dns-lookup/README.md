# 03-dns-lookup: DNS 이름 풀이 및 UDP 53 패킷 분석
---

## 1. 실습 목적

* 도메인명(`example.com`)이 실제 IP 주소로 변환되는 과정을 `nslookup`과 Python `socket.getaddrinfo()`로 확인한다.
* OS 내부 스터브 리졸버(Stub Resolver)가 재귀 DNS 서버에 질의를 보낼 때 사용하는 **UDP 53번 포트** 패킷 구조를 Wireshark로 검증한다.

---

## 2. 실습 환경 및 IP·포트 정보

| 구분 | 내용 |
| :--- | :--- |
| **OS / 도구** | Windows, VS Code (PowerShell), Python 3, Wireshark |
| **클라이언트 IP (실습 PC)** | `172.29.96.87` (Wireshark 캡처 기준) |
| **기본 재귀 DNS 서버** | `20.249.183.121` (`nslookup example.com` 기본 응답) |
| **지정 재귀 DNS 서버** | `8.8.8.8` (Google Public DNS, Wireshark 캡처 대상) |
| **조회 대상 도메인** | `example.com` |
| **전송 프로토콜 / 포트** | UDP / 클라이언트 임시 포트 `59773` → DNS 서버 포트 `53` |

---

## 3. 폴더 구성

```text
03-dns-lookup/
├── image            # 실습 결과를 캡처한 이미지 파일 저장용 폴더
├── dns_lookup.py    # Python socket.getaddrinfo()를 이용한 도메인 -> IP 조회 스크립트
├── concepts.md      # DNS 원리·보안 개념 정리 노트
└── README.md        # 실습 구성, 실행 결과, 패킷 캡처 분석, 트러블슈팅 기록
```

---

## 4. 실습 내용 및 실행 결과

### 4-1. `nslookup`으로 DNS 서버 응답 확인

```powershell
nslookup example.com
```
![nslookup 실행결과](./image/nslookup.png)


* 내 PC의 스터브 리졸버가 기본 DNS 서버(`20.249.183.121`)로 질의하여 `example.com`의 IPv4 주소 2개를 받아왔다.
* **권한 없는 응답(Non-authoritative answer)** : 해당 DNS 서버가 `example.com`의 원본 담당 서버(Authoritative DNS)가 아니라, 대신 조회하거나 캐시에 저장해 둔 응답을 반환했음을 의미한다.

### 4-2. Python `socket.getaddrinfo()`로 리졸버 호출

```python
import socket

results = socket.getaddrinfo("example.com", 80, proto=socket.IPPROTO_TCP)
for res in results:
    print(res[4][0])
```
![nslookup 실행결과](./image/dns-lookup-py.png)

* OS가 제공하는 표준 `socket` 라이브러리의 `getaddrinfo()`를 호출하면, 애플리케이션이 DNS 패킷을 직접 조립하지 않고도 IPv4(`A`) 및 IPv6(`AAAA`) 주소를 받아올 수 있다.
* `nslookup`에서 확인한 IP 주소 목록과 일치하는지 확인했다.

### 4-3. Wireshark 패킷 캡처 검증 (`dns`)

Wireshark에서 `nslookup example.com 8.8.8.8`을 실행해 질의 패킷(`Frame 57`)을 캡처했다.
![wireshark 실행결과](./image/wireshark.png)

#### 질의 패킷
![nslookup 실행결과](./image/query_packet.png)

| 항목 | 캡처 값 (`Frame 57`) | 의미 |
| :--- | :--- | :--- |
| **IPv4 주소** | `Src: 172.29.96.87` → `Dst: 8.8.8.8` | 실습 PC에서 Google DNS 서버로 전송 |
| **전송 계층 (UDP)** | `Src Port: 59773`, `Dst Port: 53` | DNS 기본 질의 포트(`53`) 사용 |
| **Transaction ID** | `0x0003` | 비연결형 UDP에서 질의와 응답(`Frame 58`)을 매칭하는 식별자 |
| **Flags** | `0x0100 Standard query` | `RD(Recursion Desired)` 비트가 `1`로 설정됨 (재귀 질의 요청) |
| **질의 내용 (Hex)** | `07 example 03 com 00 00 1c 00 01` | 도메인명 길이 바이트 인코딩 및 `AAAA`(IPv6, `0x001c`) 질의 |

#### 응답 패킷
![nslookup 실행결과](./image/response-packet.png)

---

## 5. 배운 점

* 스터브 리졸버(Stub Resolver): 전 세계 DNS 계층을 직접 탐색하지 않고, 설정된 재귀 DNS 서버(`20.249.183.121`, `8.8.8.8` 등)에 질의를 위임한다
* `socket.getaddrinfo()`는 IPv4(`A`)와 IPv6(`AAAA`)를 모두 지원하는 현대 표준 API다.
* UDP는 연결을 유지하지 않고 패킷만 던지는 방식이므로, 응답 패킷과의 짝을 맞추기 위해 `Transaction ID`가 붙는다.
* DNS 패킷에서 도메인명은 `.` 대신 각 라벨의 길이 바이트(`07` + `example` + `03` + `com` + `00`)로 인코딩된다.
