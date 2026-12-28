#!/usr/bin/env bash
# Task 7 - Nikto scan runner.
# Usage: ./run_nikto.sh http://target-host/
# Only ever point this at a server you own or have written permission to scan
# (e.g. your own local DVWA instance).
set -euo pipefail

if [ $# -ne 1 ]; then
    echo "Usage: $0 <target-url>"
    exit 1
fi

TARGET="$1"

command -v nikto >/dev/null || { echo "Nikto not found. Install: sudo apt install nikto"; exit 1; }

echo "[*] Basic scan..."
nikto -h "$TARGET" -o nikto_scan_results.txt

echo "[*] SSL-aware scan (only meaningful if the target serves HTTPS)..."
nikto -h "$TARGET" -ssl -o nikto_scan_results_ssl.txt || echo "SSL scan skipped/failed (target may not serve HTTPS)."

echo "[*] Done. See nikto_scan_results.txt and nikto_scan_results_ssl.txt"
