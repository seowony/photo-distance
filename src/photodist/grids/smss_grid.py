"""SkyMapper-native SED grids (Phase 3, task 3.1).

Step 0 (VERIFY): does the installed brutus filter set / grid machinery already include
SkyMapper uvgriz? Check brutus.filters and the grid files fetched by scripts/00.
  - If yes: regenerate/extend grids to include uvgriz and stop here.
  - If no : build bolometric corrections from the MIST BC tables (the MIST BC package
    includes a SkyMapper system), attach them to the MIST v1.2 models brutus uses,
    and register the filters. Fallback path: minimint for MIST interpolation.

Acceptance (docs/PLAN.md 3.1): synthetic solar-analog and K-dwarf uvgriz colors match
the empirical SMSS locus in the low-ext pilot field to < 0.03 mag.

Keep grid files under $PHOTODIST_DATA_DIR/grids/ with a version tag recorded in fit
provenance.
"""


def build_smss_grid(config):
    raise NotImplementedError("Phase 3, task 3.1 - see docs/PLAN.md")
