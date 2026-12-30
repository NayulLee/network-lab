# OS의 Resolver를 호출하여 IPv4, IPv6 주소를 받아온다.
import socket

# "example.com" 도메인의 IP주소 조회하고 소켓 연결에 바로 쓸 수 있는 정보 목록을 반환한다.
# res 1개의 실제 모양 예시 (5칸짜리 튜플)
# (
#   AddressFamily.AF_INET,    # [0] 주소 체계 (IPv4=AF_INET, IPv6=AF_INET6)
#   SocketKind.SOCK_STREAM,   # [1] 소켓 종류 (TCP=SOCK_STREAM)
#   6,                        # [2] 프로토콜 번호 (TCP=6)
#   '',                       # [3] 정식 이름(canonname, 기본 빈 문자열)
#   ('104.20.23.154', 80)     # [4] 소켓 주소 튜플 -> [0]이 IP, [1]이 포트
# )

# (도메인명(Host), 포트 번호(HTTP 기본 포트 80), TCP 프로토콜의 주소 정보)
result = socket.getaddrinfo("example.com", 80, proto=socket.IPPROTO_TCP)
for res in result:
    print(res[4][0]) # IP주소만 출력