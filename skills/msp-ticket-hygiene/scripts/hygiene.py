"""Audit a PSA ticket export for the defects that make AI automation fail.

Roughly half of AI ticket-deflection projects miss their targets, and the cause
named across independent post-mortems is not the model. It is the data: blank or
meaningless resolution notes, categories that disagree with themselves, and
asset records nobody has touched in a year.

This reads an export and answers one question before anyone builds anything:
is this data good enough to automate on yet.

Standard library only. Accepts CSV or a JSON array.

Usage:
  python scripts/hygiene.py tickets.csv
  python scripts/hygiene.py tickets.json --json
  python scripts/hygiene.py tickets.csv --min-grade B
  python scripts/hygiene.py --self-test
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

# Notes that pass a "field is not empty" check and carry no information. These
# are the literal strings that show up in real exports.
EMPTY_NOTES = frozenset(
    "fixed done resolved complete completed closed ok okay na n/a none null "
    "user error no issue sorted handled finished test asdf . -".split()
)
MIN_NOTE_WORDS = 4

FIELDS = {
    "id": ("id", "ticket", "ticket_id", "number", "ticketnumber"),
    "category": ("category", "type", "issue_type", "subtype", "classification"),
    "resolution": ("resolution", "resolution_notes", "notes", "close_notes", "summary"),
    "time": ("time_spent", "hours", "duration", "time"),
    "asset": ("asset", "device", "configuration_item", "ci", "hostname"),
}


def pick(row, names):
    """First matching column, compared loosely so exports do not need renaming."""
    normalised = {re.sub(r"[^a-z]", "", k.lower()): v for k, v in row.items() if k}
    for name in names:
        key = re.sub(r"[^a-z]", "", name)
        if key in normalised:
            return str(normalised[key] or "").strip()
    return ""


def load(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    if text.lstrip().startswith("["):
        return tuple(json.loads(text))
    return tuple(csv.DictReader(text.splitlines()))


def is_empty_note(note):
    words = note.lower().strip().split()
    if not words:
        return True
    if " ".join(words).strip(".- ") in EMPTY_NOTES:
        return True
    return len(words) < MIN_NOTE_WORDS


def canon(label):
    """Collapse the differences that make two categories the same category."""
    return re.sub(r"[^a-z0-9]", "", label.lower())


def audit(rows):
    """Return findings. Pure: takes rows, returns a new dict."""
    total = len(rows)
    if not total:
        raise SystemExit("The export has no rows.")

    notes = [pick(r, FIELDS["resolution"]) for r in rows]
    cats = [pick(r, FIELDS["category"]) for r in rows]
    times = [pick(r, FIELDS["time"]) for r in rows]
    assets = [pick(r, FIELDS["asset"]) for r in rows]

    empty_notes = [i for i, n in enumerate(notes) if is_empty_note(n)]
    missing_cat = [i for i, c in enumerate(cats) if not c.strip()]
    missing_time = [i for i, t in enumerate(times) if not t.strip() or t.strip() in {"0", "0.0"}]

    # Two labels that canonicalise the same are one category typed two ways.
    groups = {}
    for label in (c for c in cats if c.strip()):
        groups.setdefault(canon(label), set()).add(label)
    collisions = {k: sorted(v) for k, v in groups.items() if len(v) > 1}

    counts = Counter(c for c in cats if c.strip())
    singletons = sorted(label for label, n in counts.items() if n == 1)

    findings = (
        {
            "check": "resolution notes carry no information",
            "hit": len(empty_notes),
            "rate": len(empty_notes) / total,
            "limit": 0.10,
            "why": "This is the single most cited reason AI automation fails on MSP data. A model cannot learn a resolution pattern from the word 'fixed'.",
            "fix": "Require a resolution note of at least a sentence before a ticket can close, then re-export.",
            "rows": empty_notes[:10],
        },
        {
            "check": "the same category typed more than one way",
            "hit": sum(len(v) for v in collisions.values()),
            "rate": (sum(len(v) for v in collisions.values()) / max(len(counts), 1)),
            "limit": 0.05,
            "why": "Every spelling splits the training signal and every report undercounts. Routing rules built on one spelling silently miss the other.",
            "fix": "Merge to one label per concept in the PSA, then make the field a picklist so it cannot drift again.",
            "rows": [", ".join(v) for v in list(collisions.values())[:10]],
        },
        {
            "check": "categories used exactly once",
            "hit": len(singletons),
            "rate": len(singletons) / max(len(counts), 1),
            "limit": 0.30,
            "why": "A category with one ticket is a free-text field wearing a picklist's clothes. It cannot support routing and it inflates the taxonomy.",
            "fix": "Fold single-use categories into their nearest real one, or accept them as a documented long tail.",
            "rows": singletons[:10],
        },
        {
            "check": "tickets with no category",
            "hit": len(missing_cat),
            "rate": len(missing_cat) / total,
            "limit": 0.02,
            "why": "An uncategorised ticket cannot be routed, counted, or used as an example. It is invisible to everything downstream.",
            "fix": "Make category required at close, and backfill the uncategorised set before measuring anything.",
            "rows": missing_cat[:10],
        },
        {
            "check": "tickets with no time recorded",
            "hit": len(missing_time),
            "rate": len(missing_time) / total,
            "limit": 0.15,
            "why": "Without time entries there is no baseline, so no automation can be shown to have saved anything. This is what makes the first QBR unprovable.",
            "fix": "Capture the Day Zero baseline before the first automation goes live, not after.",
            "rows": missing_time[:10],
        },
        {
            "check": "tickets with no asset linked",
            "hit": len([i for i, a in enumerate(assets) if not a.strip()]),
            "rate": len([a for a in assets if not a.strip()]) / total,
            "limit": 0.25,
            "why": "Asset linkage is what lets an automation pull device context instead of asking the user for it.",
            "fix": "Link at close from the RMM record, and reconcile the asset list against what is actually reporting in.",
            "rows": [],
        },
    )

    failed = tuple(f for f in findings if f["rate"] > f["limit"])
    return {
        "total": total,
        "findings": findings,
        "failed": failed,
        "grade": grade_for(failed, findings),
        "ready": not failed,
    }


def grade_for(failed, findings):
    """A letter, so the answer survives being repeated in a meeting."""
    if not failed:
        return "A"
    worst = max(f["rate"] / f["limit"] for f in failed)
    if len(failed) == 1 and worst < 2:
        return "B"
    if len(failed) <= 2 and worst < 3:
        return "C"
    if len(failed) <= 3:
        return "D"
    return "F"


def render(result):
    lines = [
        f"{result['total']} tickets audited",
        f"grade {result['grade']}, " + ("ready to automate on" if result["ready"] else "not ready to automate on"),
        "",
    ]
    for f in result["findings"]:
        mark = "FAIL" if f in result["failed"] else "ok  "
        lines.append(f"{mark}  {f['check']}: {f['hit']} ({f['rate']:.0%}, limit {f['limit']:.0%})")
        if f in result["failed"]:
            lines.append(f"        why  {f['why']}")
            lines.append(f"        fix  {f['fix']}")
            if f["rows"]:
                shown = ", ".join(str(r) for r in f["rows"][:5])
                lines.append(f"        e.g. {shown}")
    if not result["ready"]:
        lines += ["", "Fix the failures above before building automation on this data.",
                  "Reporting and drafting are safe to start now. Anything that acts on a",
                  "classification will inherit these defects."]
    return "\n".join(lines)


def self_test():
    clean = [
        {"id": f"T-{i}", "category": "Password reset", "resolution": "Verified identity by MFA push and reset the account password.",
         "time_spent": "0.25", "asset": f"WS-{i}"}
        for i in range(20)
    ]
    result = audit(clean)
    assert result["ready"], result["failed"]
    assert result["grade"] == "A", result["grade"]

    dirty = list(clean) + [
        {"id": "T-90", "category": "password reset", "resolution": "fixed", "time_spent": "", "asset": ""},
        {"id": "T-91", "category": "Password Reset", "resolution": "done", "time_spent": "0", "asset": ""},
        {"id": "T-92", "category": "", "resolution": "n/a", "time_spent": "", "asset": ""},
        {"id": "T-93", "category": "Weird One Off", "resolution": ".", "time_spent": "", "asset": ""},
    ]
    bad = audit(dirty)
    assert not bad["ready"], "dirty data passed"
    checks = {f["check"]: f for f in bad["failed"]}
    assert any("no information" in c for c in checks), checks.keys()
    assert any("more than one way" in c for c in checks), checks.keys()
    assert bad["grade"] in ("C", "D", "F"), bad["grade"]

    # Casing and punctuation are the same category, not three.
    assert is_empty_note("fixed") and is_empty_note("N/A") and is_empty_note("")
    assert not is_empty_note("Replaced the failed SSD and restored from the nightly backup.")
    assert canon("Password reset") == canon("password  RESET") == canon("Password-Reset")

    # A loose header should not defeat the reader.
    assert pick({"Resolution Notes": "x"}, FIELDS["resolution"]) == "x"
    assert pick({"ticket_id": "T-1"}, FIELDS["id"]) == "T-1"

    print("self-test passed: clean data grades A, seeded defects are all caught")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("export", nargs="?", help="CSV or JSON ticket export")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--min-grade", default="B", help="grade at or above which this exits 0")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        self_test()
        return 0
    if not args.export:
        parser.error("give an export path, or --self-test")

    result = audit(load(args.export))
    if args.json:
        printable = {**result, "failed": [f["check"] for f in result["failed"]]}
        print(json.dumps(printable, indent=2))
    else:
        print(render(result))

    # A through F compare alphabetically in the same order they rank, so the
    # string comparison is the grade comparison.
    return 0 if result["grade"] <= args.min_grade.upper() else 1


if __name__ == "__main__":
    sys.exit(main())
