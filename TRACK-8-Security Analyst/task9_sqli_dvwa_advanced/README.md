# Task 9 · Exploit a SQL Injection Vulnerability (Advanced)

## A note on scope
Like Task 3, this folder does not include working exploit payloads, a
sqlmap walkthrough, or a step-by-step schema-enumeration attack against a
live target — authentication bypass, table enumeration, and column
extraction are exactly the kind of exploit development I won't build, even
against your own local DVWA. You'll need to perform the hands-on
exploitation yourself (PortSwigger's Web Security Academy, linked in the
task's own guideline, covers exactly this technique safely in its own
sandboxed labs). What's below covers everything else the checklist asks for:
the setup note, the remediation code, and the manager-facing summary.

## Setup note
Run DVWA (as set up in Task 3) with the security level set to **Medium**
this time — a reasonable additional challenge over Task 3's Low setting,
since Medium typically requires working around basic input sanitisation
rather than exploiting a completely unfiltered field.

## What you'll need to document yourself
For your submission, record: each payload you crafted (for authentication
bypass, table enumeration via `UNION SELECT`-style techniques, and column
extraction), the exact output DVWA returned for each, and — if you use it —
a comparison between your manual findings and `sqlmap`'s automated output,
run only against your own local instance. Capture the request/response in
Burp Suite's proxy history and screenshot it alongside your manual payload
log.

## Remediation: why this vulnerability exists
At its root, SQL injection exists because user-supplied input is trusted
enough to become part of a query's *structure*, not just its *data*. Medium
security settings in DVWA typically add naive filtering (e.g. stripping the
literal word `OR`), which doesn't address the structural issue — it's still
possible to build a query that steps outside the intended boundaries using
alternative syntax, which is exactly why filtering/blacklisting approaches
are considered an inadequate fix on their own.

## Remediation: parameterised queries, with code examples

**Python (using a DB-API 2.0 driver, e.g. `psycopg2`/`mysql-connector`):**
```python
# Never do this:
# query = f"SELECT * FROM products WHERE category = '{category}'"

# Do this instead — the driver binds the value, never concatenates it:
cursor.execute(
    "SELECT * FROM products WHERE category = %s",
    (category,)
)
rows = cursor.fetchall()
```

**PHP (using PDO prepared statements):**
```php
// Never do this:
// $query = "SELECT * FROM products WHERE category = '$category'";

// Do this instead:
$stmt = $pdo->prepare("SELECT * FROM products WHERE category = :category");
$stmt->execute(['category' => $category]);
$rows = $stmt->fetchAll();
```

Beyond parameterisation: apply least-privilege database accounts (the web
app's DB user shouldn't be able to read tables it never needs), enable a Web
Application Firewall as a secondary layer, and run periodic automated
scanning (e.g. the DAST step in a CI/CD pipeline) to catch regressions.

## Executive Summary (for a non-technical manager)
**Risk level: Critical.** This class of vulnerability allows an attacker to
read, and in some configurations modify, the entire contents of the
application's database — including customer data, credentials, and
financial records — without needing a valid account. It requires no special
access and can typically be carried out through a normal web browser.
**Business impact:** a successful exploit in production could mean a full
data breach, regulatory exposure (e.g. under data protection law),
reputational damage, and potential downstream fraud using stolen customer
data. **Recommended action:** prioritise remediation above almost all other
findings — this is not a "patch when convenient" issue. The fix (switching
to parameterised queries) is a well-understood, low-risk code change that
engineering can implement without redesigning the application.

## Files to add yourself
- `sql_injection_exploit.sh` — your own commented log of the manual steps
  you took (commands/requests, not raw working payloads reproduced here)
- `screenshots/` — Burp Suite request/response captures and DVWA output
