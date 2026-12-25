"""Offline Panel Solver manual."""

import sys
from pathlib import Path

from pygments.lexers.special import TextLexer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
project = "Panel Solver"
extensions = ["myst_parser", "panelsolver_docs_math"]
myst_enable_extensions = ["dollarmath"]
myst_fence_as_directive = ["math"]
myst_heading_anchors = 6
myst_update_mathjax = False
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


def setup(app):
    app.add_lexer("csv", TextLexer)
