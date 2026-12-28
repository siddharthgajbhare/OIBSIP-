#!/usr/bin/env bash
# Task 1 - Nmap scan runner.
# Usage: ./run_scans.sh <target-ip>
# Only ever point this at a machine you own or have written permission to scan.
set -euo pipefail

if [ $# -ne 1 ]; then
    echo "Usage: $0 <target-ip>"
    exit 1
fi

TARGET="$1"

echo "[*] Basic scan..."
nmap "$TARGET" -oN basic_scan.txt

echo "[*] Service/version scan..."
nmap -sV "$TARGET" -oN service_version_scan.txt

echo "[*] OS detection scan (needs sudo for best accuracy)..."
nmap -O "$TARGET" -oN os_detection_scan.txt

echo "[*] Done. See basic_scan.txt, service_version_scan.txt, os_detection_scan.txt"
