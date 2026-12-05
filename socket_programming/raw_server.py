import socket
from datetime import datetime
import json

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("127.0.0.1", 9000))
server.listen()
server.settimeout(1)

print("Server listening on port 9000")

try:
    while True:
        try:
            conn, addr = server.accept()
        except socket.timeout:
            continue

        print("Connected by:", addr)

        try:
            data = conn.recv(4096)
            request = data.decode("utf-8")
            first_line = request.split('\r\n')[0]
            method, path, version = first_line.split(' ')

            if path == '/hello':
                status = '200 OK'
                body = 'Hello! Prashant'
                content_type = 'text/plain; charset=utf-8'

            elif path == '/time':
                status = '200 OK'
                body = datetime.now().strftime("%H:%M:%S")
                content_type = 'text/plain; charset=utf-8'

            elif path == '/user':
                status = '200 OK'
                user = {
                    "name": "Prashant",
                    "age": 21,
                    "college": "IIT Kanpur"
                }
                body = json.dumps(user)
                content_type = 'application/json'

            else:
                status = '404 Not Found'
                body = 'Not Found'
                content_type = 'text/plain; charset=utf-8'

            body_bytes = body.encode("utf-8")

            response = (
                f"HTTP/1.1 {status}\r\n"
                f"Content-Type: {content_type}\r\n"
                f"Content-Length: {len(body_bytes)}\r\n"
                f"\r\n"
            ).encode("utf-8") + body_bytes

            conn.sendall(response)
            conn.sendall(response)

        finally:
            conn.close()

except KeyboardInterrupt:
    print("\nInterrupt received!")

finally:
    server.close()
    print("Server closed!")
