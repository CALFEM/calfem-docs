"""Drop ``.. only:: python`` / ``.. only:: matlab`` content of the other language at read time.

Sphinx evaluates ``only`` directives when writing, so the content of a block
for the other language is still read: its labels are registered (duplicate
labels across the two variants of a page) and its index entries end up in the
index of the wrong manual (e.g. ``np.abs`` in the MATLAB manual).

Each manual is built separately with a fixed language tag, so blocks whose
condition uses only the language tags can be resolved while reading. Blocks
that also involve other tags (``html``, ``latex``) are left to Sphinx.
"""
import re

from sphinx import addnodes
from sphinx.transforms import SphinxTransform

LANG_TAGS = {"python", "matlab"}


class ResolveLanguageOnly(SphinxTransform):
    default_priority = 100

    def apply(self, **kwargs):
        for node in list(self.document.findall(addnodes.only)):
            expr = node["expr"]
            names = set(re.findall(r"\w+", expr)) - {"and", "or", "not"}
            if not names or not names <= LANG_TAGS:
                continue
            if self.app.tags.eval_condition(expr):
                node.replace_self(node.children)
            else:
                node.parent.remove(node)


def setup(app):
    app.add_transform(ResolveLanguageOnly)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
