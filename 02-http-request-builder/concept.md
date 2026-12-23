# HTTP 리퀘스트 메시지

> 이 프로젝트의 보안 개념과 테스트는 교육 목적이며, 반드시 본인 소유의 로컬(`127.0.0.1`) 또는 격리된 VM 환경에서만 검증합니다.

---

## 1. URL 구조와 파싱(URL Structure & Parsing)

웹 브라우저 주소창에 입력된 **URL(Uniform Resource Locator)** 문자열은 그대로 네트워크에 전송되지 않으며, 먼저 각 구성 요소로 **파싱(Parsing)** 된다.

```text
[https://example.com:443/docs/index.html?page=2&lang=ko#section1]
\___/   \_________/ \_/\______________/ \____________/ \______/
scheme     host    port      path           query      fragment
```

| 구성 요소 | 역할 및 표준 규칙 | 비고 |
| :--- | :--- | :--- |
| **스킴(Scheme)** | 사용할 애플리케이션 계층 프로토콜(Application Layer Protocol) 지정 | 웹에서는 주로 `http`, `https` 사용.  |
| **호스트(Host)** | 접속할 대상 서버의 도메인명(Domain Name) 또는 IP 주소 | DNS 조회 대상 |
| **포트(Port)** | 대상 호스트 내에서 연결할 프로세스/서비스 식별 번호(0~65535) | 생략 시 기본값 적용: `http` → `80`, `https` → `443` |
| **경로(Path)** | 서버 내에서 요청할 자원의 위치 | 생략 시 일반적으로 `/`로 정규화 |
| **쿼리(Query)** | `?` 뒤에 `key=value` 형식으로 전달하는 추가 매개변수 | 비ASCII 문자나 예약 문자는 **퍼센트 인코딩(Percent-Encoding)** 변환 (예: 공백 → `%20`, 폼 전송 규격에 따라 `+` 사용) |
| **프래그먼트(Fragment)** | `#` 뒤에 위치하는 문서 내 식별자 | **클라이언트(브라우저) 내부 전용(스크롤 이동용)이며 서버로 전송되지 않음** |

* `user:pass@host` 형태의 인증 정보 포함 URL(Userinfo)도 문법상 존재하나, 자격 증명 노출 위험으로 현대 브라우저와 실무 API에서는 일반적으로 사용하지 않습니다.

---

## 2. 파일명을 생략한 경우 *(현재 기준 중요도 낮음)*

* **고전 원리**: 초기 정적 웹 서버는 URL 경로를 서버 파일 시스템 디렉터리에 직접 매핑했습니다. `http://example.com/`처럼 끝에 파일명이 없으면 서버 설정에 지정된 기본 파일(Directory Index, 예: `index.html`)을 자동으로 반환했습니다.
* **현재 방식**: 현대 웹 서비스는 파일 시스템을 직접 노출하지 않는 경우가 일반적입니다. 백엔드 프레임워크의 **라우팅(Routing)**, **REST API**(`/api/v1/users`), **SPA(Single Page Application)**, **리버스 프록시(Reverse Proxy)** 가 요청 경로를 가로채 동적 응답(JSON 등)이나 지정된 엔드포인트로 연결합니다.

---

## 3. HTTP 기본 원리(HTTP Fundamentals)

**HTTP(HyperText Transfer Protocol)** 는 클라이언트와 서버가 요청(Request)과 응답(Response) 메시지를 교환하는 **애플리케이션 계층 프로토콜**입니다.

* **클라이언트-서버 모델(Client-Server Model)**: 통신은 클라이언트의 요청으로 시작하며, 서버는 이를 처리해 응답을 반환합니다.
* **무상태성(Stateless)**: 프로토콜 자체는 이전 요청과 현재 요청 간의 상태(State)를 저장하지 않습니다.*(방금 요청을 보낸 사람이 누군지 기억x)* 인증 유지나 사용자 상태 식별은 **쿠키(Cookie)**, **세션(Session)**, **토큰(JWT 등)** 을 요청 헤더 등에 포함해 애플리케이션 수준에서 구현합니다.

### 주요 HTTP 메서드(HTTP Methods)

