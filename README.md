# Panel Solver

`panelsolver` is a single Python distribution for two STL panel-method flow
domains:

| Domain | Use it for | Physical model or methods |
|---|---|---|
| `fmf` | Free-molecular and rarefied-flow surface loads | Sentman |
| `hypersonic` | Hypersonic pressure loads | Newtonian-family methods |

Choose FMF for free-molecular flow with complete diffuse reflection and thermal
accommodation at the surface. Choose Hypersonic for local, inviscid continuum
pressure estimates using Newtonian,
modified Newtonian, tangent-wedge, tangent-cone, or Prandtl–Meyer methods. See
[Choosing a solver](docs/index.rst#choosing-a-solver) for the model limits.

## Requirements and installation

Python 3.12 or newer is required. On macOS, version 14.4 or newer is required.
On Apple Silicon Macs, the optional `rayaccel` extra requires Python 3.12 or
3.13 and macOS 15 or newer. The v0.2.0rc1 wheel below was built before this
change and needs Python 3.12 or 3.13 on macOS. See the
[installation requirements](docs/getting-started/installation.rst#requirements).

To install the Panel Solver v0.2.0rc1 release-candidate wheel:

```bash
python -m pip install ./panelsolver-0.2.0rc1-py3-none-any.whl
```

To include the optional accelerated Embree ray backend:

```bash
python -m pip install "./panelsolver-0.2.0rc1-py3-none-any.whl[rayaccel]"
```

From a checkout:

```bash
python -m pip install .
```

For the optional accelerated Embree ray backend from a checkout:

```bash
python -m pip install ".[rayaccel]"
```

The built-in `rtree` backend remains supported. See the
[installation guide](docs/getting-started/installation.rst).

## Run

Launch the GUI for your flow domain, then choose **File > New from Example > Basic**:

```bash
panelsolver-gui fmf
panelsolver-gui hypersonic
```

Run the same examples without the GUI:

```bash
panelsolver fmf --input examples/fmf/basic.csv
panelsolver hypersonic --input examples/hypersonic/basic.csv
```

`fmf` is the free-molecular-flow domain selector. The selected physical model is
Sentman.

Case tables may be CSV, XLSX, or XLSM files. CSV input and Summary CSV output
use UTF-8 with BOM (`utf-8-sig`); BOM-less UTF-8 CSV files remain accepted on
input for compatibility.

Results are written below each example's `outputs/` directory. The
[quickstart](docs/getting-started/quickstart.rst) explains what to inspect and how
to change and rerun the example. See the [CLI guide](docs/guides/cli.rst) for
command options.

## Documentation

Every wheel includes a self-contained offline HTML site. In the GUI, use
**Help → Documentation**. Release attachments also include
`panelsolver-docs-v<version>.zip`; open its root `index.html` directly with no
server or network access.

- [Documentation home](docs/index.rst) explains how the documentation is organized.
- Begin with [Installation](docs/getting-started/installation.rst) and the
  [Quickstart](docs/getting-started/quickstart.rst).
- Then use the [Guides](docs/guides) for everyday tasks, the
  [Reference](docs/reference) for exact columns and fields, and
  [Methods](docs/methods) for the equations behind the results.
- Review the [compatibility and versioning policy](docs/about/compatibility.rst)
  for the supported commands, file formats, and Python API.
- [Developer documentation](devdocs/README.md)

## Compatibility

One `panelsolver` distribution provides command entry points for both flow
domains. Summary CSV and VTP files record the installed distribution
version. The package-root Python API is stable. See the
[compatibility policy](docs/about/compatibility.rst) and
[CHANGELOG.md](CHANGELOG.md) for compatibility guarantees and release changes.

## License

Panel Solver code, documentation, examples, and project-generated material are
licensed under the [Apache License 2.0](LICENSE). Third-party and public-domain
rights and provenance, including US1976 and PDAS, are documented in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
