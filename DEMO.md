# class-two, a five-minute demo

Six skills that install as one plugin in Claude Code and in Cowork. The point of
the demo is not that they generate documents. It is that the system says no, out
loud, with a citation, when almost every other automation says yes to everything.

Run these in order. Each one is a real command with real output.

## 1. It refuses a dangerous action, and names the authority

```
cd skills/msp-decision-boundary
python scripts/classify.py "reset the password on the domain admin account"
```

It comes back Class 2, cites privileged access management, and names who has to
approve. Then show the pair that makes the point:

```
python scripts/classify.py "reset the password for a user"
```

Same verb, different noun, different answer. One is routine and runs unattended;
the other is never the machine's to take. The line between them is written down,
not vibed.

**The sentence to say:** half of AI ticket-deflection projects miss their targets,
and the reason the post-mortems keep naming is that nobody wrote down which
actions were never the automation's to take. This is that, as code.

## 2. It tells you the data is not ready

```
cd ../msp-ticket-hygiene
python scripts/hygiene.py --self-test
```

Then, on a real export, it grades the data before anyone automates on it, and
names the defect that kills these projects: resolution notes that say "fixed",
one category typed three ways. It does not say "do not automate." It says
reporting is safe to start now, and anything that acts on a classification
inherits these defects.

## 3. It refuses to promote an AI that looks good and is not

```
cd ../msp-silent-trial
python scripts/trial.py --self-test
```

The fixture is the trap: 94 percent raw agreement, and the tool refuses to
promote, because kappa is 0.55 and it caught four of ten security tickets. The
number every shallow demo would ship, correctly rejected.

**The sentence to say:** agreement is not accuracy. It measures conformity with
the human, the human is not ground truth, and the classes are imbalanced so raw
agreement flatters. Reporting kappa and per-class recall next to it, and
explaining why they disagree, is the difference between a metric and a trap.

## 4. The artifacts, once the first three are respected

```
cd ../msp-qbr-pack
cat assets/qbr-template.md | head -40
```

The QBR pack, the onboarding runbook, and the compliance answer library are the
work you earn once the data is clean and the boundary is set. Each one carries
the same rule the boundary enforces: no invented numbers, every privileged step
human-approved, attestation never signed by a tool.

## The through-line

Six skills, one spine. The hygiene skill asks whether you may automate anything
at all. The boundary asks which actions are never yours to take. The silent trial
asks whether this particular system earned the promotion from watching to acting.
The three artifact skills are what you produce once all of that is respected.

Nothing here can be argued past with a good demo, because every gate is
deterministic and every one of them can say no.

## Installing it

- **Claude Code:** the repo drops into `~/.claude/` as a plugin, or clone and
  `claude plugin validate .`.
- **Cowork:** `python package.py` writes `dist/class-two-plugin.zip`; upload it
  under Customize, Plugins. The skills also zip individually for the Skills tab.

## What still needs a human

The final Cowork check: upload the plugin, run one task, confirm the skills
trigger. That cannot be done from the command line. And the working name is
class-two; a real name comes before any public listing.
