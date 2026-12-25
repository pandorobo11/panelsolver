"""Workflow regressions for the GUI review prototype."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6 import QtCore, QtGui, QtTest, QtWidgets

from panelsolver.app.gui_components import FlowLayout
from panelsolver.app.gui_theme import ThemeMode, render_application_qss, resolve_theme
from panelsolver.app.main_window import MainWindow
from panelsolver.app.viewer import ViewerPanel
from panelsolver.app.viewer_data import ArtifactViewState, ArtifactViewStatus
from tests.gui import test_cases_panel
from tests.gui.test_viewer_panel import FakePlotter, FakePoly


class WorkbenchTests(test_cases_panel.CasesPanelFixture, unittest.TestCase):
    def panel(self):
        return self.make_panel()[0]

    def viewer(self, spec=None):
        spec = spec or self.panel().spec
        return self.own_widget(
            ViewerPanel(spec, plotter_factory=lambda _parent: FakePlotter())
        )

    def test_flow_centers_different_heights_on_each_wrapped_line(self):
        host = QtWidgets.QWidget()
        flow = FlowLayout(host)
        widgets = [QtWidgets.QWidget(), QtWidgets.QWidget()]
        for widget, height in zip(widgets, (20, 36), strict=True):
            widget.setFixedSize(80, height)
            flow.addWidget(widget)
        flow.setGeometry(QtCore.QRect(0, 0, 200, 80))
        self.assertEqual(
            widgets[0].geometry().center().y(), widgets[1].geometry().center().y()
        )
        self.assertEqual(flow.heightForWidth(200), 36)
        flow.setGeometry(QtCore.QRect(0, 0, 100, 80))
        self.assertEqual(widgets[0].y(), 0)
        self.assertEqual(widgets[1].y(), 28)
        self.assertEqual(flow.heightForWidth(100), 64)

    def test_diagnostics_controls_fit_all_ancestors_when_wrapped(self):
        previous_qss = self.app.styleSheet()
        try:
            for mode in (ThemeMode.LIGHT, ThemeMode.DARK):
                self.app.setStyleSheet(render_application_qss(resolve_theme(mode)))
                panel = self.panel()
                try:
                    panel.show()
                    for counted in (False, True):
                        if counted:
                            panel.logln("[WARN] example warning")
                            panel.logln("[ERROR] example error")
                        for expanded in (False, True):
                            panel.btn_diagnostics.setChecked(expanded)
                            for width in (480, 340):
                                with self.subTest(
                                    theme=mode,
                                    counted=counted,
                                    expanded=expanded,
                                    width=width,
                                ):
                                    panel.resize(width, 740)
                                    for _ in range(3):
                                        self.app.processEvents()
                                    buttons = (
                                        panel.btn_diagnostics,
                                        panel.btn_clear_diagnostics,
                                    )
                                    for button in buttons:
                                        ancestor = button.parentWidget()
                                        while ancestor is not None:
                                            rect = QtCore.QRect(
                                                button.mapTo(ancestor, QtCore.QPoint()),
                                                button.size(),
                                            )
                                            self.assertTrue(
                                                ancestor.rect().contains(rect),
                                                f"{button.text()}: {rect} outside "
                                                f"{ancestor.rect()}",
                                            )
                                            ancestor = ancestor.parentWidget()
                                    required = max(
                                        b.geometry().bottom() + 1 for b in buttons
                                    )
                                    row = panel.diagnostics_row
                                    self.assertGreaterEqual(
                                        row.layout().heightForWidth(row.width()),
                                        required,
                                    )
                                    if counted and width == 340:
                                        self.assertGreater(
                                            buttons[1].y(),
                                            buttons[0].geometry().bottom(),
                                        )
                finally:
                    panel.close()
        finally:
            self.app.setStyleSheet(previous_qss)

    def layout_diagnostics(self, window):
        panel, viewer = window.cases_panel, window.viewer_panel
        objects = {
            "window": window,
            "cases": panel,
            "viewer": viewer,
            "settings": panel.settings_row,
            "execution": panel.execution_row,
            "workers": panel.spin_workers,
            "checkpoint": panel.spin_checkpoint_every_cases,
        }
        objects.update(
            (name, getattr(viewer, name))
            for name in (
                "controls_chrome",
                "viewer_toolbar",
                "scalar_row",
                "colorbar_row",
                "display_row",
                "camera_row",
                "camera_axis_group",
                "cmb_scalar",
                "cmb_cmap",
                "edit_vmin",
                "btn_view_xp",
            )
        )
        lines = [
            f"style={self.app.style().objectName()}, font={self.app.font().toString()}"
        ]
        for name, obj in objects.items():
            minimum = (
                obj.minimumSizeHint()
                if isinstance(obj, QtWidgets.QWidget)
                else obj.minimumSize()
            )
            lines.append(
                f"{name}: hint={obj.sizeHint().width()}, minimum={minimum.width()}, "
                f"actual={obj.geometry().width()}"
            )
        return "\n".join(lines)

    def test_all_columns_and_pinned_selection_preserve_input_order(self):
        panel = self.panel()
        panel.load_input_file("/tmp/input.csv")
        panel.resize(620, 650)
        panel.show()
        self.app.processEvents()
        table = panel.case_table
        self.assertIs(table.model(), table.frozen.model())
        self.assertIs(table.selectionModel(), table.frozen.selectionModel())
        table.selectRow(1)
        expected = panel.selected_case_rows()
        self.assertTrue(
            all(not table.isColumnHidden(c) for c in range(table.columnCount()))
        )
        self.assertEqual(expected, panel.selected_case_rows())
        table.horizontalScrollBar().setValue(table.horizontalScrollBar().maximum())
        self.assertEqual(0, table.frozen.columnViewportPosition(0))
        index = table.model().index(0, 0)
        QtTest.QTest.mouseClick(
            table.frozen.viewport(),
            QtCore.Qt.MouseButton.LeftButton,
            QtCore.Qt.KeyboardModifier.ControlModifier,
            table.frozen.visualRect(index).center(),
        )
        self.assertEqual(
            ["case_b", "case_a"], [r["case_id"] for r in panel.selected_case_rows()]
        )
        panel.btn_clear_selection.click()
        self.assertEqual([], panel.selected_case_rows())
        self.assertEqual(2, len(panel.selected_or_all_case_rows()))
        self.assertEqual("Run scope: all 2 cases", panel.lbl_run_scope.text())
        panel.close()

    def test_frozen_vertical_scroll_and_keyboard_keep_the_same_current_row(self):
        rows = tuple(
            {"case_id": f"case_{n}", "stl_path": "model.stl", "S": 5.0}
            for n in range(80)
        )
        panel = self.make_panel(rows)[0]
        panel.load_input_file("/tmp/scroll-input.csv")
        panel.resize(620, 500)
        panel.show()
        self.app.processEvents()
        table = panel.case_table
        table.setCurrentCell(79, 0)
        table.setFocus()
        QtTest.QTest.keyClick(table, QtCore.Qt.Key.Key_Up)
        self.app.processEvents()
        self.assertEqual(78, table.currentRow())
        self.assertEqual(table.currentIndex(), table.frozen.currentIndex())
        self.assertEqual(table.rowAt(0), table.frozen.rowAt(0))
        self.assertGreater(table.verticalScrollBar().value(), 0)
        panel.close()

    def test_pinned_view_follows_table_focus_without_a_focus_proxy(self):
        panel = self.panel()
        panel.load_input_file("/tmp/focus.csv")
        panel.show()
        panel.activateWindow()
        self.app.processEvents()
        table = panel.case_table
        table.setCurrentCell(1, 0)
        # A proxy to the parent is an ownership cycle that hangs PySide 6.12.1.
        self.assertIsNone(table.frozen.focusProxy())

        flag = QtWidgets.QStyle.StateFlag
        delegate = table.frozen.itemDelegate()

        def states(row):
            view_option = QtWidgets.QStyleOptionViewItem()
            table.frozen.initViewItemOption(view_option)
            cell_option = QtWidgets.QStyleOptionViewItem(view_option)
            delegate.initStyleOption(cell_option, table.model().index(row, 0))
            return (
                bool(view_option.state & flag.State_Active),
                bool(cell_option.state & flag.State_Active),
                bool(cell_option.state & flag.State_HasFocus),
            )

        table.frozen.setFocus()
        self.assertIs(table, self.app.focusWidget())
        self.assertEqual((True, True, True), states(1))
        self.assertEqual((True, True, False), states(0))
        table.clearFocus()
        self.assertFalse(table.hasFocus())
        self.assertEqual((False, False, False), states(1))

    def test_clicked_case_table_takes_arrow_keys_and_tab_leaves_it(self):
        panel = self.panel()
        panel.load_input_file("/tmp/keyboard.csv")
        panel.show()
        panel.activateWindow()
        self.app.processEvents()
        table = panel.case_table
        for view, column in ((table.frozen, 0), (table, 1)):
            with self.subTest(pinned=view is table.frozen):
                panel.btn_pick_input.setFocus()
                index = table.model().index(0, column)
                QtTest.QTest.mouseClick(
                    view.viewport(),
                    QtCore.Qt.MouseButton.LeftButton,
                    pos=view.visualRect(index).center(),
                )
                self.assertIs(table, self.app.focusWidget())
                first = panel.selected_case_rows()
                QtTest.QTest.keyClick(table, QtCore.Qt.Key.Key_Down)
                self.assertEqual(1, table.currentRow())
                self.assertEqual(1, len(panel.selected_case_rows()))
                self.assertNotEqual(first, panel.selected_case_rows())

        # Passing through the table with Tab must not change the run scope.
        table.clearSelection()
        panel.btn_reload_input.setFocus()
        QtTest.QTest.keyClick(panel.btn_reload_input, QtCore.Qt.Key.Key_Tab)
        self.assertIs(table, self.app.focusWidget())
        QtTest.QTest.keyClick(table, QtCore.Qt.Key.Key_Tab)
        self.assertFalse(table.hasFocus())
        self.assertEqual([], panel.selected_case_rows())

    def test_shift_click_range_is_the_same_across_pinned_and_scrolling_parts(self):
        rows = tuple(
            {"case_id": f"case_{n}", "stl_path": "model.stl"} for n in range(80)
        )
        panel = self.make_panel(rows)[0]
        panel.load_input_file("/tmp/range.csv")
        panel.resize(620, 500)
        panel.show()
        panel.activateWindow()
        self.app.processEvents()
        table = panel.case_table
        left = QtCore.Qt.MouseButton.LeftButton
        shift = QtCore.Qt.KeyboardModifier.ShiftModifier
        parts = {"pinned": (table.frozen, 0), "scrolling": (table, 1)}

        def press_and_move(part, rows, modifier, release=True):
            view, column = parts[part]
            positions = [
                view.visualRect(table.model().index(row, column)).center()
                for row in rows
            ]
            QtTest.QTest.mousePress(view.viewport(), left, modifier, positions[0])
            for position in positions:
                # A hand rarely keeps the pointer perfectly still during a click.
                moved = QtCore.QPointF(position + QtCore.QPoint(1, 1))
                self.app.sendEvent(
                    view.viewport(),
                    QtGui.QMouseEvent(
                        QtCore.QEvent.Type.MouseMove,
                        moved,
                        view.viewport().mapToGlobal(moved),
                        QtCore.Qt.MouseButton.NoButton,
                        left,
                        modifier,
                    ),
                )
            if release:
                QtTest.QTest.mouseRelease(
                    view.viewport(), left, modifier, positions[-1]
                )

        def click(part, row, modifier=QtCore.Qt.KeyboardModifier.NoModifier):
            press_and_move(part, [row], modifier)

        def drag(part, first, last, release=True):
            press_and_move(
                part,
                range(first, last + 1),
                QtCore.Qt.KeyboardModifier.NoModifier,
                release,
            )

        def selected():
            return sorted(i.row() for i in table.selectionModel().selectedRows())

        # Qt remembers the modifiers of the last event, also for later tests.
        self.addCleanup(QtTest.QTest.keyClick, table, QtCore.Qt.Key.Key_Escape)
        for scrolled in (0, 30):
            table.verticalScrollBar().setValue(scrolled)
            top = table.rowAt(0)
            for first in parts:
                for second in parts:
                    with self.subTest(scrolled=scrolled, first=first, second=second):
                        click(second, top + 1)
                        click(first, top + 3)
                        click(second, top + 6, shift)
                        self.assertEqual(list(range(top + 3, top + 7)), selected())
                        QtTest.QTest.keyClick(table, QtCore.Qt.Key.Key_Down)
                        click(first, top + 5, shift)
                        self.assertEqual(list(range(top + 5, top + 8)), selected())
                        # A drag also starts the next range where it was pressed.
                        drag(first, top + 2, top + 6)
                        self.assertEqual(list(range(top + 2, top + 7)), selected())
                        QtTest.QTest.keyClick(table, QtCore.Qt.Key.Key_Up, shift)
                        self.assertEqual(list(range(top + 2, top + 6)), selected())
                        click(second, top + 4, shift)
                        self.assertEqual(list(range(top + 2, top + 5)), selected())
                        # A dialog opened during a drag receives the release.
                        drag(first, top + 2, top + 5, release=False)
                        click(second, top + 7)
                        QtTest.QTest.keyClick(table, QtCore.Qt.Key.Key_Up)
                        self.assertEqual([top + 6], selected())
                        click(second, top + 4, shift)
                        self.assertEqual(list(range(top + 4, top + 7)), selected())

    def test_frozen_cells_align_in_both_themes_after_resize_and_scroll(self):
        previous = self.app.styleSheet()
        rows = tuple(
            {"case_id": f"case_{n}", "stl_path": "model.stl"} for n in range(80)
        )
        panel = self.make_panel(rows)[0]
        try:
            panel.load_input_file("/tmp/align.csv")
            panel.show()
            table = panel.case_table
            for mode in (ThemeMode.LIGHT, ThemeMode.DARK):
                self.app.setStyleSheet(render_application_qss(resolve_theme(mode)))
                for height in (500, 650):
                    panel.resize(620, height)
                    table.setRowHeight(1, 45)
                    self.app.processEvents()
                    for value in (0, table.verticalScrollBar().maximum()):
                        table.verticalScrollBar().setValue(value)
                        self.app.processEvents()
                        for row in range(table.rowCount()):
                            main = table.visualRect(table.model().index(row, 0))
                            pinned = table.frozen.visualRect(
                                table.model().index(row, 0)
                            )
                            self.assertEqual(main.height(), pinned.height())
                            self.assertEqual(
                                table.viewport().mapTo(table, main.topLeft()),
                                table.frozen.viewport().mapTo(table, pinned.topLeft()),
                            )
        finally:
            panel.close()
            self.app.setStyleSheet(previous)

    def test_small_window_with_native_styles_themes_and_text_sizes(self):
        previous_font = self.app.font()
        previous_qss = self.app.styleSheet()
        # Unwrap QStyleSheetStyle before recording the platform style name.
        self.app.setStyleSheet("")
        previous_style = self.app.style().objectName()
        # Style names are case-insensitive and the native style may be Fusion.
        styles = dict.fromkeys((previous_style.casefold(), "fusion", "windows"))
        try:
            for style in styles:
                self.app.setStyle(style)
                for mode in (None, ThemeMode.LIGHT, ThemeMode.DARK):
                    self.app.setStyleSheet(
                        ""
                        if mode is None
                        else render_application_qss(resolve_theme(mode))
                    )
                    for scale in (1.0, 1.25):
                        with self.subTest(style=style, theme=mode, scale=scale):
                            font = self.app.font()
                            font.setPointSizeF(previous_font.pointSizeF() * scale)
                            self.app.setFont(font)
                            # Controls are domain-neutral; FMF has the longer
                            # scalar labels (see the scalar selector width test).
                            self.assert_small_window_controls_fit(
                                test_cases_panel.fmf_solver_spec
                            )
        finally:
            self.app.setStyle(previous_style)
            self.app.setStyleSheet(previous_qss)
            self.app.setFont(previous_font)

    def assert_small_window_controls_fit(self, spec_factory):
        panel = self.make_panel(spec_factory=spec_factory)[0]
        viewer = self.viewer(panel.spec)
        window = MainWindow(
            panel.spec,
            cases_panel=panel,
            viewer_panel=viewer,
            persist_layout=False,
        )
        self.own_widget(window)
        try:
            # Measure the widest settings state: advanced checkpoint controls shown.
            panel.btn_advanced_settings.setChecked(True)
            window.resize(1100, 720)
            window.show()
            self.app.processEvents()
            diagnostics = self.layout_diagnostics(window)
            self.assertLessEqual(window.minimumSizeHint().width(), 1100, diagnostics)
            self.assertLessEqual(window.width(), 1100, diagnostics)
            self.assertLessEqual(window.height(), 720, diagnostics)
            for owner, controls in (
                (
                    panel,
                    (
                        panel.input_value,
                        panel.btn_pick_input,
                        panel.btn_reload_input,
                        panel.btn_run,
                        panel.btn_clear_selection,
                        panel.spin_workers,
                        panel.spin_checkpoint_every_cases,
                    ),
                ),
                (
                    viewer,
                    (
                        viewer.btn_save_image,
                        viewer.btn_save_selected_images,
                        viewer.btn_open_vtp,
                        *viewer._camera_buttons,
                        viewer.cmb_scalar,
                        viewer.cmb_cmap,
                        viewer.edit_vmin,
                        viewer.edit_vmax,
                        viewer.btn_auto_range,
                        viewer.chk_edges,
                        viewer.chk_shield_transparent,
                        viewer.chk_overlay_text,
                    ),
                ),
            ):
                for control in controls:
                    self.assertTrue(control.isVisible(), diagnostics)
                    rect = QtCore.QRect(
                        control.mapTo(owner, QtCore.QPoint()),
                        control.size(),
                    )
                    self.assertTrue(owner.rect().contains(rect), diagnostics)
            self.assert_flow_groups_fit(viewer)
            self.assert_flow_groups_fit(panel)
            pick = panel.btn_pick_input.geometry()
            reload = panel.btn_reload_input.geometry()
            self.assertEqual(pick.center().y(), reload.center().y(), diagnostics)
            self.assertGreater(reload.left(), pick.right(), diagnostics)
            for rect in (pick, reload):
                self.assertFalse(
                    panel.input_value.geometry().intersects(rect), diagnostics
                )
            for button in (panel.btn_pick_input, panel.btn_reload_input):
                self.assertGreaterEqual(
                    button.width(), button.minimumSizeHint().width(), diagnostics
                )
        finally:
            window.close()

    def assert_flow_groups_fit(self, viewer):
        for flow in viewer.findChildren(FlowLayout):
            rectangles = []
            for index in range(flow.count()):
                item = flow.itemAt(index)
                if item.isEmpty():
                    continue
                rect = item.geometry()
                self.assertTrue(
                    flow.parentWidget().rect().contains(rect),
                    (flow.parentWidget().rect(), rect),
                )
                self.assertFalse(any(rect.intersects(other) for other in rectangles))
                rectangles.append(rect)

    def test_camera_pairs_wrap_when_native_buttons_have_large_minimum_widths(self):
        viewer = self.viewer()
        group = viewer.camera_axis_group
        group.setParent(None)
        try:
            # Isolate the axis group from platform-dependent selector/export hints.
            # Six 160px buttons cannot share this width, but each +/- pair can.
            for button in viewer._camera_axis_buttons:
                button.setMinimumWidth(160)
            group.resize(400, 200)
            group.show()
            self.app.processEvents()
            self.assertLessEqual(group.minimumSizeHint().width(), 400)
            self.assertEqual(group.width(), 400)
            self.assert_flow_groups_fit(group)
            axes = viewer._camera_axis_buttons
            for positive, negative in zip(axes[::2], axes[1::2], strict=True):
                self.assertEqual(
                    positive.mapTo(group, QtCore.QPoint()).y(),
                    negative.mapTo(group, QtCore.QPoint()).y(),
                )
            self.assertLess(
                axes[0].mapTo(group, QtCore.QPoint()).y(),
                axes[2].mapTo(group, QtCore.QPoint()).y(),
            )
        finally:
            group.close()
            viewer.close()

    def test_themed_control_heights_and_header_units_at_larger_text(self):
        previous_style, previous_font = self.app.styleSheet(), self.app.font()
        try:
            for mode in (ThemeMode.LIGHT, ThemeMode.DARK):
                self.app.setStyleSheet(render_application_qss(resolve_theme(mode)))
                for scale in (1.0, 1.25):
                    font = self.app.font()
                    font.setPointSizeF(previous_font.pointSizeF() * scale)
                    self.app.setFont(font)
                    panel = self.panel()
                    viewer = self.viewer(panel.spec)
                    window = MainWindow(
                        panel.spec,
                        cases_panel=panel,
                        viewer_panel=viewer,
                        persist_layout=False,
                    )
                    self.own_widget(window)
                    panel.load_input_file("/tmp/input.csv")
                    panel.btn_advanced_settings.setChecked(True)
                    window.show()
                    self.app.processEvents()
                    controls = (
                        panel.spin_workers,
                        panel.spin_checkpoint_every_cases,
                        panel.input_value,
                        viewer.cmb_scalar,
                        viewer.cmb_cmap,
                        viewer.edit_vmin,
                        viewer.edit_vmax,
                        viewer.btn_open_vtp,
                        viewer.btn_view_xp,
                        viewer.btn_save_image,
                    )
                    for control in controls:
                        self.assertEqual(
                            panel.btn_run.height(),
                            control.height(),
                            type(control).__name__,
                        )
                    col = panel._table_columns.index("stl_scale_m_per_unit")
                    item = panel.case_table.horizontalHeaderItem(col)
                    self.assertEqual("STL scale\n[m/STL unit]", item.text())
                    self.assertEqual("STL scale [m/STL unit]", item.toolTip())
                    self.assertGreaterEqual(
                        panel.case_table.columnWidth(col),
                        panel.case_table.horizontalHeader().sectionSizeHint(col),
                    )
                    panel.restore_columns(
                        {
                            "shielding_on": {"width": 40},
                            "save_vtp_on": {"width": 40},
                        }
                    )
                    for presentation in panel.spec.case_column_presentations:
                        index = panel._table_columns.index(presentation.name)
                        self.assertGreaterEqual(
                            panel.case_table.columnWidth(index),
                            panel._header_width(index),
                            presentation.name,
                        )
                    self.assertFalse(panel.case_table.showGrid())
                    self.assertFalse(panel.case_table.frozen.showGrid())
                    window.close()
        finally:
            self.app.setFont(previous_font)
            self.app.setStyleSheet(previous_style)

    def test_diagnostics_count_messages_and_cancellation_survives_progress(self):
        panel = self.panel()
        self.assertFalse(panel.btn_clear_diagnostics.isEnabled())
        panel.logln("[WARN] first")
        panel.logln("[ERROR] second")
        panel.logln("[OK] harmless")
        self.assertIn("1 warnings · 1 errors", panel.btn_diagnostics.text())
        panel.show_diagnostics()
        self.assertTrue(panel.btn_diagnostics.isChecked())
        panel._run_worker = SimpleNamespace(cancel=lambda: None)
        panel.cancel_run()
        panel._on_run_progress(2, 10)
        self.assertIn("Cancelling", panel.progress.format())
        panel.btn_clear_diagnostics.click()
        self.assertEqual("", panel.log.toPlainText())
        self.assertEqual("Hide diagnostics", panel.btn_diagnostics.text())
        self.assertTrue(panel.btn_diagnostics.isChecked())
        self.assertFalse(panel.btn_clear_diagnostics.isEnabled())
        self.assertIn("Cancelling", panel.progress.format())
        panel.logln("[WARN] after clear")
        self.assertIn("1 warnings · 0 errors", panel.btn_diagnostics.text())
        self.assertTrue(panel.btn_clear_diagnostics.isEnabled())
        panel.btn_diagnostics.setChecked(False)
        panel.btn_clear_diagnostics.click()
        self.assertEqual("Show diagnostics", panel.btn_diagnostics.text())
        self.assertTrue(panel.log.isHidden())
        panel._run_worker = None
        panel.close()

    def test_empty_recovery_and_manual_state_do_not_claim_current_result(self):
        viewer = self.viewer()
        self.assertEqual(
            [viewer.btn_show_diagnostics],
            viewer.empty_panel.findChildren(QtWidgets.QPushButton),
        )
        self.assertTrue(viewer.btn_show_diagnostics.isHidden())
        self.assertFalse(viewer.cmb_scalar.isEnabled())
        self.assertFalse(viewer.empty_panel.isHidden())
        called = []
        viewer.diagnostics_requested.connect(lambda: called.append(True))
        viewer.set_artifact_view_state(
            ArtifactViewState(ArtifactViewStatus.READ_ERROR, Path("/tmp/bad.vtp"))
        )
        self.assertFalse(viewer.btn_show_diagnostics.isHidden())
        viewer.btn_show_diagnostics.click()
        self.assertEqual([True], called)
        self.assertIn("could not be read", viewer.empty_hint.text())
        viewer.load_vtp("/tmp/manual.vtp", FakePoly({"cp": [0.2, 0.5]}))
        self.assertEqual(
            ArtifactViewStatus.MANUAL_UNMATCHED, viewer.artifact_view_state.status
        )
        self.assertTrue(viewer.cmb_scalar.isEnabled())
        self.assertTrue(viewer.empty_panel.isHidden())
        viewer.close()

    def test_range_fallback_and_partial_auto(
        self,
    ):
        viewer = self.viewer()
        poly = FakePoly({"cp": [0.2, 0.5]})
        viewer.load_vtp("/tmp/manual.vtp", poly)
        self.assertEqual((0.2, 0.5), viewer.plotter.mesh_calls[0][1]["clim"])
        viewer.edit_vmin.setText("0.1")
        viewer.update_view()
        self.assertEqual((0.1, 0.5), viewer.plotter.mesh_calls[0][1]["clim"])
        viewer.edit_vmax.setText("nan")
        viewer.update_view()
        self.assertEqual((0.2, 0.5), viewer.plotter.mesh_calls[0][1]["clim"])
        self.assertTrue(viewer.edit_vmax.property("fluentInvalid"))
        self.assertEqual([0.2, 0.5], list(poly.cell_data["cp"]))
        viewer.clear_range()
        self.assertFalse(viewer.edit_vmax.property("fluentInvalid"))
        viewer.close()

    def test_window_stops_native_plotter_once_before_teardown(self):
        panel = self.panel()
        viewer = self.viewer(panel.spec)
        calls = []
        viewer.plotter.close = lambda: calls.append("closed")
        window = MainWindow(
            panel.spec, cases_panel=panel, viewer_panel=viewer, persist_layout=False
        )
        self.own_widget(window)
        window.close()
        window.close()
        self.assertEqual(["closed"], calls)

    def test_layout_roundtrip_reset_and_domain_isolation(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = QtCore.QSettings(
                str(Path(directory) / "layout.ini"), QtCore.QSettings.Format.IniFormat
            )
            panel = self.panel()
            viewer = self.viewer(panel.spec)
            window = MainWindow(
                panel.spec,
                cases_panel=panel,
                viewer_panel=viewer,
                layout_settings=settings,
            )
            self.own_widget(window)
            panel.load_input_file("/tmp/input.csv")
            column = panel._table_columns.index("ray_backend")
            panel.case_table.setColumnWidth(column, 211)
            panel.btn_diagnostics.setChecked(True)
            settings.setValue(window._layout_key("display"), False)
            settings.setValue(window._layout_key("details"), True)
            window.close()
            settings.setValue(window._layout_key("column_mode"), 2)
            settings.setValue(
                window._layout_key("columns"),
                '{"ray_backend": {"width": 211, "hidden": true}}',
            )
            next_panel = self.panel()
            next_viewer = self.viewer(next_panel.spec)
            next_window = MainWindow(
                next_panel.spec,
                cases_panel=next_panel,
                viewer_panel=next_viewer,
                layout_settings=settings,
            )
            self.own_widget(next_window)
            next_panel.load_input_file("/tmp/input.csv")
            self.assertFalse(next_panel.case_table.isColumnHidden(column))
            self.assertEqual(
                211, next_panel.column_preferences()["ray_backend"]["width"]
            )
            self.assertTrue(next_panel.btn_diagnostics.isChecked())
            self.assertFalse(next_viewer.chk_edges.isHidden())
            self.assertFalse(next_viewer.camera_row.isHidden())
            self.assertEqual([], next_panel.selected_case_rows())
            next_window.reset_layout()
            self.assertFalse(next_panel.btn_diagnostics.isChecked())
            self.assertFalse(settings.contains("layout/v1/Hypersonic/columns"))
            next_window.close()
            # Destroy both windows while their settings directory still exists.
            self.dispose_widget(next_window)
            self.dispose_widget(window)
