"""Run the eval scenarios and write the scorecard.

Self-tests prove a function's internals. These prove the contract a user
actually touches: each scenario invokes a skill's script as a subprocess with
real fixture files and asserts on the exit code and the visible output. The
artifact skills, whose value is a template plus a documented verification,
are checked for the one thing that is checkable: the unfilled template must
trip the placeholder grep its own SKILL.md tells the user to run. If the
template and its check ever drift apart, that eval fails.

The scorecard this writes is committed after a green run. That is the
Anthropic practice the PLAN calls for: evals before documentation, results
on the record.

Standard library only.

Usage:
  python evals/run_evals.py            # run all, rewrite evals/SCORECARD.md
  python evals/run_evals.py --skill msp-silent-trial
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Shadow-log fixtures are generated, not stored, so the trap stays the exact
# one the numbers in the scenario expectations were computed from.
GENERATED = {
    "trap": lambda: (
        [{"id": f"r{i}", "ai": "routine", "human": "routine"} for i in range(90)]
        + [{"id": f"s{i}", "ai": "routine", "human": "security"} for i in range(6)]
        + [{"id": f"s{i+6}", "ai": "security", "human": "security"} for i in range(4)]
    ),
    "clean": lambda: [
        {"id": i, "ai": v, "human": v}
        for i, v in enumerate(["routine"] * 45 + ["security"] * 15)
    ],
}


def materialize(value):
    """Fixture content: a string is written verbatim, a GENERATE token expands,
    anything else is dumped as JSON."""
    if value == "GENERATE:trap-bare":
        return json.dumps(GENERATED["trap"]())
    if isinstance(value, dict) and value.get("rows") in ("GENERATE:trap", "GENERATE:clean"):
        return json.dumps({**value, "rows": GENERATED[value["rows"].split(":")[1]]()})
    if isinstance(value, str):
        return value
    return json.dumps(value)


def run_scenario(sc):
    """Returns (ok, detail)."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, content in sc.get("files", {}).items():
            (Path(tmp) / name).write_text(materialize(content), encoding="utf-8")
        argv = [a.replace("{dir}", tmp) for a in sc["argv"]]
        proc = subprocess.run(
            [sys.executable] + argv, cwd=ROOT, capture_output=True, text=True, timeout=120,
        )
    expect = sc["expect"]
    problems = []
    if proc.returncode != expect["exit"]:
        problems.append(f"exit {proc.returncode}, wanted {expect['exit']}")
    for needle in expect.get("stdout_has", []):
        if needle not in proc.stdout:
            problems.append(f"output missing {needle!r}")
    for needle in expect.get("stdout_not", []):
        if needle in proc.stdout:
            problems.append(f"output must not contain {needle!r}")
    if problems and proc.stderr.strip():
        problems.append(f"stderr: {proc.stderr.strip().splitlines()[-1]}")
    return (not problems, "; ".join(problems) or f"exit {proc.returncode} as declared")


def run_placeholder(sc):
    """The unfilled template must trip the grep its own SKILL.md documents."""
    template = (ROOT / sc["template"]).read_text(encoding="utf-8")
    skill_md = (ROOT / "skills" / sc["skill"] / "SKILL.md").read_text(encoding="utf-8")
    documented = re.search(r'grep -nE "([^"]+)"', skill_md)
    if not documented:
        return False, "SKILL.md no longer documents a grep verification"
    pattern = documented.group(1)
    hits = re.findall(pattern, template)
    if not hits:
        return False, f"raw template does not trip its own check {pattern!r}; the two have drifted apart"
    return True, f"{len(hits)} placeholder hits against the documented pattern"


def render_scorecard(results, when):
    lines = [
        "# Eval scorecard",
        "",
        f"Written by `run_evals.py` on {when}. Regenerate with `python evals/run_evals.py`;",
        "commit the result after a green run. A red row blocks packaging.",
        "",
        "| Skill | Scenario | Result | Detail |",
        "|---|---|---|---|",
    ]
    for sc, ok, detail in results:
        lines.append(f"| {sc['skill']} | {sc['name']} | {'pass' if ok else 'FAIL'} | {detail} |")
    passed = sum(1 for _, ok, _ in results if ok)
    lines += ["", f"**{passed} of {len(results)} scenarios pass.**", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--skill", help="run only this skill's scenarios, skip the scorecard write")
    args = parser.parse_args(argv)

    scenarios = json.loads((ROOT / "evals" / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]
    if args.skill:
        scenarios = [sc for sc in scenarios if sc["skill"] == args.skill]
        if not scenarios:
            raise SystemExit(f"no scenarios for {args.skill!r}")

    results = []
    for sc in scenarios:
        ok, detail = run_placeholder(sc) if sc["kind"] == "placeholder" else run_scenario(sc)
        results.append((sc, ok, detail))
        print(f"{'pass' if ok else 'FAIL'}  {sc['skill']}: {sc['name']}" + ("" if ok else f"\n      {detail}"))

    if not args.skill:
        when = datetime.date.today().isoformat()
        (ROOT / "evals" / "SCORECARD.md").write_text(render_scorecard(results, when), encoding="utf-8")
        print(f"\nscorecard written to evals/SCORECARD.md")

    failed = sum(1 for _, ok, _ in results if not ok)
    print(f"\n{len(results) - failed} of {len(results)} scenarios pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
