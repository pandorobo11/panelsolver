Coordinate and attitude conventions
===================================

Both the FMF and Hypersonic solvers use the coordinate and attitude conventions
on this page. Accepted input values and ranges are listed in
:ref:`Preparing cases <attitude-modes>`; required columns and defaults are
listed in the solver input references.

Key points
----------

- **Zero-attitude flow direction:** at zero attitude, the oncoming flow travels
  along ``+X_STL``. A nose or front panel facing straight into the flow has its
  outward panel normal along ``-X_STL``.
- **Positive-angle example:** in the default ``beta_sin`` mode,
  ``alpha_deg=10, beta_or_bank_deg=0`` tilts the flow direction 10° from
  ``+X_STL`` toward ``+Z_STL``. Setting positive sideslip
  ``beta_or_bank_deg=5`` tilts the flow direction toward ``-Y_STL``.
- **Body axes vs. STL axes:** body axes flip X and Z and keep Y unchanged:
  ``(X_body, Y_body, Z_body) = (-X_STL, +Y_STL, -Z_STL)``.
- **One flow vector for all modes:** ``beta_sin``, ``beta_tan``, and ``bank``
  are three ways to define the same unit flow vector
  :math:`\hat{\boldsymbol V}_{\mathrm{STL}}`.

.. _frames-direction-and-angle-units:

Frames, direction, and angle units
----------------------------------

The **STL frame** is the coordinate frame in which the input STL geometry is
stored. The resolved unit freestream-velocity direction is written as
:math:`\hat{\boldsymbol V}_{\mathrm{STL}}=(V_x,V_y,V_z)`, or ``Vhat_stl`` /
``velocity_hat_stl`` in field and API names. It points the way the flow travels
(downstream), expressed in STL axes. At zero attitude it points along
:math:`+X_{\mathrm{STL}}`.

The fixed STL-to-body axis mapping is

.. math::

   (x_{\mathrm{body}},y_{\mathrm{body}},z_{\mathrm{body}})
   =(-x_{\mathrm{STL}},+y_{\mathrm{STL}},-z_{\mathrm{STL}}).

All attitude definitions below are in the STL frame. Public case angles and
resolved-angle result fields are in degrees. Trigonometric functions in the
equations use radian arguments; input degrees are converted before evaluation,
and resolved ``atan2`` results are converted back to degrees.

Every mode resolves directly to one unit flow vector. Physical loads and ray
shielding use that vector. The stability angle is derived separately; the flow
direction is never reconstructed from resolved tangent angles.

The default input mode is ``beta_sin`` when ``attitude_input`` is omitted or
blank. Explicit ``beta_tan`` and ``bank`` selections use the definitions below.

A **periodic angle** wraps every 360°, so adding or subtracting multiples of
360° (for example, 370° vs. 10°) gives the same flow direction.

Sine-definition sideslip input (``beta_sin``)
---------------------------------------------

For ``alpha_deg`` :math:`\alpha` and ``beta_or_bank_deg`` :math:`\beta_s`:

.. math::

   \hat{\boldsymbol V}_{\mathrm{STL}}=
   \begin{bmatrix}
   \cos\alpha\cos\beta_s\\
   -\sin\beta_s\\
   \sin\alpha\cos\beta_s
   \end{bmatrix}.

``alpha_deg`` is any finite periodic angle; sideslip ``beta_or_bank_deg`` is in
[-90°, 90°], including endpoints. This covers every flow direction, including
backward flow. Positive sideslip always tilts the flow direction toward
``-Y_STL``. At ``beta_or_bank_deg = ±90°``, the flow direction is along
``∓Y_STL`` regardless of ``alpha_deg``, so the geometric angle of attack is
undetermined.

Tangent-angle input (``beta_tan``)
----------------------------------

In ``beta_tan`` mode, ``alpha_deg`` (:math:`\alpha`) is the angle of the flow
vector's **XZ projection** (its projection onto the STL XZ plane), and
``beta_or_bank_deg`` (:math:`\beta_t`) is sideslip measured relative to the
absolute X component of the flow vector:

.. math::

   \beta_t=\mathrm{atan2}(-V_y,|V_x|).

For input angles :math:`\alpha` and :math:`\beta_t`, the forward map is

