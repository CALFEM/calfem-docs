"""Apply the automatic fixes from review/style.md to source/*.rst.

Usage:  python -I review/scripts/style_fix.py source RULE [RULE ...]

Rules: F (file hygiene: F1-F3), P1, P3, P5, C1, C2, M2, R1, T1.
Each rule rewrites files in place, keeps CRLF line endings, and prints the
number of changes per file. Run style_check.py afterwards.
"""
import re, sys
from pathlib import Path

FIELDS = r"(Purpose|Syntax|Description|Theory|Limitations|Examples?|Figures|Note|See also)"
TERMS = [  # unambiguous prose replacements (outside code, math and inline code)
    (r"\b(one|two|three) dimensional\b", r"\1-dimensional"),
    (r"\b(One|Two|Three) dimensional\b", r"\1-dimensional"),
    (r"\bcross[ -]section area\b", "cross-sectional area"),
    (r"\bYoung['’]s modulus\b", "modulus of elasticity"),
    (r"\beigen[ -]value", "eigenvalue"),
    (r"\bvisualis", "visualiz"), (r"\binitialis", "initializ"), (r"\bnormalis", "normaliz"),
    (r"Poisson’s", "Poisson's"),
    (r"\bdof['’]s\b", "DOFs"), (r"\bdofs\b", "DOFs"), (r"\bdof\b", "DOF"),
]


def indent(l):
    return len(l) - len(l.lstrip())


def is_field(l, ind=None):
    m = re.match(rf"^(\s*):{FIELDS}:(.*)$", l)
    return bool(m) and (ind is None or len(m.group(1)) == ind)


def is_heading(lines, k):
    return k + 1 < len(lines) and lines[k].strip() and re.fullmatch(r"\s*([=\-^~*#\"'])\1{2,}", lines[k + 1]) is not None


def literal_lines(lines):
    """Indices of lines inside code/math blocks (directive line excluded)."""
    out = set()
    for i, l in enumerate(lines):
        m = re.match(r"^(\s*)\.\. (code|code-block|sourcecode|math)::", l)
        if m:
            for k in range(i + 1, len(lines)):
                if lines[k].strip() and indent(lines[k]) <= len(m.group(1)):
                    break
                out.add(k)
    return out


def fix_F(name, lines):
    n = 0
    for i, l in enumerate(lines):
        new = l.rstrip().replace("\t", "   ")
        if new != l:
            lines[i] = new
            n += 1
    return n  # final newline is restored when writing


def fix_P1(name, lines):
    label = f".. _{name}:"
    if lines and lines[0].strip() == label:
        return 0
    if any(l.strip() == label for l in lines):
        # label exists further down: move it to the top
        k = next(i for i, l in enumerate(lines) if l.strip() == label)
        del lines[k]
        if k < len(lines) and not lines[k].strip() and (k == 0 or not lines[k - 1].strip()):
            del lines[k]
    lines.insert(0, label)
    if len(lines) > 1 and lines[1].strip() and not lines[1].startswith(".. "):
        lines.insert(1, "")  # blank line between the label and a title
    return 1


def fix_P3(name, lines):
    n = 0
    for i in range(1, len(lines)):
        if re.fullmatch(r"\^{3,}", lines[i]) and lines[i - 1].strip() and \
                len(lines[i]) != len(lines[i - 1].rstrip()):
            lines[i] = "^" * len(lines[i - 1].rstrip())
            n += 1
    return n


