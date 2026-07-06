"""Posterior summaries and flags (Phase 2, task 2.2).

Per star: 16/50/84 percentiles of (dist, mu, A_V, R_V, Teff, logg, feh, mass);
best chi2 / n_bands; P(dwarf) = posterior mass with logg > 4.0;
multimodality flag = distance posterior mass split across modes separated > 0.5 dex;
provenance (grid version, config hash, NIR source per star).

Freeze the output schema in docs/DATA.md once implemented. Unit test: a synthetic
bimodal posterior must set the multimodality flag and report the dominant mode.
"""


def summarize_posteriors(raw):
    raise NotImplementedError("Phase 2, task 2.2 - see docs/PLAN.md")
