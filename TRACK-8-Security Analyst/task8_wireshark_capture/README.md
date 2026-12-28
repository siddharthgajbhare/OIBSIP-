# Task 8 · Capture Network Traffic with Wireshark

## Installing Wireshark
```bash
sudo apt update && sudo apt install wireshark tshark
# During install, choose "Yes" to allow non-root users to capture packets,
# or afterwards: sudo usermod -aG wireshark $USER (then log out/in)
```
Capturing packets needs elevated privileges (raw socket access), which is why
the install prompt / group membership above matters, or why you may need to
run Wireshark/tshark with `sudo`.

## Capturing traffic
GUI: open Wireshark, select your active interface (e.g. `eth0`, `en0`,
`Wi-Fi`), click the blue shark-fin "start capture" button, let it run for at
least 2 minutes while browsing a couple of HTTP and HTTPS sites, then stop
and `File > Save As` → `wireshark_capture.pcap`.

CLI equivalent (what `capture_traffic.sh` does): captures with `tshark`,
saves the `.pcap`, and runs the three required filters against it
automatically.
```bash
sudo ./capture_traffic.sh eth0 120
```

## Applying filters
- **HTTP:** type `http` in the Wireshark display-filter bar. Screenshot the
  filtered packet list.
- **DNS:** type `dns`. Screenshot the filtered list — you should see query
  and response pairs with the domain name resolved.
- **TCP 3-way handshake:** type `tcp`, find any stream's first three packets:
  **SYN** (client → server, `[SYN]`), **SYN-ACK** (server → client,
  `[SYN, ACK]`), **ACK** (client → server, `[ACK]`). Right-click → *Follow →
  TCP Stream* to see the whole conversation, and annotate the three packets
  in your screenshot (e.g. with Wireshark's packet comment feature, or
  arrows added afterwards).

## Unencrypted data example
Filter on `http.request` and open any plain HTTP GET request. In the packet
details pane, the full request line, `Host` header, and any query-string
parameters are all visible in cleartext — document exactly what you can see
in your own capture (e.g. the URL path, cookies if sent over HTTP, or a
login field if you test against a non-HTTPS form on a server you control).

## Why unencrypted HTTP is dangerous, and how HTTPS prevents it
Anyone with visibility into the network path — another device on the same
Wi-Fi, a compromised router, an ISP — can read plain HTTP traffic exactly as
Wireshark displays it: URLs, headers, form data, cookies, all in the clear.
HTTPS wraps that same traffic in TLS, which encrypts the payload and
authenticates the server via its certificate, so an eavesdropper on the same
network sees only ciphertext and the destination's hostname (via SNI),
not the content of the request or response.

## Glossary
- **Packet** — a single unit of data transmitted over a network, containing
  both a header (addressing/control info) and a payload (the actual data).
- **Protocol** — an agreed-upon set of rules that defines how devices format,
  transmit, and interpret data (e.g. HTTP, DNS, TCP).
- **Port** — a numbered logical endpoint on a host that identifies which
  service or application a packet is addressed to (e.g. port 443 for HTTPS).
- **Payload** — the actual content being carried inside a packet, as opposed
  to the header information that routes and describes it.
- **Handshake** — an initial exchange of messages used to establish a
  connection before data transfer begins (e.g. TCP's SYN/SYN-ACK/ACK).

## Files
- `capture_traffic.sh` — captures traffic and applies the HTTP/DNS/TCP filters automatically
- `wireshark_capture.pcap` — your saved capture (generate this yourself; not included here since no real capture was taken in this build environment)
- `screenshots/` — annotated screenshots of each filtered view
