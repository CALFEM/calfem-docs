"""Find text in the wrong language in the built HTML manuals.

Reads the HTML of both manuals (so ``only::`` filtering and includes are already
applied) and reports, per section:

* code blocks in the other manual's language (a MATLAB block in the Python
  manual is allowed in a section that carries the "MATLAB only" note);
* prose (text outside code blocks) with patterns that belong to the other
  language, e.g. ``Ed(1,:)`` or ``zeros(`` in the Python manual, ``np.`` or
  ``Python`` in the MATLAB manual. Sections with the "MATLAB only" note may
  mention MATLAB, and pages that compare the languages on purpose are skipped.

Usage:

    python review/scripts/parity_check.py HTML_PYTHON_DIR HTML_MATLAB_DIR

Needs BeautifulSoup (bs4). Exit status 1 if anything is reported.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

from bs4 import BeautifulSoup

PROSE = {
    # patterns that should not appear in the prose of the given manual
    "python": {
        "MATLAB indexing": r"\b[A-Za-z]\w*\((?:\s*:\s*,[^()]*|[^()]*,\s*:\s*)\)",
        "MATLAB call": r"(?<![\w.])(?:zeros|ones|eye|size|length|sparse|num2str|disp)\(",
        "MATLAB file": r"\.m\b(?![\w-])|\bm-file",
        "MATLAB comment/continuation": r"(?<!\S)%(?=\s)|\.\.\.(?=\s*$)",
        "mentions MATLAB": r"\bMATLAB\b",
    },
    "matlab": {
        "Python module": r"\b(?:np|cfc|cfv|cfu|cfm|cfg|plt)\.\w",
        "Python word": r"\b(?:Python|NumPy|numpy|ndarray|None|import|matplotlib)\b",
        "0-based indexing": r"\b[A-Za-z]\w*\[\s*[\d:]",
    },
}
OTHER = {"python": "matlab", "matlab": "python"}

# Pages whose prose compares the languages on purpose (prose is not checked).
COMPARE_PAGES = {"python": {"general_purpose_python.html", "matrix_functions.html"}, "matlab": set()}


def section_of(node):
    for parent in node.parents:
        if parent.name == "section" and parent.get("id"):
            return parent["id"]
    return "?"


def scan(manual, root):
    hits = defaultdict(list)
    for page in sorted(Path(root).rglob("*.html")):
        if page.name in ("genindex.html", "search.html", "py-modindex.html"):
            continue
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        body = soup.find(attrs={"role": "main"}) or soup.body
        if body is None:
            continue
        noted = set()
        for adm in body.find_all(class_="admonition"):
            if "MATLAB only" in adm.get_text() or "MATLAB built-in" in adm.get_text():
                noted.add(section_of(adm))
        for div in body.find_all("div", class_=re.compile(r"^highlight-")):
            lang = next(c for c in div["class"] if c.startswith("highlight-"))[10:]
            sec = section_of(div)
            if lang == OTHER[manual] and not (manual == "python" and sec in noted):
                first = div.get_text().strip().split("\n")[0][:60]
                hits[(page.name, sec)].append(f"{lang} code block: {first!r}")
            div.decompose()
        if page.name in COMPARE_PAGES[manual]:
            continue
        for node in body.find_all(["p", "li", "td", "dd", "th"]):
            if node.find(["p", "li", "td", "dd"]):
                continue  # only innermost text containers
            text = " ".join(node.get_text(" ").split())
            sec = section_of(node)
            for what, pat in PROSE[manual].items():
                if what == "mentions MATLAB" and sec in noted:
                    continue  # the "MATLAB only" note and its text
                for m in re.finditer(pat, text):
                    s = max(0, m.start() - 40)
                    hits[(page.name, sec)].append(
                        f"{what}: ...{text[s:m.end() + 30]}..."
                    )
    return hits


def main(argv):
    total = 0
    for manual, root in (("python", argv[0]), ("matlab", argv[1])):
        hits = scan(manual, root)
        n = sum(len(v) for v in hits.values())
        total += n
        print(f"== {manual} manual: {n} hits in {len(hits)} sections")
        for (page, sec), items in sorted(hits.items()):
            print(f"  {page}#{sec}")
            for it in dict.fromkeys(items):
                print(f"      {it}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
