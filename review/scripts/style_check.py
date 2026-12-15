"""Check source/*.rst against the mechanical rules in review/style.md.

Usage:
    python -I review/scripts/style_check.py source            # summary per rule
    python -I review/scripts/style_check.py source -v         # every hit with file:line
    python -I review/scripts/style_check.py source -r P5 -v   # one rule only

Exit code is 1 when any rule outside --allow is violated, so it can run in CI.
The mesh_api/ pages are generated and not checked here.
"""
import argparse, re, sys
from collections import defaultdict
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("src", nargs="?", default="source")
ap.add_argument("-v", "--verbose", action="store_true")
ap.add_argument("-r", "--rule", action="append", help="only these rule ids")
ap.add_argument("--allow", default="", help="comma-separated rule ids that do not fail the run")
args = ap.parse_args()

RULES = {
    "F1": "file does not end with a newline",
    "F2": "trailing whitespace",
    "F3": "tab character",
    "F4": "LF line endings (expected CRLF)",
    "P1": "first line is not the page label '.. _<file name>:'",
    "P2": "index directive missing or not in single:/pair: form",
    "P3": "title underline length differs from title",
    "P4": "field order or required field (Purpose, Syntax, Description[, Theory])",
    "P5": "field body not 'blank line + 4-space indent', or content left outside its field",
    "P7": "non-standard field name (e.g. :Example Code:)",
    "P6": "Purpose does not end with a period",
    "C1": "'.. code::' instead of '.. code-block::'",
    "C2": "code block without a language",
    "M1": "LaTeX inside :code:",
    "M2": "bold matrix written {\\mathbf{X}}, \\bf, or \\boldsymbol on a Latin letter",
    "R1": ":func: role (resolves to nothing; use :ref:)",
    "R2": "single backticks (default role); use ``code`` or :code:`code`",
    "T1": "terminology (see style.md section 9)",
}
ORDER = ["Purpose", "Syntax", "Description", "Theory", "Limitations", "Example", "Examples", "Figures", "Note", "See also"]
GROUP_PAGES = {"index", "introduction", "examples", "element_functions", "system_functions",
               "statements", "matrix_functions", "general_purpose_python", "general_purpose_matlab"}
TERMS = [  # (pattern, preferred form); [decide] items included, filter with -r/--allow as needed
    (r"\b(two|three|one) dimensional\b", "N-dimensional"),
    (r"\bcross[ -]section area\b", "cross-sectional area"),
    (r"\bYoung['’]s modulus\b", "modulus of elasticity"),
    (r"\beigen[ -]values?\b", "eigenvalue"),
    (r"\bvisualis\w*|\binitialis\w*|\bnormalis\w*", "US spelling (-ize)"),
    (r"Poisson’s", "Poisson's"),
    (r"\bdofs?\b", "DOF / DOFs"),
]

hits = defaultdict(list)


def hit(rule, path, line, text=""):
    hits[rule].append((path, line, text))


