# GUI visual smoke on macOS

Use the repository-owned macOS helper when a GUI change needs inspection of the
real `MainWindow`, including the PyVista/VTK `QtInteractor`, through Computer
Use. This is development tooling; it does not change or package the production
GUI.

## Prerequisites

macOS 14.4 or newer and Python 3.12 or newer are required. On Apple Silicon Macs,
the optional `rayaccel` extra still requires Python 3.12 or 3.13 and macOS 15 or
newer (`embreex4` packages exist only for those). Python 3.12 is the CI
baseline. Prepare the locked local environment from the repository root:

```bash
uv sync --locked --python 3.12 --extra rayaccel --group docs
.venv/bin/python scripts/build_macos_visual_app.py
```

The second command requires Xcode Command Line Tools (`xcrun clang`). It builds
the native executable for the current Mac inside the existing app bundle. The
generated executable is ignored by Git; build it after cloning and rebuild it
after changes to `tools/macos/visual_launcher.m`. Close the helper before
rebuilding it. No Python headers, fixed Python library link, or new production
dependency is needed; the launcher uses macOS Foundation and `dlopen`.

The helper resolves the repository root from its own bundle location. It uses
`.venv/bin/python` when available and otherwise falls back to `uv run --locked`.
A short isolated Python subprocess reports that interpreter's shared-library
path; the native launcher loads it and calls `Py_BytesMain` in its own process.
The GUI still runs `scripts/gui_visual_smoke.py` with the original arguments,
checkout working directory and normal-display environment. Python's
`sys.executable` remains the selected interpreter so multiprocessing workers
start ordinary Python processes rather than recursively opening this app.

