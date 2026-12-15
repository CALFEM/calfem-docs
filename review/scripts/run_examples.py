"""Run the Python code of the example pages and compare with the documented output.

Each page's ``code-block:: python`` blocks are executed in order in one
namespace. Doctest-style blocks (``>>>``) have their prompts stripped and the
inline output lines collected as expected output; script-style blocks take the
``code-block:: none`` block that directly follows them as expected output.
Printed output is compared after whitespace normalization; numbers are compared
with a relative tolerance.

Function pages with Python code in their ``:Example:`` field are run too; only
the blocks after ``:Example:`` are executed there.

Usage (from the repository root, with calfem-python importable):

    python review/scripts/run_examples.py [--figs DIR] [page ...]

With --figs, every figure a block leaves open is saved as
DIR/<page>_<line>_<n>.png for visual comparison with the manual's images.

Exit status 1 if any block raises or any output differs.
"""
import contextlib
import io
import math
import re
import sys
import textwrap
import traceback
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SOURCE = Path(__file__).resolve().parents[2] / "source"
FIGDIR = None

# Pages that continue from another page's namespace.
PREREQ = {
    "exd_beam2_b": "exd_beam2_m",
    "exd_beam2_t": "exd_beam2_m",
    "exd_beam2_tr": "exd_beam2_m",
}

# Library debug output that is not part of the examples (finding L1:
# calfem.core.beam2de prints its arguments). Removed before comparing.
NOISE = re.compile(r"^E, A, I, m, a, b, L\n[^\n]*\n?", re.M)

NUM = re.compile(r"[-+]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?")


def blocks(path):
    """Yield (lineno, lang, text) for every code-block in an rst file."""
    lines = path.read_text(encoding="utf-8").split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"^(\s*)\.\. code-block::\s*(\S+)", lines[i])
        if not m:
            i += 1
            continue
        ind, lang, start = len(m.group(1)), m.group(2), i + 1
        i += 1
        while i < len(lines) and re.match(r"^\s+:\w[\w-]*:", lines[i]):
            i += 1  # options
        body = []
        while i < len(lines) and (not lines[i].strip() or len(lines[i]) - len(lines[i].lstrip()) > ind):
            body.append(lines[i])
            i += 1
        yield start, lang, textwrap.dedent("\n".join(body)).strip("\n")


def split_doctest(text):
    """Return (source, expected output) of a doctest-style block."""
    src, out = [], []
    for line in text.split("\n"):
        if line.startswith(">>>"):
            src.append(line[4:] if len(line) > 3 else "")
        elif line.startswith("...") and src:
            src.append(line[4:] if len(line) > 3 else "")
        else:
            out.append(line)
    return "\n".join(src), "\n".join(out).strip()


def norm_tokens(s):
    # Table borders change width with the values (e.g. -2.3e-12 printed for 0),
    # so they are left out of the comparison.
    # Brackets and commas separate tokens, so numpy's padding ("[   0.]" against
    # "[-2.22e-16]" on another platform) does not change the token count.
    s = re.sub(r"[\[\](),]", " ", s)
    return [w for w in s.split() if not re.fullmatch(r"[+|=-]+", w)]


def same(got, want, rtol=1e-3, atol=1e-9):
    g, w = norm_tokens(got), norm_tokens(want)
    if len(g) != len(w):
        return False
    for a, b in zip(g, w):
        if a == b:
            continue
        na, nb = NUM.fullmatch(a.strip("[](),")), NUM.fullmatch(b.strip("[](),"))
        if not (na and nb):
            return False
        x, y = float(na.group()), float(nb.group())
        if not math.isclose(x, y, rel_tol=rtol, abs_tol=atol):
            return False
    return True


def example_start(path):
    """Line number of the :Example: field of a function page (0 for example pages)."""
    if re.match(r"ex[sdn]_", path.stem):
        return 0
    lines = path.read_text(encoding="utf-8").split("\n")
    return next((i + 1 for i, l in enumerate(lines) if l.startswith(":Example:")), None)


def function_pages():
    """Function pages with Python code in their :Example: field."""
    out = []
    for p in sorted(SOURCE.glob("*.rst")):
        start = example_start(p)
        if start and any(lang == "python" and line > start for line, lang, _ in blocks(p)):
            out.append(p.stem)
    return out


def run_page(name, ns, report):
    path = SOURCE / f"{name}.rst"
    start = example_start(path) or 0
    # function pages: only the :Example: field runs (the Syntax blocks are not code)
    items = [b for b in blocks(path) if b[0] > start]
    ok = True
    for k, (line, lang, text) in enumerate(items):
        if lang != "python":
            continue
        if text.lstrip().startswith(">>>"):
            src, want = split_doctest(text)
        else:
            src, want = text, ""
            if k + 1 < len(items) and items[k + 1][1] == "none":
                want = items[k + 1][2].strip()
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(src, f"{name}.rst:{line}", "exec"), ns)
        except Exception:
            ok = False
            tb = traceback.format_exc().strip().split("\n")
            report.append(f"{name}.rst:{line}: ERROR {tb[-1]}")
            frames = [t for t in tb if f"{name}.rst" in t]
            if frames:
                report.append(f"    at {frames[-1].strip()}")
            continue
        finally:
            if FIGDIR:
                for n in plt.get_fignums():
                    plt.figure(n).savefig(FIGDIR / f"{name}_{line}_{n}.png", dpi=80)
            plt.close("all")
        got = NOISE.sub("", buf.getvalue()).strip()
        if want and not same(got, want):
            ok = False
            report.append(f"{name}.rst:{line}: OUTPUT differs")
            gl, wl = got.split("\n"), want.split("\n")
            for j in range(max(len(gl), len(wl))):
                a = gl[j] if j < len(gl) else "<none>"
                b = wl[j] if j < len(wl) else "<none>"
                if not same(a, b):
                    report.append(f"    line {j + 1}: got  {a!r}")
                    report.append(f"    {' ' * len(str(j + 1))}       doc  {b!r}")
                    break
    return ok


def main(argv):
    global FIGDIR
    import calfem.vis_mpl as cfv

    if argv[:1] == ["--figs"]:
        FIGDIR = Path(argv[1])
        FIGDIR.mkdir(parents=True, exist_ok=True)
        argv = argv[2:]

    cfv.show_and_wait = lambda *a, **k: None
    plt.show = lambda *a, **k: None
    names = argv or sorted(
        p.stem for p in SOURCE.glob("ex[sdn]_*.rst") if not p.stem.endswith("_ml")
    ) + function_pages()
    failed = 0
    for name in names:
        ns = {"__name__": "__main__"}
        report = []
        pre = PREREQ.get(name)
        if pre and not run_page(pre, ns, []):
            report.append(f"(prerequisite {pre} had errors)")
        ok = run_page(name, ns, report)
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
        for r in report:
            print("     " + r)
    print(f"\n{len(names) - failed} of {len(names)} pages ran clean")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
