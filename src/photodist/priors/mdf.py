"""Position-dependent metallicity prior (Phase 3, task 3.3).

Mandatory at E(B-V) >= 0.5 where u,v drop out (see CLAUDE.md).

Default spec (docs/METHODOLOGY.md sec. 3; all numbers config-overridable):
  thin disk : N(-0.05 + grad*(R - R0), 0.20), grad ~ -0.06 dex/kpc, R0 = 8.2 kpc
  thick disk: N(-0.50, 0.25)
  halo      : N(-1.50, 0.50)
  mixture weights f(R, z) from the same density model used in the distance prior
  (keep consistent with the brutus Galactic prior parameters).

Interface:
    lnprior_feh(feh_grid, R_kpc, z_kpc, params) -> ln p, normalized over feh_grid

Deliverables also include a prior-predictive plot per pilot field, and a
"prior-sensitivity" variant set used by task 3.5.
"""


def lnprior_feh(feh_grid, R_kpc, z_kpc, params=None):
    raise NotImplementedError("Phase 3, task 3.3 - see docs/PLAN.md")
