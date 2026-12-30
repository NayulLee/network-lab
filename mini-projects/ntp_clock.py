# pool.ntp.org 서버(UDP port 123)로 48byte 요청 패킷을 보내고, 48byte 응답 패킷에서 현재 시각을 뽑아낸다.

import socket
import struct
import time

NTP_EPOCH = 2208988800

# socket(주소 체계(Address Family), 소켓 타입(전송 계층 프로토콜 TCP, UDP))
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) # User Datagram Protocol(↔ SOCK_STREAM)
request = b'\x1b'+ 47*b'\x00'   # 00(LI, 윤초 경고 없음) + 011(VN, NTP v3) + 011(Mode, 클라이언트)

# 패킷 전송
# TCP와 달리 연결 과정(connet())이 없으므로 보낼 때마다 목적지 주소를 함께 넘긴다.
sock.sendto(request, ('pool.ntp.org', 123)) # 매개변수로 (address, port num) 튜플

# 응답 받기
# recvfrom(bufsize: 한번에 읽어들일 최대 바이트)
data, addr = sock.recvfrom(1024) 
sock.close()

# 48바이트 data를 4바이트 정수 12개로 쪼개 튜플로 반환
# ! : 네트워크 바이트 오더(빅엔디안, 상위 바이트부터 읽기)
# 12 : 뒤에 오는 자료형 12번 반복
# I : unsigned int, 부호 없는 4바이트 정수
unpacked = struct.unpack('!12I', data)
ntp_time = unpacked[10] 
unix_time = ntp_time - NTP_EPOCH

print("응답 서버:", addr)
print("현재 시각:", time.ctime(unix_time))