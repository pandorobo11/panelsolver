Ray shielding
=============

Both the FMF and Hypersonic solvers use the same ray-shielding method to detect
geometric **occlusion**—whether another part of the vehicle blocks the oncoming
flow from reaching a panel. Setting ``shielding_on=1`` enables ray shielding for
a case.

Key points
----------

- **Upstream visibility test:** from each panel, the solver casts one ray
  upstream (opposite the flow direction) against the whole vehicle mesh.
- **Simple example:** imagine two flat plates placed one behind the other along
  the flow. A ray cast upstream from the rear plate hits the front plate, so
  the rear plate is marked shielded and its local traction is set to exact
  zero.
- **All components participate:** the test checks every STL component in the
  case, so one component can shield another.
- **No secondary effects:** a shielded panel contributes zero force and moment;
  multiple reflections and flow interactions between surfaces are not modeled.

The :doc:`FMF input reference <../reference/fmf-case-table>` and
:doc:`Hypersonic input reference <../reference/hypersonic-case-table>` list the
accepted ``shielding_on`` and ``ray_backend`` values and defaults.

.. _ray-shielding-versus-leeward-eq-shield:

Ray shielding versus ``leeward_eq=shield``
------------------------------------------

``shielding_on=1`` and ``leeward_eq=shield`` are independent settings with
different meanings:

.. list-table::
   :header-rows: 1

   * - Setting
     - Applies to
     - Effect
   * - ``shielding_on=1``
     - FMF and Hypersonic
     - Tests upstream geometric occlusion and zeros the entire traction vector
       on hidden panels, regardless of their orientation or selected pressure
       equation.
   * - ``leeward_eq=shield``
     - Hypersonic
     - Assigns ``Cp = 0`` to active leeward panels based on their orientation
       alone (it does not trace rays).

Geometry-occlusion method
-------------------------

The unit flow vector points the way the flow travels (downstream), as defined
in :ref:`Coordinate and attitude conventions
<frames-direction-and-angle-units>`. Ray shielding tests the opposite, upstream
direction.

For each panel, the solver starts one upstream ray just off that panel's face
center and tests it against the entire case mesh, including every ordered STL
component. The first hit determines the result: when that hit is a face other
than the source panel, the source panel is marked ray-shielded. The resulting
mask depends on the entire case geometry and the resolved flow direction.

A ray-shielded panel gets an exact-zero local traction vector and therefore
contributes zero force and moment. This face-center first-hit approximation
excludes multiple reflections and flow interactions between surfaces.

.. _backend-behavior:

Backend behavior
----------------

A **backend** is the ray-intersection engine that tests rays against the mesh
triangles. ``ray_backend`` selects which engine to use:

- ``auto`` selects an available ray-intersection backend (Embree if installed,
  otherwise ``rtree``).
- ``rtree`` explicitly selects the Trimesh triangle-intersection path.
- ``embree`` selects the accelerated path and requires the optional Embree
  dependency. If ``embree`` is requested explicitly but unavailable, the case
  fails with an error.
- When shielding is disabled (``shielding_on=0``), the effective backend is
  ``not_used``.

Results record the effective backend as ``ray_backend_used`` in :ref:`Summary
CSV <execution-and-output-fields>` and :ref:`VTP field data
<common-field-data>`. The per-panel mask is stored as VTP :ref:`shielded
<common-cell-data>`, and Summary CSV reports the total count of shielded panels
as ``shielded_faces``.

Ray-query batching can be tuned as described in the :doc:`Environment-variable
reference <../reference/environment-variables>`.
