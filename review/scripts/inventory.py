"""Structure inventory of the CALFEM manuals.

Usage:  python -I review/scripts/inventory.py <repo-root>

Follows toctree *and* include directives from index.rst, honouring
``.. only:: python|matlab`` blocks and each config's exclude_patterns, and
reports page membership per manual, e/s pairs, example pairs, section order
patterns and the state of incoming/250925 relative to source/.
"""
import re, sys, filecmp
from collections import defaultdict
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
src = root / "source"
docs = {p.relative_to(src).with_suffix("").as_posix(): p for p in src.rglob("*.rst")}
EXCLUDE = {"python": {"general_purpose_matlab"},
           "matlab": {"general_purpose_python", "utility_functions"}}


def indent(line):
    return len(line) - len(line.lstrip())


def edges(doc):
    """(target, only-contexts, kind) for every include/toctree entry in doc."""
    lines = docs[doc].read_text(encoding="utf-8").splitlines()
    base = Path(doc).parent.as_posix()
    out = []
    for i, line in enumerate(lines):
        targets, kind = [], None
        m = re.match(r"^\s*\.\. include::\s*(\S+)", line)
        if m:
            targets, kind = [m.group(1)], "inc"
        elif re.match(r"^\s*\.\. toctree::", line):
            kind, k = "toc", i + 1
            while k < len(lines) and (not lines[k].strip() or indent(lines[k]) > indent(line)):
                s = lines[k].strip()
                if s and not s.startswith(":"):
                    targets.append(re.sub(r"^.*<(.+)>$", r"\1", s))
                k += 1
        if not targets:
            continue
        ctx, cur = set(), indent(line)
        for j in range(i - 1, -1, -1):
            if lines[j].strip() and indent(lines[j]) < cur:
                mm = re.match(r"^\s*\.\. only::\s*(.+)$", lines[j])
                if mm:
                    ctx.add(mm.group(1).strip())
                cur = indent(lines[j])
                if cur == 0:
                    break
        for t in targets:
            t = t.removesuffix(".rst").lstrip("/")
            if base != "." and not t.startswith(base):
                t = f"{base}/{t}"
            out.append((t, ctx, kind))
    return out


def manual(tag):
    seen, parents, stack = set(), defaultdict(list), ["index"]
    while stack:
        d = stack.pop()
        if d in seen or d in EXCLUDE[tag]:
            continue
        seen.add(d)
        for t, ctx, kind in edges(d):
            if ctx and not any(tag in c for c in ctx):
                continue
            if t not in docs:
                print(f"  MISSING target: {d} -> {t}")
                continue
            parents[t].append(f"{d}({kind})")
            stack.append(t)
    return seen, parents


print("== Pages per manual")
pages = {}
for tag in ("python", "matlab"):
    pages[tag], parents = manual(tag)
    print(f"[{tag}] {len(pages[tag])} pages")
    for t, p in sorted(parents.items()):
        if len(p) > 1:
            print(f"  pulled in {len(p)}x: {t} <- {p}")
print("In neither manual:", sorted(set(docs) - pages["python"] - pages["matlab"]))
print("Python only:", sorted(pages["python"] - pages["matlab"]))
print("MATLAB only:", sorted(pages["matlab"] - pages["python"]))

top = {d: p for d, p in docs.items() if "/" not in d}
print("\n== Element e/s pairs")
for d in sorted(top):
    if d.endswith("_functions"):
        continue
    if re.match(r"^(bar|beam|flw|plan|plat|soli|spring).*e$", d) and d[:-1] + "s" not in top:
        print(f"  {d}: no matching {d[:-1]}s")
    if re.match(r"^(bar|beam|flw|plan|plat|soli|spring).*s$", d) and d[:-1] + "e" not in top:
        print(f"  {d}: no matching {d[:-1]}e")

print("\n== Examples")
ex = sorted(d for d in top if re.match(r"^ex[sdn]_", d))
for d in ex:
    if d.endswith("_ml") and d[:-3] not in top:
        print(f"  {d}: no Python counterpart")
    elif not d.endswith("_ml") and d + "_ml" not in top:
        print(f"  {d}: no _ml counterpart")
tests = {p.stem.removeprefix("test_") for p in (root / "tests").glob("test_*.py")}
print("  Python examples without a test:", [d for d in ex if not d.endswith("_ml") and d not in tests])

print("\n== Section order (field-list headings, consecutive duplicates merged)")
groups = defaultdict(list)
for d, p in sorted(top.items()):
    hs = re.findall(r"^\s*:(Purpose|Syntax|Description|Theory|Example|Examples|Note|Comments?):",
                    p.read_text(encoding="utf-8"), re.M)
    order = []
    for h in hs:
        if h not in order:
            order.append(h)
    if order:
        groups[" > ".join(order)].append(d)
for k, v in sorted(groups.items(), key=lambda x: -len(x[1])):
    print(f"  {len(v):3d}  {k}\n        {v}")

print("\n== Directive style")
cb = {d for d, p in top.items() if ".. code-block::" in p.read_text(encoding="utf-8")}
c = {d for d, p in top.items() if re.search(r"\.\. code::", p.read_text(encoding="utf-8"))}
print(f"  code-block: {len(cb)} files, code: {len(c)} files, both: {len(cb & c)}")

print("\n== only:: balance (python vs matlab block count)")
for d, p in sorted(top.items()):
    t = p.read_text(encoding="utf-8")
    py, ml = len(re.findall(r"\.\. only::\s*python", t)), len(re.findall(r"\.\. only::\s*matlab", t))
    if py != ml:
        print(f"  {d}: python={py} matlab={ml}")

inc = root / "incoming" / "250925"
if inc.exists():
    print("\n== incoming/250925 vs source")
    ind = {p.stem: p for p in inc.glob("*.rst")}
    print("  only in incoming:", sorted(set(ind) - set(top)))
    print("  only in source:", sorted(set(top) - set(ind)))
    diff = [d for d in ind if d in top and not filecmp.cmp(ind[d], top[d], shallow=False)]
    newer = [d for d in diff if ind[d].stat().st_mtime > top[d].stat().st_mtime]
    print(f"  identical: {len(ind) - len(diff) - len(set(ind) - set(top))}, differ: {len(diff)}, "
          f"incoming newer: {newer}")
