Free Molecular Flow (FMF)
=========================

The FMF solver computes free-molecular-flow panel loads with the Sentman model.

Key points
----------

- **Normal and tangential loads:** unlike the Hypersonic solver, each panel
  carries both a normal (pressure-like) traction pushing inward on the panel
  and a tangential (shear) traction along the in-plane flow direction.
- **Thermal motion creates load even at grazing incidence:** because gas
  molecules have random thermal motion, a panel parallel to the flow—for
  example, a flat plate held edge-on to the oncoming flow—still experiences
  tangential shear and a small normal push.
- **Fixed surface-interaction model:** molecules are assumed to re-emit
  diffusely with complete thermal accommodation at the wall temperature
  (``T_r = T_w``). Multiple reflections between surfaces are not modeled.

.. _flow-inputs:

Flow inputs
-----------

Supply exactly one of these input pairs:

- **Mode A:** positive molecular speed ratio ``S = V_inf / sqrt(2 R Ti)`` and
  positive incident freestream translational (static) temperature ``Ti_K``.
- **Mode B:** positive ``Mach`` and geometric ``Altitude_km`` in the inclusive
  ``0–1000 km`` range of the bundled US1976 table. The solver linearly
  interpolates static temperature, speed of sound, and mean molecular speed. It
  computes ``V_inf = Mach * c``, converts mean molecular speed to most-probable
  speed with ``V_mp = sqrt(pi) / 2 * V_mean``, and resolves ``S = V_inf / V_mp``
  and ``Ti_K``.

Both modes also require positive wall temperature ``Tw_K``, which sets the
temperature of the diffusely reflected molecules (``T_r = T_w``).

The :doc:`FMF input reference <../reference/fmf-case-table>` lists columns,
defaults, and validity requirements.

Sentman local-load equation
---------------------------

For each panel, the Sentman model computes a local nondimensional traction
vector :math:`\boldsymbol\tau` in STL axes from two physical effects:

- **Incident molecules** deliver momentum in the flow direction (producing both
  normal and tangential traction) plus a normal push from their random thermal
  motion.
- **Diffusely reflected molecules** leave the wall at temperature :math:`T_w`.
  Under complete diffuse reflection, their tangential momentum cancels
  statistically, so they contribute only a normal push into the panel.

Panel-area weighting and whole-vehicle force/moment integration are defined in
:ref:`Load and coefficient conventions
<local-traction-and-panel-contributions>`.

Geometry and symbols
~~~~~~~~~~~~~~~~~~~~

- :math:`\hat{\boldsymbol V}` is the unit flow direction in the STL frame
  (pointing the way the flow travels).
- :math:`\boldsymbol n_{\mathrm{out}}` is the panel's STL outward unit normal.
- :math:`\boldsymbol n_{\mathrm{in}}=-\boldsymbol n_{\mathrm{out}}` is the
  panel's inward unit normal, matching Sentman's original report.
- :math:`\gamma=\boldsymbol n_{\mathrm{in}}\mathbin{\boldsymbol\cdot}
  \hat{\boldsymbol V}` is the local incidence direction cosine between the flow
  direction and the panel's inward normal (note: here :math:`\gamma` is a
  geometric cosine, not the gas specific-heat ratio used in the Hypersonic
  solver).
- :math:`S` is the molecular speed ratio (``S``), :math:`T_i` is the incident
  translational temperature (``Ti_K``), and :math:`T_w` is the wall temperature
  (``Tw_K``).

Auxiliary functions and local traction
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Define the auxiliary quantities :math:`h`, :math:`\Phi`, and :math:`E`, where
the error-function and exponential terms account for the random thermal motion
of incident molecules:

.. math::

   h = \gamma S,
   \qquad
   \Phi = 1 + \mathrm{erf}(h),
   \qquad
   E = e^{-h^2}.

The implemented load coefficients are :math:`c_{\parallel}` (incident-molecule
load along the flow direction), :math:`c_{n,i}` (normal load from incident
molecular thermal motion), and :math:`c_{n,r}` (normal load from diffusely
reflected molecules):

.. math::

   c_{\parallel}
   =
   \gamma\Phi
   +
   \frac{E}{S\sqrt{\pi}},

.. math::

   c_{n,i}
   =
   \frac{\Phi}{2S^2},

and

.. math::

   c_{n,r}
   =
   \frac{1}{2}
   \sqrt{\frac{T_w}{T_i}}
   \left[
   \frac{\gamma\sqrt{\pi}}{S}\Phi
   +
   \frac{E}{S^2}
   \right].

The local traction coefficient vector is therefore

.. math::

   \boldsymbol{\tau}
   =
   c_{\parallel}\hat{\boldsymbol V}
   +
   \left(c_{n,i}+c_{n,r}\right)\boldsymbol n_{\mathrm{in}}.

