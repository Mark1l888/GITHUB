"""
dgp_ac.py — Canonical Data Generating Processes for HYBRID 3.0 Phase AC
(Statistical Remediation & Positive Edge Detection Validation, 2026-11-23).

ALL processes are SYNTHETIC. No market data is used.

Canonical namespace: AC-N* (negative controls, null beta1=0) and AC-P*
(positive controls, alternative beta1!=0). Phase AB identifiers (D1-D7) are
NOT reused.

Each DGP generator has signature:
    dgp_*(n, R, beta1=0.0, ..., seed=None) -> (y, X)
    y : (R, n) float array
    X : (R, n, 2) float array, column 0 = intercept, column 1 = slope predictor

RNG architecture (Phase AC):
- Each DGP derives a deterministic per-DGP seed and builds exactly ONE
  numpy Generator via np.random.default_rng(int(seed)) in _make_rng().
- There is no SeedSequence hierarchy in this module (contrary to an earlier
  docstring); the seed is (base_seed * 1000003 + tag) mod (2^31 - 1).
- Python built-in hash() is PROHIBITED for seed creation.

Per-DGP seeds derived deterministically:
    seed = (base_seed * 1000003 + tag) mod (2^31 - 1)
"""

from __future__ import annotations

import math
import numpy as np

from ac11_common import (
    MODULUS, SEED_MULTIPLIER,
    ProtectedSeedError,
    derive_dgp_seed,
    validate_derived_seed_not_protected,
    validate_seed_not_protected,
    validate_seed_derivation_inputs,
)


# ---------------------------------------------------------------------------
# RNG helpers (Stage 6, F-02 protected seed boundary).
#
# Every RNG constructor passes through _make_rng(), which validates the seed
# against protected values BEFORE any numpy RNG is constructed.
# ---------------------------------------------------------------------------

# Stage 7: derive_dgp_seed has exactly ONE owner, ac11_common. The Stage 6
# ImportError was caused by a duplicate definition here plus a runner import
# from the wrong module. The canonical implementation is imported above.


def _make_rng(seed, context: str = "_make_rng"):
    """Create an independent default_rng from a required seed.

    F-02: The seed is validated against protected governance values BEFORE
    any numpy RNG is constructed. Protected seeds, string/numeric aliases,
    modulo-equivalent aliases, and derived protected seeds are all rejected
    before np.random.default_rng() is called.

    seed is mandatory (DEFECT-009). An unseeded RNG (seed=None) was a latent
    reproducibility risk: any DGP called without a seed would produce
    non-deterministic data. Callers must always pass an explicit integer seed.
    """
    validate_seed_not_protected(seed, context=context)
    return np.random.default_rng(int(seed))


def _ar1_vectorized(n, R, rho, innov, init_draws):
    """AR(1): x_t = rho * x_{t-1} + innov_t.  x : (R, n).

    innov and init_draws are pre-drawn by the caller from the data-generation
    RNG stream, so no internal RNG is needed (DEFECT-010: removed the unused
    unseeded _make_rng(seed=None) call that was a latent non-determinism risk).
    """
    x = np.empty((R, n))
    x[:, 0] = init_draws
    for t in range(1, n):
        x[:, t] = rho * x[:, t - 1] + innov[:, t]
    return x


def _make_X(n, R, x):
    """x : (R, n) -> X : (R, n, 2) with intercept in col 0."""
    X = np.empty((R, n, 2))
    X[:, :, 0] = 1.0
    X[:, :, 1] = x
    return X


def _t5_unit_variance(shape, seed=None):
    """Student-t df=5 innovations scaled to unit variance."""
    rng = _make_rng(seed)
    z = rng.standard_t(df=5.0, size=shape)
    # Var(t_5) = 5/(5-2) = 5/3; scale by sqrt(3/5) for unit variance.
    return z * np.sqrt(3.0 / 5.0)


# ===========================================================================
# Negative controls — true null (beta1 = 0)
# ===========================================================================

