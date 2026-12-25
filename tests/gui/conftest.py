"""Fail the GUI test that leaves a native panel or window to Python cyclic GC."""

from __future__ import annotations

import os
import threading

import pytest
from PySide6 import QtCore

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from panelsolver.app.cases_panel import CasesPanel
from panelsolver.app.main_window import MainWindow


@pytest.fixture(autouse=True)
def native_panels_die_on_the_gui_thread(monkeypatch):
    """A panel left to cyclic GC could be collected by a Qt worker (issue #297)."""
    gui_thread = threading.get_ident()
    created: list[str] = []
    destroyed: dict[int, int] = {}

    def watch(cls):
        original = cls.__init__

        def initialize(self, *args, **kwargs):
            original(self, *args, **kwargs)
            token = len(created)
            created.append(cls.__name__)
            # Capture only a token, never the widget whose lifetime we measure.
            # Direct: a queued signal from another thread would never arrive.
            self.destroyed.connect(
                lambda: destroyed.__setitem__(token, threading.get_ident()),
                QtCore.Qt.ConnectionType.DirectConnection,
            )

        monkeypatch.setattr(cls, "__init__", initialize)

    watch(CasesPanel)
    watch(MainWindow)
    yield
    # unittest cleanups have already run, so every owned widget must be gone.
    leaked = [name for token, name in enumerate(created) if token not in destroyed]
    assert not leaked, f"test left native GUI widgets alive: {leaked}"
    foreign = [created[t] for t, thread in destroyed.items() if thread != gui_thread]
    assert not foreign, f"destroyed outside the GUI thread: {foreign}"
