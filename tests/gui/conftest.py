"""Fail the GUI test that leaves a native panel or window to Python cyclic GC."""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6 import QtWidgets

from panelsolver.app.cases_panel import CasesPanel
from panelsolver.app.main_window import MainWindow


def _native_panels() -> list[QtWidgets.QWidget]:
    if QtWidgets.QApplication.instance() is None:
        return []
    return [
        widget
        for widget in QtWidgets.QApplication.allWidgets()
        if isinstance(widget, (CasesPanel, MainWindow))
    ]


@pytest.fixture(autouse=True)
def no_leaked_native_panels():
    """A leaked widget could later be collected by a Qt worker (issue #297)."""
    before = _native_panels()
    yield
    # unittest cleanups have already run, so every owned widget must be gone.
    leaked = [type(w).__name__ for w in _native_panels() if w not in before]
    assert not leaked, f"test left native GUI widgets alive: {leaked}"
