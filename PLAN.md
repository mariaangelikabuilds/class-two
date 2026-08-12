# class-two

Working name, chosen for the idea the kit is built around: a Class 2 action is
one that is irreversible, security-relevant, or carries client-facing financial
or legal weight, and it always needs a named human. Run the name-hunter pass
before anything is published.

## What this is

Five Claude Skills for the internal operations of a managed service provider,
authored to the portable six-field spec so the same files work in Claude Code
from `~/.claude/skills/` and upload to Claude Desktop and Cowork as a zip.

## Why these five

A Perplexity sweep of MSP operations on 2026-08-11 (saved at
`Obsidian/03-resources/msp-operations-and-ai-research-2026-08-11.md`) found two
things worth building against.

The first is that the failure mode is known and specific. Roughly half of AI
ticket-deflection projects in 2025 missed their targets, and the cause named
across independent sources is not the model. It is dirty PSA data, and deploying
AI as a decision-maker before anyone defined which actions require a named human.
Where that boundary was missing, technicians overrode the tool and adoption died.

The second is that no MSP-specific published Claude Skill was found as of August
2026. Not triage, not QBR, not onboarding, not compliance.

So the kit is not five utilities. It is one governed system with a spine:

- **msp-ticket-hygiene** answers "are you ready to automate anything at all."
- **msp-decision-boundary** answers "which of these actions is never yours to take."
- **msp-silent-trial** answers "has the automation earned the next rung," scoring
  a shadow run against the human record and gating promotion on criteria that
  were declared before the run. Added 2026-08-12 after the shadow-mode research
  sweep found no published tool that measures AI-vs-human agreement.
- **msp-qbr-pack**, **msp-onboarding-runbook**, **msp-compliance-answers** are the
  artifacts you earn once the first two are respected.

## The one rule that makes it a system

`rules.json` at the repo root is the single source of truth for action
classification. Every skill consults it. QBR roadmap items carry a class tag.
Onboarding phases mark which steps need a named approver. Compliance answers flag
attestation as never-automatable.

Skills are isolated once uploaded, so cross-skill file references do not exist.
The packaging script stamps a copy of `rules.json` into each skill that needs it
at zip time. One source in git, duplicated only at build.

## Build order

Deterministic first, prose last. The reasoning is that a skill whose value is
prose is a prompt, and a skill whose value is a checked artifact is a tool.

1. `rules.json` plus a pure-stdlib classifier with a self-test.
2. The hygiene linter, same shape.
3. Eval scenarios as data, three or more per skill, written before documentation
   because that is Anthropic's own published practice and because a skill written
   to pass its own evals is shorter than one written to sound complete.
4. SKILL.md prose, structured after Anthropic's published skills.
5. Packaging and validation.
6. DEMO.md and the Cowork project instructions.

## Hard constraints

- Six frontmatter fields only: `name`, `description`, `license`, `compatibility`,
  `metadata`, `allowed-tools`. A seventh is a hard upload failure, not a warning.
- Folder name must equal the `name` field.
- Scripts are Python standard library only. No pip install on screen during a
  demo, and no dependency on the container's network settings.
- Forward slashes in every path reference.
- References one level deep from SKILL.md.
- Nothing claims to be the first MSP skill. The honest phrasing is that no
  published MSP-specific skill was found as of August 2026.

## Open, not done

- Agents in Cowork: unresolved at time of writing. If agents turn out to be
  Claude Code only, say so plainly and split the story. Skills run everywhere,
  agents are the Claude Code half.
- Final Cowork verification needs Angel's hands: upload one zip through
  Customize then Skills, run one task, confirm. That step cannot be done for her.
- CI comes after a green local run, never before. A workflow file that has never
  executed is not a claim.