| 메서드 | 목적 | 안전성(Safe) | 멱등성(Idempotent) |
| :--- | :--- | :---: | :---: |
| `GET` | 자원 조회 | O | O |
| `HEAD` | 본문(Body) 없이 응답 헤더만 조회 | O | O |
| `POST` | 자원 생성 또는 데이터 제출·처리 요청 | X | X |
| `PUT` | 대상 자원 전체 교체(없으면 생성) | X | O |
| `PATCH` | 대상 자원 일부 수정 | X | 구현에 따라 다름 |
| `DELETE` | 대상 자원 삭제 | X | O |
| `OPTIONS` | 대상 자원이 지원하는 메서드/통신 옵션 확인 | O | O |

* **안전성(Safe)**: 요청이 서버의 자원 상태를 변경하지 않는 성질(읽기 전용).
* **멱등성(Idempotent)**: 동일한 요청을 1회 실행한 결과와 여러 번 반복 실행한 결과가 서버 상태 기준으로 동일한 성질. 네트워크 재시도(Retry) 설계의 핵심 기준이 됩니다.

### 주요 상태 코드(Status Codes)

| 대역 | 의미 | 대표 코드 |
| :--- | :--- | :--- |
| `2xx` | 요청 성공(Success) | `200 OK`, `201 Created`, `204 No Content` |
| `3xx` | 리다이렉션(Redirection)<br>"다른 주소로 다시 가라" | `301 Moved Permanently`, `302 Found`, `304 Not Modified` |
| `4xx` | 클라이언트 오류(Client Error) | `400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found` |
| `5xx` | 서버 오류(Server Error) | `500 Internal Server Error`, `502 Bad Gateway`, `503 Service Unavailable` |

---

## 4. HTTP/1.1 리퀘스트 메시지 구조(Request Message Format)

파싱한 URL 정보를 바탕으로 HTTP/1.1 규격에 따라 조립한 원시(Raw) 요청 메시지 예시입니다.

![http 메시지 사진](image/http_request_message.jpg)

```http
GET /docs/index.html?page=2&lang=ko HTTP/1.1\r\n
Host: example.com\r\n
User-Agent: MyRawClient/1.0\r\n
Accept: text/html, */*\r\n
Connection: close\r\n
\r\n
```

HTTP/1.1 메시지는 아래 4개 영역으로 구성됩니다.

1. **요청 라인(Request Line)**: `Method SP Request-Target SP HTTP-Version CRLF`
   * `SP`는 공백, `Request-Target`은 일반적으로 스킴과 호스트를 제외한 **경로+쿼리(origin-form)** 를 넣습니다(프록시 서버를 경유할 때는 전체 URL을 넣는 absolute-form 예외 존재).
2. **헤더 필드(Header Fields)**: `Field-Name: Field-Value CRLF` 형식의 메타데이터
   * `Host`: **HTTP/1.1에서 필수 헤더**입니다. 단일 IP/포트에서 여러 도메인을 함께 운영하는 가상 호스팅(Virtual Hosting) 환경에서 대상 도메인을 식별합니다. 비기본 포트(예: `8080`) 사용 시 `Host: 127.0.0.1:8080` 형태로 포트를 포함합니다.
   * `Connection`: `close`(응답 완료 후 연결 종료) 또는 `keep-alive`(연결 재사용, HTTP/1.1 기본 동작) 지정.
   * `Content-Length` / `Transfer-Encoding`: 본문(Body)이 있는 경우 본문의 끝 지점을 알리는 헤더.
3. **빈 줄(Empty Line)**: 헤더 영역의 끝을 구분하는 구분자입니다.
   * 줄바꿈은 반드시 **CRLF(`\r\n`, Hex `0x0D 0x0A`)** 를 사용해야 하며, 헤더 끝에는 `\r\n\r\n`(`0d 0a 0d 0a`)이 연속으로 배치됩니다. LF(`\n`, `0x0A`)만 사용하면 규격 위반으로 `400 Bad Request`를 반환하는 서버가 많습니다.
4. **본문(Message Body)**: 선택 영역으로, `POST`/`PUT`/`PATCH` 등에서 JSON이나 폼 데이터를 담아 전송합니다. `GET` 요청은 일반적으로 본문이 비어 있습니다.

---

## 5. HTTP/1.1 리스폰스 메시지 구조(Response Message Format)


요청을 수신한 서버가 반환하는 응답 메시지 역시 동일한 계층 구조를 따릅니다.

