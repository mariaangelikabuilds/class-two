# Compliance Answer Library

> One entry per canonical question. Reuse the approved answer; never reuse one
> past its review date without re-certifying it. New answers are drafts until a
> named owner approves them.

## Trust pack checklist

- [ ] SOC 2 Type II report (or Type I + readiness letter)
- [ ] ISO 27001 certificate (if held)
- [ ] Pre-filled CAIQ v4
- [ ] SIG Lite, current within the quarter
- [ ] Penetration test executive summary, last 12 months

---

## Entry template

**Canonical question:** [the question pattern this covers]
**Short answer:** [ yes / no / n/a ]
**Long answer:** [1 to 4 sentences]
**Evidence:** [link to the policy, control, or artifact]
**Owner:** [named person accountable for this staying true]
**Last reviewed:** [YYYY-MM-DD]  → flag [STALE] if older than the review cadence
**Frameworks:** [SOC 2 control / CAIQ id / SIG domain]

---

## Example entries

**Canonical question:** Do you enforce multi-factor authentication for all administrative access?
**Short answer:** yes
**Long answer:** MFA is enforced for all administrative and remote access via [IdP], using phishing-resistant factors. Access is reviewed [cadence] and revoked on termination within [SLA].
**Evidence:** [access control policy link]
**Owner:** [security lead]
**Last reviewed:** [YYYY-MM-DD]
**Frameworks:** SOC 2 CC6.1 / CAIQ IAM-* / SIG H

**Canonical question:** Is data encrypted at rest and in transit?
**Short answer:** yes
**Long answer:** Data at rest is encrypted with AES-256; data in transit uses TLS 1.2 or higher. Keys are managed in [KMS] with rotation every [period].
**Evidence:** [encryption standard link]
**Owner:** [infrastructure lead]
**Last reviewed:** [YYYY-MM-DD]
**Frameworks:** SOC 2 CC6.7 / CAIQ EKM-* / SIG G

**Canonical question:** Do you have a formal incident response plan with defined notification timelines?
**Short answer:** yes
**Long answer:** An incident response plan is maintained and tested [cadence]. Customer notification of a confirmed breach affecting their data occurs within [72 hours / contractual window].
**Evidence:** [IR plan link]
**Owner:** [incident commander]
**Last reviewed:** [YYYY-MM-DD]
**Frameworks:** SOC 2 CC7.* / CAIQ SEF-* / SIG K

---

## Gap answer pattern, for when the honest answer is No

**Canonical question:** [the control you do not fully meet]
**Short answer:** no
**Long answer:** We do not currently [X]. The compensating control is [Y], which addresses [the risk]. Remediation is planned for [date]. We are happy to discuss risk acceptance on a call.
**Evidence:** [compensating control link]
**Owner:** [named person]
**Last reviewed:** [YYYY-MM-DD]
**Frameworks:** [mapping]
