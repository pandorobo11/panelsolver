Hypersonic Panel Methods
========================

The Hypersonic solver computes pressure-only panel loads using local
Newtonian-family models. For each case (or each STL component in a multi-part
case), you choose one windward method (``windward_eq``) for panels facing into
the flow and one leeward method (``leeward_eq``) for panels facing away from or
parallel to the flow.

Choosing a method
-----------------

All methods evaluate each panel independently from its local angle to the flow,
using inviscid relations for a calorically perfect gas with constant
specific-heat ratio :math:`\gamma`. Geometry and whole-vehicle force/moment
integration are the same for every choice.

.. list-table::
   :header-rows: 1

   * - Selector
     - Surface and physical model
     - Mach requirement
     - Where it stops being valid
   * - ``windward_eq=newtonian``
     - Windward panels. Impact-momentum estimate (:math:`C_p=2` at normal
       incidence), independent of Mach and :math:`\gamma`.
     - ``Mach > 0``
     - Ignores finite-Mach stagnation pressure, shocks, and :math:`\gamma`.
       Accepts subsonic Mach values, though the model is a hypersonic limit.
   * - ``windward_eq=modified_newtonian``
     - Windward panels. Same :math:`\sin^2\delta` shape, scaled to the
       finite-Mach normal-shock stagnation cap :math:`C_{p,\max}`.
     - ``Mach > 1``
     - Ignores oblique-shock wave structure on slender surfaces.
   * - ``windward_eq=tangent_wedge``
     - Windward panels. Local 2D weak oblique-shock pressure for a wedge of the
       same turning angle.
     - ``Mach > 1``
     - Attached shock ends at the maximum wedge turning angle
       :math:`\delta_{\max}`; above :math:`\delta_{\max}`, the solver uses a
       pressure continuation to :math:`C_{p,\max}`, not a detached-shock
       solution.
   * - ``windward_eq=tangent_cone``
     - Windward panels. Local Taylor–Maccoll conical-flow pressure for a
       circular cone of the same half-angle.
     - ``Mach > 1``
     - Attached shock ends at the maximum cone half-angle
       :math:`\delta_{\max}`; above :math:`\delta_{\max}`, the solver uses the
       same pressure continuation to :math:`C_{p,\max}`. Does not reconstruct
       surface curvature or a physical cone axis.
   * - ``leeward_eq=shield``
     - Leeward and grazing panels. Sets :math:`C_p=0` (freestream static
       pressure).
     - ``Mach > 0``
     - Ignores leeward expansion suction. Not geometric ray shielding.
   * - ``leeward_eq=prandtl_meyer``
     - Leeward panels. Isentropic Prandtl–Meyer expansion suction, clamped at
       vacuum pressure :math:`C_{p,\mathrm{vac}}`.
     - ``Mach > 1``
     - Assumes attached isentropic expansion; excludes separated wake flow.

A single selector applies to every STL component in the case. For multiple STL
components, you may instead provide one semicolon-separated selector per
component to assign equations independently. Empty entries and mismatched
counts are invalid.

.. note::

   ``leeward_eq=shield`` sets :math:`C_p=0` using panel orientation alone. It
   does not test whether another part of the vehicle blocks the flow; that is
   controlled separately by ``shielding_on=1``. See
   :ref:`Ray shielding versus leeward_eq=shield
   <ray-shielding-versus-leeward-eq-shield>`.

.. _assumptions-and-limits:

Assumptions and limits
----------------------

Every method in the Hypersonic solver shares these limits:

- **Local and inviscid:** each panel is evaluated from its own orientation
  only, with no viscosity, boundary layers, heat transfer, or coupled flow
  between panels.
- **Calorically perfect gas:** constant specific-heat ratio :math:`\gamma`,
  with no real-gas chemistry.
- **No shock interactions:** shock–shock and shock–boundary-layer interactions
  are excluded.
- **Accepted inputs vs. physical accuracy:** accepted input ranges mean the
  equations can be evaluated, not that the model is physically accurate for
  every condition.

Method-specific approximations are:

- **Tangent wedge:** each panel uses its own local weak oblique-shock relation.
- **Tangent cone:** the panel angle supplies a cone half-angle; surface
  curvature and a physical cone axis are not reconstructed.
- **Prandtl–Meyer:** isentropic expansion, excluding separated flow.
- **Beyond attachment:** tangent methods use the
  :ref:`detached-branch continuation <detached-branch-continuation>` defined
  below.

