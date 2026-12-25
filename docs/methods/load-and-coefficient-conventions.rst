Load and coefficient conventions
================================

This page defines how both solvers represent local panel loads, add them up into
forces and moments for the whole vehicle and each component, and turn these into
dimensionless coefficients. See the :doc:`FMF solver
page <fmf>` for the Sentman equations, the :doc:`Hypersonic solver page
<hypersonic>` for pressure-model equations, and the :doc:`VTP reference
<../reference/vtp>` for array shapes and data types.

Key points
----------

- **Force signs:** ``CA`` is positive for force along ``-X_body`` (``+X_STL``,
  pushing toward the tail), ``CY`` is positive for force along ``+Y_body``
  (``+Y_STL``), and ``CN`` is positive for force along ``-Z_body``
  (``+Z_STL``).
- **Moment signs:** ``Cl``, ``Cm``, and ``Cn`` are right-hand roll, pitch, and
  yaw moments about ``+X_body``, ``+Y_body``, and ``+Z_body`` taken about the
  moment reference point.
- **Simple example:** when flow along ``+X_STL`` hits a flat plate whose
  outward normal points along ``-X_STL``, the flow pushes the plate toward
  ``+X_STL`` (``-X_body``), giving positive ``CA`` and positive ``CD``.
- **Local load vs. panel contribution vs. total:** each panel has an unweighted
  local traction vector ``traction_coeff_stl``. Multiplying by
  ``area_m2 / Aref_m2`` gives that panel's force-coefficient contribution
  ``C_face_stl``. Summing ``C_face_stl`` over all panels gives the vehicle
  total.
- **Stability axes:** ``CD`` and ``CL`` are body-axis ``CA`` and ``CN`` rotated
  by ``alpha_stability_deg`` in the XZ plane. When sideslip is nonzero, they
  remain stability-axis components, not full wind-axis force components.

Reading coefficients
--------------------

All eight coefficients (``CA``, ``CY``, ``CN``, ``Cl``, ``Cm``, ``Cn``, ``CD``,
``CL``) are dimensionless. Their magnitudes depend on ``Aref_m2``; moments also
depend on the moment reference point and the three ``Lref_*_m`` lengths. Use
the same reference conventions when comparing cases or external data; see
:ref:`Preparing cases <choose-reference-quantities>`. The :doc:`Summary CSV
<../reference/summary-csv>` reports these coefficients for the whole vehicle
and, for multiple STL components, each component.

.. _local-traction-and-panel-contributions:

Local traction and panel contributions
--------------------------------------

For panel :math:`j`, a physical model returns a local nondimensional traction
coefficient vector :math:`\boldsymbol\tau_{j,\mathrm{STL}}` in STL axes, stored
as ``traction_coeff_stl``. This is the unweighted local load per unit area
(normalized by freestream dynamic pressure), acting on the panel.

To weight each panel by its area :math:`A_j` relative to the reference area
:math:`A_{\mathrm{ref}}` (``Aref_m2``), the integrator forms the per-panel
force-coefficient contribution ``C_face_stl``:

.. math::

   \boldsymbol C_{\mathrm{face},j,\mathrm{STL}}
   =
   \boldsymbol\tau_{j,\mathrm{STL}}
   \frac{A_j}{A_{\mathrm{ref}}},

and sums the panel contributions to obtain the total STL-frame force
coefficient:

.. math::

   \boldsymbol C_{\mathrm{total},\mathrm{STL}}
   =\sum_j\boldsymbol C_{\mathrm{face},j,\mathrm{STL}}.

Hypersonic traction acts strictly normal to the panel surface; Sentman traction
also includes a tangential (shear) component. Integration uses the full 3D
vector in both solvers. The scalar outputs ``cp``, ``normal_traction_coeff``,
and ``tangential_traction_coeff`` describe local loads for visualization; their
definitions are on the solver pages and in the :ref:`VTP reference
<model-specific-cell-data>`.

Ray shielding may set a panel's local traction, and therefore its
``C_face_stl``, to exact zero. See :doc:`Ray shielding <ray-shielding>`.

Body-axis force coefficients
----------------------------

The total STL-frame force coefficient is transformed to body axes with the
fixed STL-to-body mapping defined in :ref:`Coordinate and attitude conventions
<frames-direction-and-angle-units>`:

.. math::

   \boldsymbol C_{\mathrm{body}}
   =\mathrm{STLToBody}(\boldsymbol C_{\mathrm{total},\mathrm{STL}}).

Writing its components as :math:`(C_{X,\mathrm{body}},C_{Y,\mathrm{body}},
C_{Z,\mathrm{body}})`, the public body-axis force coefficients are

