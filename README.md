# photodist

Bayesian photometric distances for southern main-sequence stars in **high-extinction
regions (E(B−V) ≥ 0.5)**, beyond Gaia's parallax horizon.

Per-star simultaneous inference of (distance, A_V, R_V, T_eff, log g, [Fe/H], mass) from
**SkyMapper DR4 (uvgriz) + Gaia DR3 (parallax in the likelihood) + VVV/VHS/2MASS + CatWISE**,
using [`brutus`](https://github.com/joshspeagle/brutus) as the fitting engine.

## Quickstart

```bash
cp .env.example .env       # set PHOTODIST_DATA_DIR (and DB creds if using Q3C backend)
make setup                 # venv + editable install with [dev,db]
make test && make lint
make assets                # download brutus grids + dust maps (large; outside the repo)
```

## Where things are

- `CLAUDE.md` — project context, design decisions, conventions (start here).
- `docs/PLAN.md` — the phased task queue with acceptance criteria (source of truth).
- `docs/METHODOLOGY.md`, `docs/DATA.md`, `docs/VALIDATION.md`, `docs/REFERENCES.md`.

## Suggested first Claude Code session

> Read CLAUDE.md and docs/PLAN.md, docs/METHODOLOGY.md, docs/DATA.md. Then execute
> Phase 0 (tasks 0.1–0.4) end-to-end. Do not start Phase 1 until `make test` and
> `make lint` pass and the asset manifest is verified.