Flow inputs and constraints
---------------------------

``Mach`` must be positive and ``gamma`` must be greater than 1. Modified
Newtonian, tangent wedge, tangent cone, and Prandtl–Meyer require ``Mach > 1``.
Newtonian with ``leeward_eq=shield`` accepts any positive Mach, including
subsonic inputs.

See the :doc:`Hypersonic input reference <../reference/hypersonic-case-table>`
for the complete case schema. Local ``cp`` is documented in the
:ref:`VTP reference <hypersonic>`; integrated coefficients are in the
:doc:`Summary CSV reference <../reference/summary-csv>`.

.. _pressure-model-equations:

Pressure-model equations
------------------------

Panel geometry and local pressure convention
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The **turning angle** :math:`\delta` is the angle by which a panel deflects the
oncoming flow. It is positive when the panel faces into the flow (windward),
zero when the panel is parallel to the flow (grazing), and negative when the
panel faces away from the flow (leeward).

For each panel, define:

- :math:`\hat{\boldsymbol V}`: unit flow direction in the STL frame (pointing
  the way the flow travels);
- :math:`\boldsymbol n_{\mathrm{out}}`: STL outward unit normal of the panel;
- :math:`\boldsymbol n_{\mathrm{in}}=-\boldsymbol n_{\mathrm{out}}`: inward
  unit normal of the panel;
- :math:`\mu=\boldsymbol n_{\mathrm{in}}\mathbin{\boldsymbol\cdot}
  \hat{\boldsymbol V}`: local incidence direction cosine;
- :math:`\delta=\sin^{-1}\mu`: local panel turning angle.

Panels with :math:`\mu>0` are windward (:math:`\delta>0`); panels with
:math:`\mu\leq0` (including grazing panels) are leeward (:math:`\delta\leq0`).
The output normal-to-flow angle is
:math:`\mathtt{theta\_deg}=\cos^{-1}(\boldsymbol
n_{\mathrm{out}}\mathbin{\boldsymbol\cdot} \hat{\boldsymbol V})`, or
:math:`90^\circ+\delta` when expressed in degrees.

All pressure models define the local pressure coefficient :math:`C_p` from
surface static pressure :math:`p`, freestream static pressure
:math:`p_\infty`, freestream density :math:`\rho_\infty`, freestream speed
:math:`V_\infty`, freestream Mach number :math:`M_\infty`, and specific-heat
ratio :math:`\gamma`:

.. math::

   C_p
   =
   \frac{p-p_\infty}{\tfrac12\rho_\infty V_\infty^2}
   =
   \frac{2}{\gamma M_\infty^2}
   \left(\frac{p}{p_\infty}-1\right),

The local panel pressure coefficient is stored as ``cp``. For panel :math:`j`,
it produces a local traction vector :math:`\boldsymbol{\tau}_j` acting opposite
the outward panel normal :math:`\boldsymbol n_{\mathrm{out},j}` (pushing inward
on the surface when :math:`C_{p,j}>0`):

.. math::

   \boldsymbol{\tau}_j=-C_{p,j}\boldsymbol n_{\mathrm{out},j}.

Panel-area weighting, force/moment integration, and coefficient signs are
defined in :doc:`Load and coefficient conventions
<load-and-coefficient-conventions>`.

Newtonian
~~~~~~~~~

For a windward panel, the Newtonian impact approximation estimates pressure
from the surface-normal momentum change of particles striking the panel:

.. math::

   C_p=2\sin^2\delta=2\mu^2.

The coefficient depends only on local incidence.

Modified Newtonian
~~~~~~~~~~~~~~~~~~

Modified Newtonian replaces the factor 2 with a finite-Mach stagnation-point
cap :math:`C_{p,\max}`:

.. math::

   C_p=C_{p,\max}\sin^2\delta=C_{p,\max}\mu^2.

The solver obtains :math:`C_{p,\max}` from a normal shock (post-shock static
pressure :math:`p_2` and Mach number :math:`M_2`) followed by isentropic
deceleration of the post-shock flow to rest (stagnation pressure
:math:`p_{0,2}`):

.. math::

   \frac{p_2}{p_\infty}
   =1+\frac{2\gamma}{\gamma+1}\left(M_\infty^2-1\right),
   \qquad
   M_2^2
   =
   \frac{1+\tfrac12(\gamma-1)M_\infty^2}
   {\gamma M_\infty^2-\tfrac12(\gamma-1)},

