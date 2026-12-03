"""
WHAT THIS FILE DOES:
This is a simple TCP socket client used to test connecting to server.py
on port 9000 from either the same laptop or your partner's laptop.

HOW IT WORKS:
1. It takes the server's IP address from the terminal command.
2. It opens a TCP connection to <server_ip>:9000 and sends a short message.
3. It prints the server's reply ("LOCAL" or "REMOTE").
4. It pauses at input() so the TCP connection stays open while you take
   a screenshot of ss -tnp or netstat.
"""

import socket
import sys

if len(sys.argv) < 2:
    print("Usage: python3 sockets/client.py <server_ip>")
    sys.exit(1)

server_ip = sys.argv[1]
message = sys.argv[2] if len(sys.argv) > 2 else "Hello from client"
port = 9000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.settimeout(5.0)

try:
    client.connect((server_ip, port))
    client.sendall(message.encode("utf-8"))
    reply = client.recv(1024).decode("utf-8", errors="replace")
    print(f"Connected to {server_ip}:{port} -> Server replied: {reply}")
    input("Press Enter to close connection (run ss -tnp now)...")
except ConnectionRefusedError:
    print(f"Connection refused by {server_ip}:{port}")
except socket.timeout:
    print(f"Connection timed out to {server_ip}:{port}")
finally:
    client.close()