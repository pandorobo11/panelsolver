Examples
========

Panel Solver includes small example cases. Each example demonstrates one
feature so you can inspect valid inputs and expected results before preparing
your own case table.

Open an example
---------------

- **In the GUI:** choose **File > New from Example** and pick an example.
  Select a folder; the GUI copies the case table, geometry, and any sectional
  definition file there and opens it.
- **From the CLI:** use the ``examples/`` folder of a source checkout, or
  extract ``panelsolver-examples-v<version>.zip`` from the release page. Run
  commands from the folder that contains ``examples/``.

For example:

.. code-block:: bash

   panelsolver fmf --input examples/fmf/flow_modes.csv

Ordinary example tables write their Summary CSV to
``examples/<solver>/outputs/<table>_result.csv`` and their VTP files to
``examples/<solver>/outputs/<case_id>.vtp``. Within each solver, ordinary
example tables use distinct ``case_id`` values so they do not overwrite each
other's VTP files.

Sectional examples reuse the ``sphere_cone.csv`` case table and write only
their own sectional CSV to the destination you choose.

All example geometry is in metres (``stl_scale_m_per_unit=1``). Every case uses
the origin as the moment reference point, 1 m reference lengths, and
``Aref_m2=1``, except the sphere-cone examples, which use the cone's maximum
cross-section area, π × (0.5 m)².

Ordinary examples
-----------------

Most examples exist for both solvers. **Flow Modes** is FMF only and **Pressure
Models** is Hypersonic only.

.. list-table::
   :header-rows: 1

   * - Menu item
     - Case table
     - Geometry
     - What it shows
   * - **Basic**
     - ``fmf/basic.csv``, ``hypersonic/basic.csv``
     - Plate
     - Smallest complete run. Walked through in :doc:`Quickstart <quickstart>`.
   * - **Sphere-cone: Angle Effects**
     - ``fmf/sphere_cone.csv``, ``hypersonic/sphere_cone.csv``
     - Sphere-cone
     - How surface loads and ``CL``/``CD`` vary with angle of attack (0°, 15°,
       30°).
   * - **Attitude Modes**
     - ``fmf/attitude_modes.csv``, ``hypersonic/attitude_modes.csv``
     - Cube
     - One flow direction written in ``beta_sin``, ``beta_tan``, and ``bank``
       modes. All three rows produce the same coefficients.
   * - **Components**
     - ``fmf/components.csv``, ``hypersonic/components.csv``
     - Cube and offset plate
     - Two STL parts in one case. The Summary CSV has one ``total`` row and one
       ``component`` row per part; the parts sum to the total. In Hypersonic,
       each part uses its own pressure method.
   * - **Flow Modes** (FMF)
     - ``fmf/flow_modes.csv``
     - Plate
     - The same flow given as ``S`` and ``Ti_K`` (Mode A) and as ``Mach=25`` at
       ``Altitude_km=100`` (Mode B). Both rows produce the same coefficients.
   * - **Pressure Models** (Hypersonic)
     - ``hypersonic/pressure_models.csv``
     - Plate and cube
     - The four windward pressure methods side by side, plus the Prandtl–Meyer
       leeward method.
   * - **Shielding**
     - ``fmf/shielding.csv``, ``hypersonic/shielding.csv``
     - Two plates, one behind the other
     - Ray shielding off and on. With shielding on, the rear plate is occluded,
       carries zero load, and the total force is halved.

Sectional examples
------------------

Both sectional examples reuse ``sphere_cone.csv`` and can also be run from the
CLI; see :ref:`Sectional loads and Cp <sectional-loads-from-the-cli>`.

.. list-table::
   :header-rows: 1

   * - Menu item
     - Input files
     - Geometry
     - What it shows
   * - **Sectional Loads**
     - ``fmf/sphere_cone.csv`` or ``hypersonic/sphere_cone.csv``, with
       ``sectional_loads.csv``
     - Sphere-cone
     - Strip loads along the body axis and across its height. Opens the
       **Sectional Loads** window.
   * - **Sectional Cp**
     - ``fmf/sphere_cone.csv`` or ``hypersonic/sphere_cone.csv``, with
       ``sectional_cp.csv``
     - Sphere-cone
     - Panel values on rings around the nose and cone, and along the windward
       and leeward lines. Opens the **Sectional Cp** window.

What to look for
----------------

- **Basic:** one ``total`` row; read ``CA``, ``CD``, and ``CL``. In the
  **Viewer**, inspect **Cp** (Hypersonic) or **Normal traction coeff.** and
  **Tangential traction coeff.** (FMF).
- **Sphere-cone: Angle Effects:** at zero angle of attack, ``CL`` and ``CY``
  are near zero. As the angle grows, loads shift onto the windward side. Keep
  the same camera and color range when comparing the three cases.
- **Attitude Modes, Flow Modes:** the rows represent the same physical
  condition, so their force and moment coefficients agree within a small
  numerical tolerance. Other columns—such as ``case_id``, input mode fields,
  and run timestamps—still differ between rows.
- **Components:** compare the ``component`` rows against the ``total`` row, and
  check ``component_stl_path`` to identify each part.
- **Shielding:** compare ``shielded_faces`` and the coefficients between the
  two rows. In the **Viewer**, color by **Shielded** to see the occluded
  panels.
- **Sectional Loads, Sectional Cp:** compare the three angles. As angle of
  attack grows, strip loads and panel values shift toward the windward
  (``-Z_stl``) side, and nose values drop toward the cone. The lengthwise and
  heightwise strips each add up to the case's Summary coefficients.

All examples are idealized cases for learning the workflow, not validation
data. ``examples/README.md`` (in the checkout and the examples archive) lists
the exact inputs for every case.