No developer-specific checkout or interpreter path is compiled into the helper.
Runtime discovery happens on every launch, including after moving the checkout
or replacing its environment. CPython must provide a shared library or framework;
discovery/load failures print a diagnostic to stderr and exit nonzero. The GUI
script's exit status is returned unchanged. Use `open --stderr /tmp/visual.log`
to retain diagnostics for Finder/Launch Services launches, or invoke
`Contents/MacOS/PanelSolverVisualNative` directly when an automation needs the
actual process exit status (`open -W` waits, but is not the child's exit status).

## Launch

From the repository root, resolve the helper in the current physical checkout
and open an ordinary production-composed window that follows the system theme:

```bash
visual_app="$(pwd -P)/tools/macos/PanelSolverVisual.app"
printf '%s\n' "$visual_app"
open "$visual_app" --args --domain fmf --theme system
```

Keep the printed absolute path: pass that exact path to Computer Use so the
launched bundle and the inspected bundle come from the same checkout.

The development-only launcher accepts:

- `--domain fmf|hypersonic`;
- `--theme light|dark|system`;
- `--input PATH` to load a supported CSV/XLSX/XLSM file after the window opens;
- `--row N` to select and focus a zero-based row after loading the input.

For a representative state containing loaded cases, an enabled Run button, a
disabled Cancel button, and a focused selected row, use:

```bash
open "$visual_app" --args \
  --domain hypersonic \
  --theme light \
  --input examples/hypersonic/pressure_models.csv \
  --row 0
```

Repeat with `--theme dark` for the dark-theme inspection. Close the first helper
instance before launching the second one. If matching generated VTP outputs are
already present beside the input, selecting the row also exercises the normal
artifact-matching path and displays the real VTP. The helper does not generate
or copy solver output.

## Capture without Computer Use

For a stable `MainWindow` state, the helper can save the Qt client area without
using Computer Use or macOS Screen Recording permission. For non-interactive
automation, remove any old image, launch a new helper instance with `open -W -n`
so the command waits for that instance to exit, and verify that a nonempty image
was written:

```bash
shot="/tmp/panelsolver-hypersonic-light.png"
rm -f -- "$shot"
open -W -n "$visual_app" --args \
  --domain hypersonic \
  --theme light \
  --input examples/hypersonic/pressure_models.csv \
  --row 0 \
  --screenshot "$shot" \
  --quit-after-screenshot
test -s "$shot"
```

The non-interactive path validates the input and requested row before opening
the GUI. Invalid input, an out-of-range row, state-preparation failure, or image
capture failure exits nonzero and does not attempt the screenshot. Removing an
old image first and checking it after `open -W -n` prevents a failed run from
being mistaken for a fresh capture. Use `--stderr PATH` with `open` when an
automation runner needs the helper's diagnostics in a file.

The capture combines Qt's client-area image with the real `QtInteractor`
viewport exported through PyVista. This avoids the blank native child surface
that `QWidget.grab()` produces when used alone and preserves HiDPI output. The
result includes the cases panel, selection and focus state, log, VTK viewport,
viewer controls, and enabled/disabled state. It does not include the native
title bar, window shadow, separate dialogs, open menus, or tooltips.

The ordinary interactive workflow remains the earlier `open "$visual_app"`
form without `--quit-after-screenshot`: it leaves the GUI open and retains the
normal validation dialogs for a person to inspect. A screenshot may still be
requested in that mode, but `open` is asynchronous and must not be used as a
completion signal for downstream automation.

This is still a normal-display workflow. Do not set `QT_QPA_PLATFORM=offscreen`
or `PYVISTA_OFF_SCREEN`; those limitations remain unchanged. Use Computer Use
when evidence must include native window chrome or interaction with transient or
separate windows.

## Computer Use target

Use the absolute path printed during launch as the Computer Use app target. For
example, pass the fully expanded value in this form:

```text
/absolute/path/to/current/checkout/tools/macos/PanelSolverVisual.app
```

The `open "$visual_app"` target and the path passed to Computer Use must identify
the same bundle. The stable bundle identifier remains available as a shorter
target when only one matching bundle is registered:

```text
io.github.pandorobo11.panelsolver.visual-smoke
```

Multiple checkouts or Codex worktrees can each contain this app. Launch Services
may register more than one copy, all with the intentionally stable bundle ID, so
Computer Use can reject the bundle-ID target as ambiguous. If that happens,
switch to the current checkout's absolute app path; the path uniquely selects
the intended copy without changing its bundle ID.

The app's native executable remains the running process while Python executes
inside it. In a macOS 27.0.1 investigation, the former shell/`exec` launcher
left `NSRunningApplication.processIdentifier` at `-1` despite a live Python
process, and Computer Use timed out. A native launcher that also used `exec`
reproduced the same failure; in-process Python kept a valid PID and permitted
real GUI inspection. This is an observed launch-identity issue, not evidence
that Qt accessibility or screen-recording permissions should be disabled.
Inspect the fresh accessibility tree after every action and use it to locate
the current controls. This helper does not change the installed
`panelsolver-gui` command or the numerical product.

Capture evidence should normally show:

- the complete `MainWindow` and native title bar;
- CasesPanel input path, table, selection, spin controls, Run/Cancel, progress,
  and log;
- the real VTK canvas plus ViewerPanel combo boxes, checkboxes, range fields,
  camera buttons, and export state;
- keyboard focus, selected row, enabled/disabled controls, and both themes.

Keep incidental screenshots outside the repository and attach them to the
relevant issue or pull request. Commit screenshots only when they are an
intentional part of durable documentation.

## GUI evidence privacy

Before uploading a GUI screenshot, recording, or companion evidence to GitHub,
remove developer- and machine-specific paths from every value the artifact or
capture tooling can emit. For a pixel screenshot, sanitize rendered widgets,
table cells, visible logs, and captured tooltip or status text. When uploading
an accessibility/UI-tree or text dump, also sanitize emitted accessible text,
hidden serialized text, What's This content, and other captured metadata.
Prefer a runtime-only sanitized capture from the real GUI, and never upload a
raw Computer Use capture first and attempt to redact it afterward.

Sanitization must preserve the geometry and state being evaluated. Do not let
redaction trigger autosizing, column resizing, reflow, wrapping, minimum-size
changes, control repositioning or visibility changes, or changes to focus,
checked, or running state. Preserve representative text width, or sanitize
after layout and width calculation without retriggering autosizing or reflow.

Inspect each upload candidate visually and, where available and practical, use
text and metadata checks such as OCR, embedded-string scanning, and metadata
inspection. Cover macOS, Linux, and Windows user-profile, checkout/worktree,
and temporary paths, including drive-letter and environment-based Windows
forms, as well as local usernames and temporary output paths. Upload only the
verified sanitized files.

## Maintained GUI-guide screenshots

Regenerate both committed light-theme screenshots in `docs/assets/screenshots/`
from a prepared development environment with one normal-display command:

```bash
python scripts/generate_docs_gui_screenshots.py
```

The generator copies the Hypersonic pressure-model input and its geometry to a
temporary workspace, calculates `newt_pm` through the current GUI adapter/runtime
path, loads the temporary input into the real `MainWindow`, and reuses this
helper's Qt/VTK compositor. It validates the empty and current-result Viewer
states before capture and replaces the visible input path with its stable example
path after layout. It writes only `gui-overview.png` and `gui-result.png` to the
repository; calculation outputs remain temporary.

## Why normal display is required

Do not set either of these variables for this workflow:

```text
QT_QPA_PLATFORM=offscreen
PYVISTA_OFF_SCREEN
```

On macOS, `pyvistaqt.QtInteractor` connects Qt's native widget handle to VTK's
Cocoa render window. Qt's offscreen platform can return a placeholder `winId`
without a native Cocoa `NSView`; VTK then fails while configuring its native
render window and the process may exit with status 139. Opening this helper app
through Launch Services attaches the process to the normal WindowServer and
provides the native view required by the real interactor.

Headless GUI tests should continue to inject a lightweight plotter/interactor
where appropriate. The helper is for visual validation, not a production VTK
workaround and not a replacement for focused automated tests.

## macOS table accessibility dependency

macOS requires `pyside6>=6.12.1,<7`, while Windows and Linux stay at
`pyside6>=6.9.3,<7`. Do not lower the macOS lower bound below 6.12.1, and keep
normal table accessibility enabled.

Qt had two native table-accessibility crashes on macOS:

- **QTBUG-134784** (cell lifetime): reading native cell contents and
  then destroying the table crashes on Qt 6.9.0. It is fixed in Qt 6.9.1.
- **[QTBUG-149612](https://bugreports.qt.io/browse/QTBUG-149612)** (selected
  cell): resolving a selected cell deletes the table's accessibility interface.
  It affects Qt 6.11.2 and 6.12.0 and is fixed in Qt 6.12.1.

PySide6/Qt 6.12.1 is the first tested release that passes both checks. Requiring
it resolves issue #284, which applied to v0.1.0 and v0.2.0rc1.

`tests/gui/test_macos_accessibility.py` runs both native probes in an isolated
normal-display process against the Cocoa bridge, covering both `QTableWidget`
and `FrozenCaseTable` (including the pinned Case ID view):

- the selected-cell probe checks that inspecting native rows, cells, and
  selections preserves the parent table accessibility interface (QTBUG-149612);
- the cell-lifetime probe reads native cell text, destroys the table, and
  drains the autorelease pool (QTBUG-134784).

Observed results on macOS: Qt 6.9.0 crashes in the cell-lifetime probe,
Qt 6.11.2 and 6.12.0 crash in the selected-cell probe, and Qt 6.12.1 passes
both. The probes open real windows for a moment and need a normal display, but
they do not need Computer Use or accessibility permission. Offscreen or
Python-only checks do not exercise these native Cocoa paths.

Moving off PySide6 6.9.0 removes the macOS-only Python 3.12–3.13 limit:
Python 3.12 or newer now applies on all platforms, and the base install and GUI
tests were checked on macOS with Python 3.14.

macOS 14.4 or newer is now required, while 6.9.0 supported macOS 12 and 13.
[Qt 6.12 requires macOS 14.4](https://doc.qt.io/qt-6.12/macos.html), and its
libraries declare that minimum. The PySide6 6.12.1 wheels are tagged
`macosx_14_0`, so `pip` rejects macOS 13 and older but still installs on macOS
14.0 to 14.3, which Qt does not support.

## Scope of visual findings

Record visual findings without silently expanding the implementation under
review. In particular, QPalette/QSS does not control the pixels painted inside
VTK's OpenGL render surface. A theme-specific VTK background would require an
explicit Viewer/theme integration change and belongs in its own bounded issue.
