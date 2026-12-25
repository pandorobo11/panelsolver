Reading results
===============

This guide explains how to locate your output files, read force and moment
coefficients, inspect surface loads, and avoid common mistakes. For complete
column and field definitions, see :doc:`Summary CSV reference
<../reference/summary-csv>`, :doc:`VTP reference <../reference/vtp>`,
:doc:`Sectional load CSV <../reference/sectional-loads-csv>`, and
:doc:`Sectional Cp CSV <../reference/sectional-cp-csv>`.

Find the right file
-------------------

By default, an ordinary run writes the Summary CSV to
``<input folder>/outputs/<input name>_result.csv`` (or to the path you chose
with ``-o`` or the GUI save dialog). When ``save_vtp_on=1`` (the default), each
case's VTP is written to ``<input folder>/outputs/<case_id>.vtp``.

Before using a Summary CSV, check these columns:

- ``solver_version`` and ``case_signature`` — confirm which version and case
  definition produced the row.
- ``run_started_at_utc`` and ``run_finished_at_utc`` — confirm when the case
  ran.
- ``vtp_path`` — on a ``total`` row, this is the VTP path written by **this**
  run. It is blank when ``save_vtp_on=0``, when writing the VTP failed, or on
  ``component`` rows.

In the GUI, selecting a row loads an existing VTP from ``outputs/`` whenever
its ``case_id`` and ``case_signature`` match the current case—even if the
latest run had ``save_vtp_on=0`` or used an equivalent periodic angle such as
380° instead of 20°. Use ``vtp_path`` in the Summary CSV to confirm that a VTP
was written by the latest run.

If a run was cancelled or failed partway through, the Summary CSV may hold only
the last checkpoint, with cases in completion order instead of case-table
order. See :doc:`Batch runs and recovery <batch-runs>`.

Total rows vs. component rows
-----------------------------

Every case in the Summary CSV has one row with ``scope=total`` for the whole
vehicle.

If a case lists multiple STL files in ``stl_path``, the Summary CSV also
includes one ``scope=component`` row per part, identified by ``component_id``
(``0``, ``1``, ...) and ``component_stl_path``. Each component row uses the
case's global reference area, moment reference point, and reference lengths, so
the component coefficients add up to the ``total`` row (within numerical
rounding).

.. warning::

   Never add ``total`` rows and ``component`` rows together. Always filter to
   ``scope=total`` for whole-vehicle results, or to ``scope=component`` when
   comparing individual parts.

Read the coefficients
---------------------

All eight aerodynamic coefficients are dimensionless. Their exact equations are
in :doc:`Load and coefficient conventions
<../methods/load-and-coefficient-conventions>` and :doc:`Coordinate and
attitude conventions <../methods/coordinate-and-attitude-conventions>`.

Body-axis forces and moments use ``(X_body, Y_body, Z_body) = (-X_stl, +Y_stl,
-Z_stl)``. At zero attitude, the flow travels along ``+X_stl`` (which is
``-X_body``, nose-to-tail along the vehicle).

.. list-table::
   :header-rows: 1

   * - Column
     - Quantity
     - Axis frame
     - Positive direction (of force or moment)
   * - ``CA``
     - Axial force
     - Body X
     - Force along ``-X_body`` (``+X_stl``, toward the tail)
   * - ``CY``
     - Side force
     - Body Y
     - Force along ``+Y_body`` (``+Y_stl``)
   * - ``CN``
     - Normal force
     - Body Z
     - Force along ``-Z_body`` (``+Z_stl``)
   * - ``Cl``
     - Rolling moment
     - Body X
     - Right-hand moment about ``+X_body`` (normalized by ``Lref_Cl_m``)
   * - ``Cm``
     - Pitching moment
     - Body Y
     - Right-hand moment about ``+Y_body`` (normalized by ``Lref_Cm_m``)
   * - ``Cn``
     - Yawing moment
     - Body Z
     - Right-hand moment about ``+Z_body`` (normalized by ``Lref_Cn_m``)
   * - ``CD``
     - Drag force
     - Stability X
     - Force along ``-X_stability`` (downstream in the XZ plane)
   * - ``CL``
     - Lift force
     - Stability Z
     - Force along ``-Z_stability`` (perpendicular to the XZ flow projection)

Watch the capitalization of ``CL`` (uppercase ``L``, lift force) versus ``Cl``
(lowercase ``l``, rolling moment).

``CD`` and ``CL`` are stability-axis coefficients computed from ``CA``, ``CN``,
and ``alpha_stability_deg``:

- ``CD = CA * cos(alpha_stability_deg) + CN * sin(alpha_stability_deg)``
- ``CL = -CA * sin(alpha_stability_deg) + CN * cos(alpha_stability_deg)``

When sideslip is nonzero, ``CD`` and ``CL`` remain stability-axis components
(rotated only by ``alpha_stability_deg``), not full wind-axis force components.

Check a supplied example
------------------------

Both **Basic** examples (``examples/fmf/basic.csv`` and
``examples/hypersonic/basic.csv``) place a 1 m × 1 m flat plate in the STL Y/Z
plane, centered at the origin, with both triangles facing ``-X_stl``. The flow
has ``alpha_deg=10`` and zero sideslip, so the flow travels along ``+X_stl``
tilted 10° toward ``+Z_stl``.

Illustrative rounded values from running the Basic examples (for checking signs
and magnitude, not as regression tolerances):

