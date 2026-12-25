Hypersonic case table
=====================

This page lists every column of a Hypersonic case table. Columns can appear in
any order. In the Summary CSV, these standard input columns appear in the order
shown here, followed by any extra columns of your own. Do not name an extra
column after a Summary CSV result column (such as ``CD`` or ``scope``): that
stops an ordinary CLI or GUI run before calculation starts, though the table
can still be opened in the GUI and used for sectional runs.

For file formats, paths, and checks that apply to every table, see
:doc:`Preparing cases <../guides/preparing-cases>` and its
:ref:`common validation <common-validation>` list. Omitting a column with a
default, or leaving its cell empty, uses the default (see
:ref:`Columns and defaults <columns-and-defaults>`).

.. list-table::
   :header-rows: 1

   * - Column
     - Required
     - Default
     - Unit / values
     - Meaning
   * - ``case_id``
     - yes
     - —
     - portable text
     - Unique case ID and VTP filename stem
   * - ``stl_path``
     - yes
     - —
     - path; ``;`` separates components
     - Ordered STL sources
   * - ``stl_scale_m_per_unit``
     - yes
     - —
     - m / STL unit, > 0
     - Geometry scale
   * - ``Mach``
     - yes
     - —
     - dimensionless, > 0
     - Freestream Mach number
   * - ``gamma``
     - yes
     - —
     - dimensionless, > 1
     - Specific-heat ratio
   * - ``windward_eq``
     - no
     - ``newtonian``
     - see below
     - Windward pressure equation(s)
   * - ``leeward_eq``
     - no
     - ``shield``
     - see below
     - Leeward pressure equation(s)
   * - ``alpha_deg``
     - yes
     - —
     - degrees
     - First attitude value; meaning depends on ``attitude_input``
   * - ``beta_or_bank_deg``
     - yes
     - —
     - degrees
     - Second attitude value; meaning depends on ``attitude_input``
   * - ``attitude_input``
     - no
     - ``beta_sin``
     - ``beta_sin``, ``beta_tan``, ``bank``
     - Attitude representation used to interpret the two angles
   * - ``ref_x_m``
     - yes
     - —
     - m
     - Moment reference X in the STL frame
   * - ``ref_y_m``
     - yes
     - —
     - m
     - Moment reference Y in the STL frame
   * - ``ref_z_m``
     - yes
     - —
     - m
     - Moment reference Z in the STL frame
   * - ``Aref_m2``
     - yes
     - —
     - m², > 0
     - Reference area
   * - ``Lref_Cl_m``
     - yes
     - —
     - m, > 0
     - Roll-moment reference length
   * - ``Lref_Cm_m``
     - yes
     - —
     - m, > 0
     - Pitch-moment reference length
   * - ``Lref_Cn_m``
     - yes
     - —
     - m, > 0
     - Yaw-moment reference length
   * - ``shielding_on``
     - no
     - ``0``
     - ``0`` or ``1``
     - Enable :doc:`ray shielding <../methods/ray-shielding>`
   * - ``ray_backend``
     - no
     - ``auto``
     - ``auto``, ``rtree``, ``embree``
     - :ref:`Ray-shielding backend <backend-behavior>`
   * - ``save_vtp_on``
     - no
     - ``1``
     - ``0`` or ``1``
     - ``1`` writes the case VTP; ``0`` skips it

**Pressure methods.** A *windward* panel faces into the oncoming flow
(``mu > 0``). A *leeward* panel faces away from or parallel to the oncoming flow
(``mu <= 0``, including grazing incidence).

.. list-table::
   :header-rows: 1

   * - Column
     - Accepted values and Mach requirement
   * - ``windward_eq``
     - ``newtonian`` (``Mach > 0``); ``modified_newtonian``,
       ``tangent_wedge``, ``tangent_cone`` (each requires ``Mach > 1``)
   * - ``leeward_eq``
     - ``shield`` (``Cp = 0``, ``Mach > 0``); ``prandtl_meyer`` (requires
       ``Mach > 1``)

Write one value to apply it to every STL part, or one value per part separated
by semicolons in the same order as ``stl_path``.

``leeward_eq=shield`` sets ``Cp = 0`` from panel orientation alone; it does not
trace rays to hide panels behind other parts. Use ``shielding_on=1`` for
:doc:`ray shielding <../methods/ray-shielding>`.

See the :ref:`Hypersonic method page <pressure-model-equations>` for each
pressure equation and its limits. For attitude modes and their accepted ranges,
see :ref:`Preparing cases <attitude-modes>`. Axes and signs are defined in
:doc:`Coordinate and attitude conventions
<../methods/coordinate-and-attitude-conventions>`.
