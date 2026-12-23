# 01. 서브넷 마스크와 라우터 기반 ping 통신 실습

- **실습 일자:** 2026-12-22
- **실습 환경:** Kali Linux, Cisco Packet Tracer (가상 네트워크 환경)
- **개념 정리 노트:** [concepts.md 보기](./concepts.md)

## 1. 실습 목표

1. 가상 시뮬레이터(Cisco Packet Tracer) 안에서 PC 2대와 스위치 1대를 연결하고, **IP 주소와 서브넷 마스크(`255.255.255.0`, `/24`)에 따라 동일 네트워크와 다른 네트워크가 구분되는 원리**를 `ping` 성공·실패 결과로 확인한다.
2. 스위치 단독 구성에 라우터 1대와 기본 게이트웨이(`Default Gateway`)를 추가하여, 서로 다른 네트워크(`192.168.1.0/24`, `192.168.2.0/24`) 간 `ping` 통신이 성립하는 과정을 검증한다.


## 2. 네트워크 구성 (토폴로지)

### 2-1. 스위치 단독 구성

![PC1, PC2, Switch0 토폴로지](./images/topology.png)

| 출발 장비 (포트) | 케이블 종류 | 도착 장비 (포트) |
|---|---|---|
| `PC1` (`FastEthernet0`) | Copper Straight-Through | `Switch0` (`2960`, `FastEthernet0/1`) |
| `PC2` (`FastEthernet0`) | Copper Straight-Through | `Switch0` (`2960`, `FastEthernet0/2`) |



### 2-2. 라우터 추가 구성 (7단계)

![PC1, Switch0, Router0, Switch1, PC2 토폴로지](./images/topology_2.png)

| 출발 장비 (포트) | 케이블 종류 | 도착 장비 (포트) |
|---|---|---|
| `PC1` (`FastEthernet0`) | Copper Straight-Through | `Switch0` (`2960`, `FastEthernet0/1`) |
| `Switch0` (`2960`, `FastEthernet0/24`) | Copper Straight-Through | `Router0` (`2911`, `GigabitEthernet0/0`) |
| `Router0` (`2911`, `GigabitEthernet0/1`) | Copper Straight-Through | `Switch1` (`2960`, `FastEthernet0/24`) |
| `PC2` (`FastEthernet0`) | Copper Straight-Through | `Switch1` (`2960`, `FastEthernet0/1`) |



## 3. 실험별 IP 설정 및 ping 결과

### 3-1. 스위치 단독 구성 실험

`PC1`은 `192.168.1.10 / 255.255.255.0`으로 고정하고, `PC2`의 IP 주소만 변경하며 `PC1`에서 `ping`을 실행했습니다.

| 실험 | PC1 IP / 마스크 | PC2 IP / 마스크 | 네트워크 식별부(앞 3옥텟) 비교 | 결과 |
|---|---|---|---|---|
| **실험 1 (4단계)** | `192.168.1.10` / `/24` | `192.168.1.20` / `/24` | 동일 (`192.168.1`) | **성공** (`ping 192.168.1.20`, 4회 모두 응답) |
| **실험 2 (5단계)** | `192.168.1.10` / `/24` | `192.168.2.20` / `/24` | 불일치 (`192.168.1` vs `192.168.2`) | **실패** (`ping 192.168.2.20`, 응답 없음) |
| **실험 3 (6단계)** | `192.168.1.10` / `/24` | `192.168.1.200` / `/24` | 동일 (`192.168.1`) | **성공** (`ping 192.168.1.200`) |

### 3-2. 라우터 추가 구성 실험 (7단계)

양쪽 PC에 각 서브넷 측 라우터 인터페이스 주소를 `Default Gateway`로 지정하고, `PC1`에서 `ping 192.168.2.20`을 실행했습니다.

| 장비 | 포트 | IPv4 Address | Subnet Mask | Default Gateway |
|---|---|---|---|---|
| **PC1** | `FastEthernet0` | `192.168.1.10` | `255.255.255.0` | `192.168.1.1` |
| **Router0** | `GigabitEthernet0/0` | `192.168.1.1` | `255.255.255.0` | — |
| **Router0** | `GigabitEthernet0/1` | `192.168.2.1` | `255.255.255.0` | — |
| **PC2** | `FastEthernet0` | `192.168.2.20` | `255.255.255.0` | `192.168.2.1` |

- **테스트 명령:** `PC1` Command Prompt → `ping 192.168.2.20`
- **결과:** **성공** (라우터 경유 양방향 ICMP Echo Request/Reply 통신 확인)

**`Router0` CLI 설정 명령어**

```text
enable
configure terminal
interface g0/0
ip address 192.168.1.1 255.255.255.0
no shutdown
interface g0/1
ip address 192.168.2.1 255.255.255.0
no shutdown
end
```

### 3-3. 결과 캡처

**실험 1 — 동일 서브넷 `ping` 성공 (`192.168.1.20`)**


**실험 2 — 다른 서브넷 `ping` 실패 (`192.168.2.20`, 라우터 없음)**

![ping 192.168.1.20 성공 화면](./images/ping-success.png)


**실험 4 — 다른 서브넷 `ping` 성공 (`192.168.2.20`, 라우터 및 게이트웨이 추가)**

![라우터 추가 후 ping 192.168.2.20 성공 화면](./images/ping_success_2.png)

## 4. 핵심 결론

1. 동일한 스위치에 물리적으로 연결되어 링크 표시등이 초록색이어도, 서브넷 마스크(`255.255.255.0`) 기준 네트워크 식별부(앞 3옥텟)가 다르면 서로 다른 네트워크로 판별된다.
2. 앞 3옥텟(`192.168.1`)이 같고 할당 가능 호스트 범위(`.1`~`.254`) 안에 속하면 기본 게이트웨이 없이 스위치만으로 동일 네트워크 내 통신이 가능하다.
3. 서로 다른 서브넷(`192.168.1.0/24`, `192.168.2.0/24`) 간 통신에는 두 네트워크를 연결하는 라우터 인터페이스 설정과 양쪽 PC의 `Default Gateway` 설정이 모두 필요하다(요청·응답 양방향 경로 확보).
4. Cisco 라우터 인터페이스는 기본값이 비활성(`shutdown`)이므로 `no shutdown` 명령으로 활성화해야 하며, 라우터를 1대 경유할 때마다 `ping` 응답의 `TTL` 값이 1씩 감소한다.

## 5. 폴더 구성

```text
01-subnet-mask-ping/
├── README.md                  # 실습 구성, IP 표, 결과 요약
├── concepts.md                # 학습 개념·원리 정리 노트
├── lab01_subnet_test.pkt      # 스위치 단독 구성 원본 파일
├── lab02_router_gateway.pkt   # 라우터 추가 구성 원본 파일
└── images/
    ├── topology.png           # PC1, PC2, Switch0 토폴로지
    ├── ping-success.png       # 실험 1 ping 성공 화면
    ├── ping-fail.png          # 실험 2 ping 실패 화면
    ├── topology_2.png         # 라우터 추가 토폴로지
    └── ping_success_2.png     # 실험 4 ping 성공 화면
```

## 6. 다음 학습 계획

- `show ip interface brief`, `show ip route` 명령으로 라우터 인터페이스 상태 및 라우팅 테이블 확인
- Packet Tracer `Simulation` 모드를 활용해 ARP 조회와 ICMP 패킷 전달 과정 단계별 추적
- 라우터 기반 DHCP 서버 설정 및 자동 IP 할당 실습