def fix_P5(name, lines):
    """Field name alone on its line, a blank line, body indented 4 more than the field."""
    n, i = 0, 0
    while i < len(lines):
        m = re.match(rf"^(\s*):{FIELDS}:(.*)$", lines[i])
        if not m:
            i += 1
            continue
        k, rest = len(m.group(1)), m.group(3).strip()
        body_ind = " " * (k + 4)
        changed = False
        if rest:  # text on the field line: move it into the body
            lines[i] = f"{m.group(1)}:{m.group(2)}:"
            lines[i + 1:i + 1] = ["", body_ind + rest]
            j = i + 3  # continuation lines of that paragraph
            while j < len(lines) and lines[j].strip() and not is_field(lines[j]):
                lines[j] = body_ind + lines[j].lstrip()
                j += 1
            changed = True
            start = j
        else:
            start = i + 1
        # first non-blank line after the field line (or after the moved paragraph)
        nxt = next((j for j in range(start, len(lines)) if lines[j].strip()), None)
        if nxt is None:
            n += changed
            break
        if not rest:
            if indent(lines[nxt]) > k:
                # proper body: normalise indentation to k+4, then blank line
                end = next((j for j in range(nxt, len(lines))
                            if lines[j].strip() and indent(lines[j]) <= k), len(lines))
                delta = (k + 4) - indent(lines[nxt])
                if delta:
                    for j in range(nxt, end):
                        if lines[j].strip():
                            lines[j] = " " * max(indent(lines[j]) + delta, k + 1) + lines[j].lstrip()
                    changed = True
                if nxt == i + 1:
                    lines.insert(i + 1, "")
                    changed = True
                n += changed
                i += 1
                continue
        # body at the field's own indentation (or after a moved paragraph): it was meant to
        # belong to the field. Indent it up to the next field/heading/label at this level.
        if indent(lines[nxt]) == k and not is_field(lines[nxt], k) and not is_heading(lines, nxt) \
                and not re.match(r"^\s*\.\. (_[^:]+:|index::)", lines[nxt]):
            j = nxt
            while j < len(lines):
                l = lines[j]
                if l.strip() and (indent(l) < k or is_field(l, k) or is_heading(lines, j)
                                  or (indent(l) == k and re.match(r"^\s*\.\. (_[^:]+:|index::)", l))):
                    break
                j += 1
            while j > nxt and not lines[j - 1].strip():
                j -= 1
            for q in range(nxt, j):
                if lines[q].strip():
                    lines[q] = "    " + lines[q]
            if nxt == i + 1:
                lines.insert(i + 1, "")
            changed = True
        elif not rest and nxt == i + 1:
            lines.insert(i + 1, "")
            changed = True
        n += changed
        i += 1
    return n


def fix_C1(name, lines):
    n = 0
    for i, l in enumerate(lines):
        new = re.sub(r"^(\s*)\.\. (code|sourcecode)::", r"\1.. code-block::", l)
        if new != l:
            lines[i] = new
            n += 1
    return n


def fix_C2(name, lines):
    n = 0
    for i, l in enumerate(lines):
        if re.match(r"^\s*\.\. code-block::\s*$", l):
            lines[i] = l.rstrip() + " none"
            n += 1
    return n


def fix_M2(name, lines):
    n = 0
    for i, l in enumerate(lines):
        # keep the braces when they are the argument of \bar, \hat, ^, _ ...
        new = re.sub(r"(?<![A-Za-z^_])\{(\\mathbf\{[^{}]+\})\}", r"\1", l)
        new = re.sub(r"\\boldsymbol\{([A-Za-z]+)\}", r"\\mathbf{\1}", new)  # Greek keeps \boldsymbol
        new = re.sub(r"\{\\bf\s+([^{}]+?)\}", r"\\mathbf{\1}", new)
        if new != l:
            lines[i] = new
            n += 1
    return n


def fix_R1(name, lines):
    n = 0
    for i, l in enumerate(lines):
        new = re.sub(r":func:`([^`<]+?)(\(\))?`", r":ref:`\1`", l)
        if new != l:
            lines[i] = new
            n += 1
    return n


