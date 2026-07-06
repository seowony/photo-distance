# VALIDATION

## Datasets

1. **Gaia holdout** (all pilot fields): stars with `parallax_over_error > 10`, refit with
   the parallax term removed. Ground truth: geometric distance from `parallax_zpcorr`.
2. **Open clusters** (Hunt & Reffert membership via CDS): ≥ 5 southern clusters spanning
   E(B−V) ≈ 0.1–1.5. Candidates to confirm (membership quality, SMSS coverage, E(B−V)):
   Blanco 1 / NGC 2516 (low ext), NGC 6231, NGC 4755, IC 2944 (mid), Trumpler 14/16
   region and one embedded Carina-arm cluster (high, differential extinction stress test).
   Finalize the list in task 4.1.
3. **Spectroscopy**: APOGEE DR17 (southern plane dwarfs+giants), GALAH DR4 (mostly |b|>10).
4. **External catalogs**: DECaPS per-star catalog (high-ext field), Huang & Beers 2025
   (low-ext [Fe/H]/T_eff), StarHorse/SHBoost where overlapping.
5. **Red clump** stars in the same fields as an independent standard-candle cross-check
   of the extinction solution (not of MS distances directly).

## Metrics and pass thresholds (initial; revisit after Phase 2)

| Metric | Definition | Threshold |
|---|---|---|
| Distance bias | median (d_phot − d_plx)/d_plx, single-MS holdout | \|bias\| < 5% (low ext), < 10% (clusters, E(B−V) ≤ 1) |
| Distance scatter | robust σ of the same | < 20% |
| 68% coverage | fraction of holdout truths inside reported 16–84 interval | 0.60–0.75 |
| T_eff RMS | vs spectroscopy, dwarfs | < 150 K |
| [Fe/H] RMS | vs spectroscopy, dwarfs with u,v | < 0.25 dex |
| [Fe/H] prior sensitivity | Δμ between MDF-prior variants at E(B−V) ≥ 0.5 | reported per spectral-type bin (no threshold; paper figure) |
| Dwarf purity | vs spectroscopic log g > 4.0, after flags | > 95% |

## Reporting

`python -m photodist.validation.report` regenerates the full validation report
(markdown + figures) from cached fit outputs; the report is versioned with the config
hash and grid version so numbers in the paper are reproducible.
