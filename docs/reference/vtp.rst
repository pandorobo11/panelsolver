VTP reference
=============

A VTP file holds the surface result of one case: the mesh, and one value per
triangle for each result field. Open it in the :doc:`Panel Solver GUI
<../guides/gui-viewer>`, ParaView, or another VTK viewer to see where the load
acts on the surface. The GUI loads the matching file automatically when you
select a case; **Open VTP...** opens any file.

.. _relating-vtp-to-summary-csv:

Fields to start with:

- Hypersonic: ``cp``, the local pressure coefficient.
- FMF: ``normal_traction_coeff`` and ``tangential_traction_coeff``, the pressure
  and shear parts of the local load.

These describe single panels. For the force and moment on the whole vehicle, use
the :doc:`Summary CSV <summary-csv>`.

Each file is saved as ``<input folder>/outputs/<case_id>.vtp``; see
:ref:`Preparing cases <paths-vtp-destinations-and-components>`. For write
failures, see :doc:`Batch runs and recovery <../guides/batch-runs>`. The tables
below define every field, for use in your own scripts or other tools.

Guaranteed VTP contents
-----------------------

Each VTP file stores three kinds of data:

- **the mesh** — vertex coordinates (points) and triangle connectivity (cells);
- **per-panel arrays** (*cell data*) — one value or 3-vector per triangle, in
  triangle-cell order;
- **whole-file metadata** (*field data*) — single-element arrays describing the
  case as a whole.

Panel Solver's compatibility guarantee covers the mesh, cell-data arrays, and
field-data arrays below, including their names, associations, shapes, stored
dtypes, units, meanings, and roles in integration. Numeric values are compared
with the tolerance appropriate to the selected physical model. The guarantee
does not cover XML element order, binary encoding details, compression,
temporary files, or byte-for-byte equality.

There are no Panel Solver-defined point-data arrays. Every cell-data array is
aligned with the VTP triangle-cell order. Array names are case-sensitive.

PolyData mesh
-------------

The VTP contains the loaded, validated, SI-scaled panel mesh used by the
calculation.

.. list-table::
   :header-rows: 1

   * - Element
     - Association
     - Shape
     - Stored dtype
     - Unit
     - Meaning
   * - Points
     - point coordinates
     - ``(n_vertices, 3)``
     - ``float64``
     - m
     - Vertex coordinates in the STL frame after applying
       ``stl_scale_m_per_unit``.
   * - Triangle connectivity
     - polygon cells
     - ``n_faces`` triangles of 3 vertex indices
     - ``int64`` VTK IDs
     - —
     - Face topology and face order used by geometry, shielding, model
       evaluation, and every cell-data array.

VTK and PyVista readers expose the faces as ordinary triangle cells.

.. _common-cell-data:

Common cell data
----------------

.. list-table::
   :header-rows: 1

   * - Array
     - Shape
     - Stored dtype
     - Unit
     - Meaning
     - Role in integration
   * - ``C_face_stl``
     - ``(n_faces, 3)``
     - ``float64``
     - dimensionless
     - One panel's contribution to the vehicle's force coefficient in STL axes:
       local traction multiplied by ``area_m2 / Aref_m2``.
     - **Integrated value.** Summing all rows gives the total STL-frame force
       coefficient; summing one ``stl_index`` subset gives that component's
       force coefficient. Moments use the same panel force with the configured
       lever arm.
   * - ``area_m2``
     - ``(n_faces,)``
     - ``float64``
     - m²
     - Triangle area used by the calculation.
     - Supplies the area factor incorporated into ``C_face_stl``.
   * - ``center_x_stl_m``
     - ``(n_faces,)``
     - ``float64``
     - m
     - Panel-centroid X coordinate in the STL frame.
     - Geometry/case record; the three center arrays define the moment lever arm
       with the configured reference point.
   * - ``center_y_stl_m``
     - ``(n_faces,)``
     - ``float64``
     - m
     - Panel-centroid Y coordinate in the STL frame.
     - Geometry/case record; used with the other center coordinates for moments.
   * - ``center_z_stl_m``
     - ``(n_faces,)``
     - ``float64``
     - m
     - Panel-centroid Z coordinate in the STL frame.
     - Geometry/case record; used with the other center coordinates for moments.
   * - ``shielded``
     - ``(n_faces,)``
     - ``uint8``
     - ``0`` or ``1``
     - :doc:`Ray-shielding <../methods/ray-shielding>` mask. ``1`` means the
       panel was geometrically blocked for this case.
     - Shielded panels have exact-zero local traction and therefore exact-zero
       ``C_face_stl``. A Hypersonic leeward ``shield`` selector is a different
       pressure rule and does not set this mask.
   * - ``stl_index``
     - ``(n_faces,)``
     - ``int32``
     - zero-based component ID
     - Input-STL/component assignment in ordered ``stl_path`` order.
     - Selects the panels used for each component row in the Summary CSV.
   * - ``theta_deg``
     - ``(n_faces,)``
     - ``float64``
     - degrees
     - Angle ``acos(n_out_stl · Vhat_stl)`` between the outward panel normal and
       the direction in which the flow travels, in the range 0–180 degrees.
     - Diagnostic/model geometry scalar.

The relationship between ``C_face_stl``, whole-case coefficients, frames, signs,
and moments is defined in :doc:`Load and coefficient conventions
<../methods/load-and-coefficient-conventions>`.

.. _model-specific-cell-data:

