"""Compare the Syntax sections of the function pages with the real code.

Usage (Python side needs numpy/scipy/matplotlib):

    PYTHONPATH=<calfem-python>/src MPLBACKEND=Agg python review/scripts/signature_check.py \
        source [<calfem-matlab-dir>] [-v]

Without the MATLAB directory only the Python side is checked. The exit code
is 1 when any Python issue is found, so the script can run in CI.

For every documented call line:
  Python  - function exists in the module behind the alias (cfc, cfv, cfu, ...)
          - argument count fits the signature (required <= n <= total)
          - output count is one of the arities of the function's return statements
          - argument names match parameter names (position by position)
  MATLAB  - a .m file with that function exists
          - argument count <= nargin of the 'function' line (unless varargin)
          - output count <= nargout (unless varargout)
          - argument names match the 'function' line
Per function it also lists optional parameters that no syntax line uses.
"""
import ast, importlib, inspect, re, sys, textwrap
from collections import defaultdict
from pathlib import Path

pos = [a for a in sys.argv[1:] if not a.startswith("-")]
src = Path(pos[0])
mdir = Path(pos[1]) if len(pos) > 1 else None
verbose = "-v" in sys.argv
SKIP_PAGES = {"general_purpose_python", "general_purpose_matlab", "matrix_functions", "statements"}
ALIASES = {"cfc": "calfem.core", "cfv": "calfem.vis_mpl", "cfu": "calfem.utils",
           "cfm": "calfem.mesh", "cfg": "calfem.geometry"}
PY = re.compile(r"^(?:(.+?)\s*=\s*)?(cf[a-z]+)\.(\w+)\((.*)\)\s*$")
ML = re.compile(r"^(?:(\[[^\]]*\]|\w+)\s*=\s*)?(\w+)\((.*)\)\s*;?$")


