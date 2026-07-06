# CLAUDE.md — photodist

## Project in one paragraph
Bayesian photometric distances for main-sequence (MS) stars in the southern sky, designed to
work in **high-extinction regions (E(B−V) ≥ 0.5)** where Gaia parallaxes are too imprecise.
We fit **(distance, A_V, R_V, stellar parameters) simultaneously per star** using
SkyMapper DR4 (uvgriz) + Gaia DR3 (parallax inside the likelihood) + NIR (VVV/VVVX, VHS, 2MASS)
+ MIR (CatWISE W1/W2) photometry, with the `brutus` engine (Speagle et al. 2025,
arXiv:2503.02227) as the core fitter. Classical "deredden with a 2D map, then apply a
color–absolute-magnitude relation" photometric parallax is **explicitly out of scope**:
it breaks at E(B−V) ≳ 0.3 because the reddening vector runs nearly parallel to the MS locus
in optical colors.

## Scientific niche (do not drift from this)
DECaPS (Zucker et al. 2025, arXiv:2503.02657) already produced per-star distances/reddenings
and a 3D dust map for the southern plane (|b| < 10°, dec < −30°, ~10 kpc, A_V ≲ 12) with the
same engine. Our value-add, in priority order:
1. **Bright stars** saturated in DECaPS (SMSS covers ~9–18 mag; overlaps Gaia's sweet spot).
2. **Simultaneous [Fe/H]** via SkyMapper u,v where detected — metallicity is the dominant
   M_abs systematic for FGK dwarfs (~0.5–1 mag/dex at red colors).
3. **Intermediate-latitude E(B−V) ~ 0.5 regions outside the DECaPS strip**, over the full
   southern sky (SMSS footprint), where no per-star high-extinction distance catalog exists.

## Non-negotiable design decisions
- **Gaia parallax enters the per-star likelihood** (never used only as training labels).
  The method must transition smoothly parallax-dominated → photometry-dominated with distance.
- **Extinction is fit per star**; 3D dust maps (Edenhofer 2024, DECaPS, Bayestar19) are used
  only as line-of-sight *priors*, never for dereddening the data.
- **R_V is a fit parameter** with an informative prior (Zhang & Green 2025 R_V map; fallback
  N(3.1, 0.3) truncated to [2.2, 5.5]) — never hard-fixed to 3.1.
- **MDF prior is mandatory**: at E(B−V) ≥ 0.5 the u,v bands drop out
  (SMSS DR4 10σ depths: u = 18.6, v = 18.9) and [Fe/H] becomes prior-dominated.
  The prior must be a function of Galactic position (thin/thick disk + halo mixture).
- **Unresolved binaries** are modeled via secondary mass fraction (brutus `smf`), not ignored
  (equal-mass binaries otherwise bias distances low by up to ~30%).
- **Missing bands are the norm**, handled via mask arrays. Never impute magnitudes.

## Repo layout
```
configs/          field definitions, band metadata (all run parameters live here, not in code)
docs/PLAN.md      phased task list with acceptance criteria — the source of truth for what to do next
docs/METHODOLOGY.md   statistical model, priors, failure modes
docs/DATA.md      catalogs, access endpoints, crossmatch spec, storage schema
docs/VALIDATION.md    validation datasets, metrics, pass thresholds
docs/REFERENCES.md    key papers with one-line context
scripts/          numbered entry-point scripts (00_fetch_assets.py, ...)
src/photodist/    the package: data/ grids/ priors/ fitting/ validation/ pipeline/
tests/            pytest; every numerical routine gets a hand-checkable test
notebooks/        exploratory only; nothing in notebooks may be a dependency of src/
```

## Environment
- Python ≥ 3.10, virtualenv at `.venv` (`make setup`).
- Heavy data (SED grids, dust maps, photometry, fit outputs) live **outside the repo** under
  `$PHOTODIST_DATA_DIR` (see `.env.example`). Never commit data or credentials.
- Crossmatch backend: local PostgreSQL + Q3C (the maintainer runs one already); an
  astropy-based in-memory fallback must exist for pilot-field scale (≲ 10^6 rows).
- Commands: `make setup` · `make test` · `make lint` · `make assets`.

## Coding conventions
- Config-driven: no hard-coded paths, field coordinates, band lists, or match radii in code.
- `astropy.units`/`SkyCoord` at public API boundaries; plain float64 arrays internally
  (document units in docstrings).
- Magnitude systems are heterogeneous: SMSS/Gaia = AB-ish/Vega-G, 2MASS/VVV/VHS/WISE = Vega.
  Always encode the system in column names (`mag_ks_vega`, `mag_g_ab`). Conversions are
  explicit functions in `photodist.data`, never inline constants.
- Small pure functions; I/O isolated in `photodist.data`; fits reproducible from config + seed.
- English for code, comments, and docs. Conversation with the maintainer may be in Korean.

## Domain gotchas (read before touching fitting code)
- **A_band/A_V coefficients depend on stellar T_eff and on A_V itself** (curvature of the
  extinction law across broad bands). At A_V ≳ 2 they must come from the model grid /
  extinction-curve integration — never constant R_band values from low-extinction papers.
- **Dwarf/giant misclassification is the largest failure mode** (ΔM ≈ 5–7 mag → ~10×
  distance error). Keep parallax (even low-S/N) and reduced proper motion in the
  classification path, and always flag posterior multimodality in outputs.
- 2MASS is shallow (Ks ~ 14.3): the faint end must switch to VVV/VHS; expect heterogeneous
  NIR provenance per star and record it.
- SMSS resolution → crowding systematics at |b| ≲ 2°; compare against DECaPS photometry in
  overlap regions before trusting plane fields.
- Model-vs-data photometric zero-point offsets must be calibrated per band on a
  low-reddening field (brutus ships a procedure for this) before any science fits.
- brutus's precomputed grids cover PS1/SDSS/2MASS/WISE/Gaia-style bands; **native SkyMapper
  uvgriz support must be verified and, if absent, grids must be generated from MIST
  bolometric-correction tables (which do include SkyMapper)** — this is Phase 3, task 3.1.

## Working style for Claude Code sessions
- `docs/PLAN.md` is the task queue. At session start: read it, pick the first unchecked task
  (unless told otherwise), restate the acceptance criteria, then implement.
- Update checkboxes and add a dated one-line note under the task when done.
- Do not begin a later phase while an earlier phase's acceptance criteria fail.
- When an external API/table name is uncertain (marked VERIFY in docs), probe it first
  (e.g., query TAP_SCHEMA) and record the verified name in docs/DATA.md.
- Prefer extending brutus over reimplementing it; isolate all brutus calls in
  `photodist/fitting/brutus_wrapper.py` so the engine stays swappable.

## Key references (details in docs/REFERENCES.md)
brutus: arXiv:2503.02227 + https://brutus.readthedocs.io · DECaPS 3D map: arXiv:2503.02657 ·
R_V map: Zhang & Green 2025 (Science 387, 1209) · Edenhofer+2024 dust map (≤1.25 kpc) ·
SMSS DR4: Onken et al. 2024 · SMSS DR4 photometric parameters: Huang & Beers 2025
(arXiv:2503.09305) · Casagrande et al. 2019 (SkyMapper T_eff/[Fe/H] calibrations) ·
RJCE: Majewski et al. 2011 · Classical baseline: Ivezić et al. 2008.
