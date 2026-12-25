Preparing cases
===============

A **case** is one calculation: one geometry, one flow condition, one attitude,
and one set of reference quantities. You list cases as rows of a **case table**
in CSV, XLSX, or XLSM format.

This guide walks through adapting a supplied example, checking your STL mesh,
entering inputs in a spreadsheet, and resolving validation errors. For the
complete column list of each solver, see :doc:`FMF case table
<../reference/fmf-case-table>` and :doc:`Hypersonic case table
<../reference/hypersonic-case-table>`.

.. _adapt-an-example-to-your-own-case:

Start from a supplied example
-----------------------------

The fastest way to build a valid case table is to copy the **Basic** example
(:doc:`Quickstart <../getting-started/quickstart>`) into a new working folder,
keeping the table and its ``geometry/`` folder together.

#. Set a new ``case_id`` and point ``stl_path`` to your STL file (or a
   semicolon-separated list of STL parts).
#. Verify the mesh orientation, scale, and normals (:ref:`Orient and scale the
   STL <orient-and-scale-the-stl>`).
#. Enter the flow condition and attitude for your solver. In FMF, fill either
   ``S`` and ``Ti_K`` **or** ``Mach`` and ``Altitude_km``, and always fill
   ``Tw_K``. In Hypersonic, fill ``Mach``, ``gamma``, and optional pressure
   methods. Confirm the model fits your flow regime in :doc:`FMF / Sentman
   model <../methods/fmf>` or :doc:`Hypersonic pressure methods
   <../methods/hypersonic>`.
#. Set the reference area, moment reference point, and reference lengths
   (:ref:`Choose reference quantities <choose-reference-quantities>`).
#. Turn on :doc:`ray shielding <../methods/ray-shielding>`
   (``shielding_on=1``) if one part of the vehicle can block the flow from
   reaching another part. Keep ``save_vtp_on=1`` so you can inspect the 3D
   surface.
#. Run this single case first, inspect the geometry and results, and then add
   more rows for your sweep.

.. _orient-and-scale-the-stl:

Orient, scale, and check the STL
--------------------------------

**Coordinate frame and flow direction.** Panel Solver uses the STL vertex
coordinates in the **STL frame** exactly as exported. At zero attitude, the
freestream flow travels along **+X of the STL frame** (``+X_stl``). A nose or
front surface that faces into the oncoming flow therefore has its outward
normal pointing toward ``-X_stl``. Increasing ``alpha_deg`` tilts the flow
toward ``+Z_stl``; increasing sideslip in the default ``beta_sin`` mode (near
zero attitude) tilts the flow toward ``-Y_stl``.

Body axes—used for ``CA``, ``CY``, ``CN``, and the moments—are mapped from STL
axes by ``(X_body, Y_body, Z_body) = (-X_stl, +Y_stl, -Z_stl)``. See
:doc:`Coordinate and attitude conventions
<../methods/coordinate-and-attitude-conventions>` for full definitions.

**Scale (length units).** STL files do not store their length unit. Set
``stl_scale_m_per_unit`` to the number of metres in one STL unit: ``1`` for
metres, ``0.001`` for millimetres, or ``0.0254`` for inches. Every STL vertex
coordinate is multiplied by this factor. All case-table columns ending in
``_m`` or ``_m2`` are always in metres and square metres.

**Winding, watertightness, and open surfaces.** Every triangle's vertex order
(**winding**) defines its outward normal direction. A closed surface with no
gaps or holes is **watertight**.

- Export triangles with consistent outward-pointing normals. Panel Solver tries
  to repair inconsistent winding when loading a mesh, and stops with an error
  if winding cannot be repaired.
- A non-watertight mesh (such as an **open surface** like a flat plate, or a
  body with a gap) logs a warning and still runs. For an open surface, Panel
  Solver cannot tell which face you intend to face the flow, so check that side
  yourself.
- **Degenerate triangles** (zero-area or collapsed triangles) stop the case
  with an error.

**Multiple parts.** Export all STL parts in the same assembly frame and units,
already positioned relative to each other. Panel Solver applies one
``stl_scale_m_per_unit`` to all parts in the case.

**Check the mesh in the Viewer.** After running your first case with
``save_vtp_on=1``, open it in the :doc:`Viewer <gui-viewer>` and verify:

- **Upstream** and **Downstream** camera views: confirm the vehicle faces the
  expected direction relative to the flow.
- **STL index**: confirm multi-part geometry has every part in place and in the
  expected ``0``, ``1``, ... order.
- **Area [m^2]**: confirm panel areas match your expected vehicle size (a
  1000× scale mistake changes areas by 10⁶).
- **Theta [deg]**: confirm panels facing into the flow show values above 90°
  (180° when facing straight into the flow). On an open plate, if the
  front-facing side shows values below 90°, the plate's normals are reversed
  and must be flipped in your CAD or mesh tool.

.. _choose-reference-quantities:

Choose reference quantities
---------------------------

Reference quantities normalize integrated forces and moments into dimensionless
coefficients. Use the same values as any external data you compare against, and
keep them fixed across cases in a comparison.

.. list-table::
   :header-rows: 1

   * - Column
     - Meaning and how to choose it
   * - ``Aref_m2``
     - Reference area in m² (for example planform or frontal area). Keep it
       constant across attitudes. Doubling ``Aref_m2`` halves integrated force
       and moment coefficients, without changing local ``cp`` or traction
       values.
   * - ``ref_x_m``, ``ref_y_m``, ``ref_z_m``
     - Moment reference point in metres in the scaled STL frame (often the
       center of mass or wind-tunnel moment center). Moving this point changes
       moments but not forces.
   * - ``Lref_Cl_m``, ``Lref_Cm_m``, ``Lref_Cn_m``
     - Reference lengths in metres for roll, pitch, and yaw moments (for
       example span for roll and yaw, chord for pitch). They need not be equal.

Multi-part component rows use the case's global references so the parts add up
to the ``total`` row. See :doc:`Load and coefficient conventions
<../methods/load-and-coefficient-conventions>` for exact equations.

.. _columns-and-defaults:

Spreadsheet and column rules
----------------------------

- **File format:** save CSV files as UTF-8 (with or without a byte-order mark).
  Excel ``.xlsx`` and ``.xlsm`` files use their first worksheet only. Legacy
  ``.xls`` files are not supported; resave them as ``.xlsx`` or CSV first.
- **Headers and column order:** row 1 must contain exact column names from the
  :doc:`FMF <../reference/fmf-case-table>` or :doc:`Hypersonic
  <../reference/hypersonic-case-table>` reference. Columns may appear in any
  order.
- **Numbers and text:** enter numbers in plain decimal or scientific notation
  without embedded units or spaces. Format ``case_id`` as text so spreadsheets
  do not strip leading zeros or reformat IDs.
- **Defaults and empty cells:** required columns must be present and filled. A
  column with a default may be omitted, or its cell left empty to use the
  default. Leave unused cells truly empty (no spaces or placeholder text). For
  example, omitting ``save_vtp_on`` still saves VTP files; set it to ``0`` to
  skip them.
- **FMF flow pairs:** fill exactly one complete pair per row: ``S`` and
  ``Ti_K``, **or** ``Mach`` and ``Altitude_km``. One table may mix both modes
  if all four columns are present.
- **Extra columns:** you may add your own columns (such as notes or test IDs);
  they are copied to the Summary CSV after the standard input columns. Do not
  name an extra column after a Summary CSV result column (such as ``CD``,
  ``CL``, ``scope``, or ``vtp_path``)—the run stops with an error. Rename any
  colliding column, for example to ``measured_CD``.
- **After editing:** save the file in your spreadsheet program, then choose
  **Reload** in the GUI (or reopen the file) before running.

.. _paths-vtp-destinations-and-components:

Paths, VTP destinations, and components
---------------------------------------

Relative paths in ``stl_path`` are resolved relative to the folder that
contains the case table, not your current terminal folder. Absolute paths are
used as written, and ``~`` expands to your home folder.

When ``save_vtp_on=1``, each case writes ``<input folder>/outputs/<case_id>.vtp``,
where ``<input folder>`` is the folder containing the case table. The VTP
folder cannot be set per case. Keep case tables with overlapping ``case_id``
values in separate folders so their VTP files do not overwrite each other. See
:doc:`VTP reference <../reference/vtp>` and :doc:`Batch runs and recovery
<batch-runs>`.

To combine several STL parts (components) in one case, separate their paths
with semicolons:

.. code-block:: text

   geometry/body.stl;geometry/fin.stl

Parts are numbered from zero in the order listed (component IDs ``0``, ``1``,
...). The Summary CSV writes one ``total`` row and one ``component`` row per
part. In Hypersonic, ``windward_eq`` and ``leeward_eq`` accept either one
method for all parts or one method per part separated by semicolons.

.. _attitude-modes:

Attitude modes
--------------

All angles in case tables are in degrees. ``attitude_input`` selects how
``alpha_deg`` and ``beta_or_bank_deg`` define the flow direction:

.. list-table::
   :header-rows: 1

   * - Mode
     - ``alpha_deg``
     - ``beta_or_bank_deg``
     - When to use it
   * - ``beta_sin`` (default)
     - Angle of attack (any finite angle)
     - Sideslip, sine definition (−90° to 90°)
     - Your sideslip uses the sine definition
   * - ``beta_tan``
     - Angle of attack (any finite angle)
     - Sideslip, tangent definition (−90° to 90°)
     - Your data gives two tangent angles
   * - ``bank``
     - Total angle between flow and ``+X_stl`` (any finite angle)
     - Bank (roll) angle about ``+X_stl`` (any finite angle)
     - Your data gives total angle of attack and roll angle

If ``attitude_input`` is omitted or blank, ``beta_sin`` is used. Older versions
defaulted to ``beta_tan``; set ``attitude_input=beta_tan`` explicitly to
reproduce older tables.

When using ``beta_tan``, avoid entering an odd multiple of 90° for
``alpha_deg`` together with ±90° for ``beta_or_bank_deg``; that combination is
rejected. Full formulas and edge cases are in :doc:`Coordinate and attitude
conventions <../methods/coordinate-and-attitude-conventions>`.

.. _common-validation:

Validating your table
---------------------

Panel Solver validates the **entire case table** when it opens the file—before
case selection or calculation—and reports the row, case ID, and column of every
problem. This includes checking that every ``stl_path`` exists, so a missing
STL in an unselected row still blocks the run. Mesh loading and triangle checks
happen when each selected case runs.

Common rules checked on every case table:

- ``case_id`` is also the VTP file stem, so it must be a portable file name:
  not empty; no path separators or control characters; no Windows reserved
  names such as ``CON``; no trailing dot or space; and not ``.`` or ``..``.
- ``case_id`` values must be unique, ignoring upper and lower case.
- Numeric cells must be finite numbers. Spreadsheet booleans (``TRUE`` /
  ``FALSE``) are rejected as numeric values.
- ``stl_scale_m_per_unit``, ``Aref_m2``, ``Lref_Cl_m``, ``Lref_Cm_m``, and
  ``Lref_Cn_m`` must be greater than zero.
- Use ``0`` or ``1`` for ``shielding_on`` and ``save_vtp_on``.
- ``ray_backend`` must be ``auto``, ``rtree``, or ``embree``.
- Extra columns must not share a name with any Summary CSV result column (such
  as ``CD`` or ``scope``).
- Removed columns ``save_npz_on`` and ``out_dir`` are rejected; delete them
  from older tables.
- When a case runs, each STL mesh must be non-empty, have finite coordinates,
  and contain no degenerate triangles or unrepairable winding.
