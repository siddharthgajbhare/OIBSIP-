#!/usr/bin/env bash
# Task 2 - UFW firewall configuration script.
# Run with sudo on a Linux system (Ubuntu/Kali/Debian) with ufw installed.
#   sudo ./ufw_configuration.sh
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
    echo "Please run as root: sudo $0"
    exit 1
fi

echo "[*] Installing ufw if missing..."
apt-get update -qq && apt-get install -y ufw

echo "[*] Setting default policy: deny incoming, allow outgoing..."
ufw default deny incoming
ufw default allow outgoing

echo "[*] Allow SSH (port 22) so we don't lock ourselves out..."
ufw allow ssh                      # equivalent to: ufw allow 22/tcp

echo "[*] Deny HTTP (port 80)..."
ufw deny http                      # equivalent to: ufw deny 80/tcp

echo "[*] Allow HTTPS (port 443)..."
ufw allow https                    # equivalent to: ufw allow 443/tcp

echo "[*] Allow a specific application port, e.g. a local dev server on 8080..."
ufw allow 8080/tcp

echo "[*] Deny a specific IP range (example: block a known-bad subnet)..."
ufw deny from 203.0.113.0/24

echo "[*] Enabling UFW..."
ufw --force enable

echo "[*] Current rules:"
ufw status verbose
