Sectional definition CSV
========================

A sectional definition CSV lists one or more axes along which to slice each
case. Sectional loads and Sectional Cp use separate definition files with almost
the same columns. Keep definition files separate from your case tables.

Each row defines one axis by its origin, its direction, an optional range, a
strip or plane count, and an optional list of STL parts. For example, this
sectional-load row slices all parts along ``+Y_stl`` into 30 equal strips
across the full span of the geometry:

.. code-block:: text

   section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,direction_x_stl,direction_y_stl,direction_z_stl,start_m,stop_m,bin_count,component_ids
   span,0,0,0,0,1,0,,,30,

See :doc:`Sectional loads and Cp <../guides/sectional>` for how to run
sectional calculations. From Python, pass the same values as arguments to
:ref:`compute_sectional_loads <sectional-aerodynamic-load-distributions>` or
:ref:`compute_sectional_cp <sectional-cp-sections>`.

Common columns
--------------

.. list-table::
   :header-rows: 1

   * - Column
     - Required
     - Meaning
   * - ``section_id``
     - yes
     - Case-sensitive label for the definition. Leading and trailing spaces are
       removed and Unicode text is normalized to NFC; labels must be unique
       after these steps. Stored as text, so ``001`` stays ``001``.
   * - ``origin_x_stl_m``, ``origin_y_stl_m``, ``origin_z_stl_m``
     - yes
     - Point where axis position ``s = 0``, in STL coordinates and metres.
   * - ``direction_x_stl``, ``direction_y_stl``, ``direction_z_stl``
     - yes
     - Axis direction in STL coordinates. Any nonzero length is accepted; it is
       normalized to unit length while keeping its sign.
   * - ``start_m``, ``stop_m``
     - no
     - Signed range along the axis in metres. Leave both empty to cover the
       selected geometry automatically, or fill both.
   * - ``component_ids``
     - no
     - Zero-based STL part IDs separated by semicolons, for example ``0;2``.
       Each ID may appear once. Leave empty to include all parts.

**Signed axis position.** The position of any point ``r_stl_m`` along the axis
is the signed distance ``s = dot(r_stl_m - origin_stl_m, unit_direction_stl)``.
The axis origin only sets where ``s = 0``. It is **not** the moment reference
point: reference area, moment reference point, reference lengths, and attitude
always come from the case.

**File rules.** Columns can appear in any order. The file must be UTF-8, with
or without a byte-order mark. Required cells cannot be empty, and a cell with
only spaces counts as empty. Duplicate columns, unknown columns, an empty file,
duplicate section IDs, and non-finite numbers (NaN or infinity) are errors.
Quote cells that contain commas or line breaks, as usual in CSV. Do not put
case IDs in this file.

Panel Solver checks the whole definition file before any case runs, including
definitions you did not select. Errors report the row, the section ID when
known, and the column.

**Automatic range.** When ``start_m`` and ``stop_m`` are both empty, the range
spans the vertices of the selected parts (including shielded panels). It is
computed separately for each case, so different geometries can get different
ranges. Sectional loads and multiple Cp planes require nonzero geometry length
along the axis for an automatic range; otherwise, give an explicit range. A
single automatic Cp plane uses the midpoint even when that length is zero,
though the coplanar-panel failure rule still applies.

**Explicit range.** Filling both ``start_m`` and ``stop_m`` uses the same
positions in every case. A range that covers only part of the geometry, or none
of it, is valid.

**Selected components.** Component IDs refer to positions in each case's own
``stl_path`` list (``0``, ``1``, ...). Panel Solver does not match part names
between different assemblies. Requesting an ID that a case does not have fails
that case–section pair.

.. _sectional-load-definitions:

Sectional load definitions
--------------------------

Sectional loads add one column:

.. list-table::
   :header-rows: 1

   * - Column
     - Required
     - Meaning
   * - ``bin_count``
     - yes
     - Number of equal-width strips, at least ``1``. Must be written as a
       decimal integer without a decimal point or exponent: ``30`` is valid,
       ``30.0`` and ``3e1`` are not.

.. code-block:: text

   section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,direction_x_stl,direction_y_stl,direction_z_stl,start_m,stop_m,bin_count,component_ids
   span,0,0,0,0,1,0,,,30,
   oblique,0,0,0,0.2,0.9,0.4,-1,1,20,0

With an explicit range, ``start_m`` must be less than ``stop_m``. A range that
misses the geometry gives zero for every strip and sets
``covers_selected_geometry`` to false. The ``total`` scope in the result covers
only the selected parts within the range.

Each strip reports the integrated force and moment coefficients of that strip,
not a value per metre. Running totals, structural internal loads, and pressure
sections are not part of this workflow. See :doc:`Sectional load CSV
<sectional-loads-csv>` for the output columns.

.. _sectional-cp-definitions:

Sectional Cp definitions
------------------------

Sectional Cp uses ``section_count`` instead of ``bin_count``:

.. list-table::
   :header-rows: 1

   * - Column
     - Required
     - Meaning
   * - ``section_count``
     - yes
     - Number of equally spaced cutting planes, at least ``1``. Uses the same
       decimal-integer rule as ``bin_count`` (no decimal point or exponent).
       For multiple planes, both ends of the range get a plane.

.. code-block:: text

   section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,direction_x_stl,direction_y_stl,direction_z_stl,start_m,stop_m,section_count,component_ids
   span,0,0,0,0,1,0,-0.2,0.2,5,
   center,0,0,0,0,1,0,0,0,1,

The axis direction is the normal of the cutting planes.

- For several planes, ``start_m`` must be less than ``stop_m``.
- For a single plane at a fixed position, set ``start_m`` and ``stop_m`` to the
  same value.
- With an automatic range, several planes are spread over the selected
  geometry, and a single plane is placed at its midpoint. Several automatic
  planes require nonzero geometry length along the axis.

Sectional Cp records the panel value wherever a plane crosses a panel: ``cp``
in Hypersonic, and ``normal_traction_coeff`` in FMF. It does not integrate
loads, and FMF tangential traction is not included. See :doc:`Sectional Cp CSV
<sectional-cp-csv>` for the output columns and what happens when a plane
touches a vertex, runs along an edge, or lies in a panel.
