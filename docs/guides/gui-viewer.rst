Viewing results in the GUI
==========================

The **Viewer** shows the 3D surface result (VTP file) of one case, coloring
each panel by a chosen surface value (a **scalar**, such as ``Cp`` or
``Theta [deg]``). Run your cases first as described in :ref:`Using the GUI
<run-cases>`.

Select a result
---------------

After a run finishes, the **Viewer** refreshes automatically only if the first
requested case wrote a VTP file. If that first case had ``save_vtp_on=0`` or
its VTP write failed, select another row explicitly to inspect its result.

Selecting any row loads ``<input folder>/outputs/<case_id>.vtp`` automatically
when that file is a **matching file**—meaning its stored ``case_id`` and
``case_signature`` match the row's current inputs. This works even if the
latest run had ``save_vtp_on=0`` (that flag controls writing, not loading). To
confirm that the latest run wrote the VTP, check ``vtp_path`` in the Summary
CSV. If the file is missing or was made from different settings, the **Viewer**
explains why nothing is shown.

.. image:: ../assets/screenshots/gui-result.png
   :alt: Panel Solver Viewer showing the newt_pm cube result colored by Cp

*The* ``newt_pm`` *case with its matching VTP colored by* ``Cp``.

To look at any VTP file, choose **File > Open VTP...** or the Viewer's **Open
VTP...** button, or drag the ``.vtp`` file onto the window. The file does not
need to match a case in the table.

If a file cannot be read or written, the Viewer shows the error and a
**Diagnostics** button.

Choose surface data and coloring
--------------------------------

Below the Viewer, choose the value to color by (**Scalar**) and the **Colormap**
(``jet``, ``viridis``, or ``bwr``). The color bar shows the value name and its
range. The scalar names match these :doc:`VTP fields <../reference/vtp>`:

.. list-table::
   :header-rows: 1

   * - VTP field
     - GUI label
   * - ``cp``
     - Cp
   * - ``normal_traction_coeff``
     - Normal traction coeff.
   * - ``tangential_traction_coeff``
     - Tangential traction coeff.
   * - ``shielded``
     - Shielded
   * - ``theta_deg``
     - Theta [deg]
   * - ``area_m2``
     - Area [m^2]
   * - ``center_x_stl_m``
     - Center X [m]
   * - ``center_y_stl_m``
     - Center Y [m]
   * - ``center_z_stl_m``
     - Center Z [m]
   * - ``stl_index``
     - STL index

**Range:** enter a minimum and maximum to fix the color limits, for example to
compare several cases on the same scale. Leave a box empty to set that limit
automatically, or choose **Auto range** to clear both. If either box contains
invalid text or a nonfinite number, the box is marked with a tooltip and
**both** limits revert to automatic scaling.

**Display:**

.. list-table::
   :header-rows: 1

   * - Option
     - Default
     - What it does
   * - **Show edges**
     - on
     - Draws the triangle edges.
   * - **Smooth colors**
     - off
     - Blends colors across panels; see :ref:`below
       <smooth-color-distributions>`.
   * - **Shielded transparent**
     - on
     - Draws panels hidden by :doc:`ray shielding <../methods/ray-shielding>` at
       30% opacity, so you can see what is behind them. Turn it off to draw them
       solid.
   * - **Show info text**
     - on
     - Shows the case ID and flow conditions on top of the geometry.

**Camera:**

.. list-table::
   :header-rows: 1

   * - Button
     - View
   * - **+X**, **-X**, **+Y**, **-Y**, **+Z**, **-Z**
     - From that side of the model, along an STL axis.
   * - **-X -Y +Z**, **+X -Y -Z**
     - From one of two diagonal (isometric) directions in STL coordinates.
   * - **Upstream**
     - From upstream, looking along the flow direction of the case.
   * - **Downstream**
     - From downstream, looking back against the flow.
   * - **Fit**
     - Zooms to fit the model, without rotating it.

You can also rotate, pan, and zoom with the mouse.

**Background:** **Follow theme** (the default) uses white in light mode and
black in dark mode. **White** or **Black** keep that color in this window. Text
and axes switch to a contrasting color, and saved images use the same
background.

**Comparing cases and checking geometry:** to compare cases fairly, choose one
camera view (such as **Upstream** or **-X -Y +Z**), set fixed **Range**
limits, and step through rows in the case table. To verify mesh orientation,
scale, and open-surface normals on a new vehicle, check **Upstream**,
**Downstream**, **STL index**, **Area [m^2]**, and **Theta [deg]** as described
in :ref:`Orient, scale, and check the STL <orient-and-scale-the-stl>`.

.. _smooth-color-distributions:

Smooth color distributions
--------------------------

Use **Smooth colors** in the Display row to see broad patterns across the
surface, and turn it off to inspect individual panel values and sharp changes.
Turn off **Show edges** as well for an uninterrupted surface.

Smooth colors only changes the picture—calculated values, output files, and
automatic color limits are unchanged. Keep these limits in mind:

- Blending can lower peaks and blur sudden changes.
- Colors are not blended across different STL parts, across shielded and
  unshielded panels, or across sharp edges (more than about 30°).
- The color bar title shows **(interpolated)** while it is on (including in
  saved images).
- **Shielded**, **STL index**, and other on/off fields are never blended.
- If blending fails for a result, the **Viewer** falls back to panel values,
  notes this on the color bar, and logs the reason in **Diagnostics**.
- Blending does not repair inconsistent mesh normals; fix normals before
  running.

Save images
-----------

**Save Image...** saves the current view as a PNG. For a case in the table, the
suggested file is ``<input
folder>/outputs/images/<case_id>__<scalar_name>.png``, where ``scalar_name`` is
the VTP field name from the table above, for example ``normal_traction_coeff``.
For a VTP opened by hand, the suggestion is an ``images/`` folder next to that
file. You can change the folder and name. Characters that are not allowed in
file names are replaced.

**Save Selected Images...** saves one image for each selected case, colored by
the current scalar. Unlike running calculations—where selecting no rows runs
all cases—batch image export requires at least one selected row **and** at
least one existing VTP among the selected rows; otherwise the button is
disabled. Selected cases whose VTP is missing or does not match the current
case settings are skipped and listed in **Diagnostics**. The suggested image
folder is ``<input folder>/outputs/images``. Existing images are kept: a number
is added to the new file name instead.
