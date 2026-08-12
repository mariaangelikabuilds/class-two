---
name: msp-compliance-answers
description: Maintain a reusable answer library for security compliance questionnaires (SOC 2, CAIQ, SIG) and answer new questionnaires from it, flagging staleness for human re-certification. Use when responding to a vendor security questionnaire, filling a CAIQ or SIG, building or updating a trust pack, or when a compliance answer needs review. Attestation and any claim of compliance stay human-affirmed; this skill drafts and flags, it never signs.
license: MIT
compatibility: Works from the bundled answer-library template. No script required.
metadata:
  structure: trust pack plus reusable answer library, the 2026 practitioner pattern
---

# The compliance answer library

Security questionnaires (SOC 2, CAIQ, SIG) arrive per deal and mostly repeat.
Practitioners answer them not as one-off documents but as a reusable library plus
a trust pack, because 70 to 90 percent of any questionnaire is the same questions
answered before. This maintains that library and answers new questionnaires from
it, and it treats staleness as the real failure mode, not a missing answer.

The rule that cannot bend: **attestation is human-affirmed, always.** This skill
drafts answers, reuses approved ones, and flags what is stale. It never signs a
questionnaire and never states that the organization is compliant. Under SOC 2
and CMMC that affirmation is a named person's act with legal weight, a Class 2
action per the msp-decision-boundary skill. The library speeds the drafting; a
human still affirms the truth.

## How to use this skill

1. **Answer from the library first.** For each incoming question, find the
   canonical question it matches in `assets/answer-library.md` and reuse the
   approved answer. Reuse is the whole point.
2. **Draft only the genuinely new questions**, and mark them as needing human
   review before they go out. A new answer is a draft until a person approves it.
3. **Check the freshness date on every reused answer.** An answer past its
   review date is flagged for re-certification, not reused silently. A stale
   answer stated as current is how a questionnaire becomes a false attestation.
4. **Handle a gap honestly.** When the true answer is No, say No, name the
   compensating control, give a remediation date if there is one, and offer a
   call. A dressed-up No is the answer that gets found in the audit.

## The answer-library record

Each entry in the library carries the fields that make reuse safe, in the
template:

- **canonical question**, the pattern this answer covers
- **short answer**, yes / no / n/a
- **long answer**, one to four sentences
- **evidence link**, the policy, control, or artifact that backs it
- **owner**, the named person accountable for keeping it true
- **last reviewed**, the date, which drives the staleness flag
- **frameworks**, the tags (SOC 2 control, CAIQ id, SIG domain) it maps to

An answer without an owner and a review date is not reusable, because nobody is
responsible for whether it is still true.

## The trust pack

The library answers questions; the trust pack is what you send alongside. It
holds the SOC 2 Type II report (or a Type I plus readiness letter), an ISO 27001
certificate if held, a pre-filled CAIQ, a SIG Lite kept current quarterly, and a
penetration test executive summary from the last twelve months. The template
lists it as a checklist so nothing ships missing.

## Gotchas

- **Staleness is the failure mode, not absence.** A missing answer is obvious and
  gets written. A reused answer that quietly went out of date is the one that
  turns into a false statement. Every reuse checks the date.
- **A No with a compensating control is a strong answer.** Buyers expect gaps.
  What loses trust is a stretched Yes that the audit later contradicts. Answer
  the gap directly and show what covers it.
- **Do not let the skill state compliance.** "We are SOC 2 compliant" is an
  affirmation a person makes, not a sentence a tool writes. The skill provides the
  evidence and the drafted answers; the affirmation is signed by a named human.
- **Quarterly currency is a real cadence, not a slogan.** SIG Lite is kept current
  quarterly. An answer library with no review rhythm decays into the thing it was
  built to prevent.

## Verifying a response

Before a questionnaire goes out, confirm no reused answer is stale and no new
answer skipped review:

```
grep -nE "\[STALE|\[DRAFT, needs review|\[MISSING" the-filled-questionnaire.md
```

Anything returned is an answer that is out of date, unreviewed, or absent. None
of those should leave the building on a document a buyer treats as an attestation.
