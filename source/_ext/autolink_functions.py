"""Link inline code that names a documented function to the function's page.

Every function page starts with a label equal to its name (``.. _bar2e:``)
and a section titled with that name. Text such as ``:code:`bar2e``` or
````assem```` on another page is turned into a cross-reference to that
section, keeping the code formatting. A prefix ``cfc.``, ``cfv.`` or ``cfu.``
is allowed (``cfc.bar2e``).

Only exact matches are linked: the label must exist in this manual and its
section title must equal the name. Mentions inside the function's own
section, inside titles and inside existing references are left alone. The
links are made as pending cross-references, so they resolve in every builder
(HTML and LaTeX). The ``keyword`` type is used because it keeps the
code node as the link text, where ``ref`` replaces it with the section title.
"""
import re

from docutils import nodes
from sphinx import addnodes
from sphinx.transforms.post_transforms import SphinxPostTransform

PREFIX = re.compile(r"^(?:cfc|cfv|cfu)\.")
NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class AutolinkFunctions(SphinxPostTransform):
    # before sphinx.transforms.post_transforms.ReferencesResolver (10)
    default_priority = 5

    def run(self, **kwargs):
        labels = self.env.domaindata["std"]["labels"]
        for lit in list(self.document.findall(nodes.literal)):
            text = lit.astext()
            name = PREFIX.sub("", text)
            if not NAME.match(name):
                continue
            target = labels.get(name.lower())
            if not target or target[2] != name:
                continue
            if self._skip(lit, target[1]):
                continue
            xref = addnodes.pending_xref(
                "", refdomain="std", reftype="keyword", reftarget=name.lower(),
                refexplicit=True, refwarn=False, refdoc=self.env.docname)
            new = lit.deepcopy()
            xref += new
            lit.replace_self(xref)

    @staticmethod
    def _skip(node, labelid):
        parent = node.parent
        while parent is not None:
            if isinstance(parent, (nodes.reference, addnodes.pending_xref,
                                   nodes.title, nodes.literal_block,
                                   addnodes.desc_signature)):
                return True
            if isinstance(parent, nodes.section) and labelid in parent["ids"]:
                return True
            parent = parent.parent
        return False


def setup(app):
    app.add_post_transform(AutolinkFunctions)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
