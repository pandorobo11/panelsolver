# Installation

## Requirements

- Python 3.12 or newer.
- Windows, macOS 14 or newer, or Linux on a platform supported by the required
  packages (Qt, PyVista/VTK, Trimesh, SciPy, pandas, and rtree).
- A normal desktop display for the GUI.

On macOS, macOS 14 or newer is required because PySide6 6.12.1 packages are
published for macOS 14 and later. On older macOS versions, `pip` cannot install
it.

On Apple Silicon Macs, the optional `rayaccel` extra requires Python 3.12 or
3.13 and macOS 15 or newer, because its `embreex4` packages exist only for
those versions. Without this extra, Panel Solver uses the `rtree` backend.

The v0.2.0rc1 wheel was built before this change. On macOS it installs PySide6
6.9.0 and needs Python 3.12 or 3.13.

## Install a wheel

In the folder that contains the wheel file, run:

```bash
python -m pip install ./panelsolver-0.2.0rc1-py3-none-any.whl
```

To also install the faster Embree backend for
[ray shielding](../methods/ray-shielding.md), add the `rayaccel` extra:

```bash
python -m pip install "./panelsolver-0.2.0rc1-py3-none-any.whl[rayaccel]"
```

## Install from a source checkout

From the repository folder:

```bash
python -m pip install .
```

With Embree:

```bash
python -m pip install ".[rayaccel]"
```

## Check the installation

Each of these commands should print its help text:

```bash
panelsolver --help
panelsolver fmf --help
panelsolver hypersonic --help
panelsolver-gui --help
panelsolver-gui fmf --help
panelsolver-gui hypersonic --help
```

To print the installed version:

```bash
python -c "from importlib.metadata import version; print(version('panelsolver'))"
```

## Next step

Continue with the [Quickstart](quickstart.md) to run a supplied example.
