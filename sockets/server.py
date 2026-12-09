"""
WHAT THIS FILE DOES:
This is a simple TCP socket server that listens on port 9000.
When a client connects, it checks whether the client is on this same machine
("LOCAL") or another laptop on the network ("REMOTE"), and replies back.

HOW IT WORKS:
1. It reads the bind IP from the terminal (127.0.0.1 or 0.0.0.0).
2. It opens a TCP socket on port 9000 and waits for incoming connections.
3. Each time a client connects, it starts a separate background thread so
   multiple clients can connect at the same time without blocking each other.
4. It compares the client's IP against 127.0.0.1 and the server's own IP
   (from conn.getsockname()), sends back "LOCAL" or "REMOTE", and waits for
   the client to disconnect so you can inspect it with ss -tnp.
"""

import socket
import sys
import threading

bind_ip = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
port = 9000


def handle_client(conn, addr):
    conn.settimeout(60.0)
    client_ip, client_port = addr
    local_ip = conn.getsockname()[0]

    # Compare client IP against loopback and the IP this socket accepted on
    my_ips = ["127.0.0.1", local_ip]
    if client_ip in my_ips:
        reply = "LOCAL"
    else:
        reply = "REMOTE"

    try:
        message = conn.recv(1024).decode("utf-8", errors="replace").strip()
        print(f"[CONNECTED] Client {client_ip}:{client_port} -> {reply} | Msg: {message}")
        conn.sendall(reply.encode("utf-8"))

        # Wait until the client closes so ss -tnp shows the active connection
        conn.recv(1024)
        print(f"[DISCONNECTED] Client {client_ip}:{client_port}")
    except socket.timeout:
        print(f"[TIMEOUT] Client {client_ip}:{client_port} closed.")
    finally:
        conn.close()


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((bind_ip, port))
server.listen(5)
server.settimeout(1.0)

print(f"[LISTENING] Server is waiting on {bind_ip}:{port}")

try:
    while True:
        try:
            conn, addr = server.accept()
        except socket.timeout:
            continue

        client_thread = threading.Thread(
            target=handle_client, args=(conn, addr), daemon=True
        )
        client_thread.start()
except KeyboardInterrupt:
    print("\n[STOPPED] Server closed.")
finally:
    server.close()