# Full Network Security Assessment Report — Template

## 1. Scope
- **IP range(s) assessed:** _e.g. 192.168.56.0/24 (your local VirtualBox host-only network)_
- **Services in scope:** _e.g. all hosts and services on the above range that you own/control_
- **Time window:** _e.g. 2026-MM-DD 10:00–11:00 local time_
- **Authorisation:** this assessment is performed only against systems you own or have explicit written permission to test, within an isolated lab network (VirtualBox host-only or NAT network recommended, not a shared or production network).

## 2. Phase 1 — Reconnaissance (Nmap)
Run (reusing Task 1's script against your assessment's actual target range):
```bash
nmap -sV -O <target-range> -oN nmap_results.txt
```
Document, per host discovered:

| Host | Open Ports | Service/Version | Notes |
|---|---|---|---|
| _192.168.56.10_ | _22, 80, 3306_ | _OpenSSH 8.9, Apache 2.4.52, MySQL 8.0_ | _MySQL should not be reachable beyond localhost_ |

## 3. Phase 2 — Traffic Analysis (Wireshark)
Capture 5+ minutes per Task 8's method:
```bash
sudo ./capture_traffic.sh <interface> 300
```
Document:
- HTTP traffic observed and any sensitive data visible in cleartext.
- DNS queries observed, and whether any look anomalous (e.g. unexpected domains).
- ARP traffic — any signs of ARP spoofing (duplicate IP-to-MAC mappings)?

## 4. Phase 3 — Web Vulnerability Scan (Nikto)
If a web server was discovered in Phase 1:
```bash
nikto -h http://<target>/ -o nikto_results.txt
```
Summarise findings (reuse Task 7's table format).

## 5. Findings Register

| Finding ID | Description | Severity | Affected Asset | Recommended Fix |
|---|---|---|---|---|
| F-001 | _e.g. MySQL (3306) reachable from outside localhost_ | High | _192.168.56.10_ | Bind MySQL to 127.0.0.1 or firewall port 3306 |
| F-002 | _e.g. Apache version discloses full version string_ | Informational | _192.168.56.10_ | Set `ServerTokens Prod` |
| F-003 | _e.g. Plain HTTP login form found_ | Critical | _192.168.56.10_ | Enforce HTTPS; redirect HTTP → HTTPS |

## 6. Executive Summary
_One page, non-technical. Example structure:_
"This assessment reviewed [N] systems within the defined scope. [N] findings
were identified, including [N] Critical/High severity issues primarily
related to [theme, e.g. unencrypted traffic and overly-exposed database
ports]. Overall risk posture is [rating] — immediate attention is
recommended for the Critical findings listed in Section 5, which could
allow an attacker to [plain-language consequence] if left unaddressed."

## 7. Technical Report
_Expand each phase above with full detail and screenshots as evidence,
referencing the artefacts in `../task1_nmap_scanning/`,
`../task7_nikto_scan/`, and `../task8_wireshark_capture/`._

## 8. Remediation Roadmap

| Priority | Finding | Fix Effort | Recommended Order |
|---|---|---|---|
| 1 | F-003 — Plain HTTP login | Medium | Immediate |
| 2 | F-001 — Exposed MySQL | Easy | This week |
| 3 | F-002 — Version disclosure | Easy | Next maintenance window |

## Files
- `nmap_results.txt`, `wireshark_capture.pcap`, `nikto_results.txt` — gather these from Tasks 1, 7, and 8 against your actual assessment target, and place/reference them here.
