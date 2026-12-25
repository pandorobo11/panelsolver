Troubleshooting
===============

Find the error message or symptom below, grouped by task.

Opening and validating case tables
----------------------------------

``Missing required columns: ['Tw_K']`` or ``['Mach', 'gamma']``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** You opened a case table meant for the other solver, or the header
  row is missing required columns.
- **Fix:** Check which solver you started (FMF vs. Hypersonic) and compare your
  headers with :doc:`FMF case table <../reference/fmf-case-table>` or
  :doc:`Hypersonic case table <../reference/hypersonic-case-table>`. Starting
  from that solver's **Basic** example avoids missing headers.

An STL file cannot be found
~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Relative paths in ``stl_path`` are resolved from the folder that
  contains the case table, not from your current terminal folder. Panel Solver
  also checks every row's STL paths before applying ``--cases``, so a missing
  file in an unselected row stops the run.
- **Fix:** Check each path relative to the case table's folder. For multi-part
  cases, put semicolons only between complete paths.

``extra input columns collide with result columns``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Your case table contains a custom column with the same name as a
  Summary CSV output column (such as ``CD``, ``CL``, ``scope``, or
  ``vtp_path``). Ordinary CLI and GUI runs stop before calculating anything and
  list the colliding names. (You can still open the table in the GUI, and
  sectional runs still accept it.)
- **Fix:** Rename the custom column in your case table—for example, change
  ``CD`` to ``measured_CD``—and reload the file.

``Mach,Altitude_km: Mode B requires both 'Mach' and 'Altitude_km'.``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** An FMF row fills only one half of Mode B, or mixes Mode A
  (``S``, ``Ti_K``) and Mode B (``Mach``, ``Altitude_km``).
- **Fix:** Fill both ``Mach`` and ``Altitude_km`` and leave ``S`` and ``Ti_K``
  blank, or fill ``S`` and ``Ti_K`` and leave ``Mach`` and ``Altitude_km``
  blank.

``Mach: must be > 1 when windward_eq=tangent_wedge.``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** The chosen Hypersonic pressure method requires supersonic flow
  (``Mach > 1``).
- **Fix:** Correct ``Mach`` or choose a pressure method suited to your flow
  condition; see :doc:`Hypersonic case table
  <../reference/hypersonic-case-table>`.

``Aref_m2: must be > 0.``
~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** A reference area or reference length is zero, negative, or blank.
- **Fix:** Enter positive values in metres (or square metres) for ``Aref_m2``,
  ``Lref_Cl_m``, ``Lref_Cm_m``, ``Lref_Cn_m``, and ``stl_scale_m_per_unit``.

Legacy ``.xls`` file is rejected
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Panel Solver reads UTF-8 CSV, ``.xlsx``, and ``.xlsm`` files only.
- **Fix:** Resave the spreadsheet as ``.xlsx`` or UTF-8 CSV and open the new
  file.

Running cases and selecting IDs
-------------------------------

``Unknown case_id values: ['FMF_MODE_A']``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** CLI selection with ``--cases`` is exact and case-sensitive.
- **Fix:** Copy the exact ``case_id`` from the case table (for example
  ``fmf_mode_a``). Quote IDs that contain spaces.

``No cases selected.``
~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** ``--cases`` was passed with no usable case ID (for example
  ``--cases ,``).
- **Fix:** Supply at least one exact ``case_id``, or omit ``--cases`` to run
  all cases in the table.

``Output path collision with protected path``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** The requested output CSV matches the case table, an STL file, a
  sectional definition CSV, or a planned VTP file. Paths that differ only in
  upper and lower case count as the same file.
- **Fix:** Choose a different file name in a separate output folder.

``Example copy would overwrite an existing file:``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** **File > New from Example** found an edited file with the same
  name in the chosen folder.
- **Fix:** Pick an empty folder for the new copy, or open your existing case
  table directly.

Embree is unavailable
~~~~~~~~~~~~~~~~~~~~~

- **Cause:** The Embree ray-shielding backend is optional and not installed in
  the current environment.
- **Fix:** Reinstall Panel Solver with the ``rayaccel`` extra (see
  :doc:`Installation <../getting-started/installation>`), or run
  ``uv sync --extra rayaccel`` from a source checkout. Alternatively, set
  ``ray_backend`` to ``rtree``, which needs no extra install; see
  :ref:`Ray shielding <backend-behavior>`.

``PANELSOLVER_SHIELD_BATCH_SIZE must be an integer >= 1.``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** An environment variable override is set to a non-integer or a
  value below ``1``.
- **Fix:** Clear the variable or set it to a positive integer, then restart
  Panel Solver. See :doc:`Environment variables
  <../reference/environment-variables>`.

