"""Rebuild every majors index from the folder layout and check the vault against STYLE_GUIDE.md.

Usage:  python scripts/build_indexes.py              rebuild indexes, exit 1 on any rule violation
        python scripts/build_indexes.py --self-test  check that the rule checker itself works
"""
import re, sys, tempfile
from pathlib import Path

DEGREE = re.compile(r", (B\.[A-Za-z.]+\.)$")
DUAL = re.compile(r"(Dual Degree|Dual Program)$")
FOLDER = re.compile(r"^(.+) \((B\.[A-Za-z.]+\.)\)$")
LINK = re.compile(r"\[\[([^\]|]+?)\s*(?:\|[^\]]*)?\]\]")
# Dual degrees live in one college but are listed in every related college's index (STYLE_GUIDE §3)
CROSS_LIST = {
    "William States Lee College of Engineering": [
        "Physics, B.A. and Electrical Engineering, B.S. Dual Degree",
        "Physics, B.A. and Mechanical Engineering, B.S. Dual Degree",
    ],
}


def heading(name):
    if DUAL.search(name):
        return "Dual Degree"
    return DEGREE.search(name).group(1)


def check(root, links=True):
    """Return a list of rule violations for the vault at root (links=False skips index links)."""
    errors, majors = [], root / "Undergraduate Majors"
    notes = [p for p in root.rglob("*.md") if ".obsidian" not in p.parts]
    stems = [p.stem for p in notes]
    errors += [f"duplicate note name: {s}" for s in sorted({s for s in stems if stems.count(s) > 1})]
    for p in majors.rglob("*.md"):
        if p.stem.endswith("Index"):
            continue
        if not (DEGREE.search(p.stem) or DUAL.search(p.stem)):
            errors.append(f"name must end with its degree: {p.stem}")
        if "(Online)" in p.stem or ":" in p.stem:
            errors.append(f"forbidden marker or character in name: {p.stem}")
    for college in (d for d in majors.iterdir() if d.is_dir()):
        for d in (d for d in college.iterdir() if d.is_dir()):
            m = FOLDER.match(d.name)
            if not m:
                errors.append(f"folder must be '<Major> (<Degree>)': {d.relative_to(root)}")
            elif not (d / f"{m.group(1)}, {m.group(2)}.md").exists():
                errors.append(f"missing parent note '{m.group(1)}, {m.group(2)}' in {d.relative_to(root)}")
            if any(x.is_dir() for x in d.iterdir()):
                errors.append(f"major folders can't contain folders: {d.relative_to(root)}")
    names = set(stems)
    for idx in (p for p in notes if links and p.stem.endswith("Index")):
        errors += [f"unresolved link in {idx.name}: {n}" for n in LINK.findall(idx.read_text("utf-8")) if n not in names]
    return errors


def college_index(college):
    groups = {}  # heading -> [lines]
    entries = []  # (heading, major line, child lines)
    for p in college.iterdir():
        if p.is_file() and p.suffix == ".md" and not p.stem.endswith("Index"):
            entries.append((heading(p.stem), p.stem, []))
        elif p.is_dir() and FOLDER.match(p.name):
            m = FOLDER.match(p.name)
            parent = f"{m.group(1)}, {m.group(2)}"
            kids = sorted((c.stem for c in p.glob("*.md") if c.stem != parent),
                          key=lambda s: (" Track, " in s, s.lower()))
            entries.append((heading(parent), parent, kids))
    entries += [("Dual Degree", n, []) for n in CROSS_LIST.get(college.name, [])]
    for h, major, kids in sorted(entries, key=lambda e: e[1].lower()):
        groups.setdefault(h, []).extend([f"\t[[{major}]]"] + [f"\t\t[[{k}]]" for k in kids])
    order = sorted(groups, key=lambda h: (h == "Dual Degree", h))
    return [line for h in order for line in [h] + groups[h]]


def build(root):
    majors = root / "Undergraduate Majors"
    main = []
    for college in sorted((d for d in majors.iterdir() if d.is_dir()), key=lambda d: d.name):
        idx = next(college.glob("*Majors Index.md"), None)
        if idx is None:
            sys.exit(f"{college.name} has no '<Area> Majors Index.md'; create one whose first line is its source link")
        source = idx.read_text("utf-8").splitlines()[0]
        body = college_index(college)
        idx.write_text("\n".join([source, ""] + body) + "\n", encoding="utf-8", newline="\n")
        main += [f"[[{idx.stem}|{college.name}]]"] + ["\t" + l for l in body] + [""]
    (majors / "Undergraduate Majors Index.md").write_text("\n".join(main), encoding="utf-8", newline="\n")


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        college = Path(tmp) / "Undergraduate Majors" / "Test College"
        (college / "Good (B.S.)").mkdir(parents=True)
        (college / "Good (B.S.)" / "Good, B.S..md").touch()
        (college / "Good (B.S.)" / "Good, Some Concentration, B.S..md").touch()
        (college / "Bad Name (Online).md").touch()
        (college / "Test Majors Index.md").write_text("[Undergraduate Degrees](x)\n", encoding="utf-8")
        errors = check(Path(tmp))
        assert len(errors) == 2 and all("Bad Name (Online)" in e for e in errors), errors
        (college / "Bad Name (Online).md").unlink()
        assert college_index(college)[:3] == ["B.S.", "\t[[Good, B.S.]]", "\t\t[[Good, Some Concentration, B.S.]]"]
    print("self-test ok")


if __name__ == "__main__":
    vault = Path(__file__).resolve().parent.parent
    if "--self-test" in sys.argv:
        self_test()
        sys.exit()
    problems = check(vault, links=False)  # names/folders first (headings come from names); links after rebuild
    if not problems:
        build(vault)
        problems = check(vault)
    print("\n".join(problems) or "ok: indexes rebuilt, no style violations")
    sys.exit(1 if problems else 0)
