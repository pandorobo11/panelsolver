Load and coefficient conventions
================================

This page defines how local panel loads are represented, how they are integrated
into forces and moments, and how aggregate coefficients are formed for both
domains. See the :doc:`FMF solver page <fmf>` for the Sentman equations and
assumptions, and the :doc:`Hypersonic solver page <hypersonic>` for
pressure-model equations and assumptions. The :doc:`VTP reference
<../reference/vtp>` lists each result array's association, shape, and stored
dtype.

Reading coefficients
--------------------

``CA``, ``CY``, and ``CN`` describe body-axis axial, side, and normal forces;
``Cl``, ``Cm``, and ``Cn`` describe roll, pitch, and yaw moments about your
chosen reference point. ``CD`` and ``CL`` are the stability-axis drag and lift
coefficients defined below. The :doc:`Summary CSV <../reference/summary-csv>`
reports these for the whole case and, for multiple STLs, each component.

All eight coefficients are dimensionless. Their magnitudes depend on your
``Aref_m2``; moments also depend on the reference point and the three
``Lref_*_m`` lengths. Use the same reference conventions when comparing cases or
external data. :ref:`Preparing cases <choose-reference-quantities>` explains how
to choose these inputs. The equations below give the exact area weighting,
signs, frames, and normalization.

.. _local-traction-and-panel-contributions:

Local traction and panel contributions
--------------------------------------

For panel :math:`j`, a physical model returns a local nondimensional traction
coefficient vector :math:`\boldsymbol\tau_{j,\mathrm{STL}}`, named
``traction_coeff_stl``. This is the unweighted local load in STL axes.

The integrator forms the per-panel force-coefficient contribution ``C_face_stl``
as

.. math::

   \boldsymbol C_{\mathrm{face},j,\mathrm{STL}}
   =
   \boldsymbol\tau_{j,\mathrm{STL}}
   \frac{A_j}{A_{\mathrm{ref}}},

then sums the contributions:

.. math::

   \boldsymbol C_{\mathrm{total},\mathrm{STL}}
   =\sum_j\boldsymbol C_{\mathrm{face},j,\mathrm{STL}}.

Hypersonic traction is normal to the surface; Sentman traction also includes a
tangential contribution. Integration uses the full vector in both domains. The
scalar outputs ``cp``, ``normal_traction_coeff``, and
``tangential_traction_coeff`` describe local loads for visualization; their
meanings are defined on the solver pages and in the :ref:`VTP reference
<model-specific-cell-data>`.

Ray shielding may set a panel's local traction, and therefore its
``C_face_stl``, to exact zero. See :doc:`Ray shielding <ray-shielding>`.

Body-axis force coefficients
----------------------------

The total STL-frame force coefficient is transformed to body axes with the fixed
STL-to-body mapping defined in :ref:`Coordinate and attitude conventions
<frames-direction-and-angle-units>`:

.. math::

   \boldsymbol C_{\mathrm{body}}
   =\mathrm{STLToBody}(\boldsymbol C_{\mathrm{total},\mathrm{STL}}).

Writing its components as :math:`(C_{X,\mathrm{body}},C_{Y,\mathrm{body}},
C_{Z,\mathrm{body}})`, the public body-axis coefficients are

.. math::

   C_A=-C_{X,\mathrm{body}},
   \qquad
   C_Y=C_{Y,\mathrm{body}},
   \qquad
   C_N=-C_{Z,\mathrm{body}}.

``CA`` is axial force, ``CY`` is side force, and ``CN`` is normal force with
these fixed signs.

.. _stability-axis-force-coefficients:

Stability-axis force coefficients
---------------------------------

Drag and lift are stability-axis coefficients obtained from the body-axis axial
and normal coefficients:

.. math::

   C_D=C_A\cos\alpha_{\mathrm{stab}}+C_N\sin\alpha_{\mathrm{stab}},
   \qquad
   C_L=-C_A\sin\alpha_{\mathrm{stab}}+C_N\cos\alpha_{\mathrm{stab}}.

Here :math:`\alpha_{\mathrm{stab}}` is the :ref:`common stability angle
<stability-angle-and-numerical-boundaries>`.

These are stability-axis components, not the full wind-axis force decomposition
when sideslip is nonzero. At lateral flow the documented zero-angle fallback
selects a representative frame; body-axis forces and moments are unaffected.

Moment coefficients
-------------------

The configured moment reference point is supplied in STL coordinates. Both it
and each face center are transformed to body coordinates before the lever-arm
cross product. The body-frame, area-normalized moment numerator is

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

It has units of length because the force contribution is dimensionless. Its body
X, Y, and Z components are normalized by the configured axis-specific reference
lengths:

.. math::

   C_l=\frac{\overline C_{M,X,\mathrm{body}}}{L_{\mathrm{ref},Cl}},
   \qquad
   C_m=\frac{\overline C_{M,Y,\mathrm{body}}}{L_{\mathrm{ref},Cm}},
   \qquad
   C_n=\frac{\overline C_{M,Z,\mathrm{body}}}{L_{\mathrm{ref},Cn}}.

These are the public ``Cl``, ``Cm``, and ``Cn`` roll-, pitch-, and yaw-moment
coefficients.

Total and component coefficients
--------------------------------

A component result sums only the faces assigned to that STL component, then
applies the same transforms and coefficient definitions as the total. It uses
the case's global reference area, global moment reference point, and global
``Lref_Cl_m``, ``Lref_Cm_m``, and ``Lref_Cn_m``. Consequently, component force
and moment coefficients sum to the corresponding totals within the numerical
tolerance appropriate to the selected model.

.. _common-panel-angle:

Common panel angle
------------------

The common geometric diagnostic ``theta_deg`` is the angle between the outward
STL-frame panel normal and the resolved freestream direction:

.. math::

   \theta
   =
   \mathrm{acos}
   \left(
   \boldsymbol n_{\mathrm{out},\mathrm{STL}}
   \mathbin{\boldsymbol\cdot}
   \hat{\boldsymbol V}_{\mathrm{STL}}
   \right),

reported in degrees from 0 through 180. Its VTP cell-data array is defined in
the :ref:`VTP reference <common-cell-data>`; model-specific use is explained on
the solver pages.
