"""Run the MATLAB code of the example pages (*_ml.rst) and compare with the documented output.

Two block styles occur:

* console style: ``>>`` commands with MATLAB's printed output between them;
* script style: plain code, optionally followed by a ``code-block:: none``
  block with the output.

Each page becomes one script in which every top-level command is preceded by a
marker line, so that the output can be split per command. All pages are run in
one MATLAB session (``matlab -batch``), each in a clean workspace; the dynamic
examples run after ``exd_beam2_m_ml``. Output is compared with the same
displayed matrices parsed to numbers (scale factors such as ``1.0e+03 *`` and
``Columns i through j`` chunks are applied) and compared at the displayed
precision. Layouts that cannot be parsed (two variables side by side, elided
rows) are listed for checking by hand.

Usage (from the repository root; needs MATLAB on PATH):

    python review/scripts/run_examples_ml.py CALFEM_MATLAB_FEM_DIR WORKDIR [page ...]

Each page's final workspace is saved as WORKDIR/<page>.mat (used by
compare_examples.py). Exit status 1 if any page raises or any output differs.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from run_examples import SOURCE, blocks  # noqa: E402

PREREQ = {
    "exd_beam2_b_ml": "exd_beam2_m_ml",
    "exd_beam2_t_ml": "exd_beam2_m_ml",
    "exd_beam2_tr_ml": "exd_beam2_m_ml",
}
OPEN = re.compile(r"^\s*(for|while|if|switch|try|function|parfor)\b")
CLOSE = re.compile(r"(^|[;,\s])end\s*;?\s*(%.*)?$")


def unbalanced(code):
    code = re.sub(r"'[^'\n]*'", "", code)  # drop string literals (approximate)
    code = re.sub(r"%.*", "", code)
    return code.count("[") > code.count("]") or code.count("(") > code.count(")") \
        or code.rstrip().endswith("...")


def parse(text):
    """Split a block into [(command, expected_output)]."""
    if not text.lstrip().startswith(">>"):
        return [(text, None)]
    items, cmd, out = [], None, []
    for line in text.split("\n"):
        cont = cmd is not None and not out and (unbalanced(cmd) or depth(cmd) > 0)
        if line.startswith(">>") and not cont:
            if cmd:
                items.append((cmd, "\n".join(out).strip()))
            cmd, out = line[2:].strip(), []
        elif cont:
            # continuation lines; a ">>" on them is tolerated (seen in the pages)
            cmd += "\n" + (line[2:] if line.startswith(">>") else line).strip()
        elif cmd is not None:
            out.append(line)
    if cmd:
        items.append((cmd, "\n".join(out).strip()))
    return items


def depth(code):
    """Net number of open for/while/if/... blocks in code (approximate)."""
    d = 0
    for c in code.split("\n"):
        c = re.sub(r"'[^'\n]*'", "", re.sub(r"%.*", "", c))
        d += len(OPEN.findall(c)) + len(re.findall(r"[;,]\s*(for|while|if)\b", c))
        if not re.search(r"\(.*\bend\b.*\)", c):
            d -= len(re.findall(r"\bend\b", c))
    return d


def page_items(name):
    items = []
    bl = list(blocks(SOURCE / f"{name}.rst"))
    for k, (line, lang, text) in enumerate(bl):
        if lang != "matlab":
            continue
        parsed = parse(text)
        if parsed and not parsed[-1][1] and k + 1 < len(bl) and bl[k + 1][1] == "none":
            parsed[-1] = (parsed[-1][0], bl[k + 1][2].strip())
        items += [(line, c, o) for c, o in parsed]
    return items


def script(name, items):
    """MATLAB source with a marker before each top-level command."""
    lines, level = [], 0
    for idx, (line, cmd, _) in enumerate(items):
        if level == 0:
            lines.append(f"fprintf('@@{name}@@{idx}@@\\n');")
        lines.append(cmd)
        level = max(level + depth(cmd), 0)
    return "\n".join(lines) + "\n"


NUMTOK = re.compile(r"^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$", re.I)


def display(text):
    """Parse MATLAB display output into {name: (matrix, scale)}.

    Handles "name =" headers, "1.0e+03 *" scale factors and "Columns i through j"
    chunks. Returns None for layouts that cannot be parsed: two variables side
    by side ("a =   r ="), or rows elided with ".".
    """
    import numpy as np

    out, name, scale, chunks = {}, None, 1.0, []

    def close():
        if name is None or not any(chunks):
            return True
        rows = {len(c) for c in chunks if c}
        if len(rows) != 1:
            return False
        out[name] = (np.hstack([np.array(c, dtype=float) for c in chunks if c]), scale)
        return True

    for line in text.split("\n"):
        s = line.strip()
        if not s:
            continue
        heads = re.findall(r"(\w+) =", s)
        if len(heads) > 1 or re.fullmatch(r"[.\s]+", s):
            return None
        if heads and re.fullmatch(r"\w+ =", s):
            if not close():
                return None
            name, scale, chunks = heads[0], 1.0, [[]]
            continue
        m = re.fullmatch(r"([-+\d.e]+)\s*\*", s, re.I)
        if m:
            scale = float(m.group(1))
            continue
        if re.match(r"Columns? \d+", s):
            chunks.append([])
            continue
        toks = s.split()
        if all(NUMTOK.match(x) for x in toks):
            if name is None:
                name, chunks = "_", [[]]
            chunks[-1].append([float(x) for x in toks])
        else:
            return None
    return out if close() else None


def compare(got, want):
    """Return None if equal, otherwise a short reason. 'manual' if not parseable."""
    import numpy as np

    w = display(want)
    if w is None:
        return "manual"
    g = display(got)
    if g is None:
        return "could not parse MATLAB output"
    for name, (wm, ws) in w.items():
        key = name if name in g else ("_" if name == "_" and len(g) == 1 else None)
        if key is None and len(g) == 1 and len(w) == 1:
            key = next(iter(g))
        if key is None:
            return f"{name}: not printed"
        gm, gs = g[key]
        if gm.shape != wm.shape:
            return f"{name}: shape {gm.shape} vs doc {wm.shape}"
        gv, wv = gm * gs, wm * ws
        # Both sides are rounded to 4 decimals of their own scale factor.
        tol = 0.6e-4 * (abs(ws) + abs(gs))
        bad = np.abs(gv - wv) > np.maximum(tol, 2e-3 * np.abs(wv))
        if bad.any():
            i = tuple(np.argwhere(bad)[0])
            return f"{name}{list(int(x) + 1 for x in i)}: got {gv[i]:.6g}, doc {wv[i]:.6g}"
    return None


def main(argv):
    femdir, work = Path(argv[0]), Path(argv[1])
    names = argv[2:] or sorted(p.stem for p in SOURCE.glob("ex*_ml.rst"))
    work.mkdir(parents=True, exist_ok=True)
    items = {}
    runner = [f"addpath('{femdir}');", "set(0,'DefaultFigureVisible','off');"]
    for n in sorted(set(names) | {PREREQ[n] for n in names if n in PREREQ}):
        items[n] = page_items(n)
        (work / f"{n}.m").write_text(script(n, items[n]), encoding="utf-8")
    for n in names:
        pre = PREREQ.get(n)
        run = (f"evalc('{pre}'); " if pre else "") + n
        runner.append(
            f"clearvars; close all; fprintf('@@{n}@@start@@\\n'); "
            f"try, {run}; save('{n}.mat', '-v7'); catch e, fprintf('@@{n}@@error@@%s (line %d)\\n', "
            f"strrep(e.message, newline, ' '), e.stack(1).line); end"
        )
    (work / "run_all.m").write_text("\n".join(runner) + "\n", encoding="utf-8")
    res = subprocess.run(["matlab", "-batch", "run_all"], cwd=work, capture_output=True,
                         text=True, encoding="utf-8", errors="replace", shell=True)
    log = res.stdout + res.stderr
    (work / "output.log").write_text(log, encoding="utf-8")

    outs, errors = {}, {}
    cur = None
    for line in log.split("\n"):
        m = re.match(r"^@@(\w+)@@(\w+)@@(.*)$", line)
        if m:
            n, tag, rest = m.groups()
            if tag == "error":
                errors[n] = rest
                cur = None
            elif tag == "start":
                cur = None
            else:
                cur = (n, int(tag))
                outs[cur] = []
        elif cur:
            outs[cur].append(line)
    failed = 0
    for n in names:
        report = []
        if n in errors:
            report.append(f"ERROR {errors[n]}")
        manual = []
        for idx, (line, cmd, want) in enumerate(items[n]):
            if not want or (n, idx) not in outs:
                continue
            first = cmd.split("\n")[0][:50]
            why = compare("\n".join(outs[(n, idx)]), want)
            if why == "manual":
                manual.append(f"{n}.rst:{line}: output layout not comparable, check by hand ('{first}')")
            elif why:
                report.append(f"{n}.rst:{line}: OUTPUT differs after '{first}': {why}")
        failed += bool(report)
        print(f"{'FAIL' if report else 'ok  '} {n}")
        for r in report + manual:
            print("     " + r)
    print(f"\n{len(names) - failed} of {len(names)} pages ran clean")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
