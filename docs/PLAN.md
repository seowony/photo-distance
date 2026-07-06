# PLAN — phased task queue

Rules: work top-down; a phase is done only when all its acceptance criteria (AC) pass.
Mark `[x]` and add a dated one-line note when a task is complete. Items marked **VERIFY**
are facts to confirm against live services/docs before relying on them.

---

## Phase 0 — Bootstrap

- [ ] **0.1 Environment**: `make setup` creates `.venv`, installs the package editable with
  `[dev,db]` extras. AC: `python -c "import photodist, brutus, dustmaps"` succeeds;
  `make test` and `make lint` pass.
- [ ] **0.2 Assets**: finalize `scripts/00_fetch_assets.py` so it downloads brutus MIST grids +
  isochrones and dustmaps (SFD, Edenhofer2023/24, DECaPS) into `$PHOTODIST_DATA_DIR`.
  **VERIFY** current brutus fetch API signatures against https://brutus.readthedocs.io.
  AC: script is idempotent, prints a manifest (file, size, sha256 where available), and a
  smoke test loads one grid file.
- [ ] **0.3 Config layer**: `photodist.config` loads `configs/*.yaml` + `.env`; pilot-field
  YAML schema validated. AC: `tests/test_config.py` passes; malformed YAML raises a clear error.
- [ ] **0.4 Pilot field freeze**: query SFD (via dustmaps) at the three placeholder fields in
  `configs/pilot_fields.yaml`; adjust coordinates so median E(B−V) ≈ {0.05, 0.4, ≥1.0}, the
  high-ext field lies inside the DECaPS footprint (dec < −30°, |b| < 10°), and all three are
  in the SMSS DR4 footprint. AC: chosen (l, b, radius, median/max SFD E(B−V)) recorded in the
  YAML comments and in docs/DATA.md.

## Phase 1 — Pilot data (3 fields)

- [ ] **1.1 SMSS DR4 cone queries**: `photodist.data.tap.fetch_smss(field)` via the SkyMapper
  TAP service (**VERIFY** endpoint + table name, e.g. `dr4.master`, through TAP_SCHEMA).
  Columns per docs/DATA.md. AC: parquet per field under `$PHOTODIST_DATA_DIR/pilot/`,
  row counts and schema logged in docs/DATA.md.
- [ ] **1.2 Gaia DR3 cone queries**: `fetch_gaia(field)` (astroquery.gaia): astrometry +
  G/BP/RP + RUWE + excess-noise; apply Lindegren parallax zero-point (`gaiadr3-zeropoint`)
  into a new column `parallax_zpcorr`. AC: parquet per field; zero-point column present.
- [ ] **1.3 NIR + MIR queries**: VVV/VVVX + VHS via VSA TAP (**VERIFY** tables), 2MASS PSC and
  CatWISE2020 via IRSA. AC: parquet per field per catalog; Vega systems flagged in column names.
- [ ] **1.4 Crossmatch**: `photodist.data.crossmatch` — propagate Gaia positions to each
  catalog's epoch with Gaia PM, match with per-catalog radii from `configs/bands.yaml`,
  resolve duplicates by (separation, magnitude consistency), emit blend/ambiguity flags.
  Backends: (a) astropy in-memory for pilot scale, (b) PostgreSQL+Q3C SQL generator for
  scale-up (same interface). AC: unit test on a synthetic sky with known matches ≥ 99%
  recovered, 0 false merges; one merged parquet per pilot field.
- [ ] **1.5 Quality cuts**: `photodist.data.quality` implements the flag policy in docs/DATA.md
  (SMSS flags/nimaflags/class_star, Gaia RUWE with a documented binary caveat, 2MASS ph_qual,
  CatWISE cc-style flags). AC: per-field completeness table (fraction surviving per band) in
  a generated report.
- [ ] **1.6 EDA notebook**: CMDs and color–color loci per field; band completeness vs SFD
  E(B−V); empirical check that u,v detections collapse in the high-ext field. AC: notebook
  runs top-to-bottom; 3 headline figures saved to `$PHOTODIST_DATA_DIR/pilot/figs/`.

## Phase 2 — brutus prototype (default grids; no SkyMapper bands yet)

Rationale: establish the full inference loop with bands the shipped MIST grids already
support (Gaia G/BP/RP + 2MASS/VVV-as-2MASS + WISE) + parallax, before investing in
SkyMapper grid generation.

- [ ] **2.1 Fitter wrapper**: implement `photodist.fitting.brutus_wrapper.fit_field(...)`
  around `brutus.fitting.BruteForce`: photometry/error/mask arrays, `parallax_zpcorr` +
  error in the likelihood, LOS dust prior from dustmaps, Galactic distance prior on.
  AC: fits 10^4 stars of the low-ext field end-to-end; raw posteriors (HDF5) + summary
  parquet written; runtime per star logged.
