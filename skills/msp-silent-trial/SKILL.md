---
name: msp-silent-trial
description: Score a silent trial, where an AI ran in shadow beside human operators, logging what it would have decided while the humans decided blind. Computes agreement against the human record and issues a promote / do-not-promote verdict against criteria that were declared before the run. Use when someone asks whether an AI automation is ready to act on its own, wants an agreement rate from a shadow log, or is deciding a promotion from shadow to gated or gated to autonomous. Do NOT use for classifying which actions need a human (msp-decision-boundary) or for grading the data itself (msp-ticket-hygiene).
license: MIT
compatibility: Runs anywhere Python 3.9+ is available. Standard library only, no network access needed.
metadata:
  evidence: shadow trials are the standard pre-deployment stage in clinical AI; the projects that skipped a measured baseline and started autonomous are the ones the post-mortems describe
---

# Did the shadow trial earn a promotion

A silent trial runs the AI beside the humans without letting it act. It logs
what it would have decided, the humans decide as they always did, and the two
records are compared afterward. The result is the one trust metric that means
anything before an automation touches production: how often it agreed with the
people it wants to replace, on their real work.

This skill scores that log and issues a verdict. It sits between the other two:
msp-ticket-hygiene says whether the data is clean enough to try, and
msp-decision-boundary says which actions are never the automation's to take.
This one says whether the automation has earned the next rung of the ladder,
shadow to gated to autonomous.

| Task | Approach |
|---|---|
| **Score** a shadow log | `python scripts/trial.py shadow-log.json` |
| **Verdict** against a declared bar | `python scripts/trial.py shadow-log.json --criteria criteria.json` |
| **Feed** a report or dashboard | add `--json` |
| **Triage** disagreements | the review queue in the output, rarest confusion first |

> Paths below are relative to this skill's directory.

## The four rules that make the number mean something

The tool enforces the two it can see and prints the two it cannot.

1. **Blinded, or it is worthless.** If the human saw the AI's suggestion
   before deciding, the comparison measures influence, not agreement. The log
   must carry `"blinded_attested": true`; without it, every number prints
   under a bias warning. An approval-gated workflow is not a shadow trial.
2. **Criteria before the run.** The promotion bar lives in a criteria file
   that existed before the data did. Commit it before the first log entry and
   the git timestamp proves nobody moved the goalposts. No criteria file, no
   verdict, exit code 2. Missing keys fail closed.
3. **Agreement is conformity, not correctness.** Human error caps the
   ceiling, and the log records the counterfactual decision, never the
   counterfactual outcome. The report says so on every run, and no edit should
   remove that line.
4. **Kappa's prevalence trap.** Most tickets are routine, so raw agreement
   flatters and chance-adjusted kappa punishes. Both are reported, per class,
   with the prevalence that explains the gap. Reporting only the flattering
   one is how a trial turns into a toy.

## Running it

```
python scripts/trial.py shadow-log.json --criteria criteria.json
python scripts/trial.py shadow-log.json          # metrics only, exit 2
python scripts/trial.py shadow-log.json --json
python scripts/trial.py --self-test
```

Exit codes: 0 promote, 1 do not promote yet, 2 no criteria given so no verdict.
A pipeline can gate a rollout on it directly.

**The shadow log** is JSON, either a bare array of rows or an object that
attests blindness:

```json
{
  "blinded_attested": true,
  "rows": [
    {"id": "T-1041", "ai": "routine", "human": "routine"},
    {"id": "T-1042", "ai": "routine", "human": "security"}
  ]
}
```

Labels are compared case-insensitively. Rows missing either verdict are
dropped and counted in the output.

**The criteria file** declares the bar. All four core keys are required, and a
key you forget is a failed check, not a free pass:

```json
{
  "min_rows": 200,
  "min_raw_agreement": 0.90,
  "min_kappa": 0.70,
  "max_disagreement_rate": 0.10,
  "min_class_recall": 0.80
}
```

`min_class_recall` is optional and applies per class, which is where an
imbalanced log actually fails: 95% raw agreement with 40% recall on the
security class is a do-not-promote, and only the per-class floor catches it.

## Reading the verdict

- **PROMOTE** means every declared check passed on a blinded log. It does not
  mean the automation is correct, it means it conforms to the humans at the
  declared bar. Promotion is one rung: shadow to gated, where Class 2 actions
  still need a named human per msp-decision-boundary.
- **DO NOT PROMOTE YET** names the failing checks. Extend the trial, fix the
  confusions, or settle the policy differences the queue exposes.
- **The review queue is ordered rarest-first**, deliberately. A confusion that
  happened twice is a discovery worth reading tonight; one that happened forty
  times is a policy difference between the AI's instructions and the team's
  practice, to settle in a meeting, not per ticket.

## Gotchas

- **Do not backfill the criteria file.** Writing the bar after seeing the
  score is the exact failure the file exists to prevent. If the bar was never
  declared, the honest output is metrics with no verdict, which is what exit
  code 2 says.
- **A biased log cannot be rescued by a flag.** `blinded_attested` is an
  attestation, not a switch. If dispatchers saw suggestions mid-trial, the
  trial restarts; setting the flag anyway just puts a lie in the audit trail.
- **Raw agreement and kappa disagreeing is not a bug.** It is the prevalence
  trap doing its job. The per-class table shows which rare class is being
  missed while the common class carries the average.
- **One-class logs are legal.** A log where every ticket is routine yields
  kappa 0 with an explanation, not a crash, and it should also prompt a
  question: if no rare cases arrived, the trial has not tested the cases that
  matter, and `min_rows` alone will not catch that.

## Verification

After any edit to `scripts/trial.py`:

```
python scripts/trial.py --self-test
```

The fixture is the prevalence trap itself: 90 routine tickets scored
perfectly, 6 of 10 security tickets missed. Raw agreement says ship it, kappa
and per-class recall say absolutely not, and the test asserts both readings,
plus fail-closed verdicts and kappa's survival on a single-class log.
