## 1. DNS 서버의 기본 동작(Basic DNS Server Operations)


DNS 서버는 클라이언트(리졸버 또는 다른 DNS 서버)로부터 수신한 질의 메시지에 포함된 **질의 이름(QNAME)**, **질의 클래스(QCLASS: 일반적으로 `IN`)**, **질의 타입(QTYPE: `A`, `AAAA`, `NS`, `MX` 등)** 세 가지 항목을 기준으로 보유한 리소스 레코드(Resource Record, RR)를 검색해 응답합니다.

### 주요 DNS 리소스 레코드(Resource Record) 유형

| 레코드 타입 | 역할 | 반환 값 예시 |
| :--- | :--- | :--- |
| **`A`** | 도메인명에 매핑되는 IPv4 주소 | `93.184.216.34` |
| **`AAAA`** | 도메인명에 매핑되는 IPv6 주소 | `2606:2800:220:1:248:1893:25c8:1946` |
| **`NS`** | 특정 도메인 영역(Zone)을 관리하는 권한 DNS 서버의 호스트명 | `a.iana-servers.net.` |
| **`CNAME`** | 도메인명의 별칭(Alias)을 정식 도메인명(Canonical Name)으로 연결 | `www.example.com.` → `example.com.` |
| **`MX`** | 해당 도메인으로 수신되는 메일 서버(Mail Exchange) 호스트명과 우선순위 | `10 mail.example.com.` |
| **`PTR`** | IP 주소로부터 도메인명을 조회하는 역방향 조회(Reverse DNS) 레코드 | `34.216.184.93.in-addr.arpa.` → `example.com.` |
| **`SOA`** | 영역(Zone)의 기본 정보(주 네임서버, 관리자 연락처, 일련번호, 갱신 주기 등) | 영역 동기화 및 캐시 네거티브 TTL 기준 정보 |

* **권한 있는 응답(Authoritative Answer)**: 질의 대상 도메인의 원본 존(Zone) 파일을 직접 보유한 DNS 서버가 반환하는 응답이며, DNS 헤더의 `AA(Authoritative Answer)` 비트가 `1`로 설정됩니다.
* **권한 없는 응답(Non-Authoritative Answer)**: 재귀 DNS 서버가 상위 계층에서 조회해 가져왔거나 캐시에 저장된 값을 반환하는 응답이며, `AA` 비트가 `0`으로 설정됩니다.

---

## 2. 도메인의 계층(Domain Hierarchy)

전 세계 도메인 공간은 단일 서버에 집중되지 않고 **트리(Tree) 기반의 계층 구조**로 분할되어 각 조직과 기관에 관리 권한이 위임(Delegation)됩니다. FQDN(Fully Qualified Domain Name)은 오른쪽에서 왼쪽으로 갈수록 하위 계층을 의미하며, 최상위에는 생략되는 루트 도메인(`.`)이 존재합니다.

```mermaid
flowchart TD
    Root[". (Root Domain)"]
    Com["com (TLD)"]
    Kr["kr (ccTLD)"]
    Org["org (TLD)"]
    Example["example.com (SLD)"]
    Naver["naver.com (SLD)"]
    Www["https://www.example.com"]
    Api["api.example.com"]

    Root --> Com
    Root --> Kr
    Root --> Org
    Com --> Example
    Com --> Naver
    Example --> Www
    Example --> Api
```

