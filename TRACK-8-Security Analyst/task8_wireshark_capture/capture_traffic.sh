#!/usr/bin/env bash
# Task 8 - tshark (Wireshark's CLI) capture helper.
# Usage: sudo ./capture_traffic.sh <interface> <duration-seconds>
#   sudo ./capture_traffic.sh eth0 120
# Only capture traffic on a network you own or administer.
set -euo pipefail

if [ $# -ne 2 ]; then
    echo "Usage: $0 <interface> <duration-seconds>"
    echo "Run 'tshark -D' to list available interfaces."
    exit 1
fi

IFACE="$1"
DURATION="$2"
OUT="wireshark_capture.pcap"

command -v tshark >/dev/null || { echo "tshark not found. Install: sudo apt install tshark"; exit 1; }

echo "[*] Capturing on $IFACE for ${DURATION}s -> $OUT"
tshark -i "$IFACE" -a duration:"$DURATION" -w "$OUT"

echo "[*] HTTP traffic:"
tshark -r "$OUT" -Y http -T fields -e ip.src -e ip.dst -e http.request.full_uri | tee http_filtered.txt

echo "[*] DNS traffic:"
tshark -r "$OUT" -Y dns -T fields -e ip.src -e dns.qry.name | tee dns_filtered.txt

echo "[*] TCP 3-way handshake packets (SYN/SYN-ACK/ACK):"
tshark -r "$OUT" -Y "tcp.flags.syn==1 or (tcp.flags.syn==1 and tcp.flags.ack==1)" \
  -T fields -e frame.number -e ip.src -e ip.dst -e tcp.flags.str | tee handshake_filtered.txt

echo "[*] Done. Open $OUT in the Wireshark GUI to screenshot each filtered view."
