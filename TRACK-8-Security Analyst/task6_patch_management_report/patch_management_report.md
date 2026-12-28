# The Importance of Patch Management

## Introduction
Patch management is the process of identifying, acquiring, testing, and
deploying updates ("patches") to software and systems in order to fix known
vulnerabilities, bugs, and security weaknesses. It sits at the center of the
vulnerability lifecycle: a vulnerability is discovered, reported, assigned a
public identifier, and eventually a vendor releases a patch — but the
organisation running that software only gains protection once the patch is
actually deployed. Every day between "patch available" and "patch applied"
is a window of exposure, which is why patch management is treated as a core
security discipline rather than routine IT maintenance.

## Why patches matter
Vulnerabilities are typically discovered by security researchers, vendors'
internal testing, or sometimes attackers themselves. Once confirmed, they
are catalogued publicly as CVEs (Common Vulnerabilities and Exposures) with
a unique identifier and scored for severity using the CVSS (Common
Vulnerability Scoring System). Publication of a CVE is a double-edged event:
it tells defenders what to fix, but it also tells attackers exactly what to
target, which is why exploitation attempts against newly disclosed CVEs
typically spike shortly after disclosure.

**Real-world breaches caused by unpatched systems:**
- **WannaCry (2017):** This ransomware worm spread using the EternalBlue
  exploit, which targeted a vulnerability in Microsoft's SMB protocol.
  Microsoft had released a patch (MS17-010) roughly two months before the
  outbreak, but huge numbers of unpatched Windows systems worldwide —
  including hospitals in the UK's NHS — were infected, disrupting medical
  services and causing an estimated hundreds of millions of dollars in
  global damage.
- **Equifax (2017):** Attackers exploited a known vulnerability in Apache
  Struts (CVE-2017-5638) for which a patch had been available for months
  before the breach. The resulting breach exposed sensitive personal data
  of roughly 147 million people and led to regulatory fines and settlements
  exceeding half a billion dollars.

## Consequences of not patching
- **Data breaches:** unpatched vulnerabilities are a leading entry point for
  attackers, as both case studies above demonstrate.
- **Ransomware attacks:** many ransomware families, like WannaCry, spread
  specifically by exploiting unpatched, known vulnerabilities rather than
  novel techniques.
- **Compliance violations:** frameworks such as PCI-DSS, HIPAA, and ISO 27001
  explicitly require timely patching, and failing audits can block business
  operations (e.g. losing the ability to process card payments).
- **Financial penalties:** beyond direct breach costs, regulators can levy
  fines; Equifax's settlement alone exceeded $575 million, one of the
  largest data-breach settlements on record at the time.

## Patch Management Lifecycle
1. **Discovery** — identify what software/assets exist across the
   organisation and which have newly released patches or disclosed CVEs
   relevant to them (asset inventory is a prerequisite — you can't patch
   what you don't know you have).
2. **Assessment** — evaluate each patch's relevance and urgency using CVSS
   score, exploitability, and whether the affected system is internet-facing
   or holds sensitive data, to prioritise what gets patched first.
3. **Testing** — apply the patch in a staging/test environment first to
   confirm it doesn't break existing functionality, since a bad patch can
   itself cause an outage.
4. **Deployment** — roll the patch out to production, typically in waves
   (a pilot group first, then the wider fleet) to catch unexpected issues
   before they affect everyone.
5. **Verification** — confirm the patch was actually applied successfully
   fleet-wide (not just pushed) and that the vulnerability is closed, often
   via a follow-up vulnerability scan.

## Best Practices: 7-Step Patch Management Checklist
1. Maintain a complete, current inventory of all hardware and software assets.
2. Subscribe to vendor and CVE/NVD notifications for every product in that inventory.
3. Triage new vulnerabilities by CVSS score and exploitability, not just severity label alone.
4. Set explicit SLAs for patch deployment by severity (e.g. Critical within 72 hours, High within 7 days).
5. Always test patches in a staging environment before production rollout.
6. Automate patch deployment where possible (WSUS, Ansible, management platforms) to reduce manual delay and human error.
7. Verify and document patch compliance with regular vulnerability scans, and report gaps to management.

## Challenges and how to overcome them
- **Legacy systems that can't be patched** (end-of-life software, embedded
  devices) — mitigate with network segmentation and compensating controls
  (firewalling the legacy system off from the rest of the network) when the
  patch itself isn't available.
- **Downtime concerns** — mitigate with redundant/clustered systems and
  patching in rolling waves outside peak hours, so no single patch requires
  a full-service outage.
- **Testing requirements slow things down** — mitigate by maintaining a
  representative staging environment and automating regression tests, so
  testing doesn't become the bottleneck that delays critical patches.
- **Organisational silos** (IT vs. security vs. business units disagreeing
  on priority) — mitigate with a clear, management-backed patching policy
  and SLA that removes ambiguity about whose call it is.

## References
1. NIST Special Publication 800-40 Rev. 4, *Guide to Enterprise Patch Management Planning* — nvlpubs.nist.gov
2. CISA — advisories and guidance on timely patching — cisa.gov
3. MITRE CVE Program — cve.mitre.org
4. FIRST.org — Common Vulnerability Scoring System (CVSS) documentation — first.org/cvss
