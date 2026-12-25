# Installation

## Requirements

- Python 3.12 or newer.
- Windows, macOS 14.4 or newer, or Linux on a platform supported by the required
  packages (Qt, PyVista/VTK, Trimesh, SciPy, pandas, and rtree).
- A normal desktop display for the GUI.

On macOS, version 14.4 or newer is required because Qt 6.12 needs it. `pip`
cannot install PySide6 6.12.1 on macOS 13 or older. On macOS 14.0 to 14.3, `pip`
can install it, but Qt does not support those versions, so update macOS first.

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
