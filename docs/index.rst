Panel Solver documentation
==========================

Panel Solver estimates the aerodynamic forces and moments on a vehicle given as
a triangle mesh (STL). You choose a **solver** (FMF or Hypersonic) and describe
each flight condition as one row (**case**) of a case table. Panel Solver
calculates the load on every triangle (**panel**) and writes **outputs**: a
Summary CSV with integrated force and moment coefficients, and an optional VTP
file per case for 3D surface inspection.

New users should start with :doc:`Installation <getting-started/installation>`,
:doc:`Quickstart <getting-started/quickstart>`, and :doc:`Basic concepts
<getting-started/concepts>`.

Workflow
--------

.. container:: workflow

   .. container:: workflow-step

      **1. Choose a solver**

      :ref:`FMF or Hypersonic <choosing-a-solver>`

   .. container:: workflow-step

      **2. Prepare the inputs**

      :doc:`Case table and STL geometry <guides/preparing-cases>`

   .. container:: workflow-step

      **3. Select cases and run**

      In the :doc:`GUI <guides/gui>` or the :doc:`CLI <guides/cli>`

   .. container:: workflow-branches

      .. container:: workflow-branch

         .. container:: workflow-step workflow-run

            **Ordinary run**

            Forces and moments of each case

         .. container:: workflow-outputs

            .. container:: workflow-output

               :doc:`Summary CSV <reference/summary-csv>`

               Coefficients

            .. container:: workflow-output

               :doc:`VTP <reference/vtp>` (optional)

               Surface data for the :doc:`Viewer <guides/gui-viewer>`

      .. container:: workflow-branch

         .. container:: workflow-step workflow-run

            **Sectional run**

            Also needs a :doc:`definition CSV
            <reference/sectional-definitions>`

         .. container:: workflow-outputs

            .. container:: workflow-output

               :doc:`Sectional load CSV <reference/sectional-loads-csv>`

               Loads in each strip along an axis

            .. container:: workflow-output

               :doc:`Sectional Cp CSV <reference/sectional-cp-csv>`

               Panel values on cutting planes

.. _choosing-a-solver:

Choosing a solver
-----------------

Panel Solver provides two solvers. Pick the solver that matches your flow
regime.

.. list-table::
   :header-rows: 1

   * -
     - FMF
     - Hypersonic
   * - Flow regime
     - Very low-density (free-molecular) flow, such as orbital altitudes, where
       gas molecules rarely collide near the vehicle.
     - High-Mach continuum flow, where a local panel pressure estimate is
       sufficient.
   * - Physical model
     - Sentman free-molecular flow with diffuse reflection at the wall
       temperature.
     - Newtonian-family local pressure methods chosen for windward and leeward
       surfaces.
   * - Flow inputs
     - Speed ratio ``S`` and gas temperature ``Ti_K``, **or** ``Mach`` and
       ``Altitude_km``; plus wall temperature ``Tw_K``.
     - ``Mach``, ``gamma``, and optional ``windward_eq`` / ``leeward_eq``
       methods.
   * - Panel load
     - Normal (pressure-like) and tangential (shear) traction.
     - Pressure only (``cp``).
   * - Not included
     - Specular reflection, partial thermal accommodation.
     - Viscosity, heat transfer, real-gas chemistry.
   * - Details
     - :doc:`FMF / Sentman model <methods/fmf>`
     - :doc:`Hypersonic pressure methods <methods/hypersonic>`

Both solvers share the same workflow, attitude inputs, reference quantities,
and core output files. Their flow-condition columns, Hypersonic pressure-method
columns, and solver-specific output fields differ.

Find what you need
------------------

Get started
~~~~~~~~~~~

- :doc:`Installation <getting-started/installation>` — system requirements and
  install commands.
- :doc:`Quickstart <getting-started/quickstart>` — run a supplied example in
  the GUI or CLI and check the output.
- :doc:`Basic concepts <getting-started/concepts>` — how cases, panels,
  solvers, and output files fit together.
- :doc:`Examples <getting-started/examples>` — every supplied example and what
  it demonstrates.

Prepare and run cases
~~~~~~~~~~~~~~~~~~~~~

