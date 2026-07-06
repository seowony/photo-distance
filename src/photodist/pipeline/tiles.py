"""HEALPix-tiled scale-up pipeline (Phase 5, task 5.1).

nside 32/64 tiles over the target footprint (E(B-V)_SFD > 0.3, southern sky, minus the
DECaPS strip for the catalog product); resumable (per-tile done-markers), parallel
(joblib), provenance (git hash + config hash + grid version) embedded in outputs.
"""


def run_tiles(config):
    raise NotImplementedError("Phase 5, task 5.1 - see docs/PLAN.md")
