"""Count which formatting conventions the manual's pages use.

Usage:  python -I review/scripts/style_survey.py source

Used to derive review/style.md from majority practice; rerun to see how far
the pages have converged.
"""
import re, sys
from collections import Counter, defaultdict
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "source")
pages = {p.stem: p.read_text(encoding="utf-8") for p in sorted(src.glob("*.rst"))}
raw = {p.stem: p.read_bytes() for p in sorted(src.glob("*.rst"))}
FIELDS = r"(Purpose|Syntax|Description|Theory|Example|Examples|Note|See also)"
tally = defaultdict(Counter)
where = defaultdict(lambda: defaultdict(list))


def count(aspect, value, page, n=1):
    tally[aspect][value] += n
    if page not in where[aspect][value]:
        where[aspect][value].append(page)


for name, t in pages.items():
    lines = t.replace("\r\n", "\n").split("\n")
    b = raw[name]
    count("line endings", "CRLF" if b"\r\n" in b else "LF", name)
    count("final newline", "yes" if b.endswith(b"\n") else "no", name)
    if any(l.rstrip() != l for l in lines):
        count("trailing whitespace", "present", name)
    if "\t" in t:
        count("tabs", "present", name)

    # Field list layout: what follows ":Field:"?
    for i, l in enumerate(lines):
        m = re.match(rf"^(\s*):{FIELDS}:(.*)$", l)
        if not m:
            continue
        rest = m.group(3).strip()
        if rest:
            layout = "text on same line"
        else:
            nxt = next((k for k in range(i + 1, len(lines)) if lines[k].strip()), None)
            if nxt is None:
                layout = "empty (end of file)"
            else:
                blank = nxt > i + 1
                ind = len(lines[nxt]) - len(lines[nxt].lstrip()) - len(m.group(1))
                if ind <= 0:
                    layout = "body NOT indented (breaks field list)"
                else:
                    layout = f"{'blank line, ' if blank else 'no blank line, '}indent {ind}"
        count("field body layout", layout, name)

    # Directive style
    for m in re.finditer(r"^\s*\.\. (code-block|code|sourcecode)::\s*(\S*)", t, re.M):
        count("code directive", f"{m.group(1)}:: {m.group(2) or '(no language)'}", name)

    # Inline variable markup
    count("inline code role", ":code:`x`", name, len(re.findall(r":code:`", t)))
    count("inline code role", "``x``", name, len(re.findall(r"(?<![`\w])``[^`]+``", t)))
    if re.search(r":code:`[^`]*\\", t):
        count("LaTeX inside :code:", "present", name)

    # Bold matrices
    count("bold math", r"{\mathbf{K}}", name, len(re.findall(r"\{\\mathbf\{\w+\}\}", t)))
    count("bold math", r"\mathbf{K}", name, len(re.findall(r"(?<!\{)\\mathbf\{\w+\}", t)))
    count("bold math", r"\bf / \boldsymbol", name, len(re.findall(r"\\bf\b|\\boldsymbol", t)))

    # Page heading
    for i in range(1, len(lines)):
        if re.fullmatch(r"([=\-^~*#\"'])\1{2,}", lines[i]) and lines[i - 1].strip() and not re.fullmatch(r"([=\-^~*#])\1+", lines[i - 1]):
            over = i >= 2 and lines[i - 2] == lines[i]
            count("first heading", ("overline+" if over else "") + lines[i][0], name)
            if len(lines[i]) != len(lines[i - 1]):
                count("heading underline length", "mismatch", name)
            break

    # Label and index
    first = [l for l in lines if l.strip()][:3]
    has_label = any(re.match(rf"^\.\. _{re.escape(name)}:", l) for l in lines)
    count("label .. _<page>:", "present" if has_label else "absent", name)
    if re.search(r"^\.\. index::", t, re.M):
        style = "single:/pair: entries" if re.search(r"^\s+(single|pair):", t, re.M) else "comma list"
        count("index directive", style, name)
    else:
        count("index directive", "absent", name)

    # Figures
    for m in re.finditer(r":width:\s*(\S+)", t):
        count("figure width", m.group(1), name)
    count("figure html/latex pairs", "only:: html", name, len(re.findall(r"only:: html", t)))
    count("figure html/latex pairs", "only:: latex", name, len(re.findall(r"only:: latex", t)))

    # Python module prefixes in syntax
    for m in re.finditer(r"\b(cf[a-z]*)\.\w+\(", t):
        count("python prefix", m.group(1), name)

    # Purpose sentence form
    m = re.search(r":Purpose:\s*\n?\s*(.+)", t)
    if m:
        s = m.group(1).strip()
        count("purpose ends with period", "yes" if s.endswith(".") else "no", name)
        first_word = s.split()[0] if s.split() else ""
        count("purpose first word", first_word, name)

    # Spelling / terminology variants
    for pat, label in [
        (r"two[ -]dimensional|three[ -]dimensional|one[ -]dimensional", None),
        (r"cross[ -]section(al)? area", None),
        (r"modulus of elasticity|Young's modulus|Young’s modulus|elastic modulus", None),
        (r"visuali[sz]\w*", None), (r"normali[sz]\w*", None), (r"initiali[sz]\w*", None),
        (r"Poisson['’]s ratio", None), (r"\b[Dd]egrees? of freedom\b|\bdofs?\b|\bDOFs?\b", None),
        (r"isoparametric|iso-parametric", None), (r"[Ee]igen ?values?|[Ee]igen-values?", None),
    ]:
        for m in re.finditer(pat, t):
            count("terminology: " + pat.split("|")[0][:24], m.group(0).lower() if "dof" not in pat else m.group(0), name)

for aspect in tally:
    print(f"\n== {aspect}")
    for value, n in tally[aspect].most_common():
        pages_ = where[aspect][value]
        ex = f"   e.g. {pages_[:8]}" if len(pages_) <= 25 else ""
        print(f"  {n:5d} ({len(pages_):3d} files)  {value}{ex}")
