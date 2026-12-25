Summary CSV reference
=====================

The Summary CSV holds the force and moment coefficients of each case. Open it in
a spreadsheet, find your ``case_id``, and read the row with ``scope`` =
``total`` for the whole vehicle. Cases with several STL parts also have one
``scope`` = ``component`` row per part. Part rows use the same reference
quantities, so they add up to the total.

The coefficients to start with:

.. list-table::
   :header-rows: 1

   * - Columns
     - Meaning
   * - ``CA``, ``CY``, ``CN``
     - Axial, side, and normal force, in body axes.
   * - ``Cl``, ``Cm``, ``Cn``
     - Roll, pitch, and yaw moment about your moment reference point.
   * - ``CD``, ``CL``
     - Drag and lift, in stability axes.

All coefficients are dimensionless. Their axes and signs are defined in
:ref:`Load and coefficient conventions <stability-axis-force-coefficients>`. For
the load on each panel, use the :doc:`VTP file <vtp>` instead.

File format and column order
----------------------------

The file is UTF-8 with a byte-order mark, which spreadsheet programs use to
detect the encoding. The columns and values described on this page are
guaranteed; exact number formatting is not.

Columns appear in this order:

#. the standard input columns of the solver, in the order listed in the
   :doc:`FMF <fmf-case-table>` or :doc:`Hypersonic <hypersonic-case-table>` case
   table reference;
#. your own extra input columns, in their order in the case table;
#. the result columns below.

Extra input columns cannot share a name with any result column below (such as
``CD`` or ``scope``). A colliding name stops an ordinary CLI or GUI run before
calculation starts, though the table can still be opened in the GUI and used for
sectional runs.

FMF result columns
~~~~~~~~~~~~~~~~~~

.. code-block:: text

   solver_version, case_signature, run_started_at_utc, run_finished_at_utc,
   run_elapsed_s, mode, out_S, out_Ti_K, out_attitude_input,
   alpha_stability_deg, velocity_hat_x_stl, velocity_hat_y_stl, velocity_hat_z_stl, scope, component_id,
   component_stl_path, ray_backend_used, CA, CY, CN, Cl, Cm, Cn, CD, CL,
   faces, shielded_faces, vtp_path

Hypersonic result columns
~~~~~~~~~~~~~~~~~~~~~~~~~

.. code-block:: text

   solver_version, case_signature, run_started_at_utc, run_finished_at_utc,
   run_elapsed_s, out_attitude_input, alpha_stability_deg,
   velocity_hat_x_stl, velocity_hat_y_stl, velocity_hat_z_stl, scope, component_id, component_stl_path,
   ray_backend_used, CA, CY, CN, Cl, Cm, Cn, CD, CL, faces,
   shielded_faces, vtp_path

Each solver writes exactly its listed result columns.

Row structure
-------------

- Each case has one ``total`` row.
- A case with several STL parts also has one ``component`` row per part, in
  ``stl_path`` order (component ID ``0``, ``1``, ...). A single-part case has
  only the ``total`` row.
- All rows for one case stay together.
- In the final file, cases appear in case-table order. While a run is still
  writing checkpoints, cases appear in the order they finished.
- Component rows repeat the case's input values and run times. Their
  coefficients, panel counts, ``component_id``, and ``component_stl_path``
  describe only that part. Part coefficients add up to the total, apart from
  rounding.

In the tables below, **blank** means an empty cell. The type column describes
the value, not its exact text formatting.

.. _provenance-and-timing-fields:

Case information and timing
---------------------------

.. list-table::
   :header-rows: 1

   * - Column
     - Solver
     - Type / format
     - Unit
     - Rows
     - Blank when
     - Meaning
   * - ``solver_version``
     - common
     - text
     - —
     - all
     - never
     - Installed ``panelsolver`` distribution version that generated the result.
   * - ``case_signature``
     - common
     - 64-character lowercase hexadecimal SHA-256
     - —
     - all
     - never
     - A fingerprint of the case. It changes when the geometry, the case inputs,
       the model version, or the shielding settings change. The GUI compares it,
       together with ``case_id``, to decide whether a VTP belongs to the current
       case.
   * - ``run_started_at_utc``
     - common
     - ISO 8601 UTC timestamp ending in ``Z``
     - —
     - all
     - never
     - Time when this case began execution.
   * - ``run_finished_at_utc``
     - common
     - ISO 8601 UTC timestamp ending in ``Z``
     - —
     - all
     - never
     - Time after this case's calculation and optional VTP write attempt
       finished.
   * - ``run_elapsed_s``
     - common
     - floating-point number
     - s
     - all
     - never
     - Monotonic elapsed time for this case, including writing its VTP file (if
       enabled) and excluding the final batch Summary CSV write.

.. _fmf-resolved-state-fields:

FMF resolved-state fields
-------------------------

These columns record the final FMF flow inputs actually used by the
calculation, whether you supplied them directly (Mode A) or the solver derived
them from ``Mach`` and ``Altitude_km`` (Mode B).

.. list-table::
   :header-rows: 1

   * - Column
     - Type / format
     - Unit / values
     - Rows
     - Blank when
     - Meaning
   * - ``mode``
     - text
     - ``A`` or ``B``
     - all
     - never
     - Sentman input mode used. Mode A uses supplied ``S`` and ``Ti_K``; Mode B
       derives them from ``Mach`` and ``Altitude_km``.
   * - ``out_S``
     - floating-point number
     - dimensionless
     - all
     - never
     - Molecular speed ratio actually used by the Sentman calculation, whether
       supplied in Mode A or derived in Mode B.
   * - ``out_Ti_K``
     - floating-point number
     - K
     - all
     - never
     - Incident freestream translational static temperature actually used,
       whether supplied in Mode A or looked up from the bundled atmosphere in
       Mode B.