def dgp_AC_N1_iid(n, R, beta1=0.0, beta0=0.0, sigma=1.0, seed=None):
    """AC-N1: IID null.
    x ~ iid N(0,1); eps ~ iid N(0,1); independent.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    eps = rng.standard_normal((R, n)) * sigma
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N2_ar1_errors(n, R, beta1=0.0, beta0=0.0, rho=0.5, sigma=1.0, seed=None):
    """AC-N2: AR(1) errors, rho=0.5.
    x ~ iid N(0,1); eps ~ AR(1) rho, stationary unit unconditional variance.
    eps_t = rho*eps_{t-1} + sigma*sqrt(1-rho^2)*z_t.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    sd_innov = sigma * np.sqrt(max(1e-12, 1.0 - rho ** 2))
    innov_e = rng.standard_normal((R, n))
    init = rng.standard_normal(R) * sigma / np.sqrt(max(1e-12, 1.0 - rho ** 2))
    eps = _ar1_vectorized(n, R, rho, innov_e * sd_innov, init)
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N3_persistent_x(n, R, beta1=0.0, beta0=0.0, rho_x=0.9, seed=None):
    """AC-N3: Persistent regressor.
    x = AR(1) rho_x=0.9; eps ~ iid N(0,1) independent of x.
    """
    rng = _make_rng(seed)
    innov = rng.standard_normal((R, n))
    sd_innov = np.sqrt(max(1e-12, 1.0 - rho_x ** 2))
    init = rng.standard_normal(R)
    x = _ar1_vectorized(n, R, rho_x, innov * sd_innov, init)
    eps = rng.standard_normal((R, n))
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N4_hetero_time(n, R, beta1=0.0, beta0=0.0, seed=None):
    """AC-N4: Heteroskedasticity, sigma(t) = 0.5 + t/n (linear trend).
    x ~ iid N(0,1); eps_t = sigma(t) * z_t.
    NOTE: sigma(t) = 0.5 + t/n is a FRESH canonical specification for Phase AC.
    It is NOT a recovery of UNRECOVERABLE Phase AB D4.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    t_idx = np.arange(n)[None, :]
    sigma_t = 0.5 + t_idx / max(n - 1, 1)
    eps = rng.standard_normal((R, n)) * sigma_t
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N5_x_dependent_variance(n, R, beta1=0.0, beta0=0.0, seed=None):
    """AC-N5: Variance dependent on x.
    x ~ iid N(0,1); eps_t = sigma_t * z_t, sigma_t = 0.5 + 0.5*|x_t|.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    sigma_t = 0.5 + 0.5 * np.abs(x)
    eps = rng.standard_normal((R, n)) * sigma_t
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N6_ar1_plus_hetero(n, R, beta1=0.0, beta0=0.0, rho=0.4, seed=None):
    """AC-N6: AR(1) errors + x-linked heteroskedasticity.
    x ~ iid N(0,1); eps_t = rho*eps_{t-1} + sd_innov*sigma_t*z_t,
    sigma_t = 0.5 + |x_t|.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    sigma_t = 0.5 + np.abs(x)
    sd_innov = np.sqrt(max(1e-12, 1.0 - rho ** 2))
    innov_e = rng.standard_normal((R, n))
    init = rng.standard_normal(R) * sigma_t[:, 0]
    eps = np.empty((R, n))
    eps[:, 0] = init
    for t in range(1, n):
        eps[:, t] = rho * eps[:, t - 1] + sd_innov * sigma_t[:, t] * innov_e[:, t]
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N7_near_unit_root(n, R, beta1=0.0, beta0=0.0, rho_x=0.98, seed=None):
    """AC-N7: Near-unit-root persistent regressor, rho_x=0.98.
    x = AR(1) rho_x=0.98; eps ~ iid N(0,1).
    """
    rng = _make_rng(seed)
    innov = rng.standard_normal((R, n))
    sd_innov = np.sqrt(max(1e-12, 1.0 - rho_x ** 2))
    init = rng.standard_normal(R)
    x = _ar1_vectorized(n, R, rho_x, innov * sd_innov, init)
    eps = rng.standard_normal((R, n))
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N8_heavy_tails(n, R, beta1=0.0, beta0=0.0, df=5.0, seed=None):
    """AC-N8: Heavy-tailed errors, Student-t df=5 scaled to unit variance.
    x ~ iid N(0,1); eps ~ t(df=5) scaled to unit variance.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    z = rng.standard_t(df=5.0, size=(R, n))
    eps = z * np.sqrt(3.0 / 5.0)
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N9_structural_break(n, R, beta1=0.0, beta0=0.0, delta=1.0, seed=None):
    """AC-N9: Structural break (mean shift delta at n/2).
    x ~ iid N(0,1); eps ~ iid N(0,1) + delta * 1{t > n/2}.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    eps = rng.standard_normal((R, n))
    shift = np.zeros(n)
    shift[n // 2:] = delta
    eps = eps + shift[None, :]
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_N10_overlapping(n, R, beta1=0.0, beta0=0.0, H=5, seed=None):
    """AC-N10: Overlapping observations, H=5.
    x ~ iid N(0,1); errors = MA(H-1) from H-average of iid innovations.
    y_ma[t] = mean(z[t:t+H]), demeaned.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    z = rng.standard_normal((R, n + H - 1))
    y_ma = np.zeros((R, n))
    for j in range(H):
        y_ma += z[:, j:j + n] / H
    y_ma = y_ma - y_ma.mean(axis=1, keepdims=True)
    y = beta0 + beta1 * x + y_ma
    return y, _make_X(n, R, x)


