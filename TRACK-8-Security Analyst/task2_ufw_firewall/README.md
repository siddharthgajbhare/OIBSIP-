# Task 2 · Basic Firewall Configuration with UFW

## What a firewall does
A firewall inspects incoming and outgoing network traffic and allows or
blocks it based on a set of rules. It's a chokepoint: instead of trusting
every service on a machine to defend itself, the firewall enforces one
consistent policy for what's allowed to reach the machine at all. UFW
("Uncomplicated Firewall") is a user-friendly front end for Linux's
`iptables`/`nftables` packet filter.

## Installing and enabling UFW
```bash
sudo apt update
sudo apt install ufw
sudo ufw enable
```

## Rules configured, and why

| Rule | Command | Reasoning |
|---|---|---|
| Default deny incoming | `ufw default deny incoming` | Secure-by-default: nothing gets in unless explicitly allowed |
| Default allow outgoing | `ufw default allow outgoing` | The machine itself should still be able to reach the internet (updates, etc.) |
| Allow SSH (22) | `ufw allow ssh` | Needed for remote administration — allowed first so enabling UFW doesn't lock out the current session |
| Deny HTTP (80) | `ufw deny http` | This machine isn't meant to serve unencrypted web traffic; explicitly denying (rather than just not allowing) makes the intent auditable |
| Allow HTTPS (443) | `ufw allow https` | If a web service is run here, it should only be reachable over encrypted TLS |
| Allow 8080/tcp | `ufw allow 8080/tcp` | Example of opening a specific application port (e.g. a local dev server) rather than a whole range |
| Deny from 203.0.113.0/24 | `ufw deny from 203.0.113.0/24` | Example of blocking a known-bad or untrusted subnet outright, regardless of port |

## Verifying the rules
```bash
sudo ufw status verbose
```
Take a screenshot of this output and place it in `screenshots/`.

## Testing that denied traffic is actually blocked
1. From another machine (or a second VM) on the same network, try to reach
   the denied service, e.g.:
   ```bash
   curl -m 5 http://<target-ip>          # should time out / fail (port 80 denied)
   curl -m 5 https://<target-ip>:443     # should succeed if a TLS service is listening
   ```
2. On the target, watch the UFW log while the test runs:
   ```bash
   sudo tail -f /var/log/ufw.log
   ```
   Blocked packets appear as `[UFW BLOCK]` entries, confirming the rule fired.

## Files
- `ufw_configuration.sh` — applies all rules above in sequence, then enables UFW and prints status
- `screenshots/` — put your `ufw status verbose` screenshot here