.. math::

   \frac{p_{0,2}}{p_2}
   =
   \left(1+\frac{\gamma-1}{2}M_2^2\right)^{\frac{\gamma}{\gamma-1}},
   \qquad
   \frac{p_{0,2}}{p_\infty}
   =
   \frac{p_2}{p_\infty}\frac{p_{0,2}}{p_2},

.. math::

   C_{p,\max}
   =
   \frac{2}{\gamma M_\infty^2}
   \left(\frac{p_{0,2}}{p_\infty}-1\right).

This cap is also the endpoint at :math:`\delta=90^\circ` used by the
detached-branch continuation for tangent wedge and tangent cone below.

Tangent wedge
~~~~~~~~~~~~~

When supersonic flow meets a wedge at a small enough turning angle
:math:`\delta`, an oblique shock stays **attached** to the leading edge. Above
a maximum turning angle :math:`\delta_{\max}`, no attached oblique-shock
solution exists and the shock becomes **detached**; past that point, the solver
switches to the :ref:`detached-branch continuation
<detached-branch-continuation>`.

Tangent wedge treats each windward panel as a local two-dimensional wedge of
turning angle :math:`\delta`. An attached shock of shock angle :math:`\beta`
satisfies the :math:`\delta` – :math:`\beta` – :math:`M` relation

.. math::

   \tan\delta
   =
   2\cot\beta
   \frac{M_\infty^2\sin^2\beta-1}
   {M_\infty^2\left(\gamma+\cos2\beta\right)+2}.

The solver selects the weak attached solution for :math:`\beta`. It then
applies the normal-shock pressure jump to the shock-normal Mach number
:math:`M_{n1}` to get the post-shock static pressure :math:`p_2` and local
:math:`C_p`:

.. math::

   M_{n1}=M_\infty\sin\beta,
   \qquad
   \frac{p_2}{p_\infty}
   =1+\frac{2\gamma}{\gamma+1}\left(M_{n1}^2-1\right),

.. math::

   C_p
   =
   \frac{2}{\gamma M_\infty^2}
   \left(\frac{p_2}{p_\infty}-1\right).

Above the maximum attached turning angle, this attached oblique-shock branch is
replaced by the :ref:`detached-branch continuation
<detached-branch-continuation>`.

Tangent cone
~~~~~~~~~~~~

Tangent cone treats each windward panel's turning angle :math:`\delta` as the
half-angle of a local circular cone in supersonic flow. As in tangent wedge, an
attached conical shock exists only up to a maximum half-angle
:math:`\delta_{\max}`; past that point, the shock detaches and the solver
switches to the :ref:`detached-branch continuation
<detached-branch-continuation>`.

For a candidate conical shock angle, the solver first obtains the immediate
post-shock state from oblique-shock relations, then integrates the
Taylor–Maccoll equations inward in polar angle :math:`\theta` from the shock to
the cone surface. Local flow speed :math:`V` is nondimensionalized by the
maximum adiabatic speed :math:`V_{\max}` from the local Mach number :math:`M`:

.. math::

   v=\frac{V}{V_{\max}}
   =
   \left[1+\frac{2}{(\gamma-1)M^2}\right]^{-1/2}.

With radial and polar nondimensional velocity components :math:`v_r` and
:math:`v_\theta`, and nondimensional squared speed of sound :math:`a`, the
integrated system is

.. math::

   \frac{dv_r}{d\theta}=v_\theta,

.. math::

   \frac{dv_\theta}{d\theta}
   =
   \frac{v_rv_\theta^2-a\left(2v_r+v_\theta\cot\theta\right)}
   {a-v_\theta^2},
   \qquad
   a=\frac{\gamma-1}{2}\left(1-v_r^2-v_\theta^2\right).

The cone surface is reached where :math:`v_\theta=0`. From the immediate
post-shock Mach number and static pressure :math:`M_2,p_2` and the cone-surface
values :math:`M_c,p_c`, isentropic compression from the shock to the cone gives
the surface pressure coefficient :math:`C_{p,c}`:

.. math::

   \frac{p_c}{p_2}
   =
   \left[
   \frac{1+\tfrac12(\gamma-1)M_2^2}
   {1+\tfrac12(\gamma-1)M_c^2}
   \right]^{\frac{\gamma}{\gamma-1}},
   \qquad
   C_{p,c}
   =
   \frac{2}{\gamma M_\infty^2}
   \left(\frac{p_c}{p_\infty}-1\right).