def split_args(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def outputs(s):
    if not s:
        return []
    s = s.strip().strip("[]")
    return [o for o in re.split(r"[,\s]+", s) if o]


# ---- documented syntax --------------------------------------------------
doc = defaultdict(list)  # (lang, func) -> [(page, line, outs, args)]
for p in sorted(src.glob("*.rst")):
    if p.stem in SKIP_PAGES:
        continue
    lines = p.read_text(encoding="utf-8").splitlines()
    insyn, lang, ind = False, None, 0
    pending, start = "", 0  # a call wrapped over several lines
    for i, l in enumerate(lines, 1):
        if pending:
            pending += " " + l.strip()
            if pending.endswith("..."):  # MATLAB continuation
                pending = pending[:-3].rstrip()
                continue
            if pending.count("(") > pending.count(")"):
                continue
            l, i = " " * (ind + 4) + re.sub(r"\(\s+", "(", pending), start
            pending = ""
        elif lang and insyn and l.strip() and len(l) - len(l.lstrip()) > ind and (
                l.rstrip().endswith("...") or l.count("(") > l.count(")")):
            pending, start = l.strip(), i
            if pending.endswith("..."):
                pending = pending[:-3].rstrip()
            continue
        m = re.match(r"^(\s*):(\w[\w ]*):", l)
        if m:
            insyn, lang = m.group(2) == "Syntax", None
            continue
        if not insyn:
            continue
        m = re.match(r"^(\s*)\.\. code-block::\s*(\w+)", l)
        if m:
            lang, ind = m.group(2), len(m.group(1))
            continue
        if lang and l.strip():
            if len(l) - len(l.lstrip()) <= ind:
                lang = None
                continue
            s = l.strip()
            if lang == "python" and (m := PY.match(s)):
                doc[("python", f"{m.group(2)}.{m.group(3)}")].append((p.name, i, outputs(m.group(1)), split_args(m.group(4))))
            elif lang == "matlab" and (m := ML.match(s)):
                doc[("matlab", m.group(2))].append((p.name, i, outputs(m.group(1)), split_args(m.group(3))))
            else:
                print(f"UNPARSED {p.name}:{i}: {s}")

issues = defaultdict(list)  # category -> [text]


def report(cat, where, text):
    issues[cat].append(f"{where}  {text}")


# ---- Python ---------------------------------------------------------------
def return_arities(fn):
    try:
        tree = ast.parse(textwrap.dedent(inspect.getsource(fn)))
    except (OSError, TypeError, SyntaxError):
        return None
    ar, func = set(), tree.body[0]

    def walk(node):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                continue
            if isinstance(ch, ast.Return):
                v = ch.value
                ar.add(0 if v is None or (isinstance(v, ast.Constant) and v.value is None)
                       else len(v.elts) if isinstance(v, ast.Tuple) else "1?" if isinstance(v, (ast.Name, ast.Call, ast.Subscript)) else 1)
            walk(ch)
    walk(func)
    return ar or {0}


for (lang, key), uses in sorted(doc.items()):
    if lang != "python":
        continue
    alias, name = key.split(".")
    modname = ALIASES.get(alias)
    where0 = f"{uses[0][0]}:{uses[0][1]}"
    if not modname:
        report("PY unknown alias", where0, key)
        continue
    mod = importlib.import_module(modname)
    fn = getattr(mod, name, None)
    if fn is None:
        report("PY missing function", where0, f"{modname}.{name}")
        continue
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        continue
    params = [q for q in sig.parameters.values() if q.kind in (q.POSITIONAL_ONLY, q.POSITIONAL_OR_KEYWORD)]
    varargs = any(q.kind == q.VAR_POSITIONAL for q in sig.parameters.values())
    required = [q for q in params if q.default is q.empty]
    ar = return_arities(fn)
    used = set()
    for page, ln, outs, args in uses:
        where = f"{page}:{ln}"
        pos = [a for a in args if not re.match(r"^\w+\s*=", a)]
        kw = [a.split("=")[0].strip() for a in args if re.match(r"^\w+\s*=", a)]
        if len(pos) < len(required):
            report("PY too few arguments", where, f"{name}({', '.join(args)}) - requires {[q.name for q in required]}")
        if len(pos) > len(params) and not varargs:
            report("PY too many arguments", where, f"{name}({', '.join(args)}) - signature {sig}")
        for k in kw:
            if k not in sig.parameters:
                report("PY unknown keyword", where, f"{name}: {k}= not in {sig}")
        for a, q in zip(pos, params):
            used.add(q.name)
            if a != q.name and re.fullmatch(r"\w+", a):
                report("PY argument name differs", where, f"{name}: doc '{a}' vs code '{q.name}'")
        used.update(kw)
        if ar is not None and outs:
            n = len(outs)
            ok = n in ar or (n >= 1 and "1?" in ar)  # a returned variable may hold a tuple
            if not ok:
                report("PY output count", where, f"{', '.join(outs)} = {name}(...) - code returns {sorted(map(str, ar))} value(s)")
        elif ar is not None and not outs and ar - {0}:
            pass  # calling without using the result is fine
    unused = [q.name for q in params if q.name not in used]
    if unused:
        report("PY parameters never shown", where0, f"{name}{sig}: {unused}")


# ---- MATLAB ---------------------------------------------------------------
mfiles = {}
for f in (mdir.rglob("*.m") if mdir else ()):
    mfiles.setdefault(f.stem, f)
FUNC = re.compile(r"^\s*function\s+(?:(\[[^\]]*\]|\w+)\s*=\s*)?(\w+)\s*(?:\(([^)]*)\))?", re.M)
for (lang, name), uses in sorted(doc.items()):
    if lang != "matlab" or mdir is None:
        continue
    where0 = f"{uses[0][0]}:{uses[0][1]}"
    f = mfiles.get(name)
    if f is None:
        report("ML missing .m file", where0, name)
        continue
    text = f.read_text(encoding="latin-1")
    m = FUNC.search(text)
    if not m:
        report("ML no function line", where0, str(f))
        continue
    outs_c = outputs(m.group(1))
    ins_c = [a.strip() for a in (m.group(3) or "").split(",") if a.strip()]
    used = set()
    for page, ln, outs, args in uses:
        where = f"{page}:{ln}"
        if len(args) > len(ins_c) and "varargin" not in ins_c:
            report("ML too many arguments", where, f"{name}({', '.join(args)}) - function line has ({', '.join(ins_c)})")
        if len(outs) > len(outs_c) and "varargout" not in outs_c:
            report("ML too many outputs", where, f"[{', '.join(outs)}] = {name} - function line has [{', '.join(outs_c)}]")
        for a, c in zip(args, ins_c):
            used.add(c)
            if c != "varargin" and a.lower() != c.lower() and re.fullmatch(r"\w+", a):
                report("ML argument name differs", where, f"{name}: doc '{a}' vs code '{c}'")
        for o, c in zip(outs, outs_c):
            if c != "varargout" and o.lower() != c.lower():
                report("ML output name differs", where, f"{name}: doc '{o}' vs code '{c}'")
    unused = [c for c in ins_c if c not in used and c != "varargin"]
    if unused:
        report("ML parameters never shown", where0, f"{name}({', '.join(ins_c)}): {unused}")

documented_ml = {n for (l, n) in doc if l == "matlab"}
print(f"Documented call lines: python {sum(len(v) for (l, _), v in doc.items() if l == 'python')}, "
      f"matlab {sum(len(v) for (l, _), v in doc.items() if l == 'matlab')}")
if mdir:
    print(f"MATLAB .m files without a documented syntax: {sorted(set(mfiles) - documented_ml)}\n")
else:
    print("MATLAB side not checked (no calfem-matlab directory given)\n")
for cat in sorted(issues):
    print(f"== {cat}: {len(issues[cat])}")
    for t in issues[cat] if verbose else issues[cat][:6]:
        print(f"   {t}")
    if not verbose and len(issues[cat]) > 6:
        print(f"   ... {len(issues[cat]) - 6} more (-v)")

py_issues = sum(len(v) for c, v in issues.items() if c.startswith("PY"))
print(f"\nPython issues: {py_issues}")
sys.exit(1 if py_issues else 0)
