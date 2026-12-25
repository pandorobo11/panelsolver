"""Prerender MyST math as offline MathML during Sphinx HTML builds."""

import re
from xml.etree import ElementTree

from docutils import nodes
from latex2mathml.converter import convert
from sphinx.errors import ExtensionError


def _render(translator, node, display):
    latex = node.astext().strip()
    try:
        markup = convert(latex, display=display)
        root = ElementTree.fromstring(markup)
        text = "".join(root.itertext()).strip()
        if (
            not text
            or root.find(".//{*}merror") is not None
            or re.search(r"\\[A-Za-z]", text)
        ):
            raise ValueError("empty or unresolved MathML")
    except Exception as exc:
        raise ExtensionError(f"Invalid LaTeX {latex!r}: {exc}") from exc
    translator.body.append(markup)
    raise nodes.SkipNode


def visit_inline(translator, node):
    _render(translator, node, "inline")


def visit_block(translator, node):
    _render(translator, node, "block")


def setup(app):
    app.add_html_math_renderer(
        "mathml",
        inline_renderers=(visit_inline, None),
        block_renderers=(visit_block, None),
    )
