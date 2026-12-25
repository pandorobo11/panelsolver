"""Offline Panel Solver manual."""

import re
import sys
from pathlib import Path

from docutils import nodes

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
project = "Panel Solver"
extensions = ["panelsolver_docs_math"]
nitpicky = True
smartquotes = False
templates_path = ["_templates"]
html_theme = "pydata_sphinx_theme"
html_theme_options = {
    "navbar_center": [],
    "navbar_end": ["theme-switcher"],
    "footer_start": [],
    "footer_end": [],
}
html_sidebars = {"**": ["sidebar-collapse.html", "site-navigation.html"]}
html_title = project
html_copy_source = False
html_show_sourcelink = False
html_show_sphinx = False
html_show_copyright = False
html_use_index = False
html_static_path = ["assets/stylesheets"]
html_css_files = ["panelsolver-docs.css"]
# Search snippets fetch each result page, which browsers block over file://.
html_show_search_summary = False
html_math_renderer = "mathml"


def _nested_literals(app, doctree, docname):
    """Allow inline literals in emphasized captions and explicit ref titles."""
    for node in doctree.findall(
        lambda n: isinstance(n, (nodes.emphasis, nodes.inline))
    ):
        if isinstance(node, nodes.inline) and "std-ref" not in node["classes"]:
            continue
        for child in list(node.children):
            if isinstance(child, nodes.Text) and "``" in child:
                parts = re.split(r"``([^`]+)``", str(child))
                node.replace(
                    child,
                    [
                        nodes.literal(text=value) if i % 2 else nodes.Text(value)
                        for i, value in enumerate(parts)
                    ],
                )


def _published_anchors(app, doctree, docname):
    """Keep existing deep links without adding unstable numbered permalinks."""
    for section in doctree.findall(nodes.section):
        # An explicit label matching the heading slug generates a second ID.
        ids = section["ids"]
        ids[1:] = [i for i in ids[1:] if not re.fullmatch(r"id\d+", i)]
        if (
            docname == "reference/python-api"
            and "api-summary-csv-vtp-correspondence" in ids
        ):
            ids.append("api--summary-csv--vtp-correspondence")


def setup(app):
    app.connect("doctree-resolved", _published_anchors)
    app.connect("doctree-resolved", _nested_literals)