def dgp_AC_N11_dependent_hypotheses(n, R, beta1=0.0, beta0=0.0, seed=None):
    """AC-N11: Dependence between hypotheses (shared x across 2 hypotheses).
    Generates y_A and y_B sharing the same x; errors independent.
    Returns y with shape (R, 2*n): first n columns = hypothesis A,
    next n columns = hypothesis B. X repeats x for both blocks.
    Used to test multiple-testing under correlated test statistics.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    eps_A = rng.standard_normal((R, n))
    eps_B = rng.standard_normal((R, n))
    y_A = beta0 + beta1 * x + eps_A
    y_B = beta0 + beta1 * x + eps_B
    y = np.concatenate([y_A, y_B], axis=1)  # (R, 2n)
    X = np.empty((R, 2 * n, 2))
    X[:, :, 0] = 1.0
    X[:, :, 1] = np.concatenate([x, x], axis=1)
    return y, X


def dgp_AC_N12_combination(n, R, beta1=0.0, beta0=0.0, rho_x=0.5, rho=0.3, df=5.0, seed=None):
    """AC-N12: Combination: AR(1) x + AR(1) hetero + heavy-tailed innovations.
    x_t = rho_x*x_{t-1} + sd_x*z_t
    eps_t = rho*eps_{t-1} + sd_innov*sigma_t*w_t, sigma_t = 0.5+0.5*|x_t|,
    w_t ~ t(df=5) scaled to unit variance.
    """
    rng = _make_rng(seed)
    innov_x = rng.standard_normal((R, n))
    sd_x = np.sqrt(max(1e-12, 1.0 - rho_x ** 2))
    init_x = rng.standard_normal(R)
    x = _ar1_vectorized(n, R, rho_x, innov_x * sd_x, init_x)
    sigma_t = 0.5 + 0.5 * np.abs(x)
    sd_innov = np.sqrt(max(1e-12, 1.0 - rho ** 2))
    w = rng.standard_t(df=5.0, size=(R, n)) * np.sqrt(3.0 / 5.0)
    innov_e = sd_innov * sigma_t * w
    init_e = rng.standard_normal(R) * sigma_t[:, 0]
    eps = np.empty((R, n))
    eps[:, 0] = init_e
    for t in range(1, n):
        eps[:, t] = rho * eps[:, t - 1] + innov_e[:, t]
    y = beta0 + beta1 * x + eps
    return y, _make_X(n, R, x)


# Registry of negative-control DGPs (beta1 = 0).
NEGATIVE_CONTROL_DGPS = {
    "AC-N1":  dict(func=dgp_AC_N1_iid,                          kwargs={}),
    "AC-N2":  dict(func=dgp_AC_N2_ar1_errors,                   kwargs={"rho": 0.5}),
    "AC-N3":  dict(func=dgp_AC_N3_persistent_x,                 kwargs={"rho_x": 0.9}),
    "AC-N4":  dict(func=dgp_AC_N4_hetero_time,                  kwargs={}),
    "AC-N5":  dict(func=dgp_AC_N5_x_dependent_variance,         kwargs={}),
    "AC-N6":  dict(func=dgp_AC_N6_ar1_plus_hetero,              kwargs={"rho": 0.4}),
    "AC-N7":  dict(func=dgp_AC_N7_near_unit_root,               kwargs={"rho_x": 0.98}),
    "AC-N8":  dict(func=dgp_AC_N8_heavy_tails,                  kwargs={"df": 5.0}),
    "AC-N9":  dict(func=dgp_AC_N9_structural_break,             kwargs={"delta": 1.0}),
    "AC-N10": dict(func=dgp_AC_N10_overlapping,                 kwargs={"H": 5}),
    "AC-N11": dict(func=dgp_AC_N11_dependent_hypotheses,        kwargs={}),
    "AC-N12": dict(func=dgp_AC_N12_combination,                 kwargs={"rho_x": 0.5, "rho": 0.3, "df": 5.0}),
}


# ===========================================================================
# Positive controls — true alternative (beta1 != 0)
# ===========================================================================

def dgp_AC_P1_iid(n, R, beta1=0.20, beta0=0.0, sigma=1.0, seed=None):
    """AC-P1: IID alternative. y = beta1*x + eps, x~nid, eps~iid."""
    return dgp_AC_N1_iid(n, R, beta1=beta1, beta0=beta0, sigma=sigma, seed=seed)


def dgp_AC_P2_ar1_errors(n, R, beta1=0.20, beta0=0.0, rho=0.5, sigma=1.0, seed=None):
    """AC-P2: AR(1) errors alternative."""
    return dgp_AC_N2_ar1_errors(n, R, beta1=beta1, beta0=beta0, rho=rho, sigma=sigma, seed=seed)


def dgp_AC_P3_persistent_x(n, R, beta1=0.20, beta0=0.0, rho_x=0.9, seed=None):
    """AC-P3: Persistent regressor alternative."""
    return dgp_AC_N3_persistent_x(n, R, beta1=beta1, beta0=beta0, rho_x=rho_x, seed=seed)


def dgp_AC_P4_hetero_time(n, R, beta1=0.20, beta0=0.0, seed=None):
    """AC-P4: Time-varying heteroskedasticity alternative."""
    return dgp_AC_N4_hetero_time(n, R, beta1=beta1, beta0=beta0, seed=seed)


def dgp_AC_P5_x_dependent_variance(n, R, beta1=0.20, beta0=0.0, seed=None):
    """AC-P5: x-dependent variance alternative."""
    return dgp_AC_N5_x_dependent_variance(n, R, beta1=beta1, beta0=beta0, seed=seed)


def dgp_AC_P6_heavy_tails(n, R, beta1=0.20, beta0=0.0, df=5.0, seed=None):
    """AC-P6: Heavy-tailed errors alternative."""
    return dgp_AC_N8_heavy_tails(n, R, beta1=beta1, beta0=beta0, df=df, seed=seed)


def dgp_AC_P7_structural_break(n, R, beta1=0.20, beta0=0.0, delta=1.0, seed=None):
    """AC-P7: Structural break alternative."""
    return dgp_AC_N9_structural_break(n, R, beta1=beta1, beta0=beta0, delta=delta, seed=seed)


def dgp_AC_P8_overlapping(n, R, beta1=0.20, beta0=0.0, H=5, seed=None):
    """AC-P8: Overlapping observations alternative."""
    return dgp_AC_N10_overlapping(n, R, beta1=beta1, beta0=beta0, H=H, seed=seed)


def dgp_AC_P9_regime_effect(n, R, beta1=0.20, beta0=0.0, beta_weak=0.10,
                            beta_strong=0.40, seed=None):
    """AC-P9: Regime-dependent effect.
    beta1(t) = beta_weak for t <= n/2, beta_strong for t > n/2.
    """
    rng = _make_rng(seed)
    x = rng.standard_normal((R, n))
    eps = rng.standard_normal((R, n))
    beta_t = np.full(n, beta_weak)
    beta_t[n // 2:] = beta_strong
    y = beta0 + beta_t[None, :] * x + eps
    return y, _make_X(n, R, x)


def dgp_AC_P10_combination(n, R, beta1=0.20, beta0=0.0, rho_x=0.5, rho=0.3, df=5.0, seed=None):
    """AC-P10: Combination AR(1) + x-hetero alternative."""
    return dgp_AC_N12_combination(n, R, beta1=beta1, beta0=beta0,
                                  rho_x=rho_x, rho=rho, df=df, seed=seed)


# Registry of positive-control DGPs (beta1 != 0).
POSITIVE_CONTROL_DGPS = {
    "AC-P1":  dict(func=dgp_AC_P1_iid,                          kwargs={}),
    "AC-P2":  dict(func=dgp_AC_P2_ar1_errors,                   kwargs={"rho": 0.5}),
    "AC-P3":  dict(func=dgp_AC_P3_persistent_x,                 kwargs={"rho_x": 0.9}),
    "AC-P4":  dict(func=dgp_AC_P4_hetero_time,                  kwargs={}),
    "AC-P5":  dict(func=dgp_AC_P5_x_dependent_variance,         kwargs={}),
    "AC-P6":  dict(func=dgp_AC_P6_heavy_tails,                  kwargs={"df": 5.0}),
    "AC-P7":  dict(func=dgp_AC_P7_structural_break,             kwargs={"delta": 1.0}),
    "AC-P8":  dict(func=dgp_AC_P8_overlapping,                  kwargs={"H": 5}),
    "AC-P9":  dict(func=dgp_AC_P9_regime_effect,                kwargs={"beta_weak": 0.10, "beta_strong": 0.40}),
    "AC-P10": dict(func=dgp_AC_P10_combination,                 kwargs={"rho_x": 0.5, "rho": 0.3, "df": 5.0}),
}

# Effect sizes (preregistered): weak=0.10, medium=0.20, strong=0.40.
POSITIVE_EFFECT_SIZES = [0.10, 0.20, 0.40]


def list_all_dgps():
    """Return dict of all DGP IDs -> (kind, func, kwargs)."""
    out = {}
    for d, spec in NEGATIVE_CONTROL_DGPS.items():
        out[d] = ("negative", spec["func"], spec["kwargs"])
    for d, spec in POSITIVE_CONTROL_DGPS.items():
        out[d] = ("positive", spec["func"], spec["kwargs"])
    return out


def dgp_identity_summary():
    """Return a human-readable summary of all canonical DGPs for the record."""
    lines = []
    lines.append("CANONICAL DGP REGISTRY — HYBRID 3.0 Phase AC (2026-11-23)")
    lines.append("Namespace: AC-N* (negative/null) and AC-P* (positive/alternative)")
    lines.append("Phase AB identifiers D1-D7 are NOT reused.")
    lines.append("")
    lines.append("Negative controls (true null, beta1 = 0):")
    for dgp_id in sorted(NEGATIVE_CONTROL_DGPS.keys()):
        spec = NEGATIVE_CONTROL_DGPS[dgp_id]
        lines.append(f"  {dgp_id}: {spec['func'].__name__} kwargs={spec['kwargs']}")
    lines.append("")
    lines.append("Positive controls (true alternative, beta1 != 0):")
    for dgp_id in sorted(POSITIVE_CONTROL_DGPS.keys()):
        spec = POSITIVE_CONTROL_DGPS[dgp_id]
        lines.append(f"  {dgp_id}: {spec['func'].__name__} kwargs={spec['kwargs']}")
    lines.append("")
    lines.append(f"Effect sizes: {POSITIVE_EFFECT_SIZES}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(dgp_identity_summary())
