Compatibility policy
====================

This page lists the commands, files, APIs, and numerical behavior that Panel
Solver keeps working across releases. If your workflows rely only on these,
your case tables, scripts, and result readers continue to work.

What you can rely on
--------------------

- **CLI commands:** ``panelsolver fmf`` and ``panelsolver hypersonic``,
  including their ``sectional-loads`` and ``sectional-cp`` subcommands.
- **GUI launchers:** ``panelsolver-gui fmf`` and ``panelsolver-gui hypersonic``,
  used through their windows and menus.
- **Python API:** the seven package-root imports and the
  ``panelsolver.postprocess`` sectional load and sectional Cp functions listed
  in :doc:`Python API reference <../reference/python-api>`.
- **Input tables:** CSV, XLSX, and XLSM case tables with the documented columns
  and defaults, plus :doc:`sectional definition CSVs
  <../reference/sectional-definitions>`.
- **Output files:** the documented columns, arrays, units, and meanings of
  :doc:`Summary CSV <../reference/summary-csv>`, :doc:`VTP <../reference/vtp>`,
  :doc:`Sectional load CSV <../reference/sectional-loads-csv>`, and
  :doc:`Sectional Cp CSV <../reference/sectional-cp-csv>`.
- **Numerical results:** the documented equations, signs, axes, reference
  normalizations, and model behavior.

What is not covered
-------------------

Undocumented behavior can change without notice. This includes how invalid
inputs are handled, the exact wording of error messages and tracebacks, and
Python internals such as object identity, pickling, and internal caches.

Updating from earlier versions
------------------------------

- Use the ``panelsolver`` package and commands instead of the names of older
  predecessor tools.
- Convert legacy ``.xls`` case tables to ``.xlsx`` or CSV.
- Remove the ``save_npz_on`` column from older case tables. Results are written
  only as Summary CSV and VTP; NPZ output and the ``Cp_n`` array no longer
  exist.
- Remove the ``out_dir`` column from older case tables. VTP files are always
  written to ``outputs/`` beside the case table.
- Set ``attitude_input=beta_tan`` explicitly if you are reusing an older table
  that omitted ``attitude_input``. Older versions defaulted to ``beta_tan``;
  current versions default to ``beta_sin``.
- Replace references to the former ``alpha_t_deg_resolved`` and
  ``beta_t_deg_resolved`` result fields with ``velocity_hat_*_stl`` and
  ``alpha_stability_deg``.
- Re-run older cases if you want automatic VTP matching in the GUI. Current
  releases use case-signature format version 2, so older VTP files do not match
  automatically (though **Open VTP...** can still display them).

Application version vs. signature version
-----------------------------------------

Two separate versions appear in Panel Solver's behavior:

- **Application version** (``solver_version``): recorded in the Summary CSV and
  in each VTP file as the installed ``panelsolver`` package version that wrote
  the file.
- **Signature format version** (currently version 2): controls how
  ``case_signature`` is hashed. It changes only when the signature schema
  itself changes, not on every release of ``panelsolver``.

The GUI loads a VTP automatically only when its ``case_id`` and
``case_signature`` match the current case. VTP files from predecessor tools are
not supported; regenerate them with Panel Solver. **Open VTP...** can still
display a file if it contains the data the **Viewer** needs.
