# ***04-dns-hierarchy***
## 1. 실습 목적
- 학습 개념 정리: [`concepts.md`](./concepts.md)

학습한 내용을 바탕으로, 도메인 계층 구조(루트 → TLD → 권한 DNS), `NS` 레코드 위임, 권한 없는 응답(`Non-authoritative answer`), 그리고 재귀 DNS 서버의 캐시 및 TTL 동작을 직접 확인한다.

---
## 2. 실습 환경 구성

| 항목 | 내용 |
| :--- | :--- |
| **OS / 도구** | Windows, PowerShell (`nslookup`), Wireshark |
| **대상 도메인** | `com.`, `example.com` |
| **조회 대상 재귀 DNS** | `8.8.8.8` (`dns.google`) |
| **전송 프로토콜 / 포트** | UDP 53 |
---
## 3. 실습 내용 및 확인 결과

### 3.1 `.com` TLD 담당 네임서버(`NS`) 확인

```powershell
# -type=ns : IP주소가 아닌 권한 DNS서버의 호스트명을 질의한다.
#(.)은 최상위 루트 도메인까지 명시한 Fully Qualified Domain Name
nslookup -type=ns com. 8.8.8.8 
```
#### 출력 결과
![root_list](./images/root_list.jpg)

- `a.gtld-servers.net` ~ `m.gtld-servers.net` 등 `.com` 최상위 도메인을 담당하는 TLD 네임서버 목록 확인
- 루트 DNS 계층(`.`)으로부터 `.com` 영역(Zone)의 관리 권한이 위임받은 TLD 네임서버 목록
- 권한 없는 응답

### 3.2 `example.com` 권한 DNS 서버(`NS`) 확인

```powershell
nslookup -type=ns example.com 8.8.8.8
```
#### 출력 결과
![root_list](./images/TLD_list.jpg)


- `example.com`을 실제로 관리하는 권한 네임서버(`NS` 레코드) 목록 확인

### 3.3 일반 조회 및 `권한 없는 응답` 확인

```powershell
nslookup example.com 8.8.8.8
```

- `권한 없는 응답(Non-authoritative answer)`
- `8.8.8.8`은 `example.com`의 원본 존(Zone) 파일을 직접 보유한 권한 DNS 서버가 아니며, 반복 질의로 탐색해 가져왔거나 캐시에 저장된 값을 반환함(DNS 헤더 `AA=0`)

### 3.4 Wireshark를 통한 `TTL` 확인

- **인터페이스 / 필터**: `Wi-Fi`  / `dns.qry.name == "example.com"`
#### 1차 응답패킷
![root_list](./images/TTL_1.jpg)

#### 2차 응답패킷
![root_list](./images/TTL_2.jpg)

*~~안 줄어들었다..(Why!)~~*

---
## 4. 트러블슈팅 및 관찰 기록

- **현상**: `nslookup example.com 8.8.8.8`을 일정 간격으로 재조회했으나 Wireshark 응답 패킷의 `TTL` 값이 감소하지 않고 동일하게 관측됨.
- **원인 추정**: 구글 공용 DNS(`8.8.8.8`)는 **Anycast** 라우팅으로 전 세계 다수의 물리 노드에 분산되어 있으며, 각 노드가 독립적인 캐시 계층을 운영함. 1차 질의와 2차 질의가 서로 다른 백엔드 캐시 인스턴스로 라우팅되거나, 짧은 대기 시간 동안 해당 노드가 새 캐시를 채웠을 가능성이 있음.
- **확인 방향**: 단일 캐시를 사용하는 공유기 DNS나 로컬 리졸버를 대상으로 재측정하면 TTL 감소 흐름을 더 일관되게 확인할 수 있음.

## 5. 배운 점

- `nslookup -type=ns`를 통해 도메인의 권한이 루트(`.`) → TLD(`.com`) → 권한 DNS(`example.com`)로 위임되는 계층 구조를 직접 확인함.
- 일반 사용자가 `8.8.8.8` 같은 재귀 DNS 서버에 질의할 때 `권한 없는 응답`이 뜨는 이유(`AA=0`)를 패킷 구조와 연결해 이해함.
- 실제 운영 환경의 공용 DNS는 Anycast 및 다중 캐시 구조로 동작하므로, 교과서적인 TTL 카운트다운이 매번 그대로 보이지 않을 수 있음을 확인함.