# class-two

Six Claude skills for running a managed service provider's internal operations,
built around one idea: an automation may do the routine, reversible work, and a
named human must approve anything irreversible, security-relevant, or
client-facing. That second category is a Class 2 action, which is where the name
comes from. Working name; a real one comes before any public listing.

Installs as one plugin in Claude Code and in Cowork.

## Why it exists

A sweep of MSP operations in August 2026 turned up two facts. Roughly half of AI
ticket-deflection projects miss their targets, and the cause named across
independent post-mortems is not the model. It is dirty data, and deploying AI as
a decision-maker before anyone defined which actions require a named human. The
same sweep found no MSP-specific Claude skill published anywhere.

So this is not six utilities. It is one governed system with a spine.

| Skill | The question it answers |
|---|---|
| **msp-ticket-hygiene** | Is the data clean enough to automate on at all? |
| **msp-decision-boundary** | Which actions are never the automation's to take? |
| **msp-silent-trial** | Has this system earned the promotion from watching to acting? |
| **msp-qbr-pack** | (artifact) the quarterly business review, from real data |
| **msp-onboarding-runbook** | (artifact) the client onboarding playbook, with a Day Zero baseline |
| **msp-compliance-answers** | (artifact) the reusable security-questionnaire library |

The first three are gates. The last three are the work you earn once the gates
are respected. Every one of them can say no, and none can be argued past with a
good demo, because the gates are deterministic.

## The one rule that makes it a system

`rules.json` at the repo root is the single source of truth for action
classification: thirteen rules mapping the vocabulary a service desk actually
uses to Class 1 or Class 2, each with the authority behind it (ITIL change
enablement, privileged access management, CMMC and NIST 800-171, ITIL access
management). Skills are isolated once uploaded, so the rule table cannot be shared
by reference; `package.py` stamps a copy into every skill that consults it at
package time. One source in git, duplicated only at build.

## The three deterministic gates

- **msp-decision-boundary** classifies an action and refuses Class 2 without a
  named approver. It only ever raises a class, never lowers one, and an action it
  has never seen comes back Class 2, unclassified, because fail-closed is the only
  safe default for the thing deciding whether a human is required.
- **msp-ticket-hygiene** grades a PSA export before anyone builds on it, and names
  the defects the post-mortems describe: empty resolution notes, categories typed
  three ways, missing baselines.
- **msp-silent-trial** scores a blinded shadow run against the human record, and
  enforces the four rules that make an agreement number mean something: blinded or
  it is worthless, criteria declared before the run, agreement is conformity not
  correctness, and both raw agreement and chance-adjusted kappa reported so the
  prevalence trap cannot hide a system that misses the cases that matter.

Each ships a standard-library Python script with an assert self-test, so there is
no install step during a demo and the checks prove themselves after any edit.

## Install

**Claude Code:** clone into a plugin directory and `claude plugin validate .`, or
drop the skills into `~/.claude/skills/`.

**Cowork:** `python package.py` writes `dist/class-two-plugin.zip`; upload it under
Customize, Plugins. Each skill also zips individually for the Skills tab.

Skills use only the six portable frontmatter fields, so the same files work in
Claude Code and in a claude.ai or Cowork upload. `package.py --check` enforces
that before it will build.

## Verify

```
python skills/msp-decision-boundary/scripts/classify.py --self-test
python skills/msp-ticket-hygiene/scripts/hygiene.py --self-test
python skills/msp-silent-trial/scripts/trial.py --self-test
python package.py --check
```

See `DEMO.md` for the five-minute walkthrough.

## License

MIT
