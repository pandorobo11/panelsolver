Environment-variable reference
==============================

These two environment variables tune how Panel Solver groups work for
performance: how many panel rays are tested together in one shielding query
(a *ray batch*), and how many cases are sent together to a parallel worker (a
*case chunk*).

Normally, leave both unset: the defaults are a good starting point. Change one
variable at a time only when measuring runtime or memory use on a
representative workload. Set variables in the environment that launches Panel
Solver; they apply to both the FMF and Hypersonic solvers.

.. list-table::
   :header-rows: 1

   * - Variable
     - Accepted value
     - Default
     - What it changes / when to try it
   * - ``PANELSOLVER_SHIELD_BATCH_SIZE``
     - integer ≥ 1
     - Embree ``64``; rtree ``8``
     - Number of panel rays tested in one shielding query batch when
       ``shielding_on=1``. Smaller batches can lower temporary memory use;
       larger batches can reduce query overhead on large meshes.
   * - ``PANELSOLVER_PARALLEL_CHUNK_CASES``
     - integer ≥ 1
     - ``8``
     - Maximum number of cases sent together in one worker task. Smaller chunks
       balance uneven case runtimes more evenly across workers; larger chunks
       reduce scheduling overhead and improve mesh reuse across similar cases.
       Set worker count and checkpoint interval through the CLI or GUI
       controls, not here.

Blank or unset variables use the defaults. Any other value must be an integer
of at least 1; invalid values cause an error when the setting is used. An
explicit configuration argument, where available, takes precedence over the
environment variable. The stable package-root Python API does not expose these
tuning arguments.

For the geometric method and backend choices, see :doc:`Ray shielding
<../methods/ray-shielding>`. For worker counts, checkpoints, and result
ordering, see :doc:`Batch runs and recovery <../guides/batch-runs>`.
