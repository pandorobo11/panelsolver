# Changelog

This file is the source of truth for `panelsolver` release notes. Legacy
migration baselines and runtime artifact version semantics are recorded in ADR
0007 and ADR 0012.

## [Unreleased]

- FMF now accepts case IDs such as `NA`, `NaN`, `null`, and `None` in CSV and
  Excel files. Empty IDs are still invalid.

- Before a run that writes a Summary CSV, the CLI and GUI now tell you which
  extra columns to rename if they use result names such as `CD` or `scope`.

- A blank or comma-only `--cases` now stops with an error. Omit `--cases` to run all cases.

- The offline manual has a new look with dark mode and full-text search.

- Rewrite the offline manual in plainer language. New **Basic concepts** and
  **Reading results** pages explain the main terms and how to check a result,
  and Troubleshooting can now be searched by error message.

- The CLI help, CLI run summary, and GUI **Help > About** now say "solver"
  instead of "domain" for the choice between FMF and Hypersonic. The `fmf` and
  `hypersonic` command names are unchanged.

- Fix Shift+click selecting the wrong cases in the GUI case table. After a click
  in any other column, Shift+click in the pinned **Case ID** column extended the
  selection from the top visible row instead of the clicked row, so extra cases
  could run. A range now starts at the same row in both parts of the table.

- Fix the GUI case table not taking keyboard focus. Previously (v0.1.0 and
  v0.2.0rc1), a side effect of the pinned **Case ID** column kept clicks from
  focusing the table, so arrow keys did nothing and Tab skipped it. Clicking
  the table now focuses it: **Up**/**Down** move the selected row,
  **Shift+Up**/**Shift+Down** extend the selection (updating which cases will
  run, the same as clicking), and clicked selections use the normal active
  selection color instead of the paler inactive color. **Tab** now moves into
  the table and out to the next control without changing the selection.