| 계층 | 명칭 | 역할 및 예시 |
| :--- | :--- | :--- |
| **루트 계층** | Root Domain (`.`) | 전 세계 최상위 계층. TLD DNS 서버의 `NS` 및 주소 정보를 관리 (`a.root-servers.net.` ~ `m.root-servers.net.`) |
| **최상위 계층** | TLD (Top-Level Domain) | 일반 최상위 도메인(**gTLD**: `com`, `net`, `org`)과 국가 코드 최상위 도메인(**ccTLD**: `kr`, `jp`). 하위 도메인의 권한 DNS 서버 정보를 관리 |
| **2차 도메인** | SLD (Second-Level Domain) | 기관·기업·개인이 등록하여 직접 운영하는 도메인 (`example.com`, `naver.com`). 해당 도메인의 실제 `A`/`AAAA`/`MX` 레코드 등을 관리 |
| **서브도메인 / 호스트** | Subdomain / Host | 2차 도메인 하위에서 서비스나 서버를 식별 (`www.example.com`, `api.example.com`) |

* 도메인명(https://www.example.com).을 오른쪽에서 왼쪽으로 읽으면 계층 순서가 된다.
  * : 루트(.) → .com → example.com
  * 각 계층의 원본 데이터를 들고 있는 서버를 권한 있는 DNS서버라고 한다.
* **영역(Zone)과 위임(Delegation)**: 상위 DNS 서버는 하위 도메인 전체 레코드를 저장하지 않고, 하위 도메인을 담당하는 네임서버 이름(`NS` 레코드)과 그 네임서버의 IP 주소(**글루 레코드, Glue Record**)만 등록해 권한을 위임합니다.

---

## 3. 담당 DNS 서버를 찾아 IP 주소를 가져온다(Iterative Resolution)


클라이언트(스터브 리졸버)로부터 재귀 질의(`RD=1`)를 받은 DNS 서버(Recursive Resolver)는 캐시에 대상 레코드가 없을 경우, 루트 DNS 서버부터 시작해 반복 질의(Iterative Query, `RD=0`) 를 순차적으로 수행하며 최종 권한 DNS 서버를 찾아 IP를 획득합니다.

```mermaid
flowchart TD
    A["① 클라이언트<br/>www.example.com 조회 요청"]
    B["② 재귀 DNS 서버<br/>8.8.8.8"]
    C["③ 루트 DNS 서버 (.)<br/>.com TLD 서버 정보 반환"]
    D["④ .com TLD DNS 서버<br/>example.com 권한 서버 정보 반환"]
    E["⑤ example.com 권한 DNS 서버<br/>A 레코드 조회"]
    F["⑥ IP 주소 반환<br/>93.184.216.34"]
    G["⑦ 클라이언트에 최종 응답"]

    A -->|"재귀 질의 (RD=1)"| B
    B -->|"반복 질의 (RD=0)"| C
    C -->|"위임 응답 (NS + Glue)"| B
    B -->|"반복 질의 (RD=0)"| D
    D -->|"위임 응답 (NS + Glue)"| B
    B -->|"반복 질의 (RD=0)"| E
    E -->|"권한 응답 (AA=1)"| B
    B -->|"최종 응답 (AA=0)"| G
```

### 재귀 질의 vs 반복 질의 비교

| 구분 | 재귀 질의(Recursive Query) | 반복 질의(Iterative Query) |
| :--- | :--- | :--- |
| **수행 구간** | 클라이언트(Stub Resolver) ↔ 재귀 DNS 서버 | 재귀 DNS 서버 ↔ 루트 / TLD / 권한 DNS 서버 |
| **`RD` 플래그** | `1` (재귀 탐색 요청) | `0` (보유 정보 또는 다음 위임 서버 반환 요청) |
| **응답 성격** | 최종 IP 주소(또는 오류)까지 탐색해 반환 | 답을 모르면 다음 계층 DNS 서버의 `NS`/IP 주소(Referral)를 반환 |

* Name Server : 도메인 이름에 대한 정보를 가지고 있는 DNS서버
* **글루 레코드(Glue Record)의 필요성**: `example.com`의 권한 네임서버 주소가 `ns1.example.com`처럼 자기 자신 도메인 하위에 있을 때 발생하는 순환 참조(Circular Dependency)를 방지하기 위해, 상위 TLD 서버가 `NS` 레코드와 함께 해당 네임서버의 `A`/`AAAA` 레코드를 추가 섹션(Additional Section)에 함께 제공한다.
  * ```
    [Authority Section]
    example.com.       NS    ns1.example.com.   → NS 레코드 : 권한 네임서버의 이름을 알려줌
    [Additional Section]
    ns1.example.com.   A     192.0.2.10  → 네임서버에 접속할 수 있도록 IP주소 함께 제공

     → DNS서버는 별도의 DNS조회 없이 192.0.2.10으로 접속!
    ```
---

## 4. DNS 서버는 캐시 기능으로 빠르게 회답할 수 있다(DNS Caching & TTL)

매 질의마다 루트 → TLD → 권한 DNS 서버까지 다단계 탐색을 반복하면 지연 시간(Latency)과 상위 계층 트래픽 부하가 급증합니다. 이를 방지하기 위해 재귀 DNS 서버는 조회 과정에서 획득한 모든 리소스 레코드를 **TTL(Time To Live, 초 단위)** 동안 메모리에 캐시합니다.

* **중간 계층 정보 캐시**: 최종 IP(`A`/`AAAA`)뿐만 아니라 조회 도중 획득한 `.com` TLD 서버 주소나 `example.com`의 `NS` 레코드도 각각의 TTL 동안 캐시됩니다. 이후 같은 `.com` 도메인의 다른 사이트를 조회할 때는 루트 DNS 서버 질의를 생략하고 바로 TLD 서버부터 질의합니다.
* **TTL 감소 동작**: 권한 DNS 서버가 `TTL=300`으로 응답한 레코드를 재귀 DNS 서버가 캐시한 뒤 45초 후에 다른 클라이언트가 조회하면, 재귀 DNS 서버는 `TTL=255`로 남은 시간을 감소시켜 응답합니다. TTL이 `0`에 도달하면 캐시에서 폐기하고 다음 질의 시 다시 탐색합니다.
* **네거티브 캐싱(Negative Caching, RFC 2308)**: 존재하지 않는 도메인(`NXDOMAIN`)이나 해당 레코드 타입이 없는 응답(`NODATA`) 역시 권한 서버의 `SOA` 레코드에 명시된 기간 동안 캐시하여, 반복적인 무효 질의가 권한 DNS 서버로 전달되는 것을 방지합니다.

> 모든 호스트 자체가 반드시 재귀DNS서버를 가지고 있는건 아니다.
> 일반적으로 공유기, 통신사DNS, Google DNS같은 외부 재귀 DNS서버를 이용한다.

---

## 5. 보안 관점(Security Considerations)

| 공격 기법 | 발생 원리 | 대표 방어 방법 |
| :--- | :--- | :--- |
| **DNS 캐시 포이즈닝(Cache Poisoning)** | 재귀 DNS 서버가 권한 DNS 서버로 보낸 반복 질의에 대해, 공격자가 트랜잭션 ID와 출발지 포트를 예측해 위조 응답을 먼저 주입함으로써 해당 재귀 서버의 모든 사용자를 악성 IP로 유도 | **DNSSEC**(공개키 기반 전자 서명 검증), 출발지 포트 랜덤화(Source Port Randomization), 0x20 비트 인코딩 |
| **DNS 증폭 DDoS(DNS Amplification)** | 출발지 IP를 피해자 IP로 스푸핑(Spoofing)한 짧은 UDP 질의(`ANY` 등)를 개방형 재귀 DNS 서버(Open Resolver)에 전송해 수십 배 큰 응답 트래픽이 피해자에게 집중되도록 유발 | 개방형 재귀 DNS 차단(인가된 클라이언트 IP만 허용), **RRL(Response Rate Limiting)**, BCP 38(출발지 IP 검증) |
| **서브도메인 테이크오버(Subdomain Takeover)** | 삭제되거나 만료된 외부 클라우드/CDN 자원을 여전히 가리키는 `CNAME` 레코드를 방치해 공격자가 해당 자원을 선점하고 정상 서브도메인의 권한을 획득 | 미사용 `CNAME`/DNS 레코드 정기 감사 및 즉시 제거 |
| **도메인 하이재킹(Domain Hijacking)** | 도메인 등록 기관(Registrar) 계정 탈취로 권한 DNS 서버(`NS` 레코드)를 공격자 서버로 변경 | 등록 기관 계정 MFA 적용, Registrar Lock(전송/변경 잠금) 활성화 |

---

## 6.Interview Q&A

1. **재귀 질의(Recursive Query)와 반복 질의(Iterative Query)의 차이를 설명하시오.**
   * 재귀 질의는 클라이언트(스터브 리졸버)가 재귀 DNS 서버에 `RD=1`로 질의를 보내고, 재귀 DNS 서버가 최종 IP(또는 오류)를 확보할 때까지 모든 탐색을 대신 수행해 결과를 반환하는 방식입니다. 반복 질의는 재귀 DNS 서버가 루트/TLD/권한 DNS 서버에 `RD=0`으로 질의를 보내며, 해당 서버가 최종 답을 모를 경우 다음 계층 담당 서버 주소(Referral)만 반환받아 재귀 DNS 서버가 직접 다음 단계로 질의를 이어가는 방식입니다.
2. **루트 DNS 서버가 13개(`a`~`m`)로 제한된 이유와, 전 세계 트래픽을 감당할 수 있는 기술적 원리는 무엇인가?**
   * 초기 UDP DNS 기본 패킷 크기 제한(512바이트) 안에 루트 서버 목록 전체가 들어가도록 하기 위해 13개 논리 식별자로 구성되었습니다. 실제 운영에서는 **Anycast** 라우팅 기술을 적용해 13개 각각에 수십~수백 대 이상의 물리 서버 인스턴스를 전 세계에 분산 배치하고, 각 클라이언트의 요청을 BGP 경로상 가장 가까운 노드로 분산시켜 처리합니다.
3. **DNS 캐싱과 `TTL` 설정이 서비스 운영(배포, 장애 조치)에 미치는 영향은 무엇인가?**
   * TTL이 길면 DNS 질의 횟수가 줄어 응답 속도가 빠르고 DNS 서버 부하가 낮아지지만, 서버 IP 변경이나 장애 조치(Failover) 시 전 세계 재귀 서버의 캐시가 만료될 때까지 구버전 IP로 트래픽이 유입됩니다. 반대로 TTL이 짧으면 IP 전환이 빠르게 반영되지만 권한 DNS 서버로의 질의 부하와 탐색 지연이 증가합니다.
4. **`nslookup` 출력에 `권한 없는 응답(Non-authoritative answer)`이 표시되는 이유는 무엇인가?**
   * 질의를 처리한 재귀 DNS 서버가 해당 도메인의 원본 존(Zone) 파일을 관리하는 권한 DNS 서버(Authoritative DNS)가 아니라, 외부 권한 DNS 서버에서 조회해 가져왔거나 자신의 캐시에 저장해 둔 레코드(`AA=0`)를 반환했기 때문입니다.

---

## 7. 실습 및 패킷 검증

이 문서를 바탕으로 `nslookup -type=ns` 명령으로 도메인 위임 계층을 확인한 뒤, `README.md` 기록 시 아래 항목을 검증합니다.

* [✔️] `nslookup -type=ns com. 8.8.8.8` 실행 결과로 `.com` TLD 담당 네임서버 목록(`gtld-servers.net` 등) 확인
* [✔️] `nslookup -type=ns example.com 8.8.8.8` 실행 결과로 `example.com`의 권한 DNS 서버(`NS` 레코드) 목록 확인
* [✔️] 동일 도메인 재조회 시 Wireshark 응답 패킷의 `Answers → Time to live (TTL)` 값이 감소하는지 확인