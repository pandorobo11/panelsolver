# Third-party and public-domain notices

This file records material and dependencies that are not relicensed by the
Panel Solver Apache License 2.0. It is informational and is not an Apache
`NOTICE` file.

## U.S. Standard Atmosphere, 1976

- Title: *U.S. Standard Atmosphere, 1976*
- Report identifiers: NOAA-S/T-76-1562 and NASA-TM-X-74335
- NASA Technical Reports Server document ID:
  [19770009539](https://ntrs.nasa.gov/citations/19770009539)
- NTRS rights record: `Distribution Limits: Public`; `Copyright: Work of the
  US Gov. Public Use Permitted`

Panel Solver uses a generated 201-row table of geometric altitude,
temperature, speed of sound, and mean molecular speed for the FMF/Sentman Mode
B atmosphere calculation. The underlying U.S. Government report and physical
data are not claimed as copyright by the Panel Solver project. Scientific and
model-facing provenance is documented in
[US1976 Sentman atmosphere data provenance](docs/about/us1976-data-provenance.rst).
Maintainer regeneration steps and audit records are stored in repository and
source-distribution path `devdocs/data/us1976-generation-and-audit.md`; that
developer page is not included in GUI Help, the wheel documentation site, or
the standalone documentation ZIP.

## Public Domain Aeronautical Software

The regeneration source is the `bigtables.py` program version 1.5 from the
Public Domain Aeronautical Software (PDAS) atmosphere package:

- upstream package: `https://www.pdas.com/packages/atmos.zip` (retrieved
  2026-08-15);
- package SHA-256:
  `6ede29f1e4f104ad3d5cbe990071682fd903ab04d7d47b168a4c17817714365a`;
- upstream `bigtables.py` SHA-256:
  `eca87577139ac3b2845d1d4eca91604ac278a491918979f2d2316bf88a9a3a28`;
- repository minimal calculation snapshot:
  `tools/reference/pdas/bigtables_v1_5.py`;
- snapshot SHA-256:
  `11e82d35d66a61c4326acf04fcad0c9ab471112721151b65cfdf4faff43f9994`.

The [PDAS legal statement](https://www.pdas.com/legal.html) distinguishes the
compilation copyright in the collection from its individual programs. It
states that the individual programs are public domain and that PDAS-added
program value is donated to the public domain. The repository uses and
redistributes only the minimal calculation snapshot needed for deterministic
regeneration. It does not vendor the PDAS Web site, `bigtables.html`, or the
PDAS collection as a whole.

The underlying PDAS program is not claimed as copyright by the Panel Solver
project and is not relicensed under Apache-2.0.

## Scientific methods and citations

The Sentman, Newtonian, Modified Newtonian, tangent-wedge, tangent-cone,
Taylor--Maccoll, and Prandtl--Meyer implementations use mathematical equations,
physical methods, and algorithms described by the technical sources cited in
the solver documentation. Those citations are technical provenance; they are
not third-party software licenses. The project does not redistribute source
publication figures or publication prose.

## Offline documentation static assets

The wheel and documentation ZIP contain the Sphinx-generated site. Versions
come from the Python distributions, the [PyData theme tag and npm lockfile](https://github.com/pydata/pydata-sphinx-theme/tree/v0.25.0),
the bundle headers and source maps, [Snowball](https://github.com/snowballstem/snowball/tree/v3.0.1)
and its [English stopword list](https://github.com/snowballstem/snowball-website/blob/efb4ae4d65769fb1652acbe608c0c817e746c730/algorithms/english/stop.txt).
Development source maps and their directives are omitted. The embedded
Bootstrap and Font Awesome notices remain alongside the scripts.

| Redistributed content | Copyright holder | License | Required preservation |
|---|---|---|---|
| Sphinx 9.1.1 HTML templates, JavaScript, CSS, images and search support | Copyright © 2007-2026 Sphinx team | BSD-2-Clause | copyright, conditions and disclaimer |
| Snowball 3.0.1 base and English stemmers and English stopwords in `language_data.js` | Martin Porter, Richard Boulton, Yoshiki Shibukawa and Olly Betts | BSD-3-Clause | copyright, conditions and disclaimer |
| Pygments 2.20.0 generated syntax highlighting styles | Copyright © 2006-2022 respective authors | BSD-2-Clause | copyright, conditions and disclaimer |
| PyData Sphinx Theme 0.25.0 templates, CSS and JavaScript | Copyright © 2018 pandas | BSD-3-Clause | copyright, conditions and disclaimer |
| accessible-pygments 0.0.5 light and dark highlighting styles | Copyright © 2022 Quansight Labs | BSD-3-Clause | copyright, conditions and disclaimer |
| Bootstrap 5.3.3 styles and JavaScript | Copyright © 2011-2024 The Bootstrap Authors | MIT | copyright and permission notice |
| Popper 2.11.8 in Bootstrap JavaScript | Copyright © 2019 Federico Zivolo | MIT | copyright and permission notice |
| webpack 5.105.1 runtime in Bootstrap JavaScript | JS Foundation and other contributors | MIT | copyright and permission notice |
| compare-versions 5.0.3 in theme JavaScript | Copyright © 2015-2021 Ole Michelsen | MIT | copyright and permission notice |
| Font Awesome Free 7.2.0 CSS and unmodified webfonts, Font Awesome SVG Core 7.3.1 JavaScript | Copyright © 2026 Fonticons, Inc. | MIT for code, SIL OFL 1.1 for fonts, CC BY 4.0 for SVG icons | attribution, complete MIT and OFL texts and upstream license links, reserved name Font Awesome retained |

The required copyright notices and license texts are preserved under
`THIRD_PARTY_LICENSES/`. That directory and this notice are copied into
`panelsolver/_docs_site/` in the wheel and therefore into the byte-equivalent
documentation ZIP alongside the generated CSS, JavaScript, image, and font
files. The same license files are also recorded as wheel metadata license
files. All static references are local; no CDN, external font, or external
JavaScript is required. These third-party works are not covered or relicensed
by Panel Solver's project Apache-2.0 `LICENSE`.

Panel Solver provides `_static/panelsolver-docs.css` under Apache-2.0.

## Fluent UI semantic color token reference

The packaged `gui_theme_tokens.json` resource contains a small, renamed
semantic color subset derived from `@fluentui/react-theme` 9.2.1. Panel Solver
does not redistribute the React package, Fluent UI components, fonts, icons,
or branded assets. The selected values are mapped to Panel Solver-owned Qt
semantic roles and are used only by the application theme resolver.

The upstream Fluent UI repository and `@fluentui/react-theme` package are
licensed under the MIT License, Copyright (c) Microsoft Corporation. The
upstream copyright and complete MIT permission notice are preserved in
`THIRD_PARTY_LICENSES/FLUENT-UI-REACT-THEME-9.2.1-MIT.txt`. The project Apache
License 2.0 does not relicense the upstream token source.

## Runtime dependencies

The runtime dependencies declared in `pyproject.toml`--NetworkX, NumPy,
openpyxl, pandas, PySide6, PyVista, pyvistaqt, Rich, rich-argparse, Rtree,
SciPy, and Trimesh--and the optional Embree bindings are installed as separate
distributions. They remain subject to their respective upstream licenses and
are not relicensed by Panel Solver. Consult each installed distribution and its
upstream project for its applicable license and notices.

Except for the audited offline-documentation assets above, the panelsolver
wheel does not contain runtime-dependency source or binaries. In particular,
it declares PySide6 as an external dependency and does not contain PySide6 or Qt
binaries. A future standalone application bundle, for example one produced with
PyInstaller, would require a separate license and notice audit for every bundled
dependency and binary.
