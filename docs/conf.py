"""Offline Panel Solver manual."""

import sys
from pathlib import Path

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
