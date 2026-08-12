"""Package class-two into per-skill zips and a plugin zip for distribution.

Skills are isolated once uploaded, so the rules table cannot be shared by
reference. It is the single source of truth in git at the repo root, and this
stamps a fresh copy into every skill that consults it at package time. One
source, duplicated only here.

  python package.py            build dist/
  python package.py --check    verify without writing zips
"""
import json, shutil, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
RULES = ROOT / "rules.json"

# Skills whose scripts read the rules table. They get a stamped assets/rules.json.
RULES_CONSUMERS = {"msp-decision-boundary"}

# The six portable frontmatter keys. A seventh is a hard upload failure on
# claude.ai and Cowork, not a warning, so packaging refuses to ship one.
ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def frontmatter_keys(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise SystemExit(f"{skill_md} has no frontmatter")
    block = text.split("---", 2)[1]
    return [line.split(":", 1)[0].strip() for line in block.splitlines()
            if line.strip() and not line.startswith((" ", "\t")) and ":" in line]


def check():
    problems = []
    skills = sorted((ROOT / "skills").iterdir())
    for skill in skills:
        md = skill / "SKILL.md"
        if not md.exists():
            problems.append(f"{skill.name}: no SKILL.md")
            continue
        keys = frontmatter_keys(md)
        extra = set(keys) - ALLOWED_FRONTMATTER
        if extra:
            problems.append(f"{skill.name}: unsupported frontmatter {sorted(extra)} (hard upload failure)")
        # Folder name must equal the name field.
        name_line = next((l for l in md.read_text(encoding="utf-8").splitlines() if l.startswith("name:")), "")
        declared = name_line.split(":", 1)[1].strip() if name_line else ""
        if declared != skill.name:
            problems.append(f"{skill.name}: name field is '{declared}', must match the folder")
    if not RULES.exists():
        problems.append("rules.json missing at repo root")
    else:
        json.loads(RULES.read_text(encoding="utf-8"))  # parse or die
    return skills, problems


def build():
    skills, problems = check()
    if problems:
        print("BLOCKED, fix these before packaging:")
        for p in problems:
            print("  -", p)
        return 1

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()

    # Stamp the rules table into every consumer, from the one source in git.
    for name in RULES_CONSUMERS:
        target = ROOT / "skills" / name / "assets" / "rules.json"
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(RULES, target)

    for skill in skills:
        zpath = DIST / f"{skill.name}.zip"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(skill.rglob("*")):
                if f.is_file():
                    z.write(f, f"{skill.name}/{f.relative_to(skill)}")
        print(f"  {skill.name}.zip")

    # The whole plugin, for the Cowork/Claude Code marketplace path.
    plugin = DIST / "class-two-plugin.zip"
    with zipfile.ZipFile(plugin, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ROOT.rglob("*")):
            if f.is_file() and "dist" not in f.parts and ".git" not in f.parts:
                z.write(f, f"class-two/{f.relative_to(ROOT)}")
    print(f"  class-two-plugin.zip")
    print(f"\n{len(skills)} skill zips + 1 plugin zip in dist/")
    return 0


if __name__ == "__main__":
    if "--check" in sys.argv:
        _, problems = check()
        if problems:
            print("problems:", *(f"\n  - {p}" for p in problems))
            sys.exit(1)
        print("all skills have valid six-field frontmatter and matching folder names")
    else:
        sys.exit(build())
