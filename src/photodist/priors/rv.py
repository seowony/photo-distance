"""R_V prior (Phase 3, task 3.4).

Primary: Zhang & Green 2025 R_V map lookup at (l, b, distance).
Fallback (map unavailable / low confidence): truncated normal N(3.1, 0.3) on [2.2, 5.5].

Interface:
    rv_prior(l_deg, b_deg, d_kpc) -> (mu, sigma, lo, hi)
"""


def rv_prior(l_deg, b_deg, d_kpc):
    raise NotImplementedError("Phase 3, task 3.4 - see docs/PLAN.md")
