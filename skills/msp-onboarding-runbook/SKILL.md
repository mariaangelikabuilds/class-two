---
name: msp-onboarding-runbook
description: Produce a client onboarding runbook for a managed-service engagement, as a phased 30 to 90 day playbook with a Day Zero baseline capture. Use when onboarding a new managed-service client, planning a client transition or migration in, building a go-live checklist, or turning a signed contract into an executable plan. Every access grant and security change in it stays human-approved; the runbook plans the work, it does not authorize the privileged actions.
license: MIT
compatibility: Works from the bundled template. No script required.
metadata:
  structure: converged from independent MSP onboarding playbooks, 5 to 7 phases
---

# The client onboarding runbook

Onboarding a managed-service client is where the relationship is won or lost, and
it is mostly the same work every time: discover the environment, collect the
credentials, harden the security baseline, deploy the monitoring, hand over. This
turns a signed contract into the phased playbook that does it, in the structure
that has converged across independent MSP onboarding templates.

Two rules shape everything in it.

**Capture the Day Zero baseline before you change anything.** Response times,
open vulnerability counts, uptime, and current cost, measured on day one. Without
it, the first quarterly review cannot prove the engagement improved anything,
because there is nothing to compare against. The baseline is the evidence the
first QBR is built on, so it is the first real task, not an afterthought.

**Every privileged action stays human-approved.** This runbook plans the access
grants, the MFA enforcement, the firewall changes. It does not authorize them. A
credential collected and a change scheduled are planning; a domain admin used and
a rule pushed are Class 2 actions that need a named person, per the
msp-decision-boundary skill. The runbook is the plan a human executes, gate by
gate.

## How to use this skill

1. **Start from the signed scope.** The MSA or statement of work defines what is
   in and out. The runbook executes that scope, it does not expand it.
2. **Fill the template**, `assets/onboarding-template.md`, phase by phase. Each
   phase has an owner and an exit condition; a phase is not done until its exit
   condition is met.
3. **Capture Day Zero during discovery**, not at go-live. The baseline is only
   honest if it is taken before any hardening changes the numbers.
4. **Hold the security gates.** The template marks which steps require a named
   approver. Those stay checkboxes a person ticks, never steps an automation
   completes on its own.

## The phases, and why each exists

- **Phase 1, pre-onboarding.** Signed MSA filed, primary contacts collected, the
  client record created in the PSA and documentation platform, kickoff scheduled,
  welcome sent. The paperwork that everything else references.
- **Phase 2, discovery and audit.** Network topology, hardware and software
  inventory with end-of-life flags, cloud services, backup status and the date of
  the last tested restore, security tooling, firewall rules, ISP contract. This
  is also where the Day Zero baseline is captured.
- **Phase 3, credential and access collection.** Domain admin, tenant admin,
  firewall, ISP portal, registrar, vendor portals, all logged into a password
  manager. Collected here, used only under approval later.
- **Phase 4, security baseline.** MFA enforced, endpoint protection deployed,
  backup deployed and a restore actually tested, DNS and mail filtering, patch
  policy. Each of these is an approved change, not an automated one.
- **Phase 5, monitoring deployment.** RMM and PSA agents rolled out, alerting
  configured and tested with a real alert, asset records created.
- **Phase 6, communication and training.** The help-desk process explained, SLA
  terms in plain language, escalation contacts confirmed with the client.
- **Phase 7, go-live review.** Day 7 to 30: open items closed, monitoring
  confirmed active, the first monthly report delivered, a satisfaction score
  captured, and the onboarding project formally closed in the PSA.

## Gotchas

- **A restore that has never been tested is not a backup.** Phase 2 records
  whether a restore was actually tested and when. "Backups are running" is not the
  same claim, and the difference is the client's whole recovery position.
- **The Day Zero baseline cannot be recaptured later.** Once hardening starts, the
  original numbers are gone. If discovery skipped the baseline, the first QBR has
  no before-picture and the engagement cannot show its value.
- **End-of-life flags in the inventory are the roadmap seed.** The gear that is
  past support is next quarter's project and this quarter's risk-register entry.
  Flag it during discovery or rediscover it during an incident.
- **Do not let the runbook authorize its own privileged steps.** The value of a
  gate is that a person stands at it. A runbook that auto-completes the MFA
  rollout has removed the control it was supposed to document.

## Verifying the runbook

Before it is handed to the team, check that no placeholder survived and every
phase has an owner and an exit condition:

```
grep -nE "\[OWNER\]|\[MISSING|\[TODO|exit:\s*$" the-filled-runbook.md
```

Anything returned is an unassigned phase or an unfilled field. A runbook with an
ownerless phase is a phase nobody runs.
