Installation
============

Panel Solver can be installed from a prebuilt Python package file (a **wheel**,
``.whl``) or from a source checkout. An optional ``rayaccel`` extra installs
the faster Embree backend for :doc:`ray shielding <../methods/ray-shielding>`;
without it, Panel Solver uses the built-in ``rtree`` backend.

Requirements
------------

Current source installations require:

- Python 3.12 or newer.
- Windows, macOS 14.4 or newer, or Linux on a platform supported by the
  required packages (Qt, PyVista/VTK, Trimesh, SciPy, pandas, and rtree).
- A normal desktop display for the GUI.

Check the Python and macOS requirements for the version you install, especially
if you need Embree:

- On macOS 14.0 to 14.3, update macOS to 14.4 or newer before installing.
- On Apple Silicon Macs, the optional ``rayaccel`` extra requires Python 3.12
  or 3.13 and macOS 15 or newer.

.. note::

   Earlier wheel releases can have narrower requirements. In particular, the
   ``v0.2.0rc1`` wheel on macOS requires Python 3.12 or 3.13 (it installs
   PySide6 6.9.0).

Install from a wheel
--------------------

In the folder that contains the ``.whl`` file, run:

.. code-block:: bash

   python -m pip install ./panelsolver-0.2.0rc1-py3-none-any.whl

To include the optional Embree backend (``rayaccel``):

.. code-block:: bash

   python -m pip install "./panelsolver-0.2.0rc1-py3-none-any.whl[rayaccel]"

Install from a source checkout
------------------------------

From the repository folder, run:

.. code-block:: bash

   python -m pip install .

To include the optional Embree backend:

.. code-block:: bash

   python -m pip install ".[rayaccel]"

Check the installation
----------------------

Each of these commands should print its help text:

.. code-block:: bash

   panelsolver --help
   panelsolver fmf --help
   panelsolver hypersonic --help
   panelsolver-gui --help
   panelsolver-gui fmf --help
   panelsolver-gui hypersonic --help

To print the installed version:

.. code-block:: bash

   python -c "from importlib.metadata import version; print(version('panelsolver'))"

Next step
---------

Continue with the :doc:`Quickstart <quickstart>` to run a supplied example.
