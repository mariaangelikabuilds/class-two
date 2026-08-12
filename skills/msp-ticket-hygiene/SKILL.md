---
name: msp-ticket-hygiene
description: Audit a PSA or service-desk ticket export for the data defects that make AI automation fail, and grade whether the data is ready to automate on. Use before building any ticket automation, when someone asks why an AI triage or deflection project is underperforming, when planning an automation rollout, or whenever a ticket export, resolution notes, or ticket categories are being evaluated. Do NOT use for auditing the automation itself, which is the msp-decision-boundary skill's job.
license: MIT
compatibility: Runs anywhere Python 3.9+ is available. Standard library only, no network access needed.
metadata:
  evidence: roughly half of AI ticket-deflection projects miss their targets, and the cause named across independent post-mortems is the data, not the model
---

# Is this ticket data good enough to automate on

Roughly half of AI ticket-deflection projects miss their targets, and the
post-mortems keep naming the same cause. Not the model. The data: resolution
notes that say "fixed", the same category typed three ways, asset records
nobody linked. A model cannot learn a resolution pattern from the word "done",
and a routing rule built on one spelling of a category silently misses the
other two.

This skill answers one question before anyone builds anything: is this export
ready to automate on. The answer is a letter grade with named defects, not an
opinion.

| Task | Approach |
|---|---|
| **Audit** an export | `python scripts/hygiene.py tickets.csv` |
| **Gate** an automation project on data quality | same command, exit 0 means at or above the minimum grade |
| **Feed** another tool or a report | `python scripts/hygiene.py tickets.csv --json` |
| **Explain** a struggling AI rollout | run the audit on the data it was trained or configured against |

> Paths below are relative to this skill's directory.

## Running it

```
python scripts/hygiene.py tickets.csv
python scripts/hygiene.py tickets.json --json
python scripts/hygiene.py tickets.csv --min-grade B
python scripts/hygiene.py --self-test
```

The export can be CSV or a JSON array. Column headers are matched loosely,
"Resolution Notes", "resolution_notes" and "close_notes" all work, so nobody
has to rename columns before auditing. Exit code is 1 when the grade falls
below `--min-grade` (default B), so a pipeline can refuse to proceed.

Run the script rather than eyeballing the export yourself. The empty-note
vocabulary and the thresholds are encoded in it, and an eyeball audit misses
exactly the defects that matter, because "fixed" looks like a filled field.

## The six checks

| Check | Limit | Why it kills automation |
|---|---|---|
| resolution notes carry no information | 10% | the single most cited failure cause; "fixed" teaches a model nothing |
| same category typed more than one way | 5% | every spelling splits the training signal and undercounts every report |
| categories used exactly once | 30% | a free-text field wearing a picklist's clothes cannot support routing |
| tickets with no category | 2% | invisible to routing, counting, and every example set |
| tickets with no time recorded | 15% | without a baseline, no automation can be shown to have saved anything |
| tickets with no asset linked | 25% | the automation cannot pull device context and has to ask the user |

Every failing check reports its rate, its limit, example rows, and the fix in
the PSA, not just a number. The grade compresses it for a meeting: A means
ready, F means stop.

## Reading the verdict

The verdict deliberately does not say "do not automate". It says what is safe
to automate today and what is not:

- **Reporting and drafting are safe to start now** on any grade. Reading,
  summarising, and drafting produce no external effect and do not inherit data
  defects in a way that hurts anyone.
- **Anything that acts on a classification inherits these defects.** Routing,
  auto-closing, and deflection built on dirty categories will misroute at
  exactly the rate the categories disagree with themselves.

This ordering, observe first and act only on clean data, is the same maturity
ladder the msp-decision-boundary skill enforces from the governance side.
Run the hygiene audit first, fix what fails, capture the Day Zero baseline
while doing it, and only then let anything act.

## Gotchas

- **A filled field is not an informative field.** "n/a", "done", "user error"
  and a lone period all pass a not-empty check and carry nothing. The script
  keeps a vocabulary of these, and a note under four words is treated as empty.
- **Casing and punctuation are the same category.** "Password reset",
  "password-reset" and "Password Reset" are one category typed three ways. The
  script canonicalises before comparing, which is how it catches drift a
  picklist would have prevented.
- **The missing-time check is the QBR check.** No time entries means no
  baseline, and no baseline means the first quarterly review cannot prove the
  automation saved anything. Capture Day Zero before the first automation goes
  live, not after.
- **Do not relax the limits to pass an export.** The limits encode the failure
  rates the post-mortems describe. An export that fails is information, and the
  fixes are all PSA configuration, not engineering.

## Verification

After any edit to `scripts/hygiene.py`:

```
python scripts/hygiene.py --self-test
```

It builds its own fixtures: clean data must grade A, and seeded defects, empty
notes, category drift, missing categories and times, must every one be caught.
A checker whose checks silently stop firing is worse than no checker.
