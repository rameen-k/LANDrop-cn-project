
import os
import socket
import sys

BIND_IP = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
PORT = 9000
ENV_SERVER_IP = os.getenv("SERVER_IP", "").strip()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((BIND_IP, PORT))
server.listen(5)
server.settimeout(1.0)  # Allows Ctrl+C to stop the server immediately on Windows

print(f"[LISTENING] Server bound to {BIND_IP}:{PORT}")

try:
    while True:
        try:
            conn, addr = server.accept()
        except socket.timeout:
            continue

        conn.settimeout(60.0)
        client_ip, client_port = addr
        local_ip = conn.getsockname()[0]

        local_ips = {"127.0.0.1", local_ip}
        if ENV_SERVER_IP:
            local_ips.add(ENV_SERVER_IP)

        status = "LOCAL" if client_ip in local_ips else "REMOTE"

        try:
            data = conn.recv(1024).decode("utf-8", errors="replace").strip()
            print(f"[CONNECTED] Client {client_ip}:{client_port} -> {status} | Msg: {data}")
            conn.sendall(status.encode("utf-8"))

            # Keep connection open until client closes so netstat/ss shows ESTABLISHED
            conn.recv(1024)
            print(f"[DISCONNECTED] Client {client_ip}:{client_port}")
        except socket.timeout:
            print(f"[TIMEOUT] Client {client_ip}:{client_port} closed due to inactivity.")
        finally:
            conn.close()
except KeyboardInterrupt:
    print("\n[SHUTDOWN] Closing server.")
finally:
    server.close()