# Task 1 · Basic Network Scanning with Nmap

## What is Nmap?
Nmap ("Network Mapper") is a free, open-source tool for discovering hosts and
services on a network. It sends crafted packets to a target and interprets
the responses to work out which ports are open, what software is listening
on them, and sometimes what operating system the host is running.

## Why network scanning matters
A system administrator can't secure what they don't know exists. Scanning is
the first step of almost every security assessment because it answers three
basic questions: *What is reachable? What is running on it? Is any of that
unnecessary or outdated?* Attackers run the exact same scans during
reconnaissance, so understanding what your own scan reveals is understanding
what an attacker would see first.

## Ethical use guidelines
- Only scan machines **you own or have explicit written permission** to scan.
- Never scan external IP ranges, production systems, or someone else's
  network/Wi-Fi, even "just to see".
- Scanning third-party systems without authorisation is illegal in most
  jurisdictions (e.g. under the US Computer Fraud and Abuse Act or the UK
  Computer Misuse Act), independent of intent.
- Keep scans to a local VM (VirtualBox + Kali/Ubuntu is the standard, free
  setup) so there is no ambiguity about ownership.

## Installing Nmap
```bash
# Debian/Ubuntu/Kali
sudo apt update && sudo apt install nmap

# macOS (Homebrew)
brew install nmap

# Windows
# Download the installer from https://nmap.org/download.html
```
Verify with `nmap --version`.

## Scans performed
See `nmap_scan_results.txt` for full output and `run_scans.sh` for the exact
commands. Three scan types were run against the target:

| Scan | Command | Purpose |
|---|---|---|
| Basic | `nmap <target>` | Fast check of the top 1000 common ports |
| Service/version | `nmap -sV <target>` | Identifies the software (and version) behind each open port |
| OS detection | `nmap -O <target>` | Fingerprints the TCP/IP stack to guess the OS |

## Port-by-port analysis (reference example — replace with your own VM's ports)

| Port | Service | What it does | Security risk |
|---|---|---|---|
| 22 | SSH | Encrypted remote shell access | Medium — brute-forceable if password auth is enabled and the password is weak; mitigate with key-based auth, `fail2ban`, and disabling root login |
| 80 | HTTP | Unencrypted web server | Medium–High — traffic (including any login form) travels in plain text; redirect to HTTPS |
| 443 | HTTPS | Encrypted web server | Low, if TLS config and certificate are current |
| 3306 | MySQL | Database service | High if exposed beyond localhost — should normally be bound to `127.0.0.1` or firewalled, never open to the internet |
| 21 | FTP | Unencrypted file transfer | High — credentials and files sent in plain text; use SFTP/FTPS instead |

**Important:** my scan here ran inside a minimal cloud sandbox used to build
this project, so its "open ports" are internal infrastructure (an outbound
proxy), not a typical teaching example. The raw results are kept in
`nmap_scan_results.txt` for transparency, together with a reference example
of what a normal Ubuntu/Kali VM scan looks like. **For your actual submission,
run `run_scans.sh` against your own local VM** (see Self-Sourcing Guideline:
a free Kali Linux VirtualBox image from kali.org/get-kali already has Nmap
installed) and replace the results file and screenshots with your real output.

## Files
- `run_scans.sh` — runs all three scans and saves output to text files
- `nmap_scan_results.txt` — combined output + port analysis reference
- `basic_scan.txt`, `service_version_scan.txt`, `os_detection_scan.txt` — raw output from each scan, as actually run in this project's build environment
- `screenshots/` — put your terminal screenshots here
