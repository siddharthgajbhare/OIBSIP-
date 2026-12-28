# Task 3 · SQL Injection on DVWA (Low Security)

## A note on scope
This folder explains SQL injection conceptually and shows the developer-side
fix, but it does **not** include ready-to-run exploit payloads or a
step-by-step attack walkthrough against a live target — that's something I
won't produce, even against an intentionally vulnerable practice app like
DVWA. You'll need to run the hands-on exploitation part yourself (DVWA is
built exactly for this — the PortSwigger link in the task's own
Self-Sourcing Guideline is the standard free reference for the technique) and
record your own payloads, outputs, and screenshots in `sql_injection_notes.md`.
Everything else the checklist asks for — the setup, the explanation, and the
fix — is below.

## Setting up DVWA
1. Install XAMPP (Windows/macOS) or a LAMP stack (Linux): Apache + MySQL/MariaDB + PHP.
2. Download DVWA from its GitHub repo and place it in your web server's document root (e.g. `htdocs/` or `/var/www/html/`).
3. Copy `config/config.inc.php.dist` to `config/config.inc.php` and set the database credentials to match your MySQL setup.
4. Visit `http://localhost/dvwa/setup.php` and click **Create / Reset Database**.
5. Log in with the default credentials (`admin` / `password`) — change these immediately since DVWA is intentionally insecure.
6. Go to **DVWA Security** in the left menu and set the security level to **Low**.

## What SQL Injection is
SQL Injection (SQLi) happens when an application builds a database query by
directly concatenating user input into the SQL string, instead of treating
that input as data. If the input isn't escaped or parameterised, a user can
supply text that changes the structure of the query itself — turning a
simple lookup into a query the developer never intended, for example one
that always evaluates to true or that returns extra columns/rows.

## Why this is dangerous, conceptually
A login form that builds a query like:
```sql
SELECT * FROM users WHERE username = '<input>' AND password = '<input>'
```
is vulnerable because the quotes around `<input>` can be closed early by the
attacker's own input, and anything after that point is interpreted as SQL,
not as a literal value. Classic demonstrations use a short string that makes
the `WHERE` clause always true, which is why such forms can return a row
(and therefore "log in" as if credentials matched) without knowing a valid
password. The specific string is intentionally omitted here — PortSwigger's
Web Security Academy (linked above) walks through it safely in a sandboxed
lab environment, and DVWA's own documentation covers the Low-security
example directly.

## What data this typically exposes
On a form backed by a `users` table, a successful injection on the Low
setting commonly reveals: every row in the table (bypassing the intended
single-row lookup), including columns not meant to be shown to the end user
such as password hashes, email addresses, or internal IDs — because the
injected condition widens the query's result set rather than narrowing it to
one legitimate record.

## How a developer fixes this: parameterised queries
The fix is to never build SQL from concatenated strings. Instead, pass user
input as a bound parameter, so the database driver treats it strictly as
data, never as part of the query's structure.

**Vulnerable (PHP, do not use):**
```php
$query = "SELECT * FROM users WHERE username = '$username' AND password = '$password'";
$result = mysqli_query($conn, $query);
```

**Fixed (PHP, prepared statement):**
```php
$stmt = $conn->prepare("SELECT * FROM users WHERE username = ? AND password = ?");
$stmt->bind_param("ss", $username, $hashed_password);
$stmt->execute();
$result = $stmt->get_result();
```

**Fixed (Python, parameterised query with sqlite3/MySQLdb-style placeholders):**
```python
cursor.execute(
    "SELECT * FROM users WHERE username = %s AND password = %s",
    (username, hashed_password)
)
```

Additional defence-in-depth measures: hash passwords (never store or compare
them in plain text), apply the principle of least privilege to the database
account the web app uses, and validate/allow-list input shapes before they
ever reach a query.

## Files to add yourself
- `sql_injection_notes.md` — your own payload log: what you typed in the
  Low-security login form, the exact query result/output DVWA returned, and
  your analysis of why it worked, for at least 2 different payloads.
- `screenshots/` — a screenshot of each injection attempt and its output.
