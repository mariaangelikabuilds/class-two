---
name: msp-decision-boundary
description: Decide whether a proposed IT or managed-service action may run unattended or requires a named human approver, and cite the framework that decides it. Use whenever someone asks to automate, script, schedule, or "just have Claude do" an operational task, before writing any automation, when reviewing an existing workflow for governance, when answering an auditor or client about what the automation is allowed to do, or any time an action touches admin accounts, production changes, client communication, billing, compliance, or deletion. Do NOT use for classifying support ticket priority or severity, which is a different question.
license: MIT
compatibility: Runs anywhere Python 3.9+ is available. Standard library only, no network access needed.
metadata:
  authorities: ITIL 4 change enablement, PAM and Microsoft PIM guidance, CMMC and NIST SP 800-171, ITIL access management
---

# The Class 1 and Class 2 boundary

Roughly half of AI ticket-deflection projects miss their targets, and the cause
named across independent post-mortems is not the model. It is deploying AI as a
decision-maker before anyone wrote down which actions require a named human.
Where that line was missing, technicians overrode the tool and adoption died.

This skill is that line, written down and executable.

- **Class 1** is routine and reversible. An automation may do it, provided it logs it.
- **Class 2** is irreversible, security-relevant, or carries client-facing financial
  or legal weight. An automation may prepare and propose it. A named human takes it.

| Task | Approach |
|---|---|
| **Classify** one proposed action | `python scripts/classify.py "the action"` |
| **Classify** a batch, or a whole workflow's steps | write them to a JSON array, then `--file` |
| **Design** an automation from scratch | classify every step first, then build only the Class 1 steps unattended |
| **Answer** an auditor or a client | quote the rule id, the authority, and the named approver |

> Paths below are relative to this skill's directory.

## Scripts

| Script | What it does |
|---|---|
| `python scripts/classify.py "action"` | Classifies one action. Exits 1 when a human is required, so a pipeline can stop on it. |
| `python scripts/classify.py --file actions.json` | Classifies a JSON array of actions or `{"action": ...}` objects. |
| `python scripts/classify.py --file actions.json --json` | Same, machine-readable, for feeding another step. |
| `python scripts/classify.py --self-test` | Checks the rule file and the two properties below. Run it after any edit to `assets/rules.json`. |

Run the script rather than reasoning about the rules yourself. The rules live in
`assets/rules.json` and change without this file changing, so a judgement made
from memory will drift from the one the organisation actually agreed to.

## Two properties that make the answer trustworthy

- **It only ever raises.** When an action matches both a Class 1 and a Class 2
  rule, Class 2 wins. "Reset the password" is Class 1; "reset the password on the
  domain admin account" is Class 2, because the privileged-account rule is present
  and nothing is allowed to talk it back down.
- **It fails closed.** An action matching no rule comes back Class 2, marked
  unclassified. An action nobody has ruled on is not thereby safe. The right
  response is to get a human ruling and add it to `assets/rules.json` as a new
  rule, which is how the file grows.

## Using the result

The output carries four things. Use all of them, because the class alone reads
as an opinion:

- **the rule id**, so the decision is traceable to a written rule
- **the authority**, which is the framework that decided it, not this skill
- **the approver**, which is the role that must sign, and
- **automation may**, which is the useful half: what the automation is still
  free to do right up to the boundary.

When reporting a Class 2 verdict, lead with what the automation may still do.
"A technician has to run this, and the automation will write the script, explain
it, dry-run it, and wait" is a design. "Not allowed" is an obstacle.

## Gotchas

- **A routine verb next to a privileged noun is not routine.** Password resets
  are the most automated request in the industry, and the same sentence about a
  domain admin account is a privileged-access event. Classify the whole sentence,
  never the verb.
- **Drafting and sending are different actions.** Reading, triaging, and writing
  a reply are Class 1 all day. The send is Class 2, because that is the moment the
  words become the provider's word. Split them into two steps before classifying.
- **Re-enrolling MFA is not a password reset.** A password reset relies on the
  existing factor to prove identity. Re-enrolling the factor changes the proof
  itself, which is why it sits with access management rather than routine service.
- **Generating a script is not running it.** Model-written code reaching a live
  endpoint with no deterministic check between is the exact failure mode this
  boundary exists to prevent.
- **Compliance attestation can never be delegated.** Under CMMC and NIST SP
  800-171 a person affirms, annually. Assembling the evidence is Class 1 and
  genuinely useful. Signing is not available to an automation at any confidence.

## Verification, required before you rely on an answer

After editing `assets/rules.json`, run:

```
python scripts/classify.py --self-test
```

It checks that every rule carries the fields the output renders, that no Class 2
rule exists without a named approver, that ids are unique, and that the raise-only
and fail-closed properties still hold. A rule file that loads but fails this check
produces confident output with missing fields, which is worse than an error.

If you added a rule, also classify one sentence that should hit it and one that
should not, and stop when both are right.

## Extending the rules

Add a rule when a human ruling has been made that the file does not yet contain.
Each rule needs an `id`, a `title`, a `class`, an `any` list of the vocabulary a
person would actually use, an `authority`, a `citation` explaining why that
authority applies, an `approver` when the class is 2, and `automation_may`.

Write the `any` list the way a service desk writes, not the way a policy is
titled. The vocabulary is matched in order with a small gap allowed, so
"reset password" catches "reset the password" without catching two unrelated
words at opposite ends of a paragraph.

## Cowork and Claude Code

The rules file is stamped into `assets/` when the skill is packaged, so the skill
is self-contained once installed and needs no access to the wider repository. In
Claude Code, running from a checkout, the script falls back to the repository
root copy so a rule edit takes effect without repackaging.