.. list-table::
   :header-rows: 1

   * - Basic case
     - ``CA``
     - ``CN``
     - ``CD``
     - ``CL``
   * - FMF (``fmf_basic``)
     - 2.32880
     - 0.34202
     - 2.35281
     - −0.06757
   * - Hypersonic (``hypersonic_basic``)
     - 1.93969
     - 0.00000
     - 1.91022
     - −0.33682

Why these signs make sense:

- ``CA`` and ``CD`` are positive: the oncoming flow pushes the plate toward
  ``+X_stl`` (``-X_body``), producing positive axial force and drag.
- ``CL`` is negative: in Hypersonic Newtonian flow, the pressure force acts
  strictly along the panel normal (``+X_stl``), so ``CN = 0``. Rotating
  ``CA > 0`` by ``alpha_stability_deg = +10°`` gives ``CL = -CA * sin(10°) <
  0``. In FMF, tangential shear along the plate adds a positive ``CN`` toward
  ``+Z_stl``, which partly offsets ``-CA * sin(10°)`` and makes ``CL`` less
  negative.
- **Moments close to zero:** ``Cl``, ``Cm``, and ``Cn`` are ``0.0`` because the
  plate is symmetric about the moment reference point ``(0, 0, 0)`` and both
  panels carry the same uniform load.

Inspect the surface
-------------------

Open the case VTP in the :doc:`GUI Viewer <gui-viewer>` or ParaView to check
where loads act on the mesh:

- **Hypersonic:** color by **Cp** (``cp``), the local pressure coefficient.
- **FMF:** color by **Normal traction coeff.** (``normal_traction_coeff``) and
  **Tangential traction coeff.** (``tangential_traction_coeff``).
- **Geometry and shielding checks:** color by **Theta [deg]** (``theta_deg``,
  the angle between each panel's outward normal and the flow direction, from 0°
  to 180°; a panel facing straight into the flow has ``theta_deg = 180°``) and
  **Shielded** (``shielded``, ``1`` for panels occluded by ray shielding).

Each VTP also stores ``C_face_stl``, the per-panel force-coefficient vector in
STL axes after multiplying local traction by ``area_m2 / Aref_m2``. Summing
``C_face_stl`` across all panels gives the vehicle's total STL-frame force
coefficient. Simply averaging local ``cp`` or traction scalars across panels
does **not** give a vehicle force coefficient, because panels vary in area,
normal direction, and reference-area scaling.

Compare cases fairly
--------------------

When comparing cases (for example across angles of attack or between solvers):

- Use the same STL scale (``stl_scale_m_per_unit``), coordinate frame, and
  reference quantities (``Aref_m2``, ``ref_x_m``/``ref_y_m``/``ref_z_m``,
  ``Lref_*_m``).
- Check ``out_attitude_input`` and ``alpha_stability_deg`` if you mix attitude
  modes.
- In the **Viewer**, pick one camera button (such as **Upstream** or **-X -Y
  +Z**) and set fixed **Range** limits before comparing or exporting images, so
  color scales stay identical.

Read sectional results
----------------------

Sectional runs produce separate CSV files (:doc:`Sectional loads and Cp
<sectional>`):

- **Sectional load CSV:** filter by ``case_id``, ``section_id``, and ``scope``
  (``total`` or ``component``). Check ``batch_status`` first. Each ``delta_*``
  column is the total coefficient over that strip, **not** a load per metre.
  Plot strip totals against ``bin_center_m``. Strip totals add up to the
  whole-vehicle Summary CSV coefficients only when both
  ``all_components_selected`` and ``covers_selected_geometry`` are true.
- **Sectional Cp CSV:** filter by ``case_id``, ``section_id``, and
  ``plane_index`` (or ``position_m``). Check ``batch_status`` and
  ``plane_status`` (``ok``, ``warning``, ``empty``, ``failed``). A normal plane
  has many rows—one straight line segment per crossed panel—with segment
  endpoints ``(x0_stl_m, y0_stl_m, z0_stl_m)`` and ``(x1_stl_m, y1_stl_m,
  z1_stl_m)``. Empty, failed, and all-omitted warning planes have one
  status-only row with blank segment columns. ``position_m`` is the plane's
  signed position along the cut normal, while the endpoint coordinates give the
  position around the cross-section. Do not sum ``omitted_segment_count``
  across rows of the same plane; it repeats the plane-wide count on every row.

Common mistakes
---------------

- Mixing up ``CL`` and ``Cl``: ``CL`` is stability-axis lift; ``Cl`` is
  body-axis rolling moment.
- **Double-counting multi-part cases:** summing all rows of a Summary CSV
  without filtering ``scope=total`` adds components on top of the total.
- **Mistaking an older matching VTP for fresh output:** a matching file in
  ``outputs/`` can load in the Viewer even when ``save_vtp_on=0``. Check
  ``vtp_path`` in the Summary CSV to confirm the latest run wrote it.
- Confusing ``leeward_eq=shield`` with ray shielding: in Hypersonic,
  ``leeward_eq=shield`` sets ``cp = 0`` on panels facing away from or parallel
  to the flow (``theta_deg <= 90°``). It does not trace rays or hide panels
  behind another part; that requires ``shielding_on=1``.
- **Treating an interrupted checkpoint as final:** after cancellation or
  failure, the checkpoint file may omit unfinished cases and list rows in
  completion order rather than case-table order.