def fix_T1(name, lines):
    n, lit = 0, literal_lines(lines)
    for i, l in enumerate(lines):
        if i in lit or re.match(r"^\s+(single|pair):", l) or re.match(r"^\s*\.\. ", l):
            continue
        # replace only outside inline code/math spans
        parts = re.split(r"(:\w+:`[^`]*`|``[^`]*``|`[^`]*`_?)", l)
        for p in range(0, len(parts), 2):
            for pat, rep in TERMS:
                parts[p] = re.sub(pat, rep, parts[p])
        new = "".join(parts)
        # a replacement at the start of a sentence, list item or table cell is capitalized
        new = re.sub(r"(^\s*(?:[*-] )*(?:- )?|[.!?:]\s+)(modulus of elasticity)",
                     lambda m: m.group(1) + m.group(2)[0].upper() + m.group(2)[1:], new)
        if new != l:
            lines[i] = new
            n += 1
    return n


STOP = r"^\s*(:[A-Z][\w ]*:|\.\. _[^:]+:|\.\. index::|\.\.\s*$|\.\. [^\w]|\.\. (?i:note|warning|tip|important|admonition)::)"


def is_heading_at(lines, k):
    return k + 1 < len(lines) and lines[k].strip() and re.fullmatch(r"\s*([=\-^~*#\"'])\1*", lines[k + 1]) \
        and len(lines[k + 1].strip()) >= len(lines[k].strip())


def fix_P5b(name, lines):
    """Content left at a field's own indentation after its body belongs to that field."""
    n, i = 0, 0
    while i < len(lines):
        m = re.match(rf"^(\s*):{FIELDS}:\s*$", lines[i])
        if not m:
            i += 1
            continue
        k = len(m.group(1))
        nxt = next((j for j in range(i + 1, len(lines)) if lines[j].strip()), None)
        if nxt is None or indent(lines[nxt]) <= k:
            i += 1
            continue
        end = next((j for j in range(nxt, len(lines)) if lines[j].strip() and indent(lines[j]) <= k), None)
        if end is None or indent(lines[end]) != k or re.match(STOP, lines[end]) or is_heading_at(lines, end):
            i += 1
            continue
        # example pages whose code follows the Description get their own :Example: field
        if m.group(2) == "Description" and name.startswith("exd_") and lines[end].lstrip().startswith(".. code-block::"):
            lines[end:end] = [" " * k + ":Example:", ""]
            n += 1
            i = end
            continue
        j = end
        while j < len(lines):
            l = lines[j]
            if l.strip() and (indent(l) < k or (indent(l) == k and (re.match(STOP, l) or is_heading_at(lines, j)))):
                break
            j += 1
        while j > end and not lines[j - 1].strip():
            j -= 1
        for q in range(end, j):
            if lines[q].strip():
                lines[q] = "    " + lines[q]
        n += 1
        i = end
    return n


def fix_P7(name, lines):
    n = 0
    for q, l in enumerate(lines):
        if re.match(r"^\s*:Example Code:\s*$", l):
            lines[q] = l.replace(":Example Code:", ":Example:")
            n += 1
    return n


FIXERS = {"F": fix_F, "P1": fix_P1, "P3": fix_P3, "P5": fix_P5, "C1": fix_C1, "C2": fix_C2,
          "M2": fix_M2, "R1": fix_R1, "T1": fix_T1, "P5b": fix_P5b, "P7": fix_P7}
GROUP_PAGES = {"index", "introduction", "examples", "element_functions", "system_functions",
               "statements", "matrix_functions", "general_purpose_python", "general_purpose_matlab"}

src, rules = Path(sys.argv[1]), sys.argv[2:]
for rule in rules:
    total = 0
    for p in sorted(src.glob("*.rst")):
        if rule in ("P1",) and (p.stem in GROUP_PAGES or p.stem.endswith("_functions")):
            continue
        raw = p.read_bytes().decode("utf-8")
        lines = raw.replace("\r\n", "\n").split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        n = FIXERS[rule](p.stem, lines)
        new = "\r\n".join(lines) + "\r\n"
        if rule == "F" and new != raw:
            n = max(n, 1)
        if n and new != raw:
            p.write_bytes(new.encode("utf-8"))
            total += n
            print(f"  {rule} {p.name}: {n}")
    print(f"{rule}: {total} changes")
