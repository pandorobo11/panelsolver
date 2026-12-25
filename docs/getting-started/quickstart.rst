Quickstart
==========

This page runs the supplied **Basic** example, shows how to check its results,
and then changes the angle of attack and runs it again. First choose the
:ref:`solver <choosing-a-solver>` you want to use (FMF or Hypersonic). Both
solvers use the same flat plate, so the steps are identical.

The Basic example
-----------------

``examples/geometry/plate.stl`` is a 1 m × 1 m flat plate in the STL Y/Z plane,
centered at the origin. It has two triangles, both facing ``-X_stl``. At zero
attitude, the flow travels along ``+X_stl``, straight into the plate.

Both Basic cases use ``alpha_deg=10``, zero sideslip, ``Aref_m2=1``, the origin
as the moment reference point, and 1 m reference lengths. Ray shielding is off.

- **FMF** (``examples/fmf/basic.csv``): molecular speed ratio ``S=5``, gas
  temperature ``Ti_K=300``, and wall temperature ``Tw_K=300``. FMF computes
  both normal (pressure-like) and tangential (shear) loads.
- **Hypersonic** (``examples/hypersonic/basic.csv``): ``Mach=6`` and
  ``gamma=1.4``. Default pressure methods apply: Newtonian on panels facing the
  flow and ``Cp = 0`` on panels facing away from or parallel to it.

Because the plate is an open surface, you will see a “Mesh is not watertight”
warning. This is expected and does not stop the calculation.

Run in the GUI
--------------

Start the GUI for your solver:

.. code-block:: bash

   panelsolver-gui fmf
   panelsolver-gui hypersonic

#. Choose **File > New from Example > Basic** and pick an empty folder. The GUI
   copies ``basic.csv`` and ``plate.stl`` there and opens the table. (Or choose
   **File > Open Input File...** to open an existing ``basic.csv`` directly.)
#. Select the case row and choose **Run Selected Cases**.
#. Accept the suggested Summary CSV path in ``outputs/`` and keep the default
   run settings.

When the run finishes, the surface result appears in the **Viewer**.

Run from the CLI
----------------

If you installed from a wheel rather than a source checkout, download and
extract ``panelsolver-examples-v<version>.zip`` from the release page first.

From the folder that contains ``examples/``, run one of:

.. code-block:: bash

   panelsolver fmf --input examples/fmf/basic.csv
   panelsolver hypersonic --input examples/hypersonic/basic.csv

Read the first results
----------------------

The run writes files to ``outputs/`` beside the input table (``examples/fmf/outputs/``
or ``examples/hypersonic/outputs/`` for the CLI, or your GUI workspace's
``outputs/`` folder):

.. list-table::
   :header-rows: 1

   * - File
     - What to check first
   * - ``basic_result.csv``
     - Open it in a spreadsheet. The ``scope`` column marks whether a row is
       the whole vehicle (``total``) or one STL part (``component``). Find the
       row with ``scope=total`` and read ``CA``, ``CD``, and ``CL``.
   * - ``fmf_basic.vtp`` (FMF)
     - In the **Viewer**, select **Normal traction coeff.**, then **Tangential
       traction coeff.**
   * - ``hypersonic_basic.vtp`` (Hypersonic)
     - In the **Viewer**, select **Cp** (local pressure coefficient).

What you should see:

- One ``total`` row with finite coefficients, and a VTP with two panels.
- Positive ``CA`` (axial force) and ``CD`` (drag), and negative ``CL`` (lift)
  at this attitude.
- Moment coefficients ``Cl``, ``Cm``, and ``Cn`` close to zero, because the
  load is symmetric about the moment reference point.
- Both panels share the same color because they carry the same uniform load.
- In Hypersonic, ``Cp`` is about 1.94.

For a full walkthrough of signs, axes, and surface scalars, see :doc:`Reading
results <../guides/reading-results>`.

Change the attitude and run again
---------------------------------

#. Copy ``basic.csv`` to ``alpha20.csv`` in the same folder so the relative STL
   path still resolves.
#. Open ``alpha20.csv`` in a spreadsheet or text editor. Change ``case_id`` to
   ``alpha20`` and ``alpha_deg`` from ``10`` to ``20``. Leave the other cells
   unchanged.
#. Run ``alpha20.csv`` in the GUI or with the same CLI command.

Compare ``outputs/alpha20_result.csv`` with ``outputs/basic_result.csv``, and
open ``outputs/alpha20.vtp``. ``CD`` and ``CL`` change, and in Hypersonic
``Cp`` drops to about 1.77 because the flow hits the plate more obliquely.
Because ``case_id`` is new, the original VTP is kept for comparison.

Next steps
----------

- Learn how cases, panels, solvers, and files fit together: :doc:`Basic
  concepts <concepts>`.
- Explore the other supplied cases: :doc:`Examples <examples>`.
- Adapt an example to your own vehicle: :ref:`Preparing cases
  <adapt-an-example-to-your-own-case>`.
