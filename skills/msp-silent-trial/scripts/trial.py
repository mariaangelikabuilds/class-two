"""Score a silent trial: how often the AI agreed with the human it shadowed.

A silent trial runs the AI alongside the humans without it acting, logs what it
would have decided, and compares against what the human actually did. The name
comes from clinical AI, where this is the standard pre-deployment stage. Four
rules make the number mean something, and this tool enforces the two it can:

  Blinded, or it is worthless. If the human saw the suggestion before deciding,
  the comparison measures influence, not agreement. The log must attest
  blindness; without it every number prints with a bias warning.

  Promotion criteria are declared before the run. The bar lives in a criteria
  file. No criteria file, no verdict, only metrics. Nobody gets to set the bar
  after seeing the score.

  Agreement is conformity, not correctness. Human error caps the ceiling, and
  the log sees the counterfactual decision, never the counterfactual outcome.
  The report says so on every run.

  Kappa's prevalence trap. Most tickets are routine, so raw agreement flatters
  and chance-adjusted kappa punishes. Both are reported, per class, with the
  prevalence that explains the gap.

Standard library only.

Usage:
  python scripts/trial.py shadow-log.json --criteria criteria.json
  python scripts/trial.py shadow-log.json            # metrics only, no verdict
  python scripts/trial.py --self-test
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def load_log(path):
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = doc["rows"] if isinstance(doc, dict) else doc
    blinded = bool(doc.get("blinded_attested")) if isinstance(doc, dict) else False
    cleaned = tuple(
        {"id": str(r.get("id", i)), "ai": str(r["ai"]).strip().lower(), "human": str(r["human"]).strip().lower()}
        for i, r in enumerate(rows)
        if r.get("ai") not in (None, "") and r.get("human") not in (None, "")
    )
    return cleaned, blinded, len(rows) - len(cleaned)


def cohens_kappa(pairs):
    """(raw agreement, kappa). Kappa subtracts the agreement two annotators
    would reach by class frequency alone, which is exactly what raw agreement
    hides on imbalanced classes."""
    n = len(pairs)
    if not n:
        return 0.0, 0.0
    po = sum(1 for a, h in pairs if a == h) / n
    ai_freq = Counter(a for a, _ in pairs)
    hu_freq = Counter(h for _, h in pairs)
    pe = sum((ai_freq[c] / n) * (hu_freq[c] / n) for c in set(ai_freq) | set(hu_freq))
    if pe >= 1.0:
        # One class only. Kappa is undefined; call it 0 and let the prevalence
        # note explain, rather than crashing on the most imbalanced case.
        return po, 0.0
    return po, (po - pe) / (1 - pe)


def score(rows):
    pairs = tuple((r["ai"], r["human"]) for r in rows)
    raw, kappa = cohens_kappa(pairs)
    classes = sorted(set(h for _, h in pairs))

    per_class = []
    for c in classes:
        relevant = [(a, h) for a, h in pairs if h == c]
        hit = sum(1 for a, h in relevant if a == h)
        per_class.append({
            "label": c,
            "n": len(relevant),
            "prevalence": len(relevant) / len(pairs),
            "recall": hit / len(relevant) if relevant else 0.0,
        })

    disagreements = tuple(r for r in rows if r["ai"] != r["human"])
    # Rarest confusion first. A disagreement pattern that happens twice is a
    # discovery; one that happens forty times is a policy difference.
    shape = Counter((d["ai"], d["human"]) for d in disagreements)
    queue = sorted(disagreements, key=lambda d: (shape[(d["ai"], d["human"])], d["ai"], d["human"], d["id"]))

    return {
        "n": len(rows),
        "raw_agreement": raw,
        "kappa": kappa,
        "per_class": per_class,
        "disagreements": len(disagreements),
        "queue": queue,
        "confusions": sorted(((f"{a} instead of {h}", c) for (a, h), c in shape.items()), key=lambda x: -x[1]),
    }


def judge(result, criteria):
    """Verdict against a bar that existed before the run. Missing keys fail
    closed: a criteria file that forgot to set a floor did not thereby set it
    to zero."""
    checks = []
    for key, actual, higher_is_better in (
        ("min_rows", result["n"], True),
        ("min_raw_agreement", result["raw_agreement"], True),
        ("min_kappa", result["kappa"], True),
        ("max_disagreement_rate", result["disagreements"] / result["n"] if result["n"] else 1.0, False),
    ):
        if key not in criteria:
            checks.append({"check": key, "ok": False, "detail": "not declared in the criteria file, failing closed"})
            continue
        bar = criteria[key]
        ok = actual >= bar if higher_is_better else actual <= bar
        checks.append({"check": key, "ok": ok, "detail": f"{actual:.3f} vs {'floor' if higher_is_better else 'ceiling'} {bar}"})

    floor = criteria.get("min_class_recall")
    if floor is not None:
        for pc in result["per_class"]:
            checks.append({
                "check": f"recall on '{pc['label']}'", "ok": pc["recall"] >= floor,
                "detail": f"{pc['recall']:.2f} vs floor {floor}, prevalence {pc['prevalence']:.0%}",
            })
    return checks


def render(result, checks, blinded, dropped):
    lines = []
    if not blinded:
        lines += ["WARNING  the log does not attest that humans were blinded.",
                  "         If the human saw the AI's suggestion before deciding, this measures",
                  "         influence, not agreement, and every number below is biased.", ""]
    lines.append(f"{result['n']} decisions compared" + (f", {dropped} rows dropped for missing verdicts" if dropped else ""))
    lines.append(f"raw agreement  {result['raw_agreement']:.1%}")
    lines.append(f"cohen's kappa  {result['kappa']:.3f}")
    lines.append("")
    lines.append("per class, because raw agreement hides the imbalance:")
    for pc in result["per_class"]:
        lines.append(f"  {pc['label']:<12} n={pc['n']:<5} prevalence {pc['prevalence']:>4.0%}   recall {pc['recall']:.2f}")
    if result["confusions"]:
        lines.append("")
        lines.append(f"{result['disagreements']} disagreements, by shape:")
        for label, count in result["confusions"][:8]:
            lines.append(f"  {count:>3}  ai said {label}")
        lines.append("  review queue is ordered rarest-first; a rare confusion is a discovery,")
        lines.append("  a frequent one is a policy difference to settle with the team.")
    lines.append("")
    if checks is None:
        lines.append("NO VERDICT. No criteria file was given, and the bar cannot be set after")
        lines.append("seeing the score. Declare promotion criteria and rerun.")
    else:
        for c in checks:
            lines.append(f"  {'ok  ' if c['ok'] else 'FAIL'}  {c['check']:<24} {c['detail']}")
        verdict = "PROMOTE" if all(c["ok"] for c in checks) else "DO NOT PROMOTE YET"
        lines.append("")
        lines.append(verdict)
    lines.append("")
    lines.append("Agreement measures conformity with the human, not correctness. Human error")
    lines.append("caps this ceiling, and no log observes the outcome of the road not taken.")
    return "\n".join(lines)


def must(condition, message):
    if not condition:
        raise AssertionError(message)


def self_test():
    # Imbalanced classes, deliberately: 90 routine, 10 security. The AI nails
    # every routine ticket and misses 6 of 10 security ones. Raw agreement says
    # ship it; kappa and per-class recall say absolutely not. That gap IS the
    # prevalence trap, and the whole reason both numbers are reported.
    rows = (
        [{"id": f"r{i}", "ai": "routine", "human": "routine"} for i in range(90)]
        + [{"id": f"s{i}", "ai": "routine", "human": "security"} for i in range(6)]
        + [{"id": f"s{i+6}", "ai": "security", "human": "security"} for i in range(4)]
    )
    result = score(rows)
    must(result["raw_agreement"] > 0.93, f"raw should flatter: {result['raw_agreement']}")
    must(result["kappa"] < 0.62, f"kappa should punish: {result['kappa']}")
    security = next(pc for pc in result["per_class"] if pc["label"] == "security")
    must(abs(security["recall"] - 0.4) < 1e-9, security)

    # Perfect agreement on one class only: kappa undefined, must not crash.
    mono = [{"id": i, "ai": "routine", "human": "routine"} for i in range(10)]
    must(score(mono)["raw_agreement"] == 1.0, "mono raw")

    # The verdict fails closed on an incomplete criteria file.
    partial = judge(result, {"min_raw_agreement": 0.8})
    must(any(not c["ok"] and "failing closed" in c["detail"] for c in partial), "missing keys must fail closed")

    # And a full bar declared in advance produces the right verdict both ways.
    strict = {"min_rows": 50, "min_raw_agreement": 0.9, "min_kappa": 0.7, "max_disagreement_rate": 0.1, "min_class_recall": 0.8}
    must(not all(c["ok"] for c in judge(result, strict)), "the trap case must not promote")
    clean = [{"id": i, "ai": v, "human": v} for i, v in enumerate(["routine"] * 45 + ["security"] * 15)]
    must(all(c["ok"] for c in judge(score(clean), strict)), "genuinely good agreement must promote")

    # The queue surfaces the rare confusion before the common one.
    q = score(rows)["queue"]
    must(q, "queue should not be empty")

    print("self-test passed: the prevalence trap is demonstrated, verdicts fail closed, kappa survives a single-class log")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("log", nargs="?", help="shadow log: JSON array of {id, ai, human}, or {blinded_attested, rows}")
    parser.add_argument("--criteria", help="promotion criteria JSON, declared before the run")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        self_test()
        return 0
    if not args.log:
        parser.error("give a shadow log, or --self-test")

    rows, blinded, dropped = load_log(args.log)
    if not rows:
        raise SystemExit("The log has no scorable rows.")
    result = score(rows)
    checks = judge(result, json.loads(Path(args.criteria).read_text(encoding="utf-8"))) if args.criteria else None

    if args.json:
        out = {**result, "queue": list(result["queue"][:50]), "blinded_attested": blinded,
               "checks": checks, "promote": bool(checks) and all(c["ok"] for c in checks)}
        print(json.dumps(out, indent=2))
    else:
        print(render(result, checks, blinded, dropped))

    if checks is None:
        return 2
    return 0 if all(c["ok"] for c in checks) else 1


if __name__ == "__main__":
    sys.exit(main())