- [ ] **2.2 Summaries**: `photodist.fitting.summarize` — 16/50/84 percentiles for
  (d, A_V, R_V, T_eff, log g, [Fe/H], mass), best-fit χ²/n_bands, n_bands used,
  **multimodality flag** (posterior mass in >1 distance mode), dwarf/giant posterior
  probability. AC: output schema documented + frozen in docs/DATA.md; unit test on a
  synthetic bimodal posterior.
- [ ] **2.3 Gaia holdout (low-ext field)**: refit stars with `parallax_over_error > 10`
  *excluding* parallax from the likelihood; compare d_phot vs 1/ϖ-based distance.
  AC: fractional bias < 5%, scatter < 20% for single MS dwarfs; figures + numbers in report.
- [ ] **2.4 High-ext field vs DECaPS**: crossmatch the high-ext pilot field with the public
  DECaPS per-star catalog; compare distance and A_V star-by-star. AC: agreement
  characterized (bias/scatter vs magnitude and A_V) and written up; discrepancies triaged.

## Phase 3 — SkyMapper-native grids, u,v, and priors

- [ ] **3.1 SMSS SED grid**: **VERIFY** whether brutus's grid machinery/filter list supports
  SkyMapper uvgriz. If yes: regenerate grids including them. If no: build bolometric
  corrections from the MIST BC tables (SkyMapper is an available BC system) and extend the
  filter set (fallback: `minimint`). AC: synthetic solar-analog and K-dwarf uvgriz colors
  match empirical SMSS loci (low-ext field) to < 0.03 mag.
- [ ] **3.2 Zero-point offsets**: apply the brutus offset-estimation procedure per band on
  the low-ext field; store in `configs/offsets.yaml`. AC: post-offset residual locus shift
  < 0.01 mag per band.
- [ ] **3.3 MDF prior**: `photodist.priors.mdf` — position-dependent thin/thick/halo mixture
  (spec in docs/METHODOLOGY.md), swappable via config. AC: unit tests for limiting cases;
  prior predictive plot for the three pilot fields.
- [ ] **3.4 R_V prior**: `photodist.priors.rv` — Zhang & Green 2025 map lookup with truncated-
  normal fallback. AC: returns (mu, sigma, bounds) for any southern (l, b, d).
- [ ] **3.5 Full-band refits**: uvgriz + NIR + MIR + parallax on all three fields. AC:
  quantified Δ[Fe/H] and Δμ vs Phase 2 fits, demonstrating the u,v value-add at low/mid
  extinction and the MDF-prior dependence at high extinction (this is a paper figure).
- [ ] **3.6 Binaries**: enable secondary-mass-fraction fitting; test on one cluster with a
  visible binary sequence. AC: binary-sequence stars get smf > 0 and distances consistent
  with the cluster, not 30% low.

## Phase 4 — Validation suite (`photodist.validation`)

- [ ] **4.1 Cluster harness**: given a cluster (members from Hunt & Reffert via CDS), fit
  members and compare to the literature distance. Run on ≥ 5 southern clusters spanning
  E(B−V) ≈ 0.1–1.5 (candidate list in docs/VALIDATION.md). AC: per-cluster bias table;
  |bias| < 10% at E(B−V) ≤ 1 for MS members.
- [ ] **4.2 Spectroscopic recovery**: crossmatch APOGEE DR17 + GALAH DR4; T_eff/[Fe/H]/log g
  recovery stats split dwarf/giant. AC: metrics vs thresholds in docs/VALIDATION.md.
- [ ] **4.3 Holdout calibration**: coverage test — fraction of holdout stars whose true
  (parallax) distance lies inside the reported 68% interval. AC: coverage in [0.60, 0.75];
  if not, error-model recalibration task is opened.
- [ ] **4.4 Classification purity**: dwarf/giant confusion matrix vs spectroscopic log g.
  AC: dwarf purity > 95% after flags in the pilot fields.
- [ ] **4.5 Report generator**: one command produces a markdown/HTML validation report with
  all figures. AC: `python -m photodist.validation.report` runs from a clean checkout.

## Phase 5 — Scale-up

- [ ] **5.1 Tiled pipeline**: `photodist.pipeline.tiles` — HEALPix (nside 32/64) batches,
  resumable, parallel, provenance (git hash, config hash, grid version) in output metadata.
- [ ] **5.2 Throughput benchmark**: stars/sec/core measured; projected wall-time for the
  target footprint (E(B−V)_SFD > 0.3 southern sky) documented; go/no-go on hardware.
- [ ] **5.3 Catalog assembly + QA maps**: median distance uncertainty vs sky position, band
  completeness maps, flag statistics.

## Phase 6 — Science products

- [ ] **6.1** Value-added catalog + column documentation + DOI-ready packaging.
- [ ] **6.2** Byproduct: intermediate-latitude line-of-sight extinction profiles
  (per-star binning or brutus dust module) outside the DECaPS strip.
- [ ] **6.3** Paper figure notebook (methods paper skeleton lives in a separate repo/overleaf).
