# Chat Application (Advanced)
1. `python chat_server.py` (default 127.0.0.1:5555)
2. In two or more terminals: `python chat_client.py` (GUI) or `python chat_client.py --cli`
Register, log in, `Join / create room` (CLI: `/join room`). Emoji shortcodes like `:smile:` render as emoji.

## Security transparency
- Passwords are stored as salted PBKDF2-SHA256 hashes in `chat.db` (SQLite).
- Messages are stored in **plain text** in `chat.db` (last 50 per room replayed on join).
- Traffic is **not encrypted** (plain TCP, no TLS) and there is no end-to-end encryption; use only on trusted networks.
- Usernames and message text are visible to the server operator.
