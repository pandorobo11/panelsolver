Using the CLI
=============

The ``panelsolver`` command runs a case table without opening the GUI. Choose
the solver (``fmf`` or ``hypersonic``) and pass the case table with ``-i``.

Run a supplied example
----------------------

From the repository root (or an extracted examples archive), run either
**Basic** example as written:

.. code-block:: bash

   panelsolver fmf -i examples/fmf/basic.csv
   panelsolver hypersonic -i examples/hypersonic/basic.csv

Each command reads a CSV, XLSX, or XLSM case table and writes:

- a :doc:`Summary CSV <../reference/summary-csv>` at
  ``<input folder>/outputs/<input name>_result.csv`` by default;
- one :doc:`VTP file <../reference/vtp>` per case at
  ``<input folder>/outputs/<case_id>.vtp`` when ``save_vtp_on=1`` (the default).

For the required columns of each solver, see :doc:`FMF case table
<../reference/fmf-case-table>` and :doc:`Hypersonic case table
<../reference/hypersonic-case-table>`.

Select cases
------------

Leave out ``--cases`` to run every row in the table. To run a subset, pass one
or more ``case_id`` values separated by spaces or commas:

.. code-block:: bash

   panelsolver fmf -i examples/fmf/flow_modes.csv --cases fmf_mode_a
   panelsolver hypersonic -i examples/hypersonic/pressure_models.csv --cases newt_newtonian,newt_modified -j 2

Keep these selection rules in mind:

- **Exact, case-sensitive match:** ``--cases`` matches ``case_id`` exactly,
  including upper and lower case (even though case-table validation rejects
  IDs that differ only by case).
- **Spaces and commas:** quote a ``case_id`` that contains spaces. Avoid commas
  in a ``case_id`` if you plan to select it with ``--cases``, because commas
  split IDs.
- **Empty or unknown selectors stop before running:** an unknown ID stops the
  command before any calculation starts. Passing ``--cases`` with no usable ID
  (for example ``--cases ,``) stops with ``No cases selected.`` and calculates
  nothing.
- **Whole-table validation:** Panel Solver validates the entire case table before
  filtering cases. A missing STL file in an unselected row still stops the run.
  An extra input column named like a Summary CSV result column (such as ``CD``)
  also stops an ordinary run before any calculation starts, with a message
  naming the columns to rename.
- **Output order:** the final Summary CSV keeps the selected cases in
  case-table order. Execution and progress messages can appear in a different
  order, even with one worker.

Choose a safe output name
-------------------------

Use ``-o`` (or ``--output``) to write the Summary CSV to a specific path:

.. code-block:: bash

   panelsolver hypersonic -i examples/hypersonic/basic.csv -o outputs/basic_check.csv

- ``-o`` moves only the Summary CSV. VTP files always go to
  ``<input folder>/outputs/<case_id>.vtp``. See :ref:`Preparing cases
  <paths-vtp-destinations-and-components>`.
- ``-o`` does not enforce a ``.csv`` extension and will overwrite an existing
  unrelated file at that path (including an earlier Summary CSV from a larger
  run). Pick a dedicated file name, especially when rerunning a subset.
- **Protected files:** before running, the CLI checks that the Summary CSV will
  not overwrite the case table, any STL file in the case table (including
  unselected rows), or any planned VTP file for the selected cases (even when
  ``save_vtp_on=0``). Paths that differ only in upper and lower case count as
  the same file.

Command options
---------------

.. code-block:: text

   panelsolver fmf -i PATH [-o PATH] [-j N] [--cases ID [ID ...]]
                   [--checkpoint-every-cases N] [--verbose] [--plain] [--debug]
   panelsolver hypersonic -i PATH [-o PATH] [-j N] [--cases ID [ID ...]]
                          [--checkpoint-every-cases N] [--verbose] [--plain] [--debug]

Two options control large batches:

- **Workers** (``-j`` / ``--workers``): how many cases run at the same time.
  The default is ``1``.
- **Checkpoints** (``--checkpoint-every-cases``): how often finished cases are
  saved to the Summary CSV during a long run. The default is ``2000``; ``0``
  saves only at the end.

See :doc:`Batch runs and recovery <batch-runs>` for how workers, checkpoints,
and cancellation behave.

.. list-table::
   :header-rows: 1

   * - Option
     - What it does
     - Default
   * - ``-i``, ``--input``
     - Case table to read (CSV, XLSX, or XLSM).
     - required
   * - ``-o``, ``--output``
     - Where to write the Summary CSV.
     - ``<input folder>/outputs/<input name>_result.csv``
   * - ``-j``, ``--workers``
     - Number of cases to run in parallel (at least ``1``).
     - ``1``
   * - ``--cases``
     - Run only these ``case_id`` values, separated by spaces or commas.
     - all cases
   * - ``--checkpoint-every-cases``
     - Save finished cases to the Summary CSV after every N cases; ``0`` saves
       only at the end. See :ref:`Checkpoints <checkpoints>`.
     - ``2000``
   * - ``--verbose``
     - Show case-level messages in the interactive terminal display.
     - off
   * - ``--plain``
     - Use plain text output instead of the live progress bar.
     - off
   * - ``--debug``
     - Show the full Python traceback when an error occurs.
     - off

Progress, errors, and exit codes
--------------------------------

In an interactive terminal, the CLI shows a summary box and a live progress
bar. Add ``--verbose`` to print case-level messages in that display. When
output is redirected to a file or pipe, or runs in CI, plain text is used
automatically (``--plain`` forces it). Plain text output always prints
case-level ``[RUN]`` lines and a final ``[OK] Wrote results`` line.

If the case table is invalid, a calculation fails, or a result file cannot be
written, the CLI prints a short error and exits with a nonzero code. Add
``--debug`` to see the full traceback.

.. list-table::
   :header-rows: 1

   * - Exit code
     - Meaning
   * - ``0``
     - All selected cases finished and every result file was written.
   * - ``1``
     - The case table was invalid, a case failed to calculate, or a result file
       could not be written.
   * - ``2``
     - Command-line arguments were invalid (for example ``--workers 0``).
   * - ``130``
     - The run was cancelled with Ctrl-C.

Sectional batches
-----------------

For ``sectional-loads`` and ``sectional-cp`` commands, see :doc:`Sectional
loads and Cp <sectional>`.