for p in sorted(Path(args.src).glob("*.rst")):
    name, rel = p.stem, p.name
    raw = p.read_bytes()
    text = raw.decode("utf-8")
    lines = text.replace("\r\n", "\n").split("\n")
    kind = "group" if name in GROUP_PAGES or name.endswith("_functions") else \
           "example" if re.match(r"ex[sdn]_", name) else "function"

    # F: file hygiene
    if not raw.endswith(b"\n"):
        hit("F1", rel, len(lines))
    if b"\r\n" not in raw:
        hit("F4", rel, 1)
    for i, l in enumerate(lines, 1):
        if l != l.rstrip():
            hit("F2", rel, i)
        if "\t" in l:
            hit("F3", rel, i)

    if kind != "group":
        # P1: label first
        # one label per file, also for _ml twins: labels inside "only::" are registered
        # in both manuals, so shared names would resolve ambiguously
        if lines[0].strip() != f".. _{name}:":
            hit("P1", rel, 1, lines[0][:60])
        # P2: index form
        idx = next((i for i, l in enumerate(lines) if l.startswith(".. index::")), None)
        if idx is None:
            hit("P2", rel, 1, "no index directive")
        elif "," in lines[idx] or (not lines[idx][10:].strip() and not re.match(
                r"^\s+(single|pair|triple|see|seealso):", lines[idx + 1] if idx + 1 < len(lines) else "")):
            # a single bare term (".. index:: exs_bar2") is the same as one single: entry
            hit("P2", rel, idx + 1, lines[idx][:60])
        # P3: title underline
        for i in range(1, len(lines)):
            if re.fullmatch(r"\^{3,}", lines[i]):
                if len(lines[i]) != len(lines[i - 1].rstrip()):
                    hit("P3", rel, i + 1, f"{lines[i - 1].strip()!r}: {len(lines[i - 1].rstrip())} vs {len(lines[i])}")
                break

    # P4/P5/P6: fields (top-level ones only for order; all for layout)
    seen = []
    for i, l in enumerate(lines):
        m = re.match(r"^(\s*):(Purpose|Syntax|Description|Theory|Limitations|Examples?|Example Code|Figures|Note|See also):(.*)$", l)
        if not m:
            continue
        ind, field, rest = len(m.group(1)), m.group(2), m.group(3).strip()
        if field == "Example Code":
            hit("P7", rel, i + 1, ":Example Code: -> :Example:")
        if ind == 0 and field not in seen:
            seen.append(field)
        nxt = next((k for k in range(i + 1, len(lines)) if lines[k].strip()), None)
        if rest:
            hit("P5", rel, i + 1, f":{field}: text on same line")
        elif nxt is not None:
            body_ind = len(lines[nxt]) - len(lines[nxt].lstrip())
            if body_ind <= ind:
                hit("P5", rel, i + 1, f":{field}: body not indented")
            elif nxt == i + 1 or body_ind - ind != 4:
                hit("P5", rel, i + 1, f":{field}: {'no blank line' if nxt == i + 1 else ''} indent {body_ind - ind}".replace("  ", " "))
        # content back at the field's own indentation that is not a new field, heading,
        # label or index ends the field list: it renders outside the field
        if nxt is not None and not rest and len(lines[nxt]) - len(lines[nxt].lstrip()) > ind:
            end = next((k for k in range(nxt, len(lines)) if lines[k].strip()
                        and len(lines[k]) - len(lines[k].lstrip()) <= ind), None)
            if end is not None and len(lines[end]) - len(lines[end].lstrip()) == ind \
                    and not re.match(r"^\s*(:[A-Z][\w ]*:|\.\. _[^:]+:|\.\. index::|\.\.\s*$|\.\. [^\w]"
                                     r"|\.\. (?i:note|warning|tip|important|admonition)::)", lines[end]) \
                    and not (end + 1 < len(lines) and re.fullmatch(r"\s*([=\-^~*#\"'])\1*", lines[end + 1])
                             and len(lines[end + 1].strip()) >= len(lines[end].strip())):
                hit("P5", rel, end + 1, f"content after :{field}: is outside the field: {lines[end].strip()[:40]}")
        if field == "Purpose" and (rest or nxt is not None):
            # first paragraph of the purpose
            para = [rest] if rest else []
            for k in range(i + 1 if rest else nxt, len(lines)):
                if not lines[k].strip() or lines[k].lstrip().startswith(".."):
                    break
                para.append(lines[k].strip())
            if para and not " ".join(para).endswith("."):
                hit("P6", rel, nxt + 1, " ".join(para)[:60])
    if kind == "function":
        required = ["Purpose", "Syntax", "Description"]
        if re.search(r"(e|s|f)$", name) and re.match(r"(bar|beam|flw|plan|plat|soli|spring)", name) \
                or name == "hooke":  # mises/dmises have no theory, as in the original manual
            required.append("Theory")
        missing = [f for f in required if f not in seen]
        order_ok = [f for f in ORDER if f in seen] == seen
        if missing or not order_ok:
            hit("P4", rel, 1, (f"missing {missing} " if missing else "") + ("" if order_ok else f"order {seen}"))

    # Lines inside code/math blocks (directive + its indented body): no prose rules there.
    literal = set()
    for i, l in enumerate(lines):
        m = re.match(r"^(\s*)\.\. (code|code-block|sourcecode|math)::", l)
        if m:
            ind = len(m.group(1))
            for k in range(i + 1, len(lines)):
                if lines[k].strip() and len(lines[k]) - len(lines[k].lstrip()) <= ind:
                    break
                literal.add(k + 1)

    # C, M, R, T: line based
    for i, l in enumerate(lines, 1):
        m = re.match(r"^\s*\.\. (code|code-block|sourcecode)::\s*(\S*)\s*$", l)
        if m:
            if m.group(1) != "code-block":
                hit("C1", rel, i, l.strip())
            if not m.group(2):
                hit("C2", rel, i, l.strip())
        for mm in re.finditer(r":code:`([^`]*)`", l):
            if "\\" in mm.group(1):
                hit("M1", rel, i, mm.group(0))
        for mm in re.finditer(r"(?<![A-Za-z^_])\{\\mathbf\{\w+\}\}|\\bf\b|\\boldsymbol\{[A-Za-z]+\}", l):
            hit("M2", rel, i, mm.group(0))
        for mm in re.finditer(r":func:`[^`]+`", l):
            hit("R1", rel, i, mm.group(0))
        if i not in literal:
            bare = re.sub(r":[\w:+-]+:`[^`]*`|``[^`]*``", " ", l)  # roles and inline literals
            for mm in re.finditer(r"`[^`]+`(?!_)", bare):
                hit("R2", rel, i, mm.group(0))
        if i not in literal and not re.match(r"^\s+(single|pair):", l):  # index entries are search terms
            prose = re.sub(r":\w+:`[^`]*`|``[^`]*``|`[^`]*`_?", " ", l)
            for pat, pref in TERMS:
                for mm in re.finditer(pat, prose):
                    hit("T1", rel, i, f"{mm.group(0)!r} -> {pref}")

selected = args.rule or list(RULES)
allowed = set(filter(None, args.allow.split(",")))
fail = False
for rule in selected:
    h = hits.get(rule, [])
    files = sorted({f for f, _, _ in h})
    print(f"{rule}  {len(h):5d} hits in {len(files):3d} files  {RULES[rule]}")
    if h and rule not in allowed:
        fail = True
    if args.verbose:
        for f, ln, t in h:
            print(f"      {f}:{ln}  {t}")
sys.exit(1 if fail else 0)