The solver evaluates candidate shock angles, retains the attached weak branch
of the cone-angle relation for :math:`C_p`, and interpolates that relation for
panel angles. Beyond its maximum attached cone angle it uses the continuation
defined below.

Leeward shield
~~~~~~~~~~~~~~

For ``leeward_eq=shield``, every leeward and grazing panel (:math:`\mu\leq0`)
gets zero pressure coefficient:

.. math::

   C_p=0.

This sets surface pressure to freestream static pressure, :math:`p=p_\infty`.
The separate :ref:`shielding_on setting
<ray-shielding-versus-leeward-eq-shield>` controls geometric occlusion.

Prandtl–Meyer expansion
~~~~~~~~~~~~~~~~~~~~~~~

When supersonic flow turns away from itself over a leeward panel, it expands
isentropically: the Mach number rises and the static pressure drops below
:math:`p_\infty`, giving negative :math:`C_p` (suction). There is a finite
**expansion limit** :math:`\nu_{\max}` at which the Mach number becomes
infinite and the pressure reaches vacuum; turning past this limit cannot lower
the pressure further, so the solver clamps :math:`C_p` at the vacuum pressure
coefficient :math:`C_{p,\mathrm{vac}}`.

Leeward panels have :math:`\delta<0` except at the grazing boundary
(:math:`\delta=0`, where :math:`C_p=0`). The Prandtl–Meyer function
:math:`\nu(M)` for :math:`M>1` is

.. math::

   \nu(M)
   =
   \sqrt{\frac{\gamma+1}{\gamma-1}}
   \tan^{-1}\left[
   \sqrt{\frac{\gamma-1}{\gamma+1}\left(M^2-1\right)}
   \right]
   -\tan^{-1}\sqrt{M^2-1}.

The solver computes the post-expansion Prandtl–Meyer angle :math:`\nu_2` and
inverts :math:`\nu(M_2)=\nu_2` for the expanded Mach number :math:`M_2`:

.. math::

   \nu_2=\nu(M_\infty)-\delta,
   \qquad
   \nu(M_2)=\nu_2.

Because :math:`\delta<0`, the Prandtl–Meyer angle increases by
:math:`|\delta|`. The solver monotonically inverts this relation numerically,
then computes the expanded static pressure :math:`p_2` and :math:`C_p` from the
isentropic pressure ratio:

.. math::

   \frac{p_2}{p_\infty}
   =
   \left[
   \frac{1+\tfrac12(\gamma-1)M_2^2}
   {1+\tfrac12(\gamma-1)M_\infty^2}
   \right]^{-\frac{\gamma}{\gamma-1}},
   \qquad
   C_p
   =
   \frac{2}{\gamma M_\infty^2}
   \left(\frac{p_2}{p_\infty}-1\right).

The finite-Mach expansion limit :math:`\nu_{\max}` and vacuum-pressure lower
bound :math:`C_{p,\mathrm{vac}}` are

.. math::

   \nu_{\max}
   =
   \frac{\pi}{2}
   \left(\sqrt{\frac{\gamma+1}{\gamma-1}}-1\right),
   \qquad
   C_{p,\mathrm{vac}}=-\frac{2}{\gamma M_\infty^2}.

Expansion states below :math:`\nu_{\max}` are inverted numerically; larger
requested turns use :math:`C_{p,\mathrm{vac}}`, which is also enforced as the
lower bound.

.. _detached-branch-continuation:

Detached-branch continuation
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Above the maximum attached turning angle :math:`\delta_{\max}`, neither tangent
wedge nor tangent cone has an attached weak-shock solution. Rather than solving
a detached bow shock, both methods blend :math:`C_p` smoothly in
:math:`\sin^2\delta` from the last attached value :math:`C_{p,\mathrm{crit}}`
at :math:`\delta_{\max}` to the Modified-Newtonian stagnation cap
:math:`C_{p,\max}` at :math:`\delta=90^\circ`.

With blending weight :math:`w` clipped to :math:`[0, 1]`, the solver uses

.. math::

   w
   =
   \mathrm{clip}\left(
   \frac{\sin^2\delta-\sin^2\delta_{\max}}
   {1-\sin^2\delta_{\max}},
   0,1
   \right),