```http
HTTP/1.1 200 OK\r\n
Content-Type: text/html; charset=utf-8\r\n
Content-Length: 45\r\n
\r\n
<!doctype html><html><body>Hello</body></html>
```

1. **상태 라인(Status Line)**: `HTTP-Version SP Status-Code SP Reason-Phrase CRLF`
2. **응답 헤더(Response Headers)**: `Content-Type`(본문 MIME 타입 및 문자 인코딩), `Content-Length`(본문 바이트 길이), `Set-Cookie`, `Location`(3xx 리다이렉션 대상) 등
3. **빈 줄(Empty Line)**: `\r\n\r\n` (`0d 0a 0d 0a`) — 헤더와 본문을 분리하는 경계. 본문이 이미지·PDF 등 바이너리 데이터일 수 있으므로 파싱 시 전체 바이트를 먼저 문자열로 디코딩하지 않고 바이트 기준으로 `b"\r\n\r\n"`을 최대 1회 분리합니다.
4. **본문(Message Body)**: HTML, JSON, 바이너리 등 실제 반환 데이터

* **단원 범위 경계**: STORY 01은 요청 메시지 문자열/바이트를 조립하고 응답 구조를 해석하는 단계입니다. 도메인명을 IP 주소로 변환하는 과정은 STORY 02~03, TCP 연결 수립과 실제 송수신·종료는 STORY 04에서 다룹니다.

---

## 6. 고전 원리 vs 현대 실무(Evolution & Modern Architecture)

### 프로토콜 발전 비교

| 항목 | HTTP/1.1 | HTTP/2 | HTTP/3 |
| :--- | :--- | :--- | :--- |
| **전송 계층(Transport)** | TCP | TCP | **QUIC (UDP 기반)** |
| **메시지 형식** | 평문 텍스트 | 바이너리 프레임(Binary Framing) | 바이너리 프레임 |
| **동시 요청 처리** | 순차 처리(파이프라이닝은 실무 제약 큼) | 단일 연결 내 **멀티플렉싱(Multiplexing)** | 스트림별 독립 전송·멀티플렉싱 |
| **헤더 압축** | 없음 | HPACK | QPACK |
| **HOLB(Head-of-Line Blocking)** | 애플리케이션·전송 계층 모두 발생 | 전송 계층(TCP 패킷 유실)에서 여전히 발생 | QUIC 스트림 독립성으로 전송 계층 HOLB 완화 |

### 실무 아키텍처 변화

* **HTTPS(TLS 1.3) 기본화**: 현대 웹에서는 평문 HTTP 대신 **TLS(Transport Layer Security)** 위에 HTTP 메시지를 실어 전송합니다. 애플리케이션 메시지 구조(헤더·본문 등)는 유지되지만, 전송 구간 전체가 암호화되며 무결성이 보호됩니다.
* **중간 계층(Edge / Proxy)의 보편화**: 클라이언트는 원본 애플리케이션 서버에 직접 연결하지 않고 **CDN(Content Delivery Network)** → **클라우드 L7 로드밸런서(Load Balancer)** → **WAF(Web Application Firewall)** → **리버스 프록시(Reverse Proxy: Nginx, Envoy 등)** 를 거쳐 내부 컨테이너/백엔드 서버로 요청을 전달하는 구조가 일반적입니다.

---

## 7. 보안 관점(Security Considerations)

| 공격 기법 | 발생 원리 | 대표 방어 방법 |
| :--- | :--- | :--- |
| **스니핑(Sniffing) / 중간자 공격(MITM)** | 평문 HTTP 메시지는 경로상에서 쿠키, 인증 토큰, 본문 열람 및 변조 가능 | **HTTPS(TLS 1.3)** 강제 적용, **HSTS(HTTP Strict Transport Security)** 응답 헤더로 다운그레이드 차단 |
| **CRLF 인젝션(CRLF Injection)** | 요청 경로·헤더 값에 `\r\n`(`%0d%0a`)을 삽입해 임의 헤더 추가 또는 HTTP 응답 분할(Response Splitting) 유발 | 입력값 내 `\r`, `\n`(인코딩 형태 포함) 검증·차단, 검증된 헤더 직렬화 API 사용 |
| **HTTP 요청 밀수(Request Smuggling)** | 앞단 프록시와 뒷단 서버가 `Content-Length`와 `Transfer-Encoding`을 다르게 해석해 요청 경계가 어긋남 | 두 헤더 동시 허용 금지, 프록시-백엔드 간 파서 규칙 및 HTTP 버전 통일(HTTP/2 이상 권장) |
| **SSRF(Server-Side Request Forgery)** | 서버가 사용자 입력 URL로 대신 요청을 보낼 때 루프백(`127.0.0.1`), 사설 대역, 클라우드 메타데이터 주소 접근 유도 | 대상 호스트 허용 목록(Allowlist) 적용, 사설/루프백 IP 차단, DNS 리바인딩(Rebinding) 방어 |
| **경로 탐색(Path Traversal)** | URL 경로에 `../../` 등을 포함시켜 지정된 루트 디렉터리 외부 파일 열람 시도 | 경로 정규화(Canonicalization) 후 허용 루트 하위 여부 검증, 프로세스 최소 권한 부여 |