The :math:`c_{\parallel}\hat{\boldsymbol V}` term acts along the flow direction
and supplies the component tangent to the panel. Both
:math:`c_{n,i}\boldsymbol n_{\mathrm{in}}` and
:math:`c_{n,r}\boldsymbol n_{\mathrm{in}}` push inward along
:math:`\boldsymbol n_{\mathrm{in}}`.

Representative angular response
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

For this illustrative plot, the unit flow direction is fixed at
:math:`\hat{\boldsymbol V}=[1,0,0]` and the panel inward normal varies as
:math:`\boldsymbol n_{\mathrm{in}}=[\sin\delta,\cos\delta,0]`. Thus
:math:`\mu=\boldsymbol n_{\mathrm{in}}\mathbin{\boldsymbol\cdot}
\hat{\boldsymbol V}=\sin\delta`, where :math:`\delta=-90^\circ` means the panel
faces directly away from the flow, :math:`\delta=0^\circ` is grazing incidence
(parallel to the flow), and :math:`\delta=+90^\circ` means the panel faces
directly into the flow. The output angle is related by
:math:`\delta=\mathtt{theta\_deg}-90^\circ`.

.. image:: ../assets/plots/sentman-local-traction-vs-angle.svg
   :alt: Sentman local normal and tangential traction versus local panel angle at S=7

**Figure.** Local panel traction at :math:`S=7`,
:math:`T_i=1000\ \mathrm{K}`, and :math:`T_w=180.625\ \mathrm{K}`, giving
:math:`\sqrt{T_w/T_i}=0.425`. The case uses complete diffuse reflection and
thermal accommodation (:math:`T_r=T_w`), with ray shielding off. The vertical
line marks grazing incidence (:math:`\delta=0^\circ`).

The plotted normal traction component (positive when pushing inward on the
panel) is

.. math::

   \mathtt{normal\_traction\_coeff}
   =
   -\boldsymbol\tau\mathbin{\boldsymbol\cdot}\boldsymbol n_{\mathrm{out}}.

The positive tangential direction :math:`\hat{\boldsymbol t}` is the unit
in-plane projection of the flow direction on the panel:

.. math::

   \hat{\boldsymbol t}
   =
   \frac{
   \hat{\boldsymbol V}
   -(\hat{\boldsymbol V}\mathbin{\boldsymbol\cdot}\boldsymbol n_{\mathrm{out}})
   \boldsymbol n_{\mathrm{out}}
   }{
   \left\lVert
   \hat{\boldsymbol V}
   -(\hat{\boldsymbol V}\mathbin{\boldsymbol\cdot}\boldsymbol n_{\mathrm{out}})
   \boldsymbol n_{\mathrm{out}}
   \right\rVert
   },

and the tangential traction component is

.. math::

   \mathtt{tangential\_traction\_coeff}
   =
   \boldsymbol\tau\mathbin{\boldsymbol\cdot}\hat{\boldsymbol t}.

At normal incidence the in-plane direction is undefined and the tangential
component is set to exactly zero. Random molecular thermal motion produces finite
traction at grazing incidence and a response extending into negative local
angles.

.. _assumptions-and-implementation-scope:

Assumptions and implementation scope
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Sentman's Eq. (21) applies within kinetic theory, free-molecular flow, and
complete diffuse reflection. The FMF solver fixes the reflected temperature to
the wall temperature as described under :ref:`Flow inputs <flow-inputs>`;
specular or mixed reflection and adjustable thermal accommodation are outside
this model's scope.

:doc:`Ray shielding <ray-shielding>` approximates geometric occlusion by setting
a hidden panel's entire traction vector to zero. Multiple reflections between
surfaces are outside this approximation.

Mode B uses the same free-molecular model. Its bundled atmosphere table provides
conditions within the tabulated altitude range. Table sources, rounding, and
reproducibility are documented in :doc:`US1976 data provenance
<../about/us1976-data-provenance>`.

Outputs and scope
-----------------

The FMF VTP includes the local ``normal_traction_coeff``,
``tangential_traction_coeff``, and ``theta_deg`` scalars. Summary CSV records
the resolved ``mode``, ``out_S``, and ``out_Ti_K``; ``Tw_K`` remains an input
column.

See the :ref:`VTP reference <fmf>` for array types and units, and the
:ref:`Summary CSV reference <fmf-resolved-state-fields>` for resolved-state
columns. Interpret results within the :ref:`model assumptions
<assumptions-and-implementation-scope>` above.

Reference
---------

Lee H. Sentman, *Free Molecule Flow Theory and Its Application to the
Determination of Aerodynamic Forces*, LMSC-448514, 1961, Section II-B,
especially Eq. (21).