Model-specific cell data
------------------------

.. _hypersonic:

Hypersonic
~~~~~~~~~~

.. list-table::
   :header-rows: 1

   * - Array
     - Shape
     - Stored dtype
     - Unit
     - Meaning
     - Role in integration
   * - ``cp``
     - ``(n_faces,)``
     - ``float64``
     - dimensionless
     - Local pressure coefficient selected by the panel's windward or leeward
       pressure method. It may be negative for Prandtl–Meyer expansion and is
       zero on ray-shielded faces.
     - Pressure-load input used to calculate ``C_face_stl``.

See :doc:`Hypersonic Panel Methods <../methods/hypersonic>` for each pressure
equation and its limits.

.. _fmf:

FMF
~~~

.. list-table::
   :header-rows: 1

   * - Array
     - Shape
     - Stored dtype
     - Unit
     - Meaning
     - Role in integration
   * - ``normal_traction_coeff``
     - ``(n_faces,)``
     - ``float64``
     - dimensionless
     - Component of the local Sentman traction opposite the outward normal,
       ``-tau · n_out_stl``, before multiplying by panel area or dividing by
       reference area.
     - Visualization/diagnostic scalar derived from local traction.
   * - ``tangential_traction_coeff``
     - ``(n_faces,)``
     - ``float64``
     - dimensionless
     - Component of local Sentman traction along the resolved flow direction
       projected into the panel plane, before area/reference-area scaling. It is
       exactly zero where that in-plane direction is undefined at normal
       incidence.
     - Visualization/diagnostic scalar derived from local traction.

See :doc:`Free Molecular Flow <../methods/fmf>` for the Sentman equation and the
exact normal and tangential components.

.. _common-field-data:

Common field data
-----------------

Every common field-data array has shape ``(1,)``.

.. list-table::
   :header-rows: 1

   * - Field
     - Stored dtype / format
     - Unit / values
     - Meaning
   * - ``alpha_stability_deg``
     - ``float64``
     - degrees
     - Common stability angle in (-180°, 180°] used for coefficient conversion,
       including the documented zero fallback. It matches the Summary CSV field
       of the same name.
   * - ``attitude_input_used``
     - string
     - ``beta_sin``, ``beta_tan``, or ``bank``
     - Normalized attitude representation used to interpret the two input
       angles. The corresponding Summary CSV field is ``out_attitude_input``.
   * - ``velocity_hat_x_stl``
     - ``float64``
     - dimensionless
     - X component of the unit STL flow vector (direction in which the
       freestream travels); matches Summary CSV.
   * - ``velocity_hat_y_stl``
     - ``float64``
     - dimensionless
     - Y component of the unit STL flow vector (direction in which the
       freestream travels); matches Summary CSV.
   * - ``velocity_hat_z_stl``
     - ``float64``
     - dimensionless
     - Z component of the unit STL flow vector (direction in which the
       freestream travels); matches Summary CSV.
   * - ``alpha_deg``
     - ``float64``
     - degrees
     - Original first input value before periodic reduction.
   * - ``beta_or_bank_deg``
     - ``float64``
     - degrees
     - Original second input value before periodic reduction.
   * - ``case_id``
     - string
     - portable case text
     - Case identifier and planned VTP basename.
   * - ``case_signature``
     - string; 64-character lowercase hexadecimal SHA-256
     - —
     - SHA-256 value that identifies the current case and associates its output
       files. It corresponds to the Summary CSV value, and the GUI compares it
       with the currently loaded case for automatic display.
   * - ``ray_backend_used``
     - string
     - ``not_used``, ``rtree``, or ``embree``
     - Effective :ref:`ray-shielding backend <backend-behavior>`. ``not_used``
       means ray shielding was disabled.
   * - ``solver_version``
     - string
     - installed version
     - ``panelsolver`` distribution version that generated the VTP file.
   * - ``stl_count``
     - ``int64``
     - positive component count
     - Number of ordered STL sources represented in the VTP file.
   * - ``stl_paths_json``
     - JSON string containing a list of strings
     - resolved absolute paths
     - Ordered STL source paths corresponding to ``stl_index=0,1,...``. JSON
       non-ASCII characters are escaped for VTK portability; parse the JSON to
       recover the original Unicode paths.

Other string field data is stored in VTK string arrays and round-trips Unicode
through supported readers. Reader-library in-memory types are not part of the
VTP file specification.

Hypersonic field data
---------------------

Each Hypersonic-only field has shape ``(1,)`` and string storage.

.. list-table::
   :header-rows: 1

   * - Field
     - Values
     - Meaning
   * - ``windward_eq_used``
     - normalized selector or semicolon-separated selectors
     - Normalized windward pressure-method specification used by the model. One
       selector applies to all components; otherwise entries correspond to
       components in ``stl_index`` order.
   * - ``leeward_eq_used``
     - normalized selector or semicolon-separated selectors
     - Normalized leeward pressure-method specification used by the model, with
       the same one-or-per-component rule.

FMF records its resolved ``mode``, ``out_S``, and ``out_Ti_K`` in the
:ref:`Summary CSV reference <fmf-resolved-state-fields>`.

The ``alpha_deg`` and ``beta_or_bank_deg`` fields keep the values you entered,
even if they include full turns. See :ref:`Coordinate and attitude conventions
<stability-angle-and-numerical-boundaries>` for when ``alpha_stability_deg``
falls back to 0°.
