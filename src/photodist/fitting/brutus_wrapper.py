"""Thin wrapper around brutus (Phase 2, task 2.1; extended in Phase 3).

ALL brutus imports/calls in this repo live here, so the engine stays swappable.

Target interface:

    result = fit_field(
        phot,            # (n_star, n_band) float64, mags in grid systems
        phot_err,        # same shape
        mask,            # bool, True = band present (missing bands are the norm)
        parallax,        # Gaia parallax_zpcorr [mas], NaN if absent
        parallax_err,    # [mas]
        coords,          # SkyCoord (for LOS dust prior + Galactic priors)
        bands,           # list[str], must match the loaded grid's filter names
        config,          # dict: grid paths, prior settings, smf on/off, R_V handling
    ) -> FitResult      # raw posteriors handle (HDF5 path) + summary DataFrame

Non-negotiables (from CLAUDE.md):
  - parallax (+err) goes INTO the likelihood; never fit photometry-only when it exists
  - LOS dust prior from dustmaps (Edenhofer/DECaPS/Bayestar; SFD envelope), prior only
  - R_V free with prior from photodist.priors.rv
  - missing bands via mask, never imputed
  - smf (secondary mass fraction) enabled per config

Engine entry point: brutus.fitting.BruteForce — check https://brutus.readthedocs.io
for the current call signature, grid loading (brutus.utils), and offset handling.
"""


def fit_field(phot, phot_err, mask, parallax, parallax_err, coords, bands, config):
    raise NotImplementedError("Phase 2, task 2.1 - see docs/PLAN.md")