.. math::

   \hat{\boldsymbol V}_{\mathrm{STL}}=\mathrm{normalize}
   \begin{bmatrix}
   \cos\alpha\cos\beta_t\\
   -|\cos\alpha|\sin\beta_t\\
   \sin\alpha\cos\beta_t
   \end{bmatrix}.

``alpha_deg`` is any finite periodic angle; sideslip ``beta_or_bank_deg`` is in
[-90°, 90°], including endpoints. Positive sideslip tilts the flow direction
toward ``-Y_STL`` for both forward and backward flow. Unlike a signed-X tangent
ratio, its lateral sign does not reverse when ``alpha_deg`` passes 90°.

At **single-angle poles**—directions where one angle places the flow directly
on an axis so the other angle has no effect—the forward map still defines a
valid flow direction, even though the original angle pair cannot be recovered:

.. list-table::
   :header-rows: 1

   * - Inputs
     - Flow direction and interpretation
   * - Alpha = ±90° modulo 360°, abs(beta) < 90°
     - Flow along ``±Z_STL``; input beta does not affect the flow direction and
       cannot be recovered.
   * - Beta = ±90°, cos(alpha) != 0
     - Flow along ``∓Y_STL``; input alpha cannot be recovered.
   * - Alpha an odd multiple of 90° and beta = ±90°
     - Undefined zero vector; rejected. Use ``beta_sin`` or ``bank`` to specify
       Y/Z proportions.

Included-angle and bank input (``bank``)
----------------------------------------

``alpha_deg`` is the included angle :math:`i` between the flow direction and
``+X_STL``, and ``beta_or_bank_deg`` is the bank angle :math:`\phi` about
``+X_STL``:

.. math::

   \hat{\boldsymbol V}_{\mathrm{STL}}=
   \begin{bmatrix}
   \cos i\\
   -\sin i\sin\phi\\
   \sin i\cos\phi
   \end{bmatrix}.

Both inputs are finite periodic angles. Zero bank places the flow in the
``+Z_STL`` meridian; positive bank rotates the flow direction toward
``-Y_STL``, following a positive right-hand rotation about ``+X_STL``. When
``sin(i) = 0``, the flow direction lies on the ``X_STL`` axis and bank has no
effect. The included angle is not generally the stability angle.

.. _stability-angle-and-numerical-boundaries:

Stability angle and numerical boundaries
----------------------------------------

The **stability angle** is the angle of the flow vector's projection onto the
STL XZ plane. Panel Solver derives it from the flow vector in every mode and
uses it for the :ref:`coefficient transformation
<stability-axis-force-coefficients>`:

.. math::

   \alpha_{\mathrm{stab}}=\mathrm{atan2}(V_z,V_x).

The result is saved as ``alpha_stability_deg``, in the range (-180°, 180°]. For
example, -180° is reported as +180°. This derived angle is separate from
``alpha_deg``, which records what you entered; in ``bank`` mode, ``alpha_deg``
is an included angle rather than the stability angle.

When the XZ projection of the flow vector is numerically too small to define a
useful stability angle (pure lateral flow along ``±Y_STL``), Panel Solver uses
0° for the coefficient transformation, so the stability axes coincide with the
body axes. This fallback does not change the flow vector used to calculate
loads and shielding.

Input angles and saved results
------------------------------

Summary CSV and VTP keep both your original inputs and the resolved attitude:

.. list-table::
   :header-rows: 1

   * - Saved information
     - Meaning
   * - ``alpha_deg``, ``beta_or_bank_deg``
     - The angles you entered, before removing full 360° turns.
   * - Attitude mode
     - The mode used to interpret those angles: ``beta_sin``, ``beta_tan``, or
       ``bank``.
   * - Unit STL flow vector
     - The resolved flow direction used for loads and shielding.
   * - ``alpha_stability_deg``
     - The angle used to transform body-axis forces into stability axes.

For example, an input ``alpha_deg`` of 460° gives the same flow direction as
100°, but the saved input remains 460°. The resolved flow direction and
stability angle are saved separately. See the :doc:`Summary CSV
<../reference/summary-csv>` and :doc:`VTP <../reference/vtp>` references for
the exact field names.

Because the flow vector does not always uniquely identify the original angle
pair (for example, with ``beta_sin`` and sideslip 90°, every ``alpha_deg``
gives the same ``-Y_STL`` flow direction), Panel Solver keeps your original
angles rather than trying to recover them from the flow vector.
