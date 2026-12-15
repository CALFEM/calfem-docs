"""Add a "Used in" field to each function page, listing the examples that call it.

The example pages of the manual being built (``exs_*``, ``exd_*``, ``exn_*``
included from ``examples.rst``; the ``*_ml`` versions in the MATLAB manual)
are scanned for function calls in their code blocks: ``cfc.name(`` and
friends in Python, ``name(`` in MATLAB. A call counts when ``name`` is a
documented function, that is a label whose section title is the name. The
field is inserted after ``Syntax`` in the function's field list and links to
each example, in the order of the examples chapter.
"""
import re
from pathlib import Path

from docutils import nodes
from sphinx import addnodes
from sphinx.transforms.post_transforms import SphinxPostTransform

INCLUDE = re.compile(r"^\s*\.\. include::\s+(\S+)\.rst", re.M)
BLOCK = re.compile(r"^([ \t]*)\.\. code-block::\s*(python|matlab)\s*\n((?:\1[ \t]+\S.*\n|[ \t]*\n)*)", re.M)
PY_CALL = re.compile(r"\bcf[a-z]\.(\w+)\s*\(")
ML_CALL = re.compile(r"(?<![\w.])(\w+)\s*\(")


def _example_calls(app):
    src = Path(app.srcdir)
    lang = "matlab" if app.tags.has("matlab") else "python"
    text = (src / "examples.rst").read_text(encoding="utf-8")
    pages = [p for p in INCLUDE.findall(text) if p.endswith("_ml") == (lang == "matlab")]
    calls = {}
    for page in pages:
        page_text = (src / f"{page}.rst").read_text(encoding="utf-8").replace("\r\n", "\n")
        names = set()
        for _indent, blang, body in BLOCK.findall(page_text):
            if blang != lang:
                continue
            names |= set((PY_CALL if lang == "python" else ML_CALL).findall(body))
        for name in names:
            calls.setdefault(name, []).append(page)
    return calls


def builder_inited(app):
    app.env.calfem_example_calls = _example_calls(app)


class UsedInExamples(SphinxPostTransform):
    default_priority = 5  # before the reference resolver

    def run(self, **kwargs):
        calls = getattr(self.env, "calfem_example_calls", {})
        labels = self.env.domaindata["std"]["labels"]
        for name, pages in calls.items():
            target = labels.get(name.lower())
            # no docname test: the LaTeX builder runs this on one assembled document
            if not target or target[2] != name:
                continue
            section = next((s for s in self.document.findall(nodes.section)
                            if target[1] in s["ids"]), None)
            if section is None:
                continue
            flist = next((c for c in section.children if isinstance(c, nodes.field_list)), None)
            if flist is None:
                continue
            para = nodes.paragraph()
            for i, page in enumerate(pages):  # in the order of examples.rst
                if i:
                    para += nodes.Text(", ")
                xref = addnodes.pending_xref(
                    "", refdomain="std", reftype="keyword", reftarget=page.lower(),
                    refexplicit=True, refwarn=False, refdoc=self.env.docname)
                xref += nodes.literal(page.removesuffix("_ml"), page.removesuffix("_ml"),
                                      classes=["code"])
                para += xref
            field = nodes.field("", nodes.field_name("", "Used in"), nodes.field_body("", para))
            names = [f[0].astext() for f in flist.children]
            pos = names.index("Syntax") + 1 if "Syntax" in names else len(names)
            flist.insert(pos, field)


def setup(app):
    app.connect("builder-inited", builder_inited)
    app.add_post_transform(UsedInExamples)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
