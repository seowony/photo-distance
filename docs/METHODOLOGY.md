# METHODOLOGY

## 1. Problem and regime

Classical photometric parallax (deredden with a 2D map → apply M(color) relation, e.g.
Ivezić et al. 2008; Jurić et al. 2008) fails at E(B−V) ≳ 0.3 for three reasons:
1. 2D maps give the *total* column, not the column in front of the star.
2. In optical color space the reddening vector is nearly parallel to the MS locus, so
   T_eff and A_V are degenerate: a red star may be a nearby late-type or a reddened
   distant early-type.
3. Metallicity shifts M_abs by ~0.5–1 mag/dex for FGK dwarfs; dereddened colors alone
   cannot separate it from T_eff at moderate S/N.

The degeneracies break when the wavelength baseline is wide:
- NIR/MIR anchor the luminosity: A_Ks ≈ 0.11 A_V, so Ks-band magnitudes are nearly
  extinction-free distance indicators once the type is known.
- Optical−NIR colors then measure the extinction; the RJCE idea (H−W2 ≈ const across
  spectral types; Majewski et al. 2011) is the limiting case.
- SkyMapper u,v (Balmer jump / Ca II HK region) measure [Fe/H] and log g when detected
  (Casagrande et al. 2019; Huang & Beers 2025).

Therefore: fit everything simultaneously, per star.

## 2. Statistical model

Per star, parameters θ = (M_ini, EEP or age, [Fe/H]) plus (μ, A_V, R_V), optionally the
secondary mass fraction `smf` for unresolved binaries.

Likelihood:
- Photometric: Gaussian in flux/mag per band b:
  m_b^pred(θ, A_V, R_V) = M_b(θ) + μ + A_b(θ, A_V, R_V),
  where A_b comes from integrating the extinction curve over the bandpass against the
  stellar SED — A_b/A_V depends on T_eff and on A_V (broadband curvature). Missing bands
  are masked, never imputed.
- Astrometric: Gaussian in parallax, ϖ_pred = 10^{−(μ+5)/5 + 1} ["] vs Gaia
  `parallax_zpcorr` and its error. Including this term makes the estimator transition
  smoothly from parallax-dominated (nearby/bright) to photometry-dominated (distant/faint).

Inference engine: `brutus` — brute-force scan over a precomputed stellar grid; for each
grid point, (μ, A_V[, R_V]) are optimized/marginalized cheaply; posteriors are then
weighted by priors. This is robust to the multimodality that MCMC handles poorly, which
matters here because dwarf/giant and reddened/unreddened modes are real.

## 3. Priors

| Quantity | Prior | Source / notes |
|---|---|---|
| Distance / position | Galactic number-density model (thin+thick disk, halo, bulge off by default) | brutus built-in; keep parameters in config |
| IMF / stellar params | brutus default (Kroupa-like) over MIST v1.2 with empirical cluster calibration | Speagle et al. 2025 |
| [Fe/H] | Position-dependent MDF mixture: thin disk N(−0.05 + ∇[Fe/H]·(R−R₀), 0.20) with ∇[Fe/H] ≈ −0.06 dex/kpc; thick disk N(−0.5, 0.25); halo N(−1.5, 0.5); weights f(R, z) | **Mandatory** where u,v are missing; module `photodist.priors.mdf`; parameters in config, defaults to be tuned in task 3.3 |
| A_V along LOS | 3D dust maps as priors: Edenhofer et al. 2024 (d ≤ 1.25 kpc), DECaPS (southern plane), Bayestar19 (dec > −30°); SFD as an upper-bound envelope elsewhere. Broad floor so the fit can override the map. | `dustmaps`; prior only — never deredden data |
| R_V | Zhang & Green 2025 map value with its uncertainty; fallback N(3.1, 0.3) truncated to [2.2, 5.5] | `photodist.priors.rv` |
| Binarity | smf ∈ [0, 1], prior weight for binary fraction ~0.4 (FGK) | brutus `smf` |

## 4. Outputs and flags (schema frozen in docs/DATA.md after task 2.2)

Per star: percentiles (16/50/84) of d, μ, A_V, R_V, T_eff, log g, [Fe/H], M_ini;
best-fit χ² and n_bands; P(dwarf) from posterior log g; **multimodality flag** = posterior
distance mass split across modes separated by > 0.5 dex; provenance (grid version, config
hash, NIR source catalog per star).

## 5. MS selection

Applied as flags, not hard cuts, so the catalog stays reusable:
1. Reduced proper motion H_G = G + 5 log₁₀(μ_pm["/yr]) + 5 as a cheap dwarf/giant prior check.
2. Gaia parallax always in the likelihood — even σ_ϖ/ϖ ~ 50% strongly disfavors the
   giant solution for apparent dwarfs.
3. Posterior P(log g > 4.0) as the primary classifier; publish it rather than a binary label.
4. u,v-based gravity sensitivity where available (bright/low-ext subset) as an external check.

## 6. Failure modes → mitigations

| Failure | Effect | Mitigation |
|---|---|---|
| Dwarf/giant misclassification | ~10× distance error | parallax in likelihood, RPM flag, multimodality flag, P(dwarf) published |
| Unresolved binaries | up to −30% distance bias | smf parameter; validate on cluster binary sequence (task 3.6) |
| [Fe/H] unconstrained at high E(B−V) | 0.2–0.3 mag μ systematic for K dwarfs | MDF prior; quantify via prior-sensitivity refits (task 3.5) |
| Wrong R_V in dense clouds | A_V and distance bias | R_V free + ZG25 prior |
| Crowding in the plane (SMSS resolution) | photometric bias | compare with DECaPS photometry in overlap; flag by neighbor density |
| Grid/data zero-point offsets | color-dependent distance bias | per-band offsets calibrated on low-ext field (task 3.2) |
| Saturated bright end | wrong fluxes | per-catalog bright limits in configs/bands.yaml |

## 7. brutus vs custom code

From brutus: grid scan engine, MIST grids + empirical calibration, Galactic priors,
dust/parallax likelihood plumbing, offset estimation, smf.
Custom (this repo): SkyMapper-band grids (3.1), position-dependent MDF prior (3.3),
R_V map prior (3.4), crossmatch + quality layer, summaries/flags, validation suite,
tiled scale-up pipeline. All brutus calls stay inside `photodist/fitting/brutus_wrapper.py`.
