"""Task 5 - Chat Application SERVER (Advanced tier: sockets + threading + SQLite).

Run:  python chat_server.py [host] [port]      (default 127.0.0.1 5555)
Protocol: one JSON object per line over TCP.
"""
import hashlib
import hmac
import json
import os
import socket
import sqlite3
import sys
import threading
from datetime import datetime

DB_FILE = "chat.db"
HISTORY_LIMIT = 50
db_lock = threading.Lock()
clients = {}            # socket -> {"user": str, "room": str}
clients_lock = threading.Lock()


def init_db():
    with sqlite3.connect(DB_FILE) as con:
        con.execute("CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, salt BLOB, hash BLOB)")
        con.execute("CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY AUTOINCREMENT,"
                    " room TEXT, user TEXT, text TEXT, ts TEXT)")


def hash_pw(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)


def register(username, password):
    if not (3 <= len(username) <= 20 and username.replace("_", "").isalnum()):
        return False, "Username must be 3-20 letters/digits/underscores."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    salt = os.urandom(16)
    try:
        with db_lock, sqlite3.connect(DB_FILE) as con:
            con.execute("INSERT INTO users VALUES (?,?,?)", (username, salt, hash_pw(password, salt)))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, "Registered. You can now log in."


def login(username, password):
    with db_lock, sqlite3.connect(DB_FILE) as con:
        row = con.execute("SELECT salt, hash FROM users WHERE username=?", (username,)).fetchone()
    if not row or not hmac.compare_digest(row[1], hash_pw(password, row[0])):
        return False
    return True


def send(sock, obj):
    try:
        sock.sendall((json.dumps(obj) + "\n").encode())
    except OSError:
        pass


def broadcast(room, obj, exclude=None):
    with clients_lock:
        targets = [s for s, c in clients.items() if c["room"] == room and s is not exclude]
    for s in targets:
        send(s, obj)


def room_history(room):
    with db_lock, sqlite3.connect(DB_FILE) as con:
        rows = con.execute("SELECT user, text, ts FROM messages WHERE room=? ORDER BY id DESC LIMIT ?",
                           (room, HISTORY_LIMIT)).fetchall()
    return [{"user": u, "text": t, "ts": ts} for u, t, ts in reversed(rows)]


def join_room(sock, room):
    room = room.strip()[:20] or "general"
    with clients_lock:
        info = clients[sock]
        old, info["room"] = info["room"], room
    if old and old != room:
        broadcast(old, {"type": "system", "text": f"{info['user']} left the room.", "ts": now()})
    send(sock, {"type": "joined", "room": room, "history": room_history(room)})
    broadcast(room, {"type": "system", "text": f"{info['user']} joined the room.", "ts": now()}, exclude=sock)


def now():
    return datetime.now().strftime("%H:%M")


def handle_client(sock, addr):
    buf = b""
    try:
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            buf += chunk
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                try:
                    msg = json.loads(line)
                except ValueError:
                    continue
                process(sock, msg)
    except (ConnectionError, OSError):
        pass
    finally:
        with clients_lock:
            info = clients.pop(sock, None)
        if info:
            broadcast(info["room"], {"type": "system", "text": f"{info['user']} disconnected.", "ts": now()})
        sock.close()


def process(sock, msg):
    t = msg.get("type")
    with clients_lock:
        authed = sock in clients
    if t == "register":
        ok, text = register(str(msg.get("username", "")).strip(), str(msg.get("password", "")))
        send(sock, {"type": "auth", "ok": ok, "text": text})
    elif t == "login":
        user = str(msg.get("username", "")).strip()
        with clients_lock:
            already = any(c["user"] == user for c in clients.values())
        if already:
            send(sock, {"type": "auth", "ok": False, "text": "That user is already logged in."})
        elif login(user, str(msg.get("password", ""))):
            with clients_lock:
                clients[sock] = {"user": user, "room": ""}
            send(sock, {"type": "auth", "ok": True, "text": f"Welcome, {user}!"})
            join_room(sock, "general")
        else:
            send(sock, {"type": "auth", "ok": False, "text": "Wrong username or password."})
    elif not authed:
        send(sock, {"type": "auth", "ok": False, "text": "Please log in first."})
    elif t == "join":
        join_room(sock, str(msg.get("room", "general")))
    elif t == "rooms":
        with clients_lock:
            names = sorted({c["room"] for c in clients.values()})
        send(sock, {"type": "rooms", "rooms": names})
    elif t == "message":
        text = str(msg.get("text", "")).strip()[:1000]
        if not text:
            return
        with clients_lock:
            info = clients[sock]
            user, room = info["user"], info["room"]
        ts = now()
        with db_lock, sqlite3.connect(DB_FILE) as con:
            con.execute("INSERT INTO messages (room,user,text,ts) VALUES (?,?,?,?)", (room, user, text, ts))
        broadcast(room, {"type": "message", "user": user, "text": text, "ts": ts})


def main():
    host = sys.argv[1] if len(sys.argv) > 1 else "127.0.0.1"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 5555
    init_db()
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((host, port))
    srv.listen()
    print(f"Chat server listening on {host}:{port}  (Ctrl+C to stop)")
    try:
        while True:
            c, a = srv.accept()
            threading.Thread(target=handle_client, args=(c, a), daemon=True).start()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        srv.close()


if __name__ == "__main__":
    main()
