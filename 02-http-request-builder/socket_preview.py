# 서버에 연결하여 HTTP주문서를 보내고 응답을 받아오는 미니 브라우저

import socket

# 서버에 전송할 HTTP 요청 메시지
# 문자열 앞의 b는 Byte변환
raw_request = (
    b"GET /index.html?a=1 HTTP/1.1\r\n"
    b"Host: 127.0.0.1:8080\r\n" # 원래 루프백 주소가 아닌 도메인명이 들어간다.
    b"Connection: close\r\n"
    b"\r\n"
)

# OS에 Socket을 요청한다
# AF_INET : IPv4 주소 사용
# SOCK_STREAM : TCP방식 사용
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.settimeout(5)
    s.connect(("127.0.0.1", 8080)) # 로컬 호스트의 port8080에 연결
    s.sendall(raw_request) # HTTP요청 메시지를 서버에 전송
    chunks=[]
    while True: # 서버의 응답을 최대 4096바이트씩 잘라 받는다.
        data = s.recv(4096)
        if not data:
            break
        chunks.append(data)

print(repr(b"".join(chunks))) # 소켓 반납