---

## 8. 면접 대비 핵심 질문(Interview Q&A)

1. **URL의 `#fragment`는 서버로 전송되는가?**
   * 전송되지 않습니다. `#fragment`는 브라우저가 수신한 문서 내 특정 위치로 이동하거나 프런트엔드 라우팅을 수행하는 클라이언트 전용 식별자이며, HTTP 요청 라인의 `Request-Target`에는 포함되지 않습니다.
2. **HTTP/1.1에서 `Host` 헤더가 필수로 도입된 이유는?**
   * IPv4 주소 부족 등으로 단일 IP/포트 뒤에 여러 도메인의 웹사이트를 동시에 운영하는 **가상 호스팅(Virtual Hosting)**을 지원하기 위해서입니다. 요청 라인에는 경로(`origin-form`)만 포함되므로 서버가 어떤 도메인에 대한 요청인지 식별하려면 `Host` 헤더가 필요합니다.
3. **`GET`과 `POST`의 차이를 멱등성(Idempotency)과 안전성(Safety) 관점에서 설명하시오.**
   * `GET`은 서버 자원을 변경하지 않는 읽기 전용 메서드이므로 안전하고 멱등합니다. `POST`는 일반적으로 서버에 새 자원을 생성하거나 상태를 변경하므로 안전하지 않으며 멱등하지 않습니다(동일 요청 재전송 시 중복 생성 위험). 또한 `GET`은 매개변수를 주로 URL 쿼리에 담아 브라우저 히스토리·서버 로그·Referer 등에 남기 쉬우므로 민감 정보 전송에 부적합합니다.
4. **HTTP/1.1에서 HTTP/2, HTTP/3로 발전하며 개선된 핵심 구조는?**
   * HTTP/1.1은 텍스트 기반 순차 처리로 애플리케이션 계층 HOLB 문제가 발생합니다. HTTP/2는 바이너리 프레이밍, 단일 TCP 연결 내 멀티플렉싱, 헤더 압축(HPACK)으로 효율을 높였으나 TCP 특성상 패킷 유실 시 전체 스트림이 지연되는 전송 계층 HOLB가 남았습니다. HTTP/3는 TCP 대신 UDP 기반 QUIC을 도입해 스트림별 독립 복구로 전송 계층 HOLB를 완화하고 연결 수립 지연을 줄였습니다.

---

## 9. 실습 및 패킷 검증 연결 포인트 (`ch01-01-http-request-builder`)

이 문서를 바탕으로 소켓 기반 HTTP 클라이언트를 구현·실행한 뒤, `README.md`의 결과 캡처 시 아래 항목을 확인합니다.

* [ ] `tcpdump -i lo -X -s 0 'tcp port 8080'` 또는 Wireshark(`Loopback: lo`)에서 전송 패킷의 줄바꿈이 `0d 0a`(`\r\n`)인지 확인
* [ ] 요청 헤더 끝 지점에 `0d 0a 0d 0a`가 연속으로 존재하는지 확인
* [ ] 입력 URL에 포함한 `#fragment` 문자열이 실제 패킷 페이로드 어디에도 나타나지 않는지 확인
* [ ] 경로를 생략한 URL 입력 시 요청 라인이 `GET / HTTP/1.1`로 정규화되는지 확인
* [ ] 비기본 포트(`8080`) 사용 시 `Host: 127.0.0.1:8080` 헤더가 포함되고 `404` 응답도 정상 분리·파싱되는지 확인