A cancelled run does not stop immediately
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Cancellation is checked between cases (or between definitions in
  a single-worker sectional run). Active calculations finish first.
- **Fix:** Wait for the running case to finish. See
  :ref:`Cancellation and calculation failures
  <cancellation-and-calculation-failures>` for which outputs remain.

Geometry and mesh warnings or errors
------------------------------------

``Mesh is not watertight (trimesh). Continuing anyway.``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** The STL is an open surface (such as the supplied flat plate) or an
  intended closed body has a gap or hole.
- **Fix:** For an open surface, inspect **Theta [deg]** in the :doc:`Viewer
  <gui-viewer>` to confirm the intended face points into the flow (values above
  90°). For a closed vehicle, repair the gap in your CAD or mesh tool and
  re-export.

``Mesh face winding remains inconsistent after normal repair.``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Triangle vertex order is inconsistent and Panel Solver could not
  repair the normals automatically.
- **Fix:** Repair triangle orientation and normals in your CAD or mesh tool,
  then re-export the STL.

Viewer and image export
-----------------------

A VTP does not load automatically
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Selecting a row loads ``<input folder>/outputs/<case_id>.vtp``
  automatically only when that file exists, was not marked failed in the
  current run, and matches the row's current ``case_id`` and
  ``case_signature``. (``save_vtp_on`` controls writing a VTP, not loading an
  already matching one.)
- **Fix:** If the file is missing, stale after an edit, or came from an older
  version, set ``save_vtp_on=1`` and run the case again. To inspect any VTP
  file regardless of the table, use **Open VTP...**.

**Save Selected Images...** is disabled
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Its tooltip explains which requirement is missing:
  ``Select rows in the case table to export their images`` (no rows selected)
  or ``No saved VTP results exist for the selected cases`` (none of the
  selected rows has a VTP in ``outputs/``).
- **Fix:** Run the cases with ``save_vtp_on=1``, select their rows in the case
  table, and then choose **Save Selected Images...**.

``Invalid number; using automatic color range``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** One of the Viewer's **Range** boxes contains invalid text or a
  nonfinite value, so both limits revert to automatic scaling.
- **Fix:** Click **Auto range** to clear both boxes, or enter finite numbers.

``Smooth colors unavailable; showing panel values:``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** The Viewer could not safely interpolate that scalar on this mesh.
- **Fix:** Inspect the unblended panel values, check **Diagnostics** for the
  reason, and reload the VTP after fixing the underlying mesh or file.

Sectional loads and Sectional Cp
--------------------------------

``Cutting plane is coplanar with source face 0``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** A Sectional Cp cutting plane lies directly on top of a surface
  triangle.
- **Fix:** Shift ``start_m`` / ``stop_m`` slightly or change the plane normal
  direction. For the **Basic** flat plate (in the Y–Z plane), use a Y-normal
  cut ``(0, 1, 0)`` through ``0`` instead of an X-normal cut.

``component_ids: absent from mesh: [2]``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** A sectional definition asks for a component index that does not
  exist in one of the selected cases.
- **Fix:** Check each case's zero-based ``stl_path`` order (``0``, ``1``, ...)
  or leave ``component_ids`` blank to include all parts.

``must use decimal integer notation``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** A spreadsheet exported ``bin_count``, ``section_count``, or
  ``component_ids`` with a decimal point (such as ``30.0``) or scientific
  notation.
- **Fix:** Format those cells as plain integers (such as ``30``) and resave the
  definition CSV.

``Failed: 0/1 case × section pairs completed.`` followed by ``Wrote partial sectional results:``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** In Sectional Cp, a failed cutting plane still produces a
  status-only row (with ``plane_status=failed``), so Panel Solver writes that
  record even when no pair completed cleanly.
- **Fix:** Check ``plane_status`` in the CSV and read **Diagnostics** (or CLI
  stderr) for the failure reason, then fix the definition before plotting.

Documentation, Python API, and bug reports
------------------------------------------

``The default browser did not accept the local documentation URL.``
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Cause:** Your desktop environment could not open the local HTML
  documentation file.
- **Fix:** Check your system's default web browser and local ``.html`` file
  association.

A Python import fails
~~~~~~~~~~~~~~~~~~~~~

- **Cause:** The package name is ``panelsolver``; older predecessor package
  names are not supported.
- **Fix:** Use the imports listed in :ref:`Python API reference
  <supported-imports-and-scope>`.

Collecting details for a problem report
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

When reporting a problem, include:

- the active solver and version from **Help > About**;
- the exact CLI command or GUI action you ran;
- the failing case-table row (and sectional definition row, if applicable);
- the relevant lines from **Diagnostics** or CLI output.

Remove any private folder names or file paths before sharing logs or
screenshots.
