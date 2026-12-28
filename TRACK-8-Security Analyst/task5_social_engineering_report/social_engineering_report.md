# Social Engineering Attacks

## Introduction
Social engineering is the manipulation of people, rather than systems, into
performing an action or divulging information that undermines security. It
is considered one of the most effective attack vectors precisely because it
bypasses technical controls entirely: no firewall or patch defends against an
employee who is convinced by a believable story to click a link or hand over
a password. Industry breach reports have repeatedly found that a large share
of confirmed breaches involve a human element — phishing in particular is
consistently cited among the top initial access vectors in annual breach
investigations.

## Phishing
**Types:**
- **Spear phishing** — a targeted email crafted for a specific individual or
  organisation, using personal or professional details to appear credible.
- **Whaling** — spear phishing aimed specifically at senior executives, who
  have high-value access and approval authority.
- **Vishing** — phishing conducted over voice calls (phone or VoIP),
  often impersonating IT support, banks, or government agencies.
- **Smishing** — phishing delivered via SMS text messages, frequently
  impersonating delivery services or banks with urgent, link-bearing texts.

**How it works:** The attacker sends a message that imitates a trusted
sender (a bank, a colleague, a vendor), creating urgency or curiosity so the
target clicks a link, opens an attachment, or replies with sensitive
information — often routing the victim to a fake login page that harvests
credentials.

**Case study:** The 2016 phishing campaign against the Democratic National
Committee used a spoofed Google security-alert email sent to a campaign
chairman, directing him to a fake Google login page. The credentials entered
there gave the attackers access to years of email correspondence, which was
later leaked publicly — a widely documented example of how a single
convincing email can lead to a large-scale breach.

**Prevention recommendations:**
1. Enable multi-factor authentication (MFA) everywhere, so a stolen password
   alone isn't enough to gain access.
2. Train staff to verify sender addresses and hover over links before
   clicking, and to report suspicious emails through a known channel.
3. Deploy email security filtering (SPF, DKIM, DMARC) to reduce spoofed
   sender addresses reaching inboxes.
4. Establish an out-of-band verification habit for any request involving
   money transfers or credential resets (e.g. call back a known number).

## Pretexting
**Definition:** Pretexting is the construction of a fabricated scenario (a
"pretext") that gives the attacker a plausible reason to request information
or access — for example impersonating an IT technician who needs a password
to "resolve an urgent issue."

**How an attacker builds a false scenario:** The attacker researches the
organisation (job titles, internal terminology, vendor relationships) to
make their cover story specific and credible, then establishes a plausible
identity (a real or invented employee, a known vendor, an auditor) and uses
confidence and authority to make the request feel routine rather than
suspicious.

**Case study:** In the widely reported 2020 Twitter breach, attackers used a
phone-based social engineering pretext — posing as internal IT staff — to
convince Twitter employees to provide credentials and access to internal
administrative tools, which were then used to compromise high-profile
verified accounts and post a cryptocurrency scam.

**Prevention measures:**
1. Require identity verification through a separate, trusted channel before
   acting on any access or password request, regardless of how it arrived.
2. Limit how much internal process and terminology information is publicly
   discoverable (job postings, social media, support forums).
3. Give employees explicit permission (and no penalty) to say no or escalate
   when a request feels urgent or unusual, even from someone claiming
   authority.

## Baiting
**Physical and digital forms:** Physical baiting leaves an infected device —
classically a USB drive labelled something enticing — where a target will
find and plug it in. Digital baiting offers a tempting download (free
software, pirated media, a "too good to be true" offer) that is actually
malware.

**Case study:** Security researchers have repeatedly demonstrated (in
controlled studies) that a large share of USB drives dropped in parking lots
or public areas get plugged into a computer by whoever finds them, often out
of simple curiosity about the contents — illustrating why this remains a
practical attack vector for initial access despite being conceptually simple.

**Prevention measures:**
1. Disable autorun for removable media and restrict USB device use via
   endpoint policy on corporate machines.
2. Train staff never to plug in found or unsolicited removable media, and
   to hand it to IT/security instead.
3. Maintain up-to-date endpoint protection to catch known malware payloads
   that do get executed.

## Quid Pro Quo (Bonus)
**Explanation:** The attacker offers something in exchange for information
or access — for example, posing as a tech support caller offering to "fix" a
nonexistent problem in exchange for login credentials, or offering a free
gift in exchange for survey answers that double as a social-engineering
questionnaire.

**Prevention:** Treat unsolicited offers of help or rewards with the same
verification standard as any other unsolicited request — confirm identity
through a known channel before giving anything in return, and train staff
that legitimate IT support does not need a password to resolve an issue.

## Comparison Table

| Attack Type | Primary Target | Psychological Lever Exploited | Best Countermeasure |
|---|---|---|---|
| Phishing | Anyone with an inbox/phone | Urgency, authority, trust in familiar brands | MFA + email authentication (SPF/DKIM/DMARC) |
| Pretexting | Employees with access/authority to grant | Trust in authority, desire to be helpful | Out-of-band identity verification |
| Baiting | Anyone curious enough to plug in/download | Curiosity, desire for free/valuable items | Disable autorun; staff training not to use found media |
| Quid Pro Quo | Employees seeking help or rewards | Reciprocity, trust in "support" roles | Verify identity before offering/accepting anything |

## Organisational Recommendations: Security Awareness Training Checklist
1. Run regular, unannounced phishing-simulation exercises and share results
   (without shaming individuals) to measure real susceptibility over time.
2. Teach a simple, memorable verification habit: *when in doubt, verify out*
   — confirm unusual requests through a separate, known channel.
3. Make reporting suspicious messages effortless (a one-click "report
   phishing" button) and encourage it, rather than requiring staff to have
   to make a case before reporting.
4. Cover non-email vectors explicitly — vishing, smishing, and physical
   tailgating/baiting — not just inbox phishing, since training often
   over-focuses on email alone.
5. Refresh training at least annually and after any real incident, since
   social engineering tactics evolve quickly and one-time training decays.

## References
1. Cybersecurity and Infrastructure Security Agency (CISA) — *Avoiding Social Engineering and Phishing Attacks* — cisa.gov
2. SANS Institute Reading Room — papers on phishing and pretexting defence — sans.org/reading-room
3. Verizon Data Breach Investigations Report (annual) — statistics on the human element in breaches
4. Wired — reporting on the 2020 Twitter social-engineering breach — wired.com