``Tw_K`` remains an input column. The Summary CSV is the file source for FMF's
resolved mode, speed ratio, and incident temperature.

Attitude and row fields
-----------------------

.. list-table::
   :header-rows: 1

   * - Column
     - Solver
     - Type / format
     - Unit / values
     - Rows
     - Blank when
     - Meaning
   * - ``out_attitude_input``
     - common
     - text
     - ``beta_sin``, ``beta_tan``, or ``bank``
     - all
     - never
     - Standardized (trimmed, lowercase) attitude mode actually used to
       interpret the two input angles (``beta_sin`` when the input cell was
       omitted or blank). The corresponding VTP field is
       ``attitude_input_used``.
   * - ``alpha_stability_deg``
     - common
     - floating-point number
     - degrees
     - all
     - never
     - Common stability angle in (-180°, 180°], including the documented zero
       fallback for lateral flow.
   * - ``velocity_hat_x_stl``
     - common
     - floating-point number
     - dimensionless
     - all
     - never
     - X component of the unit STL flow vector (direction in which the
       freestream travels).
   * - ``velocity_hat_y_stl``
     - common
     - floating-point number
     - dimensionless
     - all
     - never
     - Y component of the unit STL flow vector (direction in which the
       freestream travels).
   * - ``velocity_hat_z_stl``
     - common
     - floating-point number
     - dimensionless
     - all
     - never
     - Z component of the unit STL flow vector (direction in which the
       freestream travels).
   * - ``scope``
     - common
     - text
     - ``total`` or ``component``
     - all
     - never
     - Identifies whether the row covers the whole case geometry or one STL
       component.
   * - ``component_id``
     - common
     - non-negative integer
     - zero-based STL index
     - component
     - ``scope=total``
     - Component identifier in input ``stl_path`` order.
   * - ``component_stl_path``
     - common
     - absolute path text
     - —
     - component
     - ``scope=total``
     - Resolved absolute STL source path used to load this component.

The exact axes and angle transformations are defined in :doc:`Coordinate and
attitude conventions <../methods/coordinate-and-attitude-conventions>`.

.. _execution-and-output-fields:

Execution and output fields
---------------------------

.. list-table::
   :header-rows: 1

   * - Column
     - Solver
     - Type / format
     - Unit / values
     - Rows
     - Blank when
     - Meaning
   * - ``ray_backend_used``
     - common
     - text
     - ``not_used``, ``rtree``, or ``embree``
     - all
     - never
     - Effective backend for :doc:`ray shielding <../methods/ray-shielding>`.
       It is ``not_used`` when ray shielding was disabled; for input ``auto``,
       it records the backend actually selected.
   * - ``faces``
     - common
     - non-negative integer
     - panel count
     - all
     - never
     - Number of triangular panels in the row's scope.
   * - ``shielded_faces``
     - common
     - non-negative integer
     - panel count
     - all
     - never
     - Number of panels in the row's scope marked geometrically occluded by
       :doc:`ray shielding <../methods/ray-shielding>`.
   * - ``vtp_path``
     - common
     - absolute path text
     - —
     - total
     - VTP saving was disabled, output-directory preparation failed, or the
       current VTP write failed
     - VTP successfully written for this case during the current run. Component
       rows are always blank because one case VTP contains every component.

Use ``vtp_path`` to identify files written by the current run. For handling
older retained files, checkpoints, and write failures, see :doc:`Batch runs and
recovery <../guides/batch-runs>`.

Force and moment coefficient fields
-----------------------------------

All coefficient columns are floating-point, dimensionless, present on both
``total`` and ``component`` rows, and never blank for a successful calculation.

.. list-table::
   :header-rows: 1

   * - Column
     - Frame / axis
     - Meaning
   * - ``CA``
     - body X
     - Axial-force coefficient, ``-C_X_body``.
   * - ``CY``
     - body Y
     - Side-force coefficient, ``C_Y_body``.
   * - ``CN``
     - body Z
     - Normal-force coefficient, ``-C_Z_body``.
   * - ``Cl``
     - body X
     - Roll-moment coefficient about the configured moment reference, divided by
       ``Lref_Cl_m``.
   * - ``Cm``
     - body Y
     - Pitch-moment coefficient about the configured moment reference, divided
       by ``Lref_Cm_m``.
   * - ``Cn``
     - body Z
     - Yaw-moment coefficient about the configured moment reference, divided by
       ``Lref_Cn_m``.
   * - ``CD``
     - stability X
     - Drag coefficient, ``-C_X_stability``.
   * - ``CL``
     - stability Z
     - Lift coefficient, ``-C_Z_stability``.

Panel-area/reference-area normalization, the STL-to-body mapping, the
body-to-stability rotation, signs, and moment calculation are defined in
:doc:`Load and coefficient conventions
<../methods/load-and-coefficient-conventions>`. Per-panel contributions from
which these coefficients are integrated are stored as ``C_face_stl`` in the
:doc:`VTP reference <vtp>`.

The ``alpha_deg`` and ``beta_or_bank_deg`` input columns keep the values you
entered, even if they include full turns (for example 460°). See
:ref:`Coordinate and attitude conventions
<stability-angle-and-numerical-boundaries>` for when ``alpha_stability_deg``
falls back to 0°.
