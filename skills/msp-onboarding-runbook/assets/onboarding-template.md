# Client Onboarding Runbook

**Client:** [CLIENT NAME]
**Engagement scope:** [reference the signed MSA / SoW]
**Onboarding lead:** [NAME]
**Target go-live:** [DATE]

> Every phase has an owner and an exit condition. A phase is done only when its
> exit condition is met. Steps marked [APPROVAL] require a named person to
> authorize; they are never completed automatically.

---

## Phase 1, pre-onboarding
**Owner:** [OWNER]  **Exit:** client record live in PSA and docs, kickoff held.

- [ ] Signed MSA / SoW filed
- [ ] Primary and escalation contacts collected
- [ ] Client record created in PSA
- [ ] Client record created in documentation platform
- [ ] Kickoff scheduled
- [ ] Welcome email sent

## Phase 2, discovery and audit
**Owner:** [OWNER]  **Exit:** environment documented, Day Zero baseline captured.

- [ ] Network topology mapped
- [ ] Hardware and software inventory, with end-of-life flags
- [ ] Cloud services inventoried
- [ ] Backup status recorded, including the date of the last TESTED restore
- [ ] Security tooling inventoried
- [ ] Firewall rules captured
- [ ] ISP contract details recorded

### Day Zero baseline, captured before any hardening
| Measure | Value on day one |
|---|---|
| Mean ticket response time | [ ] |
| Open vulnerability count | [ ] |
| Uptime, trailing 30 days | [ ] |
| Current monthly cost | [ ] |

> These numbers cannot be recaptured once hardening begins. They are the
> before-picture the first QBR compares against.

## Phase 3, credential and access collection
**Owner:** [OWNER]  **Exit:** every credential in the password manager.

- [ ] Domain admin
- [ ] M365 / Google Workspace tenant admin
- [ ] Firewall
- [ ] ISP portal
- [ ] Domain registrar
- [ ] Vendor portals
> Collected here. Used later only under [APPROVAL].

## Phase 4, security baseline
**Owner:** [OWNER]  **Exit:** baseline enforced, restore tested.

- [ ] [APPROVAL] MFA enforced
- [ ] [APPROVAL] Endpoint protection deployed
- [ ] [APPROVAL] Backup deployed
- [ ] Restore actually tested, date: [ ]
- [ ] [APPROVAL] DNS and mail filtering
- [ ] [APPROVAL] Patch policy applied

## Phase 5, monitoring deployment
**Owner:** [OWNER]  **Exit:** monitoring live, a real alert seen end to end.

- [ ] RMM agent rolled out
- [ ] PSA integration configured
- [ ] Alerting configured
- [ ] Alerting tested with a real alert
- [ ] Asset records created

## Phase 6, communication and training
**Owner:** [OWNER]  **Exit:** client knows how to reach the desk and escalate.

- [ ] Help-desk process explained
- [ ] SLA terms given in plain language
- [ ] Escalation contacts confirmed with the client

## Phase 7, go-live review, day 7 to 30
**Owner:** [OWNER]  **Exit:** onboarding project closed in the PSA.

- [ ] Open items closed
- [ ] Monitoring confirmed active
- [ ] First monthly report delivered
- [ ] Satisfaction score captured: [ ]
- [ ] Onboarding project formally closed in PSA