- :doc:`Preparing cases <guides/preparing-cases>` — adapt an example, check an
  STL mesh, enter inputs, and fix validation errors.
- :doc:`Using the GUI <guides/gui>` — load tables, run cases, and read
  **Diagnostics**.
- :doc:`Using the CLI <guides/cli>` — run batches from the command line or
  scripts.
- :doc:`Batch runs and recovery <guides/batch-runs>` — workers, checkpoints,
  cancellation, and handling write errors.
- :doc:`Troubleshooting <guides/troubleshooting>` — common error messages and
  fixes.

Inspect and postprocess results
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- :doc:`Reading results <guides/reading-results>` — interpret Summary CSV
  coefficients, surface fields, and sectional outputs.
- :doc:`Viewing results in the GUI <guides/gui-viewer>` — color the 3D surface,
  compare cases, and export PNG images.
- :doc:`Sectional loads and Cp <guides/sectional>` — compute strip loads and
  cutting-plane pressure profiles.

Look up exact rules and equations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

- **Case tables:** :doc:`FMF case table <reference/fmf-case-table>`,
  :doc:`Hypersonic case table <reference/hypersonic-case-table>`, and
  :doc:`Sectional definition CSV <reference/sectional-definitions>`.
- **Output formats:** :doc:`Summary CSV <reference/summary-csv>`, :doc:`VTP
  <reference/vtp>`, :doc:`Sectional load CSV <reference/sectional-loads-csv>`,
  and :doc:`Sectional Cp CSV <reference/sectional-cp-csv>`.
- **Programming and settings:** :doc:`Python API <reference/python-api>`,
  :doc:`Environment variables <reference/environment-variables>`, and
  :doc:`Glossary <reference/glossary>`.
- **Methods:** :doc:`Coordinate and attitude conventions
  <methods/coordinate-and-attitude-conventions>`, :doc:`Load and coefficient
  conventions <methods/load-and-coefficient-conventions>`, :doc:`FMF / Sentman
  model <methods/fmf>`, :doc:`Hypersonic pressure methods
  <methods/hypersonic>`, and :doc:`Ray shielding <methods/ray-shielding>`.
- **About:** :doc:`Compatibility and versioning <about/compatibility>`,
  :doc:`US1976 data provenance <about/us1976-data-provenance>`, and :doc:`License
  and third-party notices <about/license-and-third-party-notices>`.

.. toctree::
   :hidden:
   :caption: Getting started

   Installation <getting-started/installation>
   Quickstart <getting-started/quickstart>
   Basic concepts <getting-started/concepts>
   Examples <getting-started/examples>

.. toctree::
   :hidden:
   :caption: Guides

   Preparing cases <guides/preparing-cases>
   Using the GUI <guides/gui>
   Viewing results in the GUI <guides/gui-viewer>
   Using the CLI <guides/cli>
   Sectional loads and Cp <guides/sectional>
   Batch runs and recovery <guides/batch-runs>
   Reading results <guides/reading-results>
   Troubleshooting <guides/troubleshooting>

.. toctree::
   :hidden:
   :caption: Reference

   FMF case table <reference/fmf-case-table>
   Hypersonic case table <reference/hypersonic-case-table>
   Sectional definition CSV <reference/sectional-definitions>
   Summary CSV <reference/summary-csv>
   VTP <reference/vtp>
   Sectional load CSV <reference/sectional-loads-csv>
   Sectional Cp CSV <reference/sectional-cp-csv>
   Python API <reference/python-api>
   Environment variables <reference/environment-variables>
   Glossary <reference/glossary>

.. toctree::
   :hidden:
   :caption: Methods

   Coordinate and attitude conventions <methods/coordinate-and-attitude-conventions>
   Load and coefficient conventions <methods/load-and-coefficient-conventions>
   FMF / Sentman model <methods/fmf>
   Hypersonic pressure methods <methods/hypersonic>
   Ray shielding <methods/ray-shielding>

.. toctree::
   :hidden:
   :caption: About

   Compatibility and versioning <about/compatibility>
   US1976 data provenance <about/us1976-data-provenance>
   License and third-party notices <about/license-and-third-party-notices>
