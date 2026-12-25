US1976 Sentman atmosphere data provenance
=========================================

Runtime dataset
---------------

FMF Mode B looks up atmospheric properties from a bundled table so it works
completely offline. The table has four columns:

.. list-table::
   :header-rows: 1

   * - Column
     - Unit
     - Meaning
   * - geometric altitude
     - km
     - geometric altitude above mean sea level (lookup coordinate)
   * - temperature
     - K
     - kinetic/static translational temperature
   * - speed of sound
     - m/s
     - PDAS Big Tables sound speed
   * - mean molecular speed
     - m/s
     - PDAS Big Tables mean particle speed

The table has 201 rows at 5 km intervals from 0 through 1000 km inclusive.
Using geometric altitude as the lookup coordinate, Panel Solver linearly
interpolates the three atmospheric properties (temperature, speed of sound, and
mean molecular speed) within that altitude range.

How the table is generated and its scientific source
----------------------------------------------------

Panel Solver's bundled table is generated from the Public Domain Aeronautical
Software (PDAS) ``bigtables.py`` program, version 1.5 (2022-03-18), from the
official `PDAS atmosphere package
<https://www.pdas.com/atmosdownload.html>`__. Maintainer regeneration steps,
source-hash verification, and full audit evidence are included in the
repository and source distribution.

.. |standard| replace:: *U.S. Standard Atmosphere, 1976*
.. _standard: https://ntrs.nasa.gov/api/citations/19770009539/downloads/19770009539.pdf

The underlying technical definition is |standard|_, issued as NOAA-S/T-76-1562
and NASA-TM-X-74335 and catalogued by the NASA Technical Reports Server as
document `19770009539 <https://ntrs.nasa.gov/citations/19770009539>`__. The
NTRS record identifies the report as a U.S. Government work for which public
use is permitted.

The PDAS legal statement identifies the individual programs and PDAS-added
program value as public domain. Panel Solver does not claim copyright in the
underlying U.S. Government data or PDAS program and does not relicense them as
Apache-2.0. The authoritative source identities, hashes, and rights notice are
preserved in the bundled ``THIRD_PARTY_NOTICES.md``.

Formatting and numerical compatibility
--------------------------------------

The bundled table keeps the published rounding used by PDAS ``bigtables.py``:

- altitude: integer kilometres;
- temperature: three digits after the decimal;
- speed of sound: two digits after the decimal;
- mean molecular speed: two digits after the decimal.

These published rounded values are part of the numerical contract and are used
directly for interpolation.
