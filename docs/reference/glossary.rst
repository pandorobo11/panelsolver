Glossary
========

**Attitude** — The direction of the oncoming flow relative to the vehicle,
specified by ``alpha_deg``, ``beta_or_bank_deg``, and ``attitude_input``. See
:ref:`Preparing cases <attitude-modes>`.

**Backend** (ray-shielding backend) — The ray-tracing engine used when
``shielding_on=1``: ``embree``, ``rtree``, or ``auto`` to choose automatically.
See :ref:`Ray shielding <backend-behavior>`.

**Body axes** — Vehicle-fixed axes used for ``CA``, ``CY``, ``CN``, and the
moments: ``(X_body, Y_body, Z_body) = (−X_stl, +Y_stl, −Z_stl)``. See
:doc:`Coordinate and attitude conventions
<../methods/coordinate-and-attitude-conventions>`.

**Case** — One calculation combining a geometry, flow condition, attitude, and
reference quantities; one row of a case table.

**Case ID** (``case_id``) — The unique name of a case and the filename stem of
its VTP file.

**Case–section pair** — One case evaluated against one sectional definition
during a sectional load or sectional Cp run.

**Case signature** (``case_signature``) — A fingerprint of a case, stored in the
Summary CSV and VTP. It changes when the geometry or an input that affects the
calculation changes. The GUI checks it together with ``case_id`` to tell whether
a VTP file belongs to the current case.

**Case table** — A CSV, XLSX, or XLSM file listing one case per row.

**Checkpoint** — An intermediate save of the Summary CSV written during a long
run. See :ref:`Batch runs and recovery <checkpoints>`.

**Component** — One STL file in a multi-part case, numbered from zero in
``stl_path`` order and reported separately in the Summary CSV.

**Diagnostics** — The GUI log pane that shows warnings, validation messages,
and run errors.

**Flow regime** — The physical flow condition around the vehicle, such as
free-molecular gas at orbital altitude or hypersonic continuum flow.

**FMF** — Free-molecular flow: low-density gas flow where molecules rarely
collide near the vehicle, modeled here with the Sentman equation. See
:doc:`FMF / Sentman model <../methods/fmf>`.

**Leeward panel** — A panel facing away from or parallel to the oncoming flow
(``mu <= 0``, including grazing incidence).

**Mode A / Mode B** — The two FMF flow-input pairs: ``S`` and ``Ti_K``
(Mode A), or ``Mach`` and ``Altitude_km`` (Mode B). See :doc:`FMF case table
<fmf-case-table>`.

**Moment reference point** — The point ``(ref_x_m, ref_y_m, ref_z_m)`` in the
scaled STL frame about which moments are calculated.

**Panel** — One triangle of an STL mesh. Panel Solver calculates the load on
each panel separately and then adds them up.

**Plane** (cutting plane) — A flat slice perpendicular to the section axis in
Sectional Cp, where Panel Solver records each crossed panel's ``cp`` or
``normal_traction_coeff``. See :doc:`Sectional Cp CSV <sectional-cp-csv>`.

**Ray shielding** — Geometric occlusion testing (``shielding_on=1``) that sets
the load to zero on panels blocked from the oncoming flow by another part of
the mesh. See :doc:`Ray shielding <../methods/ray-shielding>`.

**Reference area and lengths** — ``Aref_m2`` and ``Lref_Cl_m``, ``Lref_Cm_m``,
``Lref_Cn_m``, used to normalize integrated forces and moments. See
:ref:`Choose reference quantities <choose-reference-quantities>`.

**Reference normalization** — Dividing integrated forces by ``Aref_m2`` (and
moments by ``Aref_m2`` and ``Lref_*_m``) to form dimensionless coefficients.
See :doc:`Load and coefficient conventions
<../methods/load-and-coefficient-conventions>`.

**Scalar** — A single value per panel stored in a VTP file, such as ``cp`` or
``theta_deg``, that the **Viewer** can color by.

**Sectional loads / Sectional Cp** — Postprocessing calculations along an axis:
integrated strip loads or cutting-plane panel values. See :doc:`Sectional loads
and Cp <../guides/sectional>`.

**Solver** — The Panel Solver mode you select for a run: the **FMF solver** or
the **Hypersonic solver**. It determines the physical model and case-table flow
columns. See :ref:`Choosing a solver <choosing-a-solver>`.

**Stability axes** — Body axes rotated by ``alpha_stability_deg``, used for
``CD`` and ``CL``. See :ref:`Load and coefficient conventions
<stability-axis-force-coefficients>`.

**STL frame** — The coordinate system of the input STL file; at zero attitude,
the oncoming flow travels along ``+X_stl``.

**Strip** (bin) — One equal-width interval along the section axis in Sectional
loads, reporting the total force and moment coefficients of that interval. See
:doc:`Sectional load CSV <sectional-loads-csv>`.

**Summary CSV** — The table of whole-vehicle and per-component force and moment
coefficients written by an ordinary run. See :doc:`Summary CSV reference
<summary-csv>`.

**Traction (normal and tangential)** — Local load per unit area on a panel:
normal traction acts like pressure and tangential traction acts like shear
(friction). Hypersonic methods give normal pressure only; FMF gives both.

**VTP** — The VTK PolyData file format storing one case's mesh, per-panel
arrays, and whole-file metadata. See :doc:`VTP reference <vtp>`.

**Watertight** — A closed mesh with no gaps or open edges. Non-watertight
meshes (such as an open flat plate) warn and still run.

**Winding** — The vertex order of each triangle, which defines which way its
outward normal points.

**Windward panel** — A panel facing into the oncoming flow (``mu > 0``).

**Workers** — Parallel execution slots used to run multiple cases at once. See
:ref:`Batch runs and recovery <workers-and-result-order>`.
