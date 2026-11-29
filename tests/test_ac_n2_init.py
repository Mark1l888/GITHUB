"""
Regression tests for AC-11 AC-N2 stationary AR(1) initialization fix (RC4).

Verifies that the stationary AR(1) initial draw eps_0 has standard deviation
sigma (consistent with innovation SD sigma*sqrt(1-rho^2)) and that the old
over-dispersing multiplier 1 / sqrt(1-rho^2) is gone.

No simulations are run beyond a small numerical consistency check; no
confirmatory Monte Carlo is executed.
"""
import sys
import os
import inspect

import numpy as np

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import dgp_ac  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# 1. Source-level: the 1/sqrt(1-rho^2) multiplier on init is removed
# ------------------------------------------------------------------
def test_ac_n2_init_no_overdispersion_multiplier():
    """dgp_AC_N2_ar1_errors must not scale init by 1/sqrt(1-rho^2)."""
    src = inspect.getsource(dgp_ac.dgp_AC_N2_ar1_errors)
    check("AC-N2: no 'sigma / np.sqrt(1-rho^2)' init multiplier",
          "sigma / np.sqrt" not in src and "sigma / np.sqrt(max" not in src,
          f"(snippet contains 'sigma / np.sqrt': {'sigma / np.sqrt' in src})")
    check("AC-N2: init = rng.standard_normal(R) * sigma present",
          "init = rng.standard_normal(R) * sigma" in src,
          "(stationary initialization consistent with innovation SD)")


# ------------------------------------------------------------------
# 2. Numerical: stationary AR(1) unconditional SD == sigma
# ------------------------------------------------------------------
def test_ac_n2_stationary_unconditional_sd_equals_sigma():
    """For stationary AR(1) eps_t = rho eps_{t-1} + sigma*sqrt(1-rho^2) z_t,
    Var(eps) = sigma^2, so eps_0 must be drawn with SD sigma."""
    n, R, rho, sigma = 400, 3000, 0.5, 2.0
    y, X = dgp_ac.dgp_AC_N2_ar1_errors(n, R, rho=rho, sigma=sigma, seed=20240101)
    # beta1 == 0 => y == eps
    eps = y
    init_sd = float(np.std(eps[:, 0], ddof=1))
    uncond_sd = float(np.std(eps, ddof=1))
    check(f"AC-N2: init SD ~ sigma={sigma} (got {init_sd:.4f})",
          abs(init_sd - sigma) < 0.05,
          f"(init_sd={init_sd:.4f})")
    check(f"AC-N2: unconditional SD ~ sigma={sigma} (got {uncond_sd:.4f})",
          abs(uncond_sd - sigma) < 0.03,
          f"(uncond_sd={uncond_sd:.4f})")


# ------------------------------------------------------------------
# 3. _ar1_vectorized has no seed parameter (pre-drawn innov/init)
# ------------------------------------------------------------------
def test_ar1_vectorized_no_seed_param():
    """_ar1_vectorized must not accept/use a seed (DEFECT-010)."""
    sig = inspect.signature(dgp_ac._ar1_vectorized)
    params = list(sig.parameters.keys())
    check("_ar1_vectorized: no 'seed' parameter", "seed" not in params,
          f"(params={params})")
    innov = np.random.default_rng(1).standard_normal((3, 10))
    init = np.random.default_rng(2).standard_normal(3)
    x = dgp_ac._ar1_vectorized(10, 3, 0.5, innov, init)
    check("_ar1_vectorized: works without seed", x.shape == (3, 10),
          f"(shape={x.shape})")


if __name__ == "__main__":
    test_ac_n2_init_no_overdispersion_multiplier()
    test_ac_n2_stationary_unconditional_sd_equals_sigma()
    test_ar1_vectorized_no_seed_param()

    print()
    if FAILURES:
        print(f"AC-N2 INIT TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL AC-N2 INIT TESTS PASSED")
        sys.exit(0)
