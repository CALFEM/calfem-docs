"""Keep a tab label on the same page as its content in the PDF.

The example pages use ``.. tab::`` (sphinx_tabs). In LaTeX a tab label such
as "Output" is a plain paragraph, so a page break can fall between the label
and the code block below it. Sphinx moves a code block that does not fit to
the next page (it reserves 5 lines), which leaves the label alone at the
bottom of the page.

This post-transform, for the LaTeX builder only, puts ``\\Needspace`` in front
of each tab label: the label and the first lines of its content start a new
page together when less than 7 lines are left.

For builders other than HTML, sphinx_tabs gives each tab as plain containers
without classes: container(container(container(paragraph)), container(...)),
the label paragraph first and the panel second.
"""
from docutils import nodes
from sphinx.transforms.post_transforms import SphinxPostTransform

NEEDSPACE = r"\Needspace{7\baselineskip}"


class KeepTabLabelWithContent(SphinxPostTransform):
    default_priority = 400
    builders = ("latex",)

    def run(self, **kwargs):
        for tab in list(self.document.findall(nodes.container)):
            if is_tab(tab):
                raw = nodes.raw("", NEEDSPACE + "\n", format="latex")
                tab.parent.insert(tab.parent.index(tab), raw)


def plain(node):
    return isinstance(node, nodes.container) and not node.get("classes")


def is_tab(node):
    """container(container(container(paragraph)), container(...))"""
    if not (plain(node) and len(node) == 2 and plain(node[0]) and plain(node[1])):
        return False
    head = node[0]
    return (len(head) == 1 and plain(head[0]) and len(head[0]) == 1
            and isinstance(head[0][0], nodes.paragraph))


def setup(app):
    app.add_post_transform(KeepTabLabelWithContent)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