.. math::

   C_p
   =
   C_{p,\mathrm{crit}}
   +\left(C_{p,\max}-C_{p,\mathrm{crit}}\right)w.

This interpolation connects the end of the attached branch,
:math:`C_p(\delta_{\max})=C_{p,\mathrm{crit}}`, continuously to the
Modified-Newtonian cap, :math:`C_p(90^\circ)=C_{p,\max}`. It is an
implementation-defined pressure continuation, not a detached-shock solution.

Representative angular response
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Both illustrative plots below fix the unit flow direction to
:math:`\hat{\boldsymbol V}=[1,0,0]` and vary the panel inward normal as
:math:`\boldsymbol n_{\mathrm{in}}=[\sin\delta,\cos\delta,0]`. Therefore
:math:`\mu=\boldsymbol n_{\mathrm{in}}\mathbin{\boldsymbol\cdot}
\hat{\boldsymbol V}=\sin\delta`, and :math:`\delta=\mathtt{theta\_deg}-90^\circ`.
At :math:`\delta=-90^\circ` the panel faces directly away from the flow,
:math:`\delta=0^\circ` is grazing incidence (parallel to the flow), and at
:math:`\delta=+90^\circ` the panel faces directly into the flow.

Windward response
^^^^^^^^^^^^^^^^^

.. image:: ../assets/plots/hypersonic-windward-cp-vs-angle.svg
   :alt: Windward Hypersonic pressure coefficients versus local panel angle at Mach 6

**Figure.** Local panel :math:`C_p` at :math:`M_\infty=6` and
:math:`\gamma=1.4`, with ray shielding off and ``leeward_eq=shield``. Solid
Tangent segments are attached weak branches; dashed segments are the
detached-branch continuations defined above.

Newtonian reaches :math:`C_p=2` at :math:`\delta=90^\circ`. Modified Newtonian
keeps the same :math:`\sin^2\delta` shape with a finite-Mach stagnation cap.
Tangent Wedge and Tangent Cone follow their local shock relations up to their
attachment limits, then approach that same cap. Compare the curves within each
method's :ref:`physical assumptions <assumptions-and-limits>`.

Leeward response
^^^^^^^^^^^^^^^^

.. image:: ../assets/plots/hypersonic-leeward-cp-vs-angle.svg
   :alt: Leeward Hypersonic pressure coefficients versus local panel angle at Mach 6

**Figure.** Local panel :math:`C_p` at :math:`M_\infty=6` and
:math:`\gamma=1.4`, with ``windward_eq=newtonian`` and ray shielding off.
``leeward_eq=shield`` gives zero pressure coefficient. Prandtl–Meyer gives
expansion suction bounded by the vacuum pressure coefficient.

References
----------

#. Ames Research Staff, *Equations, Tables, and Charts for Compressible Flow*,
   `NACA Report 1135 <https://ntrs.nasa.gov/citations/19930091059>`__, 1953.
   Normal/oblique shocks, isentropic flow, Prandtl--Meyer expansion, and conical
   flow relations.
#. Lees, L., *Hypersonic Flow*, IAS Preprint No. 554, 1955. Newtonian and
   hypersonic local-surface approximations.
#. Taylor, G. I. and Maccoll, J. W., “The Air Pressure on a Cone Moving at High
   Speeds—I,” *Proceedings of the Royal Society A*, Vol. 139, No. 838, pp.
   278–297, 1933, `DOI 10.1098/rspa.1933.0017
   <https://doi.org/10.1098/rspa.1933.0017>`__.
#. Taylor, G. I. and Maccoll, J. W., “The Air Pressure on a Cone Moving at High
   Speeds—II,” *Proceedings of the Royal Society A*, Vol. 139, No. 838, pp.
   298–311, 1933, `DOI 10.1098/rspa.1933.0018
   <https://doi.org/10.1098/rspa.1933.0018>`__.
#. Armstrong, W. O. and Wells, W. R., *Tables of Aerodynamic Coefficients
   Obtained from Developed Newtonian Expressions for Complete and Partial Conic
   and Spheric Bodies at Combined Angles of Attack and Sideslip with Some
   Comparisons with Hypersonic Experimental Data*, `NASA TR R-127
   <https://ntrs.nasa.gov/citations/19630006549>`__, 1962. Supporting Newtonian
   and modified-Newtonian reference.
