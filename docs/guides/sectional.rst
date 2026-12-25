Sectional loads and Cp
======================

Sectional runs postprocess your vehicle along an axis you choose—for example
along the length or span—without changing your case table. You describe the
axis and cuts in a separate :doc:`sectional definition CSV
<../reference/sectional-definitions>`.

Two separate workflows
----------------------

Panel Solver offers two sectional workflows. They answer different questions
and write different files:

.. list-table::
   :header-rows: 1

   * -
     - Sectional loads
     - Sectional Cp
   * - What it divides the mesh into
     - Equal-width **strips** (bins) between parallel planes along an axis.
     - Individual flat cutting **planes** perpendicular to an axis.
   * - What it calculates
     - Total force and moment coefficients (``delta_CA`` … ``delta_CL``) of
       each strip.
     - Panel scalar value along each cut line: ``cp`` in Hypersonic, or
       ``normal_traction_coeff`` in FMF.
   * - Typical plot
     - Strip load vs. ``bin_center_m`` along the vehicle.
     - Surface pressure around a cross-section using segment endpoint
       coordinates.
   * - Result file
     - :doc:`Sectional load CSV <../reference/sectional-loads-csv>`
     - :doc:`Sectional Cp CSV <../reference/sectional-cp-csv>`

Key terms used in both workflows:

- A **definition** is one row of a sectional definition CSV. It names an axis
  (origin and direction in STL coordinates), an optional start/stop range, the
  number of strips or planes, and an optional list of components.
- A **case–section pair** is one selected case combined with one selected
  definition.

Each selected case is solved once, and then every selected definition is
applied to that solved surface. Sectional runs do not require or create a
Summary CSV or VTP files.

.. note::

   In FMF, Sectional Cp records ``normal_traction_coeff`` (the pressure-like
   load normal to each panel). It is not a continuum pressure coefficient and
   leaves out tangential (shear) traction.

Worked example on the supplied plate
------------------------------------

The **Basic** example (``examples/hypersonic/basic.csv``) uses a 1 m × 1 m flat
plate in the STL Y–Z plane (``x = 0``), spanning ``-0.5 m`` to ``+0.5 m`` in
both Y and Z.

**1. Strip loads along Z (4 strips).** Create a definition file
``plate_loads.csv`` that slices the plate along ``+Z_stl`` (direction
``0, 0, 1``). Leaving ``start_m`` and ``stop_m`` blank spans the full geometry
automatically:

.. code-block:: text

   section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,direction_x_stl,direction_y_stl,direction_z_stl,start_m,stop_m,bin_count,component_ids
   vertical_strips,0,0,0,0,0,1,,,4,

Run from the repository root (or an extracted examples archive):

.. code-block:: bash

   panelsolver hypersonic sectional-loads \
     -i examples/hypersonic/basic.csv \
     -d plate_loads.csv \
     -o outputs/plate_loads.csv

The result CSV contains 4 strips from ``-0.5 m`` to ``+0.5 m`` (each ``0.25 m``
wide). Each strip carries ``delta_CA ≈ 0.4849``—one quarter of the whole
plate's ``CA ≈ 1.9397``. Because ``all_components_selected`` and
``covers_selected_geometry`` are both ``True``, the four strip totals add up to
the whole-plate Summary CSV coefficients. Remember that each ``delta_*`` value
is the total for that strip, not a load per metre.

**2. Sectional Cp across the center (1 plane).** Create a Cp definition file
``plate_cp.csv`` that cuts the plate with a plane whose normal points along
``+Y_stl`` (direction ``0, 1, 0``) at ``0 m``:

.. code-block:: text

   section_id,origin_x_stl_m,origin_y_stl_m,origin_z_stl_m,direction_x_stl,direction_y_stl,direction_z_stl,start_m,stop_m,section_count,component_ids
   center_y,0,0,0,0,1,0,0,0,1,

Run:

.. code-block:: bash

   panelsolver hypersonic sectional-cp \
     -i examples/hypersonic/basic.csv \
     -d plate_cp.csv \
     -o outputs/plate_cp.csv

The plane crosses both triangles of the plate, so the CSV has 2 segment rows
with endpoints from ``z = +0.5`` to ``0.0`` and ``0.0`` to ``-0.5``, each with
``scalar_name = cp`` and ``scalar_value ≈ 1.9397``.

If instead you cut the plate with direction ``1, 0, 0`` at ``0 m``, the cutting
plane lies right on top of the plate (coplanar with the triangles). That plane
fails with ``Cutting plane is coplanar with source face 0`` and writes a single
status-only row with ``plane_status = failed``.

Reading and plotting sectional CSVs
-----------------------------------

- **Sectional load CSV:** filter by ``case_id``, ``section_id``, and ``scope``
  (``total`` or ``component``), and check ``batch_status``. Plot ``delta_*``
  against ``bin_center_m``.
- **Sectional Cp CSV:** a row normally represents one straight line segment
  across one crossed panel, with endpoints ``(x0_stl_m, y0_stl_m, z0_stl_m)``
  and ``(x1_stl_m, y1_stl_m, z1_stl_m)``. Empty, failed, and all-omitted
  warning planes have a single status-only row instead (with blank segment
  columns). Filter by ``case_id``, ``section_id``, and ``plane_index`` (or
  ``position_m``), check ``batch_status`` and ``plane_status``, and plot
  ``scalar_value`` against the endpoint coordinates around the cut.

See :doc:`Reading results <reading-results>` for a full interpretation
checklist.

.. _sectional-loads-in-the-gui:

Sectional loads in the GUI
--------------------------

