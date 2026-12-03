"""
WHAT THIS FILE DOES:
This is a simple TCP socket server that listens on port 9000.
When a client connects to it, the server checks the client's IP address
and replies with "LOCAL" (if the client is on this same machine) or
"REMOTE" (if the client is connecting from another machine on the network).

HOW IT WORKS:
1. It reads the bind IP from the terminal (e.g., 127.0.0.1 or 0.0.0.0).
2. It creates a TCP socket, attaches it to port 9000, and waits for clients.
3. When a client connects, it compares the client's IP against a list of
   this machine's own IP addresses (127.0.0.1, local_ip, and SERVER_IP).
4. It prints the result, sends "LOCAL" or "REMOTE" back, and keeps the
   connection open briefly so you can inspect it with ss -tnp or netstat.
"""

import os
import socket
import sys

# Take the bind IP from command line (default is 0.0.0.0 for all network cards)
bind_ip = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
port = 9000
env_server_ip = os.getenv("SERVER_IP", "").strip()

# Create a TCP socket (AF_INET = IPv4, SOCK_STREAM = TCP)
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((bind_ip, port))
server.listen(5)
server.settimeout(1.0)  # Checks every 1 second so Ctrl+C stops the server cleanly

print(f"[LISTENING] Server is waiting on {bind_ip}:{port}")

try:
    while True:
        try:
            conn, addr = server.accept()
        except socket.timeout:
            continue

        conn.settimeout(60.0)
        client_ip, client_port = addr
        local_ip = conn.getsockname()[0]

        # Build a simple list of IP addresses that belong to this laptop
        my_ips = ["127.0.0.1", local_ip]
        if env_server_ip != "" and env_server_ip not in my_ips:
            my_ips.append(env_server_ip)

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
except KeyboardInterrupt:
    print("\n[STOPPED] Server closed.")
finally:
    server.close()