"""Task 5 - Chat Application CLIENT (tkinter GUI).  Run: python chat_client.py [host] [port]
Also: python chat_client.py --cli [host] [port]   for a simple command-line client.
"""
import json
import queue
import re
import socket
import sys
import threading
from datetime import datetime

EMOJI = {":smile:": "😄", ":grin:": "😁", ":laugh:": "😂", ":heart:": "❤️", ":thumbsup:": "👍",
         ":thumbsdown:": "👎", ":sad:": "😢", ":cry:": "😭", ":wink:": "😉", ":fire:": "🔥",
         ":party:": "🎉", ":cool:": "😎", ":wave:": "👋", ":ok:": "👌", ":thinking:": "🤔",
         ":clap:": "👏", ":star:": "⭐", ":check:": "✅", ":x:": "❌"}


def render_emoji(text):
    return re.sub(r":\w+:", lambda m: EMOJI.get(m.group(0), m.group(0)), text)


class Connection:
    def __init__(self, host, port):
        self.sock = socket.create_connection((host, port), timeout=5)
        self.sock.settimeout(None)
        self.inbox = queue.Queue()
        threading.Thread(target=self._reader, daemon=True).start()

    def _reader(self):
        buf = b""
        try:
            while True:
                data = self.sock.recv(4096)
                if not data:
                    break
                buf += data
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    try:
                        self.inbox.put(json.loads(line))
                    except ValueError:
                        pass
        except OSError:
            pass
        self.inbox.put({"type": "closed"})

    def send(self, obj):
        try:
            self.sock.sendall((json.dumps(obj) + "\n").encode())
        except OSError:
            self.inbox.put({"type": "closed"})

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def line_for(m):
    if m["type"] == "message":
        return f"[{m['ts']}] {m['user']}: {render_emoji(m['text'])}"
    return f"[{m['ts']}] * {m['text']}"


# ------------------------------- CLI ---------------------------------------
def run_cli(host, port):
    conn = Connection(host, port)
    user = input("Username: ")
    pw = input("Password: ")
    if input("New account? (y/n): ").lower().startswith("y"):
        conn.send({"type": "register", "username": user, "password": pw})
        print(conn.inbox.get().get("text"))
    conn.send({"type": "login", "username": user, "password": pw})

    def printer():
        while True:
            m = conn.inbox.get()
            if m["type"] == "closed":
                print("Disconnected from server.")
                break
            if m["type"] in ("message", "system"):
                print(line_for(m))
            elif m["type"] == "auth":
                print(m["text"])
            elif m["type"] == "joined":
                print(f"--- room: {m['room']} ---")
                for h in m["history"]:
                    print(line_for({**h, "type": "message"}))
    threading.Thread(target=printer, daemon=True).start()
    print("Type messages. Commands: /join <room>, /quit")
    try:
        for line in sys.stdin:
            line = line.strip()
            if line == "/quit":
                break
            if line.startswith("/join "):
                conn.send({"type": "join", "room": line[6:]})
            elif line:
                conn.send({"type": "message", "text": line})
    finally:
        conn.close()


# ------------------------------- GUI ---------------------------------------
def run_gui(host, port):
    import tkinter as tk
    from tkinter import messagebox, simpledialog, ttk

    try:
        conn = Connection(host, port)
    except OSError as e:
        root = tk.Tk(); root.withdraw()
        messagebox.showerror("Connection failed", f"Could not reach {host}:{port}\n{e}")
        return

    root = tk.Tk()
    root.title("Chat")
    root.geometry("560x480")
    focused = {"v": True}
    root.bind("<FocusIn>", lambda e: (focused.update(v=True), root.title(base_title["v"])))
    root.bind("<FocusOut>", lambda e: focused.update(v=False))
    base_title = {"v": "Chat"}

    # --- login frame ---
    login_f = ttk.Frame(root, padding=30)
    login_f.pack(expand=True)
    ttk.Label(login_f, text="Username").grid(row=0, column=0, sticky="w")
    u_var, p_var = tk.StringVar(), tk.StringVar()
    ttk.Entry(login_f, textvariable=u_var).grid(row=0, column=1, pady=4)
    ttk.Label(login_f, text="Password").grid(row=1, column=0, sticky="w")
    ttk.Entry(login_f, textvariable=p_var, show="*").grid(row=1, column=1, pady=4)
    status = ttk.Label(login_f, text="", foreground="#b71c1c", wraplength=260)
    status.grid(row=3, column=0, columnspan=2)
    ttk.Button(login_f, text="Log in", command=lambda: conn.send(
        {"type": "login", "username": u_var.get().strip(), "password": p_var.get()})).grid(row=2, column=0, pady=6)
    ttk.Button(login_f, text="Register", command=lambda: conn.send(
        {"type": "register", "username": u_var.get().strip(), "password": p_var.get()})).grid(row=2, column=1)

    # --- chat frame ---
    chat_f = ttk.Frame(root, padding=6)
    bar = ttk.Frame(chat_f)
    bar.pack(fill="x")
    room_lbl = ttk.Label(bar, text="Room: -", font=("Arial", 11, "bold"))
    room_lbl.pack(side="left")
    text = tk.Text(chat_f, state="disabled", wrap="word")
    text.pack(fill="both", expand=True, pady=4)
    text.tag_config("sys", foreground="#757575")
    me = {"user": ""}

    def add(line, tag=None):
        text.config(state="normal")
        text.insert("end", line + "\n", tag)
        text.config(state="disabled")
        text.see("end")

    def switch_room():
        r = simpledialog.askstring("Join room", "Room name (created if new):", parent=root)
        if r:
            conn.send({"type": "join", "room": r})

    ttk.Button(bar, text="Join / create room", command=switch_room).pack(side="right")
    entry_var = tk.StringVar()
    entry = ttk.Entry(chat_f, textvariable=entry_var)
    entry.pack(fill="x")

    def send_msg(_=None):
        t = entry_var.get().strip()
        if t:
            conn.send({"type": "message", "text": t})
            entry_var.set("")

    entry.bind("<Return>", send_msg)

    def notify(m):
        if not focused["v"] and m.get("user") != me["user"]:
            root.bell()
            base_title["v"] = "Chat"
            root.title(f"(new) {m['user']}: {render_emoji(m['text'])[:30]}")

    def poll():
        try:
            while True:
                m = conn.inbox.get_nowait()
                t = m["type"]
                if t == "auth":
                    if m["ok"] and m["text"].startswith("Welcome"):
                        me["user"] = u_var.get().strip()
                        login_f.pack_forget()
                        chat_f.pack(fill="both", expand=True)
                    else:
                        status.config(text=m["text"], foreground="#b71c1c" if not m["ok"] else "#2e7d32")
                elif t == "joined":
                    room_lbl.config(text=f"Room: {m['room']}")
                    text.config(state="normal"); text.delete("1.0", "end"); text.config(state="disabled")
                    for h in m["history"]:
                        add(line_for({**h, "type": "message"}))
                    add(f"--- you are in #{m['room']} ---", "sys")
                elif t == "message":
                    add(line_for(m))
                    notify(m)
                elif t == "system":
                    add(line_for(m), "sys")
                elif t == "closed":
                    add("*** Disconnected from server ***", "sys")
                    entry.config(state="disabled")
        except queue.Empty:
            pass
        root.after(100, poll)

    def on_close():
        conn.close()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    poll()
    root.mainloop()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--cli"]
    host = args[0] if args else "127.0.0.1"
    port = int(args[1]) if len(args) > 1 else 5555
    run_cli(host, port) if "--cli" in sys.argv else run_gui(host, port)
