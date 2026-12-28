# Common Network Security Threats

## Introduction
Modern organisations run almost everything — payments, healthcare records,
industrial control systems, communication — over networks that were not
originally designed with security as the primary goal. As more of daily life
and business moves online, the attack surface available to adversaries grows
in parallel, and a single successful network-level attack can cascade into
data breaches, financial loss, reputational damage, and in critical
infrastructure, physical safety incidents. Understanding how the most common
network attacks work is the foundation of any defensive security practice.

## 1. Denial-of-Service (DoS) / Distributed Denial-of-Service (DDoS) Attacks

**How it works:** An attacker floods a target system or network with traffic
or requests, exhausting its bandwidth, memory, CPU, or connection capacity so
that legitimate users cannot get service. A DDoS attack does this using many
distributed sources at once, typically a botnet of compromised devices,
making the traffic harder to filter and the source harder to trace.

**Real-world example:** The October 2016 attack on DNS provider Dyn used the
Mirai botnet — made up of compromised IoT devices like routers and cameras —
to flood Dyn's infrastructure, which took down access to major sites
including Twitter, Netflix, Reddit, and GitHub for large parts of the US
East Coast.

**Impact:** Service outages, lost revenue, SLA violations, and reputational
damage. For infrastructure providers, the impact extends to every downstream
customer relying on that service.

**Mitigations:**
1. **Traffic scrubbing/CDN services** (e.g. Cloudflare, AWS Shield) that
   absorb and filter volumetric traffic before it reaches origin servers.
2. **Rate limiting and connection throttling** at the application and network
   layer to cap how much any single source can consume.
3. **Redundant, geographically distributed infrastructure** (anycast DNS,
   multiple data centres) so no single point of failure can take the whole
   service down.

## 2. Man-in-the-Middle (MITM) Attacks

**How it works:** An attacker secretly intercepts and potentially alters
communication between two parties who believe they are communicating
directly with each other. Common techniques include ARP spoofing on a local
network, rogue Wi-Fi access points, and DNS or BGP hijacking to redirect
traffic through the attacker's system.

**Real-world example:** In 2015, researchers demonstrated the "Superfish"
adware pre-installed on Lenovo laptops, which installed a root certificate
that allowed it (and anyone who extracted its private key) to intercept and
decrypt users' HTTPS traffic transparently — a vendor-created MITM
vulnerability affecting consumer hardware at scale.

**Impact:** Theft of credentials, session tokens, and sensitive data in
transit; injection of malicious content into legitimate traffic; undermining
trust in otherwise-encrypted connections.

**Mitigations:**
1. **Enforce TLS everywhere** (HSTS, certificate pinning where appropriate)
   so traffic cannot be read or altered even if intercepted.
2. **Use VPNs on untrusted networks** (public Wi-Fi) to tunnel traffic
   through an encrypted, authenticated channel.
3. **Network-level protections**: dynamic ARP inspection, DHCP snooping, and
   802.1X port-based authentication on switches to prevent spoofing within a
   local network.

## 3. IP Spoofing

**How it works:** An attacker forges the source IP address in packet headers
so traffic appears to originate from a trusted host. This is used to bypass
IP-based access controls, to launch reflection/amplification DoS attacks
(sending requests that appear to come from the victim, so replies flood the
victim instead of the attacker), or to make malicious traffic harder to
attribute.

**Real-world example:** Large-scale DNS and NTP amplification DDoS attacks —
such as the 2013 Spamhaus attack, then one of the largest DDoS attacks on
record — rely on IP spoofing: attackers send small spoofed-source queries to
open resolvers, which send much larger responses to the spoofed (victim) IP.

**Impact:** Amplified denial-of-service traffic, bypass of IP-based
authentication/firewall rules, difficulty in incident attribution.

**Mitigations:**
1. **Ingress/egress filtering (BCP 38)** at network edges, so ISPs and
   organisations drop packets whose source address couldn't legitimately
   originate from that network segment.
2. **Avoid IP-address-only authentication** for anything sensitive; pair with
   cryptographic authentication (e.g. mutual TLS).
3. **Rate-limit and monitor outbound UDP** from recursive resolvers and other
   services commonly abused for amplification.

## 4. DNS Poisoning / Spoofing (Bonus)

**How it works:** An attacker corrupts a DNS resolver's cache (cache
poisoning) or intercepts DNS queries to return a fraudulent IP address for a
legitimate domain name, redirecting victims to an attacker-controlled server
that can impersonate the real site, harvest credentials, or serve malware.

**Real-world example:** In 2018, attackers compromised routers and used DNS
hijacking to redirect users of certain Brazilian banks to phishing sites that
mimicked the real banking portals, capturing login credentials from
unsuspecting users whose DNS settings had been silently altered.

**Impact:** Credential theft, malware distribution, and complete loss of
trust in domain resolution for affected users, often without any visible
sign that something is wrong (the URL in the browser can look correct).

**Mitigations:**
1. **DNSSEC** to cryptographically sign DNS records so resolvers can verify
   responses haven't been tampered with.
2. **Use encrypted DNS** (DNS-over-HTTPS/DoT) to prevent on-path tampering of
   queries and responses.
3. **Secure router/resolver configuration**: change default admin
   credentials, keep firmware patched, and monitor for unauthorised DNS
   setting changes.

## Comparison Table

| Threat | Attack Vector | Who is at Risk | Difficulty to Execute | Ease of Mitigation |
|---|---|---|---|---|
| DoS/DDoS | Volumetric/protocol flooding | Any internet-facing service | Low–Medium (botnets for hire exist) | Medium (needs scrubbing/CDN infrastructure) |
| MITM | Network position (ARP/Wi-Fi/BGP/DNS) | Users on shared/untrusted networks | Medium | Medium–High (mostly solved by enforcing TLS) |
| IP Spoofing | Forged packet headers | ISPs, open resolvers, IP-trusting systems | Medium | Medium (requires edge-level filtering adoption) |
| DNS Poisoning | Cache/resolver manipulation | Anyone resolving a poisoned domain | Medium–High | Medium (DNSSEC adoption still incomplete) |

## Conclusion
1. **Encryption is the common denominator of defence** — TLS, DNSSEC, and VPNs
   each neutralise an entire class of these attacks regardless of how the
   underlying network is compromised.
2. **Many of the most damaging attacks rely on systemic weak points** (open
   DNS resolvers, unauthenticated ARP, unfiltered IP spoofing) that require
   collective action from ISPs and infrastructure operators, not just
   individual organisations, to fully close.
3. **Detection and redundancy matter as much as prevention** — no single
   control stops every attack, so monitoring, rate limiting, and redundant
   infrastructure reduce the blast radius when prevention fails.

## References
1. National Institute of Standards and Technology (NIST) — Special Publication 800-61, *Computer Security Incident Handling Guide* — nvlpubs.nist.gov
2. Cybersecurity and Infrastructure Security Agency (CISA) — *Understanding Denial-of-Service Attacks* — cisa.gov
3. MITRE ATT&CK — *Network Denial of Service (T1498)*, *Adversary-in-the-Middle (T1557)* — attack.mitre.org
4. Krebs on Security — reporting on the 2016 Dyn/Mirai DDoS attack — krebsonsecurity.com
