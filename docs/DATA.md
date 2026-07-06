# DATA

Items marked **VERIFY** must be confirmed against the live service (query TAP_SCHEMA /
service docs) before first use; record the verified value here.

## 1. Catalogs

| Catalog | Role | Access | Key columns | System / notes |
|---|---|---|---|---|
| SMSS DR4 | uvgriz optical | SkyMapper TAP, public endpoint ~ `https://api.skymapper.nci.org.au/public/tap` (**VERIFY**; team-internal access also available to the maintainer). Table `dr4.master` (**VERIFY**) | `object_id, raj2000, dej2000, u/v/g/r/i/z_psf(+_err), flags, nimaflags, class_star, ngood` | AB. 10σ depths u=18.6, v=18.9; griz deeper (**VERIFY** exact DR4 depths from Onken et al. 2024). Bright/saturation limit ~9 mag |
| Gaia DR3 | parallax, PM, G/BP/RP | `astroquery.gaia`, table `gaiadr3.gaia_source` | `source_id, ra, dec, parallax(+_error), pmra, pmdec, phot_g/bp/rp_mean_mag(+flux_over_error), ruwe, astrometric_excess_noise(+_sig), phot_bp_rp_excess_factor` | Apply Lindegren zero-point (`gaiadr3-zeropoint`) → `parallax_zpcorr`. Reference epoch J2016.0 |
| VVV / VVVX | deep NIR, plane/bulge | VSA TAP `http://tap.roe.ac.uk/vsa` (**VERIFY** current tables, e.g. `VVVDR5.vvvSource` / VVVX equivalents) | `sourceID, ra, dec, jAperMag3, hAperMag3, ksAperMag3 (+errs), *ppErrBits, mergedClass` | Vega. Saturates ~Ks 11–12 → bright end from 2MASS |
| VHS | NIR outside VVV | VSA TAP, `VHSDR6.vhsSource` (**VERIFY**) | as VVV (J, Ks; H partial) | Vega |
| 2MASS PSC | bright NIR everywhere | IRSA TAP (`fp_psc`) or Astro Data Lab | `designation, ra, dec, j_m, h_m, k_m (+errs), ph_qual, cc_flg, gal_contam` | Vega. Ks 10σ ~14.3 |
| CatWISE2020 | W1, W2 | IRSA TAP `catwise_2020` (Astro Data Lab mirror also fine) | `source_name, ra, dec, w1mpro, w2mpro (+err), ab_flags, cc_flags-like, w1snr` (**VERIFY** exact flag names) | Vega. PSF ~6″ → blending flags matter in the plane |
| DECaPS per-star catalog | validation (Phase 2.4) | Harvard Dataverse release of Zucker et al. 2025 (**VERIFY** access path; map itself via `dustmaps.decaps`) | distances, reddenings, stellar params | southern plane, dec < −30°, |b| < 10° |
| Huang & Beers 2025 (SMSS DR4 params) | comparison at low ext | Zenodo 15108911 / NADC | T_eff, luminosity class, [Fe/H] | photometric-metallicity method; low-extinction regime |
| APOGEE DR17 / GALAH DR4 | spectroscopic validation | SDSS CAS / Data Central | T_eff, log g, [Fe/H] | Phase 4.2 |
| Hunt & Reffert cluster members | cluster validation | CDS/VizieR | membership prob, cluster params | Phase 4.1 |

## 2. Crossmatch spec (task 1.4)

- Backbone: Gaia DR3. Propagate Gaia positions with PM from J2016.0 to each catalog's mean
  epoch before matching (VVV/VVVX multi-epoch: use catalog mean epoch column if present).
- Default match radii (tune in 1.4, keep in `configs/bands.yaml`):
  SMSS 1.0″ · VVV/VHS 1.0″ · 2MASS 1.5″ · CatWISE 2.0″.
- Duplicate resolution: nearest neighbor, then magnitude-consistency check (reject matches
  with implausible optical−NIR colors > 5σ from the padded stellar locus); emit
  `xmatch_ambiguous` flag when ≥ 2 candidates within 1.5× radius.
- Backends behind one interface: astropy `match_to_catalog_sky` (pilot) and generated
  Q3C SQL (`q3c_join`) for the PostgreSQL scale-up path. Same output schema for both.

## 3. Quality policy (task 1.5; flags, not silent drops)

- SMSS: `flags == 0`, `nimaflags == 0` preferred; keep others with `phot_quality_smss` flag.
  Point sources: `class_star ≥ 0.9` (relax in crowded fields, record the choice).
- Gaia: keep all; flag `ruwe > 1.4` (astrometric binarity — do NOT hard-cut, binaries are
  science-relevant), flag significant `astrometric_excess_noise`.
- 2MASS: `ph_qual` in {A,B,C} per band; `cc_flg == '000'`, `gal_contam == 0`.
- CatWISE: SNR ≥ 5 in W1; blend/artifact flags clean (**VERIFY** names).
- Every star keeps `n_bands_used` and a per-band provenance code (which NIR catalog fed J/Ks).

## 4. Storage

- Format: parquet, one file per (field | HEALPix tile) per stage:
  `raw/{catalog}/{field}.parquet` → `xmatch/{field}.parquet` → `fits/{field}_summary.parquet`
  (+ `fits/{field}_posteriors.h5` for pilot fields only), all under `$PHOTODIST_DATA_DIR`.
- Column naming: `mag_<band>_<system>`, `magerr_<band>`, `provenance_<band>`.
- Fit-summary schema: frozen after task 2.2; document the final column list here.

## 5. PostgreSQL + Q3C (scale-up path)

- Loading: `COPY` from parquet-derived CSV or `pgloader`; one table per source catalog with
  `q3c_ang2ipix(ra, dec)` index: `CREATE INDEX ON t (q3c_ang2ipix(ra, dec)); CLUSTER ...;`
- Match template: `q3c_join(g.ra_epoch, g.dec_epoch, c.ra, c.dec, radius_deg)` with the
  epoch-propagated Gaia coordinates stored as columns.
- Credentials via `.env` (never committed); see `.env.example`.

## 6. ADQL snippets (starting points)

SMSS cone (**VERIFY** table/columns first):
```sql
SELECT object_id, raj2000, dej2000, u_psf, e_u_psf, v_psf, e_v_psf,
       g_psf, e_g_psf, r_psf, e_r_psf, i_psf, e_i_psf, z_psf, e_z_psf,
       flags, nimaflags, class_star
FROM dr4.master
WHERE 1 = CONTAINS(POINT('ICRS', raj2000, dej2000),
                   CIRCLE('ICRS', :ra_deg, :dec_deg, :radius_deg))
```

Gaia cone:
```sql
SELECT source_id, ra, dec, parallax, parallax_error, pmra, pmdec,
       phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag,
       ruwe, astrometric_excess_noise, astrometric_excess_noise_sig,
       nu_eff_used_in_astrometry, pseudocolour, ecl_lat, astrometric_params_solved
FROM gaiadr3.gaia_source
WHERE 1 = CONTAINS(POINT('ICRS', ra, dec),
                   CIRCLE('ICRS', :ra_deg, :dec_deg, :radius_deg))
```
(the last four columns feed the Lindegren zero-point correction)
