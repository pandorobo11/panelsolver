# User documentation layout

The hidden Sphinx toctrees in `docs/index.rst` own the page inventory.
The PyData sidebar renders all five sections through
`docs/_templates/site-navigation.html`. Check both color modes over `file://`.
Each section's canonical
pages live directly in its corresponding directory; `docs/index.rst` is the home
page. Keep navigation labels and page headings independent of file placement.

Use `:doc:` for pages and `:ref:` for sections. Give linked sections an
explicit label matching their HTML heading ID. Keep labels unique across the
manual. Use `list-table` for tables so gettext can extract each cell separately.
Keep literal spans inside explicit reference titles escaped with backslashes.
The Sphinx configuration renders those spans and literals in emphasized
captions after resolving references.

## Section roles

| Section | Directory | Role |
|---|---|---|
| Getting started | `getting-started/` | Installation and a first supplied-example run. |
| Guides | `guides/` | Task-based instructions in plain language. Link to Reference for exact rules instead of repeating them. |
| Reference | `reference/` | Exact case-table columns, result fields, Python API, and settings. These pages carry the documented compatibility surface. |
| Methods | `methods/` | Equations, conventions, and model assumptions. |
| About | `about/` | Compatibility policy, data provenance, and licenses. |

Implementation mechanisms that users do not need in order to operate the
product belong in `devdocs/`, not in user pages; see
[Detailed user-visible behavior](../architecture/detailed-user-behavior.md). Documented file semantics,
numerical conventions, and supported commands stay in user Reference pages.

## Migration inventory

Starting main: `2cf18ad`, after PR #323. Paths are relative to `docs/`.
Home (`index.rst`), Getting started, and Methods pages keep their HTML paths.

| Navigation item | Previous canonical path | Current canonical path |
|---|---|---|
| Preparing cases | `inputs/case-files.md` | `guides/preparing-cases.rst` |
| Using the GUI | `running/gui.md` | `guides/gui.rst` |
| Viewing results in the GUI | `running/gui.md#view-and-export` | `guides/gui-viewer.rst` |
| Using the CLI | `running/cli.md` | `guides/cli.rst` |
| Sectional loads and Cp | `running/gui.md` and `running/cli.md` sectional sections | `guides/sectional.rst` |
| Batch runs and recovery | `running/batch-execution-and-recovery.md` | `guides/batch-runs.rst` |
| Troubleshooting | `running/troubleshooting.md` | `guides/troubleshooting.rst` |
| FMF case table | `inputs/fmf-input.md` | `reference/fmf-case-table.rst` |
| Hypersonic case table | `inputs/hypersonic-input.md` | `reference/hypersonic-case-table.rst` |
| Sectional definition CSV | `inputs/sectional-loads.md`, `inputs/sectional-cp.md` | `reference/sectional-definitions.rst` |
| Summary CSV | `results/summary-csv.md` | `reference/summary-csv.rst` |
| VTP | `results/vtp.md` | `reference/vtp.rst` |
| Sectional load CSV | `results/sectional-loads-csv.md` | `reference/sectional-loads-csv.rst` |
| Sectional Cp CSV | `results/sectional-cp-csv.md` | `reference/sectional-cp-csv.rst` |
| Python API | `running/python-api.md` | `reference/python-api.rst` |
| Environment variables | `product-reference/environment-variables.md` | `reference/environment-variables.rst` |
| Compatibility and versioning | `product-reference/compatibility.md` | `about/compatibility.rst` |
| US1976 data provenance | `appendix/us1976-data-provenance.md` | `about/us1976-data-provenance.rst` |
| License and third-party notices | `appendix/license-and-third-party-notices.md` | `about/license-and-third-party-notices.rst` |

## Old URLs

Previous canonical paths are removed. No compatibility pages or redirects are
shipped, so old page URLs and their deep-anchor URLs no longer resolve; use the
current paths above. Headings on moved pages are unchanged, except for sections
merged into `guides/sectional.rst` and `reference/sectional-definitions.rst`,
which received unique headings on their new page.

All reStructuredText pages under `docs/` are canonical navigation pages. Historical
records retain their recorded paths and are not current navigation sources;
the history index retains its original Markdown paths.

## Verification when changing the layout

`tests/unit/test_docs_site.py` checks section ownership, exact agreement between
the navigation and reStructuredText page inventory, all generated local links/fragments,
local image and stylesheet resources, and prerendered MathML. Run
`python scripts/check.py` for the standard gate, including strict Sphinx and
distribution builds. Verify that the wheel and release docs archive contain the
full generated page set and no removed compatibility pages.