**Try the supplied example.** Choose **File > New from Example > Sectional
Loads** and pick a folder. The GUI copies the active solver's **Sphere-cone:
Angle Effects** case table, the sphere-cone STL, and ``sectional_loads.csv``,
then opens both the case table and the **Sectional Loads** window. Existing
files that you have changed are not overwritten.

**Run with your own files:**

#. Open a case table in the main window. Select the rows to run, or leave none
   selected to run all cases.
#. Choose **File > Sectional Loads...** and open your :ref:`definition CSV
   <sectional-load-definitions>`.
#. In the **Sectional Loads** window, select the definitions to run, or leave
   none selected to run all definitions. Check the run scope summary.
#. Choose **Run All Cases × Sections** (or **Run Selected Cases × Sections**)
   and pick a destination file. The suggested path is
   ``<input folder>/outputs/<input name>_sectional_loads.csv``.
#. When the run finishes, Panel Solver saves the CSV automatically and shows
   the status, completed pair count, and saved path. Open the CSV in a
   spreadsheet or plotting tool to inspect the numbers.

The window does not edit definition files; edit the CSV externally and choose
**Reload**. A run uses the cases and definitions selected at the start, and
**Retry Save...** saves retained results without recalculating. If you close
the window while unsaved results are held, you are asked whether to **Save**,
**Discard**, or **Cancel**.

Ordinary runs, Sectional Loads, and Sectional Cp cannot run at the same time.

Sectional Cp in the GUI
-----------------------

Sectional Cp follows the same steps via **File > Sectional Cp...** and a
:ref:`Cp definition CSV <sectional-cp-definitions>`. The suggested output file
is ``<input name>_sectional_cp.csv``.

To try the supplied example, choose **File > New from Example > Sectional Cp**.
The GUI copies the files and opens the **Sectional Cp** window with
``sectional_cp.csv`` loaded; calculation starts only when you click Run and
choose an output file.

.. _sectional-loads-from-the-cli:

Sectional loads from the CLI
----------------------------

Add ``sectional-loads`` after the solver name. From the repository root (or an
extracted examples archive):

.. code-block:: bash

   panelsolver fmf sectional-loads -i examples/fmf/sphere_cone.csv -d examples/sectional_loads.csv -o outputs/fmf_sections.csv
   panelsolver hypersonic sectional-loads -i examples/hypersonic/sphere_cone.csv -d examples/sectional_loads.csv -o outputs/hypersonic_sections.csv

.. list-table::
   :header-rows: 1

   * - Option
     - What it does
   * - ``-i``, ``--input``
     - Case table (required).
   * - ``-d``, ``--definitions``
     - Sectional definition CSV (required).
   * - ``-o``, ``--output``
     - Dedicated sectional result CSV (required).
   * - ``--cases ID [ID ...]``
     - Run only these ``case_id`` values (spaces or commas, case-sensitive).
       Default: all cases. Passing ``--cases`` with no usable ID (such as
       ``--cases ,``) stops with ``No cases selected.``.
   * - ``--sections ID [ID ...]``
     - Run only these exact ``section_id`` values as separate arguments. Quote
       IDs with spaces; IDs may contain commas. Use ``--sections=--label`` for
       an ID starting with ``-``. Default: all definitions.
   * - ``-j``, ``--workers``
     - Number of cases to run in parallel. Default: ``1``.
   * - ``--plain``, ``--verbose``, ``--debug``
     - Same as for :doc:`ordinary CLI runs <cli>`.

Sectional Cp from the CLI
-------------------------

Use ``sectional-cp`` with a :ref:`Cp definition CSV <sectional-cp-definitions>`:

.. code-block:: bash

   panelsolver hypersonic sectional-cp -i examples/hypersonic/sphere_cone.csv -d examples/sectional_cp.csv -o outputs/hypersonic_sectional_cp.csv
   panelsolver fmf sectional-cp -i examples/fmf/sphere_cone.csv -d examples/sectional_cp.csv -o outputs/fmf_sectional_cp.csv

It accepts the same options as ``sectional-loads``.

Safe output names, failures, and cancellation
---------------------------------------------

- **Choose a separate output path:** ``-o`` blocks overwriting the case table,
  the definition CSV, and STL files, but it does **not** enforce a ``.csv``
  extension and can overwrite an unrelated existing file (such as an existing
  Summary CSV or VTP). Always pick a dedicated sectional output path.
- **Validation and ordering:** the entire case table and definition file are
  validated before any case runs. An unknown case ID or section ID stops the
  command immediately. (Extra input columns in the case table are still
  accepted by sectional runs.) Saved rows follow case-table order and then
  definition-file order, even though execution order can differ.
- **Cancellation:** with one worker, cancellation is checked between
  definitions; with several workers, cancellation is checked between cases.
  Work already in progress finishes first.
- **Failure behavior differs between the two workflows:**

  - **Sectional loads:** if a definition fails on a case's geometry, the batch
    stops and saves any pairs that already finished. Failed pairs are never
    written as zero rows.
  - **Sectional Cp:** if one cutting plane fails, other planes and definitions
    still run. Failed planes are written as status-only rows with
    ``plane_status = failed``, and the batch finishes with status ``failed``.

- **Partial output:** if at least one pair (or Cp plane record) was produced
  before a failure or cancellation, it is written to the output CSV with
  ``batch_status`` set to ``failed`` or ``cancelled``. If nothing was produced,
  the output file is not created or changed.

.. list-table::
   :header-rows: 1

   * - Exit code
     - Meaning
   * - ``0``
     - Every pair finished and the result was saved.
   * - ``1``
     - A validation, calculation, or save error occurred. Available results are
       saved when possible.
   * - ``2``
     - Command-line arguments were invalid.
   * - ``130``
     - The run was cancelled (Ctrl-C). Available results are saved when
       possible; cancelling before calculation or with no finished results
       leaves the output file unchanged.
