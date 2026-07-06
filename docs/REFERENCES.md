# REFERENCES (one line each — why it matters here)

## Engine and direct precedents
- **Speagle et al. 2025, arXiv:2503.02227** — `brutus`: the fitting engine; statistical
  framework, Galactic priors incl. R_V variation, MIST v1.2 empirical calibration,
  photometric offset procedure. Docs: https://brutus.readthedocs.io
- **Zucker et al. 2025, arXiv:2503.02657** — DECaPS 3D dust map of the southern plane
  (|b|<10°, dec<−30°, ~10 kpc, A_V≲12) built on brutus-style per-star fits; our
  high-extinction validation target and the map we must complement, not duplicate.
- **Green et al. 2019 (Bayestar19)** — northern counterpart map (dec > −30°).
- **Queiroz et al. 2018; Anders et al. 2022 (StarHorse)** — the closest alternative
  pipeline; useful for cross-catalog comparisons.

## Dust / extinction
- **Zhang & Green 2025, Science 387, 1209** — R_V for 130M stars from Gaia XP; our R_V prior.
  Milky Way mean R_V ≈ 3.1, 1σ ≈ 2.6–3.9.
- **Edenhofer et al. 2024, A&A** — high-resolution 3D extinction to 1.25 kpc; LOS prior
  in the nearby volume; available via `dustmaps`.
- **Schlafly et al. 2016; Fitzpatrick 2019; Gordon et al. 2023** — extinction-curve shapes
  and R_V systematics.
- **Majewski, Zasowski & Nidever 2011** — RJCE (H−[4.5]) extinction estimator; the
  intuition for why MIR anchors the fit.

## SkyMapper
- **Onken et al. 2024** — SMSS DR4 release paper (depths, coverage, flags).
- **Casagrande et al. 2019, MNRAS 482, 2770** — SkyMapper T_eff (IRFM) and [Fe/H]
  calibrations; validates u,v information content (σ[Fe/H] ≈ 0.2 dex, dwarfs M_G < 7).
- **Huang & Beers 2025, arXiv:2503.09305** — 50M-star SMSS DR4 + Gaia DR3 photometric
  T_eff/class/[Fe/H] catalog; our low-extinction comparison set and evidence for the u,v
  niche (their method needs map-based dereddening → restricted to low E(B−V)).

## Classical baseline and context
- **Ivezić et al. 2008; Jurić et al. 2008** — the classical M_r(g−i, [Fe/H]) photometric
  parallax; implement as a sanity-check baseline only.
- **Lindegren et al. 2021** — Gaia parallax zero point (`gaiadr3-zeropoint` package).
- **Hunt & Reffert 2023/2024** — open-cluster memberships for validation.
- **MIST (Choi et al. 2016; Dotter 2016)** — isochrones + bolometric-correction tables
  (SkyMapper system available) for grid generation.
