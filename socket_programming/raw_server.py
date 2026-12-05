import socket

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 9000))
server.listen()
print("Server listening on port 9000")

while True:
    conn, addr = server.accept()
    print("Connected by:", addr)

    data = conn.recv(4096)
    print("Received:", data)

    response = (
    b"HTTP/1.1 200 OK\r\n"
    b"Content-Type: text/plain\r\n"
    b"Content-Length: 5\r\n"
    b"\r\n"
    b"hello"
    )

    conn.sendall(response)

    conn.close()

server.close()