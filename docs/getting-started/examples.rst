Examples
========

Panel Solver comes with small example cases. Each one shows one feature, so you
can see what the inputs look like and what result to expect before you prepare
your own case.

Open an example
---------------

- **In the GUI:** choose **File > New from Example** and pick an example from
  the list below. Select a folder; the GUI copies the case table and its
  geometry there and opens the table. Select the rows and run them.
- **From the CLI:** use the ``examples/`` folder of a source checkout, or
  extract ``panelsolver-examples-v<version>.zip`` from the release page. Run the
  command from the folder that contains ``examples/``.

For example:

.. code-block:: bash

   panelsolver fmf --input examples/fmf/flow_modes.csv

The Summary CSV is written to ``examples/<domain>/outputs/<table>_result.csv``.
VTP files of every example go directly into ``outputs/`` as ``<case_id>.vtp``.
Case IDs differ across a domain's examples, so the tables do not replace each
other's files.

All example geometry is in metres (``stl_scale_m_per_unit=1``). The cases use
the origin as the moment reference point, 1 m reference lengths, and
``Aref_m2=1``, except the sphere-cone examples, which use the cone's maximum
cross-section area, π × (0.5 m)².

Example list
------------

The **New from Example** menu offers these examples. Most exist in both domains;
**Flow Modes** is FMF only and **Pressure Models** is Hypersonic only.

.. list-table::
   :header-rows: 1

   * - Menu item
     - Case table
     - Geometry
     - What it shows
   * - **Basic**
     - ``fmf/basic.csv``, ``hypersonic/basic.csv``
     - Plate
     - The smallest complete run. Walked through in the :doc:`Quickstart
       <quickstart>`.
   * - **Sphere-cone: Angle Effects**
     - ``fmf/sphere_cone.csv``, ``hypersonic/sphere_cone.csv``
     - Sphere-cone
     - How surface loads and ``CL``/``CD`` change with angle of attack (0, 15,
       30 degrees).
   * - **Attitude Modes**
     - ``fmf/attitude_modes.csv``, ``hypersonic/attitude_modes.csv``
     - Cube
     - One flow direction written in the three attitude modes ``beta_sin``,
       ``beta_tan``, and ``bank``. All three rows give the same results.
   * - **Components**
     - ``fmf/components.csv``, ``hypersonic/components.csv``
     - Cube and offset plate
     - A case with two STL parts. The Summary CSV has a total row and one row
       per part, and the parts add up to the total. In Hypersonic, each part has
       its own pressure method.
   * - **Flow Modes** (FMF)
     - ``fmf/flow_modes.csv``
     - Plate
     - The same flow given as ``S`` and ``Ti_K`` (Mode A) and as ``Mach=25`` at
       ``Altitude_km=100`` (Mode B). Both give the same coefficients.
   * - **Pressure Models** (Hypersonic)
     - ``hypersonic/pressure_models.csv``
     - Plate and cube
     - The four windward pressure methods side by side, and the Prandtl–Meyer
       leeward method.
   * - **Shielding**
     - ``fmf/shielding.csv``, ``hypersonic/shielding.csv``
     - Two plates, one behind the other
     - Ray shielding off and on. With shielding on, the rear plate is hidden
       from the flow, carries no load, and the force is halved.
   * - **Sectional Loads**
     - ``fmf/sphere_cone.csv`` or ``hypersonic/sphere_cone.csv``, with
       ``sectional_loads.csv``
     - Sphere-cone
     - Strip loads along the body axis and across its height. Opens the
       Sectional Loads window. See :doc:`Sectional loads and Cp
       <../guides/sectional>`.
   * - **Sectional Cp**
     - ``fmf/sphere_cone.csv`` or ``hypersonic/sphere_cone.csv``, with
       ``sectional_cp.csv``
     - Sphere-cone
     - Panel values on rings around the nose and cone, and along the windward
       and leeward lines. Opens the Sectional Cp window.

The sectional examples can also be run from the CLI, as shown in :ref:`Sectional
loads and Cp <sectional-loads-from-the-cli>`.

What to look for
----------------

- **Basic:** one ``total`` row; read ``CA``, ``CD``, and ``CL``. In the Viewer,
  look at ``Cp`` (Hypersonic) or the normal and tangential traction (FMF).
- **Sphere-cone:** at zero angle of attack, ``CL`` and ``CY`` are almost zero.
  As the angle grows, the load on the windward side increases. Keep the same
  camera and color range when you compare the three cases.
- **Attitude Modes, Flow Modes:** the rows describe the same physical condition,
  so their coefficients agree within a very small numerical tolerance. These
  examples are a good way to check that you understand the input conventions.
- **Components:** compare the ``component`` rows with the ``total`` row, and
  check ``component_stl_path`` to see which row is which part.
- **Shielding:** compare ``shielded_faces`` and the coefficients between the two
  rows. In the Viewer, color by **Shielded** to see the hidden panels.
- **Sectional Loads, Sectional Cp:** compare the three angles. As the angle
  grows, strip loads and panel values move to the windward (−Z) side, and the
  values on the nose fall towards the cone. The lengthwise and heightwise strips
  each add up to the case's Summary coefficients.

All examples are idealized cases for learning the workflow, not validation data.
``examples/README.md``, included in the checkout and in the examples archive,
lists the exact inputs of every case.