.. math::

   C_A=-C_{X,\mathrm{body}},
   \qquad
   C_Y=C_{Y,\mathrm{body}},
   \qquad
   C_N=-C_{Z,\mathrm{body}}.

``CA`` is axial force (positive along ``-X_body`` / ``+X_STL``), ``CY`` is side
force (positive along ``+Y_body`` / ``+Y_STL``), and ``CN`` is normal force
(positive along ``-Z_body`` / ``+Z_STL``).

.. _stability-axis-force-coefficients:

Stability-axis force coefficients
---------------------------------

**Stability axes** are the body axes turned about the body Y axis until the X
axis points straight against the flow's projection onto the XZ plane. The angle
of this turn is the stability angle :math:`\alpha_{\mathrm{stab}}`, defined in
:ref:`Coordinate and attitude conventions
<stability-angle-and-numerical-boundaries>`. Drag and lift are the
stability-axis force coefficients obtained from body-axis ``CA`` and ``CN``:

.. math::

   C_D=C_A\cos\alpha_{\mathrm{stab}}+C_N\sin\alpha_{\mathrm{stab}},
   \qquad
   C_L=-C_A\sin\alpha_{\mathrm{stab}}+C_N\cos\alpha_{\mathrm{stab}}.

These are stability-axis components, not the full wind-axis force decomposition
when sideslip is nonzero. At pure lateral flow (along ``±Y_STL``), the
zero-angle fallback sets :math:`\alpha_{\mathrm{stab}}=0^\circ` so stability
axes coincide with body axes; body-axis forces and moments are unaffected.

Moment coefficients
-------------------

The moment reference point :math:`\boldsymbol r_{\mathrm{ref},\mathrm{body}}`
(configured in STL coordinates as ``ref_x_m``, ``ref_y_m``, ``ref_z_m``) and
each panel's face center :math:`\boldsymbol r_{j,\mathrm{body}}` are
transformed to body coordinates before taking the lever-arm cross product with
each panel's body-axis force contribution
:math:`\boldsymbol C_{\mathrm{face},j,\mathrm{body}}`.

The resulting body-frame **moment numerator**
:math:`\overline{\boldsymbol C}_{M,\mathrm{body}}` is the area-normalized
moment before dividing by a reference length:

.. math::

   \overline{\boldsymbol C}_{M,\mathrm{body}}
   =
   \sum_j
   \left(
   \boldsymbol r_{j,\mathrm{body}}
   -\boldsymbol r_{\mathrm{ref},\mathrm{body}}
   \right)
   \times
   \boldsymbol C_{\mathrm{face},j,\mathrm{body}}.

It has units of length (metres) because the force contribution is
dimensionless. Dividing its body X, Y, and Z components by the axis-specific
reference lengths :math:`L_{\mathrm{ref},Cl}`, :math:`L_{\mathrm{ref},Cm}`,
and :math:`L_{\mathrm{ref},Cn}` gives the dimensionless roll-, pitch-, and
yaw-moment coefficients:

.. math::

   C_l=\frac{\overline C_{M,X,\mathrm{body}}}{L_{\mathrm{ref},Cl}},
   \qquad
   C_m=\frac{\overline C_{M,Y,\mathrm{body}}}{L_{\mathrm{ref},Cm}},
   \qquad
   C_n=\frac{\overline C_{M,Z,\mathrm{body}}}{L_{\mathrm{ref},Cn}}.

These are reported as ``Cl``, ``Cm``, and ``Cn``.

Total and component coefficients
--------------------------------

A component result sums only the panels assigned to that STL component, then
applies the same transforms and coefficient definitions as the total. It uses
the case's global reference area, global moment reference point, and global
``Lref_Cl_m``, ``Lref_Cm_m``, and ``Lref_Cn_m``. Consequently, component force
and moment coefficients sum to the corresponding totals within the numerical
tolerance appropriate to the selected solver.

.. _common-panel-angle:

Common panel angle
------------------

The common geometric diagnostic ``theta_deg`` is the angle between the panel's
outward STL-frame normal :math:`\boldsymbol n_{\mathrm{out},\mathrm{STL}}` and
the resolved unit flow direction :math:`\hat{\boldsymbol V}_{\mathrm{STL}}`:

.. math::

   \theta
   =
   \mathrm{acos}
   \left(
   \boldsymbol n_{\mathrm{out},\mathrm{STL}}
   \mathbin{\boldsymbol\cdot}
   \hat{\boldsymbol V}_{\mathrm{STL}}
   \right),

reported in degrees from 0 through 180 (180° when the panel faces straight into
the flow, 90° when parallel to the flow, and 0° when facing straight away from
the flow). Its VTP cell-data array is defined in the :ref:`VTP reference
<common-cell-data>`; model-specific use is explained on the solver pages.
