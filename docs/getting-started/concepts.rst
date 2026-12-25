Basic concepts
==============

This page explains how Panel Solver's inputs, solvers, and outputs fit
together.

What Panel Solver calculates
----------------------------

Panel Solver estimates aerodynamic surface loads and integrated force and
moment coefficients on a vehicle represented by a triangle mesh (STL). It evaluates
each panel using a fast local aerodynamic model and integrates those panel
loads into whole-vehicle and per-part coefficients.

It is an engineering panel-method tool, not a Navier–Stokes CFD solver. It does
not model boundary layers, heat transfer, or real-gas chemistry. See
:ref:`Choosing a solver <choosing-a-solver>` for what each solver includes.

One row is one case
-------------------

A **case** is one aerodynamic calculation. It combines:

- a unique ``case_id``;
- one or more STL geometry files and a length scale;
- a flow condition and an attitude (flow direction relative to the vehicle);
- reference area, moment reference point, and reference lengths;
- optional settings such as ray shielding and VTP output.

You store one or more cases as rows in a **case table** (CSV, XLSX, or XLSM).
See :doc:`Preparing cases <../guides/preparing-cases>` for how to build one.

Panels and components
---------------------

Each triangle in an STL file is a **panel**. Panel Solver computes a local load
on every panel from its orientation relative to the oncoming flow.

A vehicle can consist of a single STL file or several STL files listed in one
``stl_path`` cell. Each STL file is a **component**, numbered ``0``, ``1``,
and so on in the order listed. All components in a case must share the same STL
coordinate frame and length unit.

When one part of a vehicle can block the flow from reaching another part, you
can turn on **ray shielding** (``shielding_on=1``). Ray shielding sets the load
on occluded panels to zero; see :doc:`Ray shielding <../methods/ray-shielding>`.

Solver and flow regime
----------------------

A **flow regime** is the physical condition around the vehicle (free-molecular
gas at orbital altitudes versus hypersonic continuum flow). A **solver** is the
Panel Solver mode you select to model it:

- The **FMF solver** uses the Sentman free-molecular model. Each panel carries
  both a normal (pressure-like) traction and a tangential (shear) traction.
- The **Hypersonic solver** uses local Newtonian-family pressure methods. Each
  panel carries a pressure coefficient (``cp``) only.

Details and equations are in :doc:`FMF / Sentman model <../methods/fmf>` and
:doc:`Hypersonic pressure methods <../methods/hypersonic>`.

Run all cases or a selection
----------------------------

You can run every row in a case table or a chosen subset through three
interfaces:

- **GUI** (:doc:`Using the GUI <../guides/gui>`): open a case table, select
  rows (or leave none selected to run all), and inspect 3D surface results in
  the **Viewer**.
- **CLI** (:doc:`Using the CLI <../guides/cli>`): run ``panelsolver fmf`` or
  ``panelsolver hypersonic`` in a terminal or script, with ``--cases`` to
  select a subset.
- **Python API** (:doc:`Python API <../reference/python-api>`): construct cases
  in Python, run them in memory, and postprocess the returned results directly.

Output files
------------

An ordinary run reads a case table and its STL files, and writes:

- **Summary CSV** (:doc:`Summary CSV reference <../reference/summary-csv>`):
  one ``total`` row per case with whole-vehicle coefficients, plus one
  ``component`` row per STL part when a case has multiple parts.
- **VTP files** (:doc:`VTP reference <../reference/vtp>`): optional per-case 3D
  surface files written to ``outputs/<case_id>.vtp`` beside the case table when
  ``save_vtp_on=1`` (the default). You can open them in the **Viewer** (and
  export PNG images) or in ParaView.

**Sectional runs** are separate calculations (:doc:`Sectional loads and Cp
<../guides/sectional>`). They pair a case table with a
:doc:`sectional definition CSV <../reference/sectional-definitions>` and write
either a :doc:`Sectional load CSV <../reference/sectional-loads-csv>` (strip
loads along an axis) or a :doc:`Sectional Cp CSV
<../reference/sectional-cp-csv>` (panel values along cutting planes). Sectional
runs do not create or require a Summary CSV or VTP files.

Where to go next
----------------

- Run your first supplied example: :doc:`Quickstart <quickstart>`.
- Set up your own vehicle and case table: :doc:`Preparing cases
  <../guides/preparing-cases>`.
- Interpret coefficients, surface scalars, and sectional outputs: :doc:`Reading
  results <../guides/reading-results>`.
