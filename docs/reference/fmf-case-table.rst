FMF case table
==============

This page lists every column of an FMF case table. Columns can appear in any
order. In the Summary CSV, these standard input columns appear in the order
shown here, followed by any extra columns of your own. Do not name an extra
column after a Summary CSV result column (such as ``CD`` or ``scope``): that
stops an ordinary CLI or GUI run before calculation starts, though the table
can still be opened in the GUI and used for sectional runs.

For file formats, paths, and checks that apply to every table, see
:doc:`Preparing cases <../guides/preparing-cases>` and its
:ref:`common validation <common-validation>` list. Omitting a column with a
default, or leaving its cell empty, uses the default (see
:ref:`Columns and defaults <columns-and-defaults>`).

**Flow input modes.** Always fill ``Tw_K``, and fill exactly one complete flow
pair on each row:

- **Mode A:** ``S`` (molecular speed ratio) and ``Ti_K`` (freestream static gas
  temperature).
- **Mode B:** ``Mach`` and ``Altitude_km``. The FMF solver looks up the static
  gas temperature, speed of sound, and mean molecular speed at that altitude in
  the bundled US Standard Atmosphere 1976 table, and derives ``S`` and ``Ti_K``
  from them.

One table may mix Mode A and Mode B rows if all four columns are present.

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
   * - ``S``
     - Mode A
     - blank
     - dimensionless, > 0
     - Molecular speed ratio, ``V_inf / sqrt(2 R Ti)``, where ``R`` is the
       specific gas constant of the incident gas
   * - ``Ti_K``
     - Mode A
     - blank
     - K, > 0
     - Freestream incident translational (static) gas temperature, not
       total/stagnation temperature
   * - ``Mach``
     - Mode B
     - blank
     - dimensionless, > 0
     - Freestream Mach number used to derive ``S``
   * - ``Altitude_km``
     - Mode B
     - blank
     - km, 0–1000 inclusive
     - Geometric altitude for the bundled US1976 atmosphere lookup
   * - ``Tw_K``
     - yes
     - —
     - K, > 0
     - Surface wall temperature, used as the diffusely reflected molecular
       temperature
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

The Summary CSV records which flow mode was used (``mode``) and the ``out_S``
and ``out_Ti_K`` values actually used. See the :ref:`FMF method page
<flow-inputs>` for the Mode B conversion and how ``Tw_K`` is used.

For attitude modes and their accepted ranges, see :ref:`Preparing cases
<attitude-modes>`. Axes and signs are defined in :doc:`Coordinate and attitude
conventions <../methods/coordinate-and-attitude-conventions>`.
