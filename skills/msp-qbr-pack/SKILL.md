---
name: msp-qbr-pack
description: Assemble a quarterly business review pack for a managed-service client from ticket, time, security, and project data, in the structure MSPs actually use. Use when preparing a QBR, a quarterly client review, an account review deck, or a client-facing quarter summary, or when someone needs to turn a quarter of service-desk data into a client-ready narrative. Do NOT invent numbers; every figure must come from the source data or be marked as missing.
license: MIT
compatibility: Works from any data source you can read into the template. No script required.
metadata:
  structure: converged from independent MSP QBR templates
---

# The quarterly business review pack

A QBR is the quarterly meeting where a managed-service provider shows a client
what happened, what it cost, what broke, and what to do next. Prep is analyst
hours per client per quarter, and the output is inconsistent because everyone
builds it from scratch. This turns a quarter of data into the pack, in the
structure that has converged across independent MSP templates.

The one rule that outranks everything else: **every number comes from the source
data or is marked missing.** A QBR is read by a client deciding whether to renew.
An invented figure is not a formatting slip, it is the thing that ends the
account. If the data does not contain a number, the pack says so and asks for it,
it never fills the gap.

## How to use this skill

1. **Gather the quarter's data.** Ticket export, time entries, security posture
   (patch compliance, threats, backup success, training completion), project
   status, and the budget figures. The msp-ticket-hygiene skill grades the
   ticket data first; a QBR built on dirty tickets inherits every defect.
2. **Fill the template**, `assets/qbr-template.md`, section by section. Where a
   number is missing, leave the marked placeholder rather than guessing.
3. **Verify every figure against the source** before the pack leaves your hands.
   Re-check each stated number against the export it came from. This is the step
   that a single-pass generation skips and a client catches.
4. **Tag every roadmap item.** Each recommendation gets a decision: do it, defer
   it, or decline it, in writing. The written decline is the record that
   protects the provider on deferred risk, so it is required, not optional.

## The sections, and what each is for

The template carries all of these in order. The notes here are why each exists,
so nothing gets dropped as filler.

- **Executive summary.** The quarter in five lines: headline metrics, the one
  real win, the comparison to last quarter. Written last, read first.
- **Service desk performance.** Ticket volume by category, SLA achievement,
  mean resolution time, the top five recurring issues. The recurring issues are
  the ones worth a project, so they lead into the roadmap.
- **Incidents and outages.** What broke, the root cause, the timeline, and the
  prevention already in place. A client forgives an outage that was understood
  and fixed; the prevention line is the point.
- **Security posture.** Patch compliance rate, threats detected and their
  outcome, backup success rate, and training completion as assigned, complete,
  and overdue. The overdue count is a specific ask, not a vague nudge.
- **Technology health scorecard.** A 1 to 10 score per domain (network,
  endpoints, security, backup, cloud, user experience). The low scores are the
  roadmap's evidence.
- **Projects.** Delivered against what was scoped, including slippage and any
  scope change, honestly.
- **Budget.** Budgeted against actual against variance, by category, plus a
  twelve-month forward view. Variance is where the renewal conversation lives.
- **Risk register.** Each risk with likelihood, impact, mitigation, and a named
  owner. A risk without an owner is a risk nobody is handling.
- **Roadmap.** Recommendations ranked by priority with rough cost, each carrying
  its written decide, defer, or decline decision.
- **Decisions and next steps.** Every decision with an owner and a date,
  recapped to the client by email within 24 hours.

## Gotchas

- **The written decline is legal cover, not politeness.** When a client defers a
  security recommendation, the record that they were told and chose to wait is
  what protects the provider if the risk lands. Never drop a declined item; log
  the decline with the date.
- **Training completion is three numbers, not one.** Assigned, complete, overdue.
  "94% trained" hides the twelve people who are the actual exposure.
- **A scorecard number with no evidence is an opinion.** Each 1-to-10 score should
  trace to something in the data, a compliance rate, an incident count, an SLA
  figure. Scores pulled from feel are the first thing a sharp client challenges.
- **Slippage stated is trust; slippage hidden is the next escalation.** Report the
  project that ran late with the reason. The client already knows.

## Verifying the pack

Before it ships, read every figure back against its source. A fast structural
check for the placeholders the template uses:

```
grep -nE "\[MISSING|\[TODO|\bXX\b|\[insert" the-filled-pack.md
```

If that returns anything, the pack has an unfilled hole or an invented-number
marker still in it. Resolve each before the pack is client-ready.