- Require PySide6 6.12.1 or newer (`pyside6>=6.12.1,<7`) on macOS instead of
  pinning 6.9.0, resolving the macOS GUI crash during accessibility inspection
  (#284; Qt 6.12.1 fixes QTBUG-149612 and includes the QTBUG-134784 fix).
  macOS now supports Python 3.12 or newer (including Python 3.14) for the base
  install, and now requires macOS 14.4 or newer, the minimum for Qt 6.12 (6.9.0
  supported macOS 12 and 13). `pip` rejects macOS 13 and older but not macOS
  14.0 to 14.3. On Apple Silicon Macs, the optional `rayaccel` extra still
  requires Python 3.12 or 3.13 and macOS 15 or newer; without it, the `rtree`
  backend is used. Windows and Linux remain on `pyside6>=6.9.3,<7`.

- Fix the GUI freezing at startup with PySide6 6.12.1, which a new installation
  on Windows or Linux can select. The pinned **Case ID** column no longer uses a
  Qt focus proxy, which made PySide 6.12.1 loop forever.

- Fix `--output` (CLI) and the Save Results path (GUI) overwriting the STL file
  of a case that was not selected for the run. Only the selected cases' STL
  files were checked, so `--cases one --output b.stl` replaced case `two`'s
  `b.stl` with the Summary CSV. Every STL in the loaded case table is now
  protected and the run is rejected before it starts (CLI exit code 1).
  Planned VTP collision checks still cover only the selected cases. Numerical
  results and output files are unchanged.

## [0.2.0rc1] - 2026-10-16

- Fix a rare GUI freeze when a calculation or CSV save finishes. Calculation
  and save workers were destroyed on their own thread, which could deadlock
  against the GUI thread; they are now destroyed on the GUI thread. Applies to
  ordinary runs, Summary CSV retry saves, and Sectional Loads and Sectional Cp
  runs and saves. Numerical results and output files are unchanged.

- Fix permissions of atomically written outputs on macOS and Linux. The Summary
  CSV, VTP files, Sectional load CSV, and Sectional Cp CSV were always created
  as owner-only (`0600`) files. They now follow the process umask like other
  newly created files (for example `-rw-r--r--` with umask `022`), including
  when an existing file is replaced. Windows behavior, file contents, and
  numerical results are unchanged.

- **Breaking:** remove the `out_dir` case-table column (ADR 0021). Every VTP is
  now written to `<input_dir>/outputs/<case_id>.vtp`, the previous default.
  Tables that still contain `out_dir` are rejected with a message to delete
  it. Tables that set a non-default directory now write their VTPs to `outputs/`
  beside the table. Keep tables with overlapping `case_id` values in separate
  directories. The Summary CSV drops only the echoed `out_dir` input column.
  GUI image exports default to `<input_dir>/outputs/images`. Numerical results,
  VTP content, and case signatures are unchanged.

- Fix image-save dialog defaults on macOS: create the suggested `images/`
  directory before opening the dialog so **Save Image...** starts in the
  documented location. Both image-save dialogs clean up newly created
  directories that remain empty after cancellation or export.

- Reorganize the user documentation into Getting started, Guides, Reference,
  Methods, and About sections. GUI viewing and sectional workflows have their
  own guide pages, and the two sectional definition pages are merged. Page
  paths change and old documentation URLs no longer resolve; content and
  documented behavior are unchanged.
- Add Examples and Glossary pages to the user documentation, and document the
  Viewer display and camera controls, the Input Validation Errors window, and
  ordinary CLI exit codes. List the `sectional-cp` subcommand, Sectional Cp CSV,
  and `compute_sectional_cp`/`SectionalCp` (accepted in ADR 0020) in the
  compatibility policy and the supported Python imports.

- Add a shared sphere-cone example to FMF and Hypersonic, available from
  New from Example and the CLI, with 0/15/30-degree angle-of-attack cases,
  reproducible geometry and domain-appropriate surface load fields.

- Add sectional aerodynamic loads (ADR 0019) for FMF and Hypersonic. A
  separate definition CSV gives an origin, axis, component selection, range,
  and strip count; each strip reports `delta_CA`, `delta_CY`, `delta_CN`,
  `delta_Cl`, `delta_Cm`, `delta_Cn`, `delta_CD`, and `delta_CL` using the
  case's own reference quantities. Run it with
  `panelsolver {fmf,hypersonic} sectional-loads`, **File > Sectional Loads...**
  in the GUI, or `panelsolver.postprocess.compute_sectional_loads` on a solve
  result. Each case is solved once for all selected definitions; the result is
  a separate Sectional load CSV, and case tables, Summary CSV and VTP files are
  unchanged. Cancelled or failed runs keep only finished case–section pairs and
  record `batch_status`.
- Add sectional Cp (ADR 0020). Parallel cutting planes record one row per
  panel segment with both STL-frame end points and that panel's unchanged value
  (Hypersonic `cp`, FMF `normal_traction_coeff`), without interpolation. Run it
  with `panelsolver {fmf,hypersonic} sectional-cp`, **File > Sectional Cp...**,
  or `panelsolver.postprocess.compute_sectional_cp`. **File > New from Example**
  gains Sectional Loads and Sectional Cp workspaces in both domains.
- Add GUI save recovery. When a finished run's Summary CSV, Sectional load CSV
  or Sectional Cp CSV cannot be saved, **Retry Save...** writes the kept
  results to the same or another file without calculating again. Closing a
  sectional window with unsaved results asks whether to Save, Discard, or
  Cancel. Unsaved results are kept only for the session.
- Add **Reload** beside **Select Input File** to reread the current case table
  after editing it elsewhere.
- Add optional **Smooth colors** to the Viewer. It interpolates panel values
  for display only, keeps components, shielding groups and sharp edges
  separate, and defaults to off. Saved results, color limits and coefficients
  are unchanged.
- Rework the GUI layout. The empty case table offers **Select Input File** and
  **New from Example**, and case tables or VTP files can be dropped onto the
  window. The run scope is shown on one line, **Checkpoint** moves under
  **Show advanced**, and a **Run** menu adds Run Cases (Ctrl+R / ⌘R) and Cancel
  Run (Ctrl+. / ⌘.). Viewer file actions move to a toolbar above the display,
  **Save Selected...** is renamed **Save Selected Images...**, the camera gains
  **Fit**, and **Wind +/−** are renamed **Upstream/Downstream** with the same
  view directions. Long paths are shortened from the left with the full path in
  the tooltip and **Copy Path**.
- Fix GUI display defects: the colorbar title no longer overlaps the middle
  tick label, the scalar selector no longer clips FMF's default label, and
  **Clear selection** and **Save Selected Images...** are enabled only when
  they can act.
- Fix parallel run cancellation. After Cancel or Ctrl+C, no further case is
  started; worker processes ignore a terminal Ctrl+C and finish their current
  case, and an interrupted wait for worker results (seen on Windows) no longer
  fails the run.
- The macOS GUI keeps PySide6/Qt 6.9.0. The known table-accessibility crash
  (#284) remains a documented limitation: newer Qt releases, up to 6.12.0,
  fix it but still crash in a different accessibility check.

## [0.1.0] - 2026-09-11

- Generate every STL face normal from repaired face cross products using
  max-component scaling before normalization, avoiding Trimesh's absolute
  cutoff for small faces after conversion to SI (for example, scale 0.001).
  Keep strict geometry validation and all panels. Normal last-bit identity is
  not preserved: geometry fingerprints and current case signatures may change,
  requiring affected results to be regenerated for automatic artifact matching.
  Physical equations, file schemas, and historical golden evidence are unchanged.
  The mesh loader algorithm advances to v2; fingerprint encoding stays at v1.
- **Breaking:** default attitude input to `beta_sin` across API, CLI, and GUI.
  Omitted or blank modes in existing inputs now use sine sideslip and may produce
  different directions, coefficients, and signatures. Specify `beta_tan`
  explicitly to reproduce the previous default. Explicit modes, stability-axis
  rules, and CSV/VTP and signature schemas are unchanged.

- Support backward flow and single-angle poles in all attitude modes. Tangent
  sideslip uses the absolute X component; both sideslip modes now require
  beta in [-90, 90]. The simultaneous tangent pole remains invalid. All modes
  derive a common stability angle from the actual flow vector, with a documented
  zero-angle fallback for lateral flow, fixing backward-bank execution failures.
  The stability angle is in (-180°, 180°], with exact backward flow reported as +180°.
- **Breaking:** replace CSV/VTP `alpha_t_deg_resolved` and `beta_t_deg_resolved`
  with `alpha_stability_deg` and three `velocity_hat_*_stl` components. Preserve
  original input angles in CSV and add them to VTP field data. No angle-source
  flag or resolved sine-sideslip column is exported. `ResolvedAttitude` now stores
  original `alpha_deg`/`beta_or_bank_deg` and derives `alpha_stability_deg`.
  `SolveResult.attitude` exposes these inputs and the resolved state.
  Case signatures use v2 and encode the evaluated vector; old VTP signatures
  no longer auto-match. Physical model equations and body-axis signs are unchanged.

- Append only unsaved cases at Summary CSV checkpoints. The first successful
  checkpoint atomically replaces the previous CSV; later checkpoints append in
  completion order. The final save atomically rewrites all cases in input-table
  order, keeping each total row and its ascending component rows together.
  Failed appends attempt to roll back to the previous file length and retry
  unsaved cases at a later checkpoint. A rollback failure disables further
  appends but still allows the final atomic save. Forced termination or power
  loss can leave a partial trailing record or case; automatic repair and
  calculation resumption are not provided. Cancellation and calculation failure
  do not trigger an extra save. The default remains 2000 cases, and interval
  zero disables all intermediate checkpoints.
- Improve the GUI workspace with a pinned Case ID column, per-domain saved
  window placement, split position, column widths and Diagnostics visibility,
  and **View > Reset Layout**. Keep related controls together when the window
  narrows. Clarify result provenance and run status, add theme-following, white
  and black Viewer backgrounds, and show constant scalar values directly in the
  legend.
- Organize user documentation by task: getting started, methods and conventions,
  inputs, running calculations, results and product reference. Complete the
  Summary CSV, VTP and stable Python API references, centralize batch recovery
  guidance, and update the first-use workflow and GUI screenshots in the
  bundled offline site and release documentation archive.
- **Breaking:** Remove the six predecessor-product commands, their two Python
  package trees, compatibility-only tuning-variable aliases, and legacy VTP
  signature reconstruction/fallback before the first Panel Solver release.
  The only console scripts are now `panelsolver` and `panelsolver-gui`, the wheel
  contains only the `panelsolver` package, and automatic VTP loading requires the
  current case ID plus current canonical signature. Generic manual **Open VTP**
  inspection remains available; historical artifacts are unsupported and can be
  regenerated. Numerical results, canonical signature digests, current case-file
  schemas, and current CSV/VTP schemas are unchanged.
- Make manual VTP opening available from both the File menu and the existing
  Viewer control.
- Reduce case-table input latency by deduplicating repeated STL and output path
  resolution within each read, without changing validation or normalized paths.
- **Breaking:** Replace the Hypersonic VTP cell scalar `Cp_n` with `cp`, and
  replace the FMF `Cp_n` scalar with `normal_traction_coeff` and
  `tangential_traction_coeff`, without a compatibility alias. The FMF
  tangential direction is the in-plane projection of the uniform-flow vector.
  Existing VTP files must be regenerated when the new scalars are required.
  `traction_coeff_stl`, pressure and Sentman equations, case-input semantics,
  model algorithm versions, case signatures, and whole-vehicle force and
  moment coefficients are unchanged.
- Restore the offline documentation to the audited MkDocs 1.6.1 built-in
  Read the Docs theme, improving technical tables, navigation, and code
  readability. Add complete license texts and release-gate coverage for the
  newly bundled theme assets; numerical behavior and public APIs are unchanged.
- Use PySide6 6.9.0 on macOS to avoid the QTBUG-149612 table-accessibility crash
  when assistive or automation tools inspect selected cases. This temporary
  macOS pin requires Python 3.12–3.13. Windows/Linux retain PySide6 6.9.3 through
  the Qt 6 series without this Python upper limit. Require PyVistaQt 0.12 or newer.
- Document the remaining macOS Qt 6.9.0 table-cell lifetime crash
  (QTBUG-134784) during accessibility inspection as an accepted known limitation
  of v0.1.0; reproduction with ordinary mouse and keyboard use alone is unconfirmed.
- Improve GUI file workflows by remembering the last successfully opened input
  directory for the current GUI session, resolving relative Summary CSV, VTP,
  image, and `out_dir` paths from the input table's directory, and adding
  domain-specific `File > New from Example` workspaces copied with packaged
  geometry to a user-selected writable directory before opening.
- Improve batch CLI presentation with Rich, including progress display and
  `--verbose`, `--plain`, and `--debug`, while preserving plain-text output for
  non-interactive use.
- **Breaking:** Rename the CLI checkpoint option from
  `--flush-every-cases` to `--checkpoint-every-cases`, with no compatibility or
  deprecated alias. Unify the CLI, GUI, and runtime API name as
  `checkpoint_every_cases`, change the default from 100 to 2000 cases, expose
  the interval in the GUI, and allow `0` to disable intermediate checkpoints.
- **Breaking:** Remove `PANELSOLVER_SHIELD_CACHE_MAX` and the legacy
  `FMFSOLVER_SHIELD_CACHE_MAX` / `NEWTSOLVER_SHIELD_CACHE_MAX` fallbacks, plus
  `ShieldingConfig.cache_max` and `ResolvedShieldingConfig.cache_max`. Mask,
  mesh, and intersector caches are now fixed internally at one entry;
  `SHIELD_BATCH_SIZE` and `PARALLEL_CHUNK_CASES` remain advanced tuning options.
- Preserve numerical results, algorithm versions, the signature schema, and
  case signatures across these runtime-tuning changes.
- Exact-pin and fail closed on the audited MkDocs and LaTeX-to-MathML versions
  used to generate offline release documentation.
- Harden the first-release gates by accepting only the latest exact-commit
  `main` push CI run, bundling audited offline-documentation asset licenses,
  making US1976 regeneration executable from the sdist, and granting release
  validation only its required GitHub API read permissions.
- Add the first-release foundation: strict offline documentation bundled in the
  wheel, shared GUI Help/About, deterministic documentation and examples ZIPs,
  manifest schema v2, and build-once release verification.
- Unify the canonical repository, distribution, package, and command namespace
  as `panelsolver`; the human-readable product name is Panel Solver.
- Adopt the Apache License 2.0 for project-owned code, documentation, examples,
  and generated material; record author, maintainer, project URLs, PEP 639
  license metadata, and US1976/PDAS/dependency rights boundaries.
- Change Summary CSV and VTP `solver_version` provenance to the installed
  `panelsolver` distribution version for both FMF and Hypersonic; numerical
  results and case signatures are unchanged.
- Add canonical `panelsolver fmf` and `panelsolver hypersonic` batch selectors
  plus `panelsolver-gui fmf` and `panelsolver-gui hypersonic`. Add the small
  domain-specific `FMFCase`/`HypersonicCase` in-memory solve API at the package
  root; it writes no artifacts. Stable API case IDs now share portable NFC
  validation with case tables, and attitude resolution rejects non-text
  selectors. The full-direction attitude contract above supersedes the earlier
  principal-interval restriction on beta-sin alpha.
- **Breaking:** Remove legacy Excel 97–2003 BIFF `.xls` input support and the
  `xlrd` runtime dependency. Convert `.xls` case files to `.xlsx` or CSV before
  using the current release. CSV, XLSX, and XLSM behavior is unchanged, and
  solver numerical results are unaffected.
- **Breaking:** Remove NPZ output, the `save_npz_on` case field, the Summary CSV
  `npz_path` column, and both compatibility frontends' `export_npz` API. Old
  case files must delete the `save_npz_on` column. Existing NPZ files are not
  automatically deleted; use VTP for visualization and panel data, and Summary
  CSV for aggregate results.
- Correct the optional ray-acceleration install hint to use the shared
  `panelsolver[rayaccel]` distribution extra.
- Reject portable summary and planned-artifact path collisions after Unicode NFC
  normalization and casefolding, including existing symlink and hardlink aliases.
- Completed Phase 8 supported-domain compatibility remediation, final-candidate
  audit, release/rollback hardening, and durable acceptance reporting.
