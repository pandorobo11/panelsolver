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
[US1976 Sentman atmosphere data provenance](docs/about/us1976-data-provenance.md).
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

The wheel and documentation ZIP include a Sphinx-generated site. The build
tools are separate from the runtime requirements. The asset audit uses the
Sphinx and Pygments distribution licenses, the [theme tag and npm lockfile](https://github.com/readthedocs/sphinx_rtd_theme/tree/3.1.1),
the [jQuery extension](https://github.com/sphinx-contrib/jquery/tree/v4.1),
the [Snowball sources](https://github.com/snowballstem/snowball/tree/v3.0.1),
and the [English stopword list](https://github.com/snowballstem/snowball-website/blob/efb4ae4d65769fb1652acbe608c0c817e746c730/algorithms/english/stop.txt).
The shipped jQuery version comes from the extension's file header. The theme's
npm development dependency does not supply that file.

| Redistributed content | Copyright holder | License | Required preservation |
|---|---|---|---|
| Sphinx 9.1.1 HTML templates, JavaScript, CSS, images and search support | Copyright © 2007-2026 Sphinx team | BSD-2-Clause | copyright, conditions and disclaimer |
| sphinxcontrib-jquery 4.1 compatibility shim | Sphinx contributors, Adam Turner (2022) | BSD-2-Clause for the shim, 0BSD for the package | shim header and complete licenses |
| Snowball 3.0.1 base and English stemmers and English stopwords in `language_data.js` | Martin Porter, Richard Boulton, Yoshiki Shibukawa and Olly Betts | BSD-3-Clause | copyright, conditions and disclaimer |
| Pygments 2.20.0 generated syntax highlighting styles | Copyright © 2006-2022 respective authors | BSD-2-Clause | copyright, conditions and disclaimer |
| Sphinx RTD Theme 3.1.1 templates, CSS and navigation JavaScript | Copyright © 2013-2018 Dave Snider, Read the Docs, Inc. and contributors | MIT | copyright and permission notice |
| Wyrm 1.0.9 styles compiled into `css/theme.css` | Copyright © 2013 Dave Snider | MIT | copyright and permission notice |
| Bourbon 4.3.4 styles compiled into `css/theme.css` | Copyright © 2011-2017 thoughtbot, inc. | MIT | copyright and permission notice |
| Bourbon Neat 1.9.1 styles compiled into `css/theme.css` | Copyright © 2012-2015 thoughtbot, inc. | MIT | copyright and permission notice |
| Font Awesome 4.7.0 CSS and webfonts | Copyright Dave Gandy 2016 | MIT for CSS; SIL OFL 1.1 for webfonts | component/version attribution and complete MIT/OFL texts; the unmodified FontAwesome family name is retained (the tagged upstream notice does not declare a Reserved Font Name) |
| Lato 3.0.0 package webfonts (font version 2.015) | Copyright © 2010-2015 Łukasz Dziedzic / tyPoland | SIL OFL 1.1 | copyright and complete OFL text; Reserved Font Name `Lato` retained because the font files are unmodified |
| Roboto fontface 0.10.0 package's Roboto Slab webfonts (font version 1.100263) | Font data copyright Google 2013 | Apache-2.0 | upstream path scope and complete Apache-2.0 text |
| jQuery 3.6.0 | Copyright OpenJS Foundation and other contributors | MIT | copyright and permission notice |
| webpack 4.46.0 bootstrap runtime embedded in `js/theme.js` | Copyright JS Foundation and other contributors | MIT | copyright and permission notice |
| requestAnimationFrame polyfill embedded in `js/theme.js` | By Erik Möller; fixes from Paul Irish and Tino Zijdel (the upstream source provides no separate copyright line) | MIT | upstream attribution and complete permission notice |

The required copyright notices and license texts are preserved under
`THIRD_PARTY_LICENSES/`. That directory and this notice are copied into
`panelsolver/_docs_site/` in the wheel and therefore into the byte-equivalent
documentation ZIP alongside the generated CSS, JavaScript, image, and font
files. The same license files are also recorded as wheel metadata license
files. All static references are local; no CDN, external font, or external
JavaScript is required. These third-party works are not covered or relicensed
by Panel Solver's project Apache-2.0 `LICENSE`.

Panel Solver provides `_static/panelsolver-docs.css` and
`_static/panelsolver-docs.js` under Apache-2.0.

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
