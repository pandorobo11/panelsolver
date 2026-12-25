Panel Solver documentation
==========================

Panel Solver estimates the aerodynamic forces and moments on a vehicle whose
surface is given as a triangle mesh (STL). You describe each flight condition as
one row of a case table. For each case, Panel Solver gives you:

- force and moment coefficients for the whole vehicle and for each STL part, in
  a Summary CSV file;
- the load on every surface panel, in a VTP file that you can view in the Panel
  Solver GUI or in ParaView.

New users should start with :doc:`Installation <getting-started/installation>`
and the :doc:`Quickstart <getting-started/quickstart>`, which runs a supplied
example. When you are ready to use your own geometry, continue with
:doc:`Preparing cases <guides/preparing-cases>`.

.. _choosing-a-solver:

Choosing a solver
-----------------

Panel Solver has two flow domains. Pick the one that matches your flight regime.

.. list-table::
   :header-rows: 1

   * -
     - FMF
     - Hypersonic
   * - Use it for
     - Very low-density flow, such as orbital altitudes, where gas molecules
       rarely collide with each other near the vehicle
     - High-Mach flow in a continuum gas, where a simple local pressure estimate
       per panel is good enough
   * - Model
     - Sentman free-molecular flow, with molecules re-emitted diffusely at the
       wall temperature
     - Newtonian-family pressure methods that you choose per surface
   * - Main inputs
     - Speed ratio ``S`` and temperature ``Ti_K``, **or** ``Mach`` and
       ``Altitude_km``; plus wall temperature ``Tw_K``
     - ``Mach``, ``gamma``, and optional pressure methods
   * - Panel load
     - Pressure (normal) and shear (tangential)
     - Pressure only
   * - Not included
     - Specular reflection, partial accommodation
     - Viscosity, heat transfer, real-gas effects
   * - Read more
     - :doc:`FMF / Sentman model <methods/fmf>`
     - :doc:`Hypersonic pressure methods <methods/hypersonic>`

Both domains use the same case-table layout, attitude inputs, reference
quantities, and result files. Only the flow-condition columns differ.

How this documentation is organized
-----------------------------------

Getting started
~~~~~~~~~~~~~~~

:doc:`Installation <getting-started/installation>` and the :doc:`Quickstart
<getting-started/quickstart>` take you from installing Panel Solver to running a
supplied example and reading its first results. :doc:`Examples
<getting-started/examples>` lists the other supplied examples and what each one
shows.

Guides
~~~~~~

Task-based instructions for everyday use:

- :doc:`Preparing cases <guides/preparing-cases>`: set up a case table and STL
  geometry for your own vehicle.
- :doc:`Using the GUI <guides/gui>` and :doc:`viewing results in the GUI
  <guides/gui-viewer>`.
- :doc:`Using the CLI <guides/cli>` for scripted or batch runs.
- :doc:`Sectional loads and Cp <guides/sectional>`: load and pressure
  distributions along an axis.
- :doc:`Batch runs and recovery <guides/batch-runs>`: workers, checkpoints,
  cancellation, and what remains after a failure.
- :doc:`Troubleshooting <guides/troubleshooting>` for common problems.

Reference
~~~~~~~~~

Look up exact columns, fields, and options:

- Case tables: :doc:`FMF <reference/fmf-case-table>`, :doc:`Hypersonic
  <reference/hypersonic-case-table>`, and :doc:`sectional definitions
  <reference/sectional-definitions>`.
- Results: :doc:`Summary CSV <reference/summary-csv>`, :doc:`VTP
  <reference/vtp>`, :doc:`sectional load CSV <reference/sectional-loads-csv>`,
  and :doc:`sectional Cp CSV <reference/sectional-cp-csv>`.
- :doc:`Python API <reference/python-api>` and :doc:`environment variables
  <reference/environment-variables>`.
- :doc:`Glossary <reference/glossary>` of the terms used in this documentation.

Methods
~~~~~~~

The definitions and equations behind the results: :doc:`coordinate and attitude
conventions <methods/coordinate-and-attitude-conventions>`, :doc:`load and
coefficient conventions <methods/load-and-coefficient-conventions>`, the
:doc:`FMF / Sentman model <methods/fmf>`, the :doc:`Hypersonic pressure methods
<methods/hypersonic>`, and :doc:`ray shielding <methods/ray-shielding>`.

About
~~~~~

The :doc:`compatibility and versioning policy <about/compatibility>` lists what
is supported between releases. Data sources and licenses are in :doc:`US1976
data provenance <about/us1976-data-provenance>` and :doc:`License and
third-party notices <about/license-and-third-party-notices>`.

.. toctree::
   :hidden:
   :caption: Getting started

   Installation <getting-started/installation>
   Quickstart <getting-started/quickstart>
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
