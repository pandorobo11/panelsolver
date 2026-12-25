Batch runs and recovery
=======================

This page explains what you have after a normal finish, cancellation, or error,
how workers and checkpoints work, and how to rerun missing cases safely. It
applies to ordinary CLI and GUI runs. Sectional runs have their own rules in
:doc:`Sectional loads and Cp <sectional>`.

What you have after a run
-------------------------

.. list-table::
   :header-rows: 1

   * - Outcome
     - Summary CSV
     - VTP files
     - Next step
   * - Normal finish
     - Complete file in case-table order.
     - Every case with ``save_vtp_on=1`` written; ``vtp_path`` filled.
     - Use the results.
   * - Cancelled
     - Holds only cases saved by the last checkpoint (in completion order). If
       no checkpoint ran, no new file is written and any older file stays.
     - VTP files written before the stop remain.
     - Rerun missing cases into a new CSV file (:ref:`below
       <rerun-missing-cases>`), or rerun the whole table.
   * - Failed case
     - Batch stops. Same as cancellation: only the last checkpoint is on disk.
     - VTP files written before the failure remain.
     - Fix the failing case, then rerun into a new CSV or rerun the whole
       table.
   * - Failed VTP write
     - Complete file; ``vtp_path`` is blank for the failed case.
     - The failed VTP was not written (an older file with the same name may
       still exist). Other VTPs remain.
     - Check **Diagnostics** and ``vtp_path``; fix the folder or permissions
       and rerun if you need that VTP.
   * - Failed checkpoint write
     - Previous checkpoint usually stays intact; calculation continues and
       still attempts the final Summary CSV write.
     - Unaffected.
     - Check the final save message and **Diagnostics**.
   * - Failed final Summary CSV write
     - Last checkpoint (or older file) stays on disk; it may be incomplete or
       out of order.
     - VTP files from the run remain.
     - In the GUI, use **Retry Save...** without recalculating. In the CLI, fix
       the cause and rerun.

.. _workers-and-result-order:

Workers and result order
------------------------

**Workers** (GUI) or ``--workers`` (CLI) sets how many cases run at the same
time. The default is ``1`` (one case after another). In the GUI, the maximum is
your computer's CPU count.

More workers can speed up large tables, especially when ray shielding is on,
but each worker uses extra memory. For small tables, ``1`` worker is often just
as fast because starting worker processes takes time.

With any worker count, cases can run and finish in a different order than the
case table, so progress messages and **Diagnostics** may also appear out of
order. When all cases succeed, the final Summary CSV is always written in
case-table order.

.. _checkpoints:

Checkpoints
-----------

During a long run, Panel Solver can save finished cases to the Summary CSV
before the whole batch ends. Set the interval with **Checkpoint** (GUI, under
**Show advanced**) or ``--checkpoint-every-cases`` (CLI). The default is
``2000`` cases; ``0`` turns checkpoints off (the final Summary CSV is still
written).

- Every time another N cases finish, the newly finished cases are saved to the
  Summary CSV in completion order.
- The first checkpoint replaces any older file at that destination. Later
  checkpoints append rows to the end of the file.
- When all cases finish, any unsaved cases are flushed and the file is
  rewritten once more in case-table order.
- Cancelling or a failed case does **not** trigger an extra checkpoint save. If
  no checkpoint succeeded before the stop, no new Summary CSV is written.

A checkpoint file is an ordinary Summary CSV that you can inspect while a run
is still going. It holds results only; Panel Solver cannot resume a run from
it.

.. _rerun-missing-cases:

Rerun missing cases safely
--------------------------

Running a subset of cases into the **same** Summary CSV path replaces that file
with **only** the rerun cases, discarding earlier results.

To fill in missing cases without losing earlier results:

#. Keep the original checkpoint CSV untouched (or copy it to a safe name).
#. Identify which ``case_id`` values are missing from the checkpoint CSV.
#. Run only those missing cases—using ``--cases`` in the CLI or selecting their
   rows in the GUI—and save to a **new** output file (for example
   ``outputs/missing_cases_result.csv``).
#. Check the selected IDs in the new CSV, then combine the two CSV files
   yourself, making sure no ``case_id`` is duplicated.

If the table is small or quick to run, rerunning the entire table into one
fresh Summary CSV is simpler and avoids manual merging.

.. _cancellation-and-calculation-failures:

Cancellation and calculation failures
-------------------------------------

Cancellation is checked between cases. A case already running (for example a
large :doc:`ray-shielding <../methods/ray-shielding>` query) finishes first
before the batch stops.

If a case fails to calculate (for example because an STL mesh cannot be loaded
or has degenerate triangles), the batch stops. Results saved by earlier
checkpoints and VTP files already written remain on disk, but no final Summary
CSV is written.

When a result file cannot be written
------------------------------------

File-writing failures are reported separately from calculation failures. The
calculated results themselves are not lost:

- **VTP write failure:** Panel Solver keeps the case's coefficients, continues
  with the remaining cases, and leaves ``vtp_path`` blank for that case. An
  older VTP with the same name may still exist; the GUI does not load it
  automatically.
- **Checkpoint write failure:** Panel Solver logs the error and keeps
  calculating. If a failed append cannot be rolled back cleanly, further
  checkpoint appends are disabled for that run and **Diagnostics** warns that
  the end of the file may be incomplete; the final Summary CSV write is still
  attempted.
- **Final Summary CSV write failure:** In the GUI, **Retry** in the error
  dialog or **Retry Save...** beside **Cancel** saves the complete results
  without recalculating or rewriting VTPs. It stays available until you close
  the window; see :ref:`Using the GUI <if-the-summary-csv-cannot-be-saved>`.
  **Retry Save...** is not available in the CLI.

File safety and interruptions
-----------------------------

- The first checkpoint, the final Summary CSV, and each VTP file are written to
  a temporary file first and then moved into place, so a failed write leaves
  any previous file unchanged.
- On macOS and Linux, newly written files take the permissions given by your
  umask (replacing a file does not preserve its old permissions).
- Later checkpoints append directly to the end of the Summary CSV. If a power
  loss or process kill interrupts a checkpoint write, check the last saved case
  before using the file.
- To tell fresh files from older files after a stop, check **Diagnostics**,
  ``vtp_path`` in the Summary CSV, and the ``case_id`` and ``case_signature``
  stored in each VTP.
