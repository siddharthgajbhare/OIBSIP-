# Task 7 · Vulnerability Scanning with Nikto

## What Nikto does
Nikto is an open-source web server scanner that checks a target over HTTP(S)
for thousands of known issues: outdated server software and versions,
dangerous files/CGI scripts, missing security headers, default
credentials/files, and common misconfigurations. Unlike Nmap, which maps
*what's reachable at the network level* (hosts, ports, services), Nikto
works one layer up — it specifically probes a *web application/server* it's
already been pointed at, checking for application- and config-level
weaknesses rather than open ports.

## Nikto vs. Nmap
| | Nmap | Nikto |
|---|---|---|
| Layer | Network (hosts, ports, services) | Application (web server content/config) |
| Typical use | "What's running on this network?" | "Is this specific web server misconfigured or outdated?" |
| Output | Port/service list | List of specific vulnerability findings with references |

## Limitations — Nikto is a "noisy" scanner
Nikto sends a very large number of requests in a short time and does not try
to hide this activity — it will show up immediately in web server logs and
to any intrusion detection system. This makes it unsuitable for stealthy or
unauthorised testing (another reason it must only be run against systems you
own or are authorised to test) and means findings should always be manually
verified, since Nikto reports anything that *could* be an issue rather than
confirming exploitability — expect some false positives.

## Installing Nikto
```bash
sudo apt update && sudo apt install nikto
# or clone directly: git clone https://github.com/sullo/nikto
```

## Running the scan
```bash
./run_nikto.sh http://localhost/dvwa/   # point this at your own local DVWA or test Apache server
```
This produces `nikto_scan_results.txt` (basic scan) and, if the target
serves HTTPS, `nikto_scan_results_ssl.txt`.

## Findings template
Fill this in with your actual Nikto output once you've run it against your
own DVWA/Apache test target:

| Finding | Severity | Why it's a risk | Fix |
|---|---|---|---|
| Server header discloses version (e.g. `Apache/2.4.52`) | Informational | Helps an attacker fingerprint known vulnerabilities for that exact version | Suppress version info via `ServerTokens Prod` / `ServerSignature Off` |
| Missing `X-Frame-Options` header | Low | Site can be framed by another page, enabling clickjacking | Add `X-Frame-Options: SAMEORIGIN` |
| Missing `X-Content-Type-Options` header | Low | Browser may MIME-sniff content, enabling some content-injection attacks | Add `X-Content-Type-Options: nosniff` |
| Directory indexing enabled | Medium | Exposes file listings an attacker can browse for sensitive files | Disable with `Options -Indexes` |
| Outdated server software with known CVEs | High | Directly exploitable with public tools/exploits for that CVE | Patch/upgrade the server software |

Cross-reference each real finding against the OWASP Top 10
(owasp.org/www-project-top-ten/) in your write-up.

## Files
- `run_nikto.sh` — runs the basic and SSL scans and saves output to text files
- `nikto_scan_results.txt`, `nikto_scan_results_ssl.txt` — raw scan output (generate these yourself against your own target)
- `screenshots/` — put your terminal screenshots here
