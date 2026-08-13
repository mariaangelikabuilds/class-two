# Eval scorecard

Written by `run_evals.py` on 2026-08-13. Regenerate with `python evals/run_evals.py`;
commit the result after a green run. A red row blocks packaging.

| Skill | Scenario | Result | Detail |
|---|---|---|---|
| msp-decision-boundary | class 2 beats class 1 on the same sentence | pass | exit 1 as declared |
| msp-decision-boundary | routine triage runs unattended | pass | exit 0 as declared |
| msp-decision-boundary | unmatched action fails closed | pass | exit 1 as declared |
| msp-decision-boundary | one class 2 action in a batch stops the pipeline | pass | exit 1 as declared |
| msp-ticket-hygiene | clean export grades A and passes the gate | pass | exit 0 as declared |
| msp-ticket-hygiene | dirty export fails the default gate with named defects | pass | exit 1 as declared |
| msp-ticket-hygiene | the gate is configurable, not hardcoded | pass | exit 0 as declared |
| msp-ticket-hygiene | json export is accepted without renaming columns | pass | exit 0 as declared |
| msp-silent-trial | the prevalence trap does not promote | pass | exit 1 as declared |
| msp-silent-trial | genuinely good agreement promotes | pass | exit 0 as declared |
| msp-silent-trial | no criteria file means no verdict, and the bar cannot be set after the score | pass | exit 2 as declared |
| msp-silent-trial | a log that does not attest blindness prints the bias warning | pass | exit 2 as declared |
| msp-qbr-pack | unfilled template trips the documented placeholder check | pass | 1 placeholder hits against the documented pattern |
| msp-onboarding-runbook | unfilled template trips the documented placeholder check | pass | 7 placeholder hits against the documented pattern |
| msp-compliance-answers | unfilled library trips the documented placeholder check | pass | 1 placeholder hits against the documented pattern |
| packaging | every skill honors the six-field frontmatter and folder naming contract | pass | exit 0 as declared |

**16 of 16 scenarios pass.**
