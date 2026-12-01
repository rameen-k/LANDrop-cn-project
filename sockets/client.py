import socket
import sys

if len(sys.argv) < 2:
    print("Usage: python sockets/client.py <server_ip> [message]")
    sys.exit(1)

SERVER_IP = sys.argv[1]
MESSAGE = sys.argv[2] if len(sys.argv) > 2 else "Hello from client"
PORT = 9000

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.settimeout(5.0)

try:
    client.connect((SERVER_IP, PORT))
    client.sendall(MESSAGE.encode("utf-8"))
    reply = client.recv(1024).decode("utf-8", errors="replace")
    print(f"Connected to {SERVER_IP}:{PORT} -> Server replied: {reply}")
    input("Press Enter to close connection (capture netstat -an / ss -tnp now)...")
except ConnectionRefusedError:
    print(f"Connection refused by {SERVER_IP}:{PORT}")
except socket.timeout:
    print(f"Connection timed out to {SERVER_IP}:{PORT} (check hotspot/Wi-Fi or Firewall)")
except OSError as exc:
    print(f"Network error: {exc}")
finally:
    client.close()