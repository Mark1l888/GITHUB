"""
AC11 — C06 Sandwich Defect: Development Correction — Independent Test Suite.

GOVERNANCE COMPLIANCE
---------------------
- Reads the DEVELOPMENT (corrected) copy only; frozen production source is
  NOT imported and NOT modified.
- Does NOT modify any frozen source, preregistration, or governance artifact.
- Does NOT run Monte Carlo / Validation A-B / confirmatory experiments.
- Does NOT generate or reserve seeds.  Fully deterministic fixed fixtures.
- No absolute machine-specific paths (package-relative import only).
- Compares the development implementation against an INDEPENDENT reference
  derived from the score function by first principles; the reference never
  calls or duplicates the development HAC helper.

DESIGN
------
k=2 regressors [1, x], fixed non-random x, u, sigma2, df.
Fixtures include a case where the lag cross-product Gamma_l is demonstrably
NON-symmetric (a symmetric Gamma_l fixture would be insufficient).

Each test names the development function it exercises and the defect it
detects.  The old (pre-correction) HAC formula is reproduced in the test
only to demonstrate the regression (it fails the corrected checks).
"""
import json
import sys
from pathlib import Path

# Package-relative import of the development copy (no absolute D:\ paths).
_DEV_DIR = Path(__file__).resolve().parent
if str(_DEV_DIR) not in sys.path:
    sys.path.insert(0, str(_DEV_DIR))

import numpy as np
import c06_feasible_variants_dev_corrected as DEV

np.set_printoptions(precision=12, suppress=True, linewidth=180)

TOL = 1e-9
PASS_COUNT = 0
FAIL_COUNT = 0
FAILURES = []
DEFECT_CONFIRMED = 0  # checks that correctly show the OLD formula is defective


# ---------------------------------------------------------------------------
# Reporting helpers
# ---------------------------------------------------------------------------
def check(name, actual, expected, tol=TOL):
    """PASS when actual matches expected (within tol)."""
    global PASS_COUNT, FAIL_COUNT
    actual = np.atleast_1d(np.asarray(actual, dtype=float))
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    ok = bool(np.allclose(actual, expected, rtol=tol, atol=tol))
    _record(name, ok, actual, expected)
    return ok


def check_true(name, condition):
    """PASS when the boolean condition holds."""
    global PASS_COUNT, FAIL_COUNT
    ok = bool(condition)
    _record(name, ok, None, None, condition=ok)
    return ok


def check_defect(name, actual, expected, tol=1e-6):
    """PASS when actual DIFFERS from expected (confirms the old defect)."""
    global PASS_COUNT, FAIL_COUNT, DEFECT_CONFIRMED
    actual = np.atleast_1d(np.asarray(actual, dtype=float))
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    same = bool(np.allclose(actual, expected, rtol=tol, atol=tol))
    ok = not same
    _record(name, ok, actual, expected, defect=ok)
    if ok:
        DEFECT_CONFIRMED += 1
    return ok


def _record(name, ok, actual, expected, condition=None, defect=False):
    global PASS_COUNT, FAIL_COUNT
    status = "PASS" if ok else "FAIL"
    prefix = ""
    if defect:
        prefix = "(defect confirmed) " if ok else "(defect NOT confirmed) "
    if condition is not None:
        detail = f"condition={bool(condition)}"
    else:
        diff = ""
        if actual is not None:
            diff = f" max_abs_diff={np.max(np.abs(actual - expected)):.3e}"
        detail = f"actual={np.array2string(actual, precision=10)}{diff} | expected={np.array2string(expected, precision=10)}"
    print(f"  [{prefix}{status}] {name}")
    print(f"      {detail}")
    if not ok:
        FAILURES.append(name)
    if ok:
        PASS_COUNT += 1
    else:
        FAIL_COUNT += 1


# ---------------------------------------------------------------------------
# Independent reference implementation (first principles, NEVER calls DEV HAC)
# ---------------------------------------------------------------------------
def ref_components(u, X, df, sigma2):
    """Score S (n,k), Jacobian A = -sum d s/d beta', White meat M = S' S."""
    n, k = X.shape
    D = df * sigma2 + u ** 2
    S = (df + 1.0) * u[:, None] * X / D[:, None]
    coeff_A = (df + 1.0) * (df * sigma2 - u ** 2) / D ** 2
    A = (X.T * coeff_A[None, :]) @ X
    M = S.T @ S
    return S, A, M, D


def ref_hac_meat(S, lag):
    """INDEPENDENT HAC meat: Gamma_0 + sum_l w_l (Gamma_l + Gamma_l').

    Gamma_l = sum_t s_t s_{t-l}'  (generally NON-symmetric).
    Gamma_l' is added explicitly -> meat symmetric by construction.
    Does NOT call DEV._hac_meat / DEV._hac_sandwich.
    """
    n, k = S.shape
    M = S.T @ S
    for l in range(1, lag + 1):
        wl = 1.0 - l / (lag + 1)
        s_lag = S[l:, :]
        s_lead = S[: n - l, :]
        Gamma_l = s_lag.T @ s_lead            # sum s_t s_{t-l}'
        Gamma_l_T = s_lead.T @ s_lag          # sum s_{t-l} s_t' = Gamma_l'
        M = M + wl * (Gamma_l + Gamma_l_T)
    return M


def ref_sandwich(u, X, df, sigma2, lag=None):
    S, A, M, D = ref_components(u, X, df, sigma2)
    if lag is not None:
        M = ref_hac_meat(S, lag)
    A_inv = np.linalg.inv(A)
    V = A_inv @ M @ A_inv
    se = np.sqrt(np.diag(V))
    return V, se, A, M, S


# ---------------------------------------------------------------------------
# Old (defective) formula reproduced ONLY to demonstrate the regression
# ---------------------------------------------------------------------------
def old_hac_meat(S, lag):
    """Defective pre-correction meat: Gamma_0 + sum_l 2 * w_l * Gamma_l.

    Uses a single (non-symmetric) Gamma_l per lag.  NOT symmetric in general.
    """
    n, k = S.shape
    M = S.T @ S
    for l in range(1, lag + 1):
        wl = 1.0 - l / (lag + 1)
        s_lag = S[l:, :]
        s_lead = S[: n - l, :]
        Gamma_l = s_lag.T @ s_lead
        M = M + 2.0 * wl * Gamma_l
    return M


# ---------------------------------------------------------------------------
# Deterministic fixtures
# ---------------------------------------------------------------------------
def make_fixture(n, x_vals, u_vals, df=5.0, sigma2=1.0):
    x = np.array(x_vals, dtype=float)
    u = np.array(u_vals, dtype=float)
    assert len(x) == n and len(u) == n
    assert np.all(u != 0.0)
    X = np.column_stack([np.ones(n), x])
    return dict(n=n, k=2, df=df, sigma2=sigma2, x=x, u=u, X=X)


FIXTURE_BASE = make_fixture(
    n=8,
    x_vals=[-2.5, -1.5, -0.5, 0.5, 1.0, 1.5, 2.0, 3.0],
    u_vals=[0.5, -0.8, 0.3, -1.2, 0.7, -0.4, 1.1, -0.6],
    df=5.0, sigma2=1.0,
)

FIXTURE_HAC = make_fixture(
    n=12,
    x_vals=[-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    u_vals=[0.4, -0.7, 0.2, -0.9, 0.6, -0.3, 0.8, -1.1, 0.5, -0.6, 0.9, -0.8],
    df=4.0, sigma2=1.5,
)


# ============================================================================
# TEST 1 — Production/old HAC formula is defective (regression demonstration)
# ============================================================================
def test_old_hac_formula_defective(fix):
    """The OLD 2*Gamma_l HAC meat differs from the correct symmetric meat
    and is non-symmetric.  Confirms the defect the correction removes.

    Development function exercised: none directly (reference computation);
    establishes that the corrected DEV._hac_meat/_hac_sandwich must differ.
    """
    print("\n" + "=" * 78)
    print("TEST 1 — Old HAC formula (2*Gamma_l) is defective (regression basis)")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_white, D = ref_components(u, X, df, sigma2)
    lag = 2
    M_correct = ref_hac_meat(S, lag)     # independent correct: Gamma_l + Gamma_l'
    M_old = old_hac_meat(S, lag)         # defective: 2 * Gamma_l

    # Gamma_l is demonstrably non-symmetric for this fixture (requirement).
    G1 = S[1:].T @ S[:-1]
    check_true("Fixture Gamma_1 is NON-symmetric (required for a valid test)",
               not np.allclose(G1, G1.T, rtol=1e-12, atol=1e-12))

    # Old meat differs from correct meat on at least one element.
    check_defect("Old meat M_old != correct meat M_correct (2*Gamma_l defect)",
                 M_old, M_correct)
    # Old meat is non-symmetric (breaks HAC symmetry requirement).
    check_defect("Old meat M_old is not symmetric", M_old, M_old.T)
    # Ratio matrix old/correct is non-constant (structural error, not a rescale).
    with np.errstate(divide="ignore", invalid="ignore"):
        ratios = np.where(np.abs(M_correct) > 1e-12, M_old / M_correct, np.nan)
    finite_r = ratios[np.isfinite(ratios)]
    check_true("Old/correct meat ratio matrix is not constant (max != min)",
               finite_r.size > 1 and not np.allclose(np.max(finite_r), np.min(finite_r)))
    print(f"  M_correct =\n{M_correct}")
    print(f"  M_old     =\n{M_old}")
    print(f"  ratio old/correct =\n{ratios}")
    return M_old, M_correct


# ============================================================================
# TEST 2 — Corrected Dev matches independent reference (every element)
# ============================================================================
def test_corrected_matches_reference(fix, lag=2):
    """Development _white_sandwich / _hac_sandwich agree with the independent
    first-principles reference, element by element.

    Development functions exercised:
      DEV._white_sandwich (White covariance),
      DEV._hac_sandwich   (HAC covariance),
      DEV._hac_meat       (HAC meat),
      DEV._se_slope_from_V (slope SE extraction).
    Failure detected: any mismatch between development and independent math.
    """
    print("\n" + "=" * 78)
    print(f"TEST 2 — Corrected Dev matches independent reference (lag={lag})")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape

    # Independent references: White (no lag) and HAC (with lag).
    V_ref_white, se_ref_white, A_ref, M_ref_white, S_ref = ref_sandwich(
        u, X, df, sigma2)                       # lag=None -> White
    V_ref_hac, se_ref_hac, _, M_ref_hac, _ = ref_sandwich(
        u, X, df, sigma2, lag=lag)              # HAC

    X3 = X[None, :, :]          # (1,n,k)
    S3 = S_ref[None, :, :]      # (1,n,k)
    A3 = A_ref[None, :, :]      # (1,k,k)

    # White covariance (full matrix).
    V_dev_white = DEV._white_sandwich(X3, S3, A3)
    check("Dev White V == reference White V (every element)", V_dev_white[0], V_ref_white)
    check("Dev White V is symmetric", V_dev_white[0], V_dev_white[0].T)
    se_dev_white = float(DEV._se_slope_from_V(V_dev_white)[0])
    check("Dev White slope SE == reference slope SE", se_dev_white, se_ref_white[1])

    # HAC meat: symmetric by construction.
    M_dev_hac = DEV._hac_meat(S3, lag)[0]
    check("Dev HAC meat M_HAC == M_HAC.T (symmetric by construction)",
          M_dev_hac, M_dev_hac.T)
    check("Dev HAC meat == independent reference HAC meat", M_dev_hac, M_ref_hac)

    # HAC covariance.
    V_dev_hac = DEV._hac_sandwich(X3, S3, A3, lag)
    check("Dev HAC V == reference HAC V (every element)", V_dev_hac[0], V_ref_hac)
    check("Dev HAC V is symmetric", V_dev_hac[0], V_dev_hac[0].T)
    se_dev_hac = float(DEV._se_slope_from_V(V_dev_hac)[0])
    check("Dev HAC slope SE == reference HAC slope SE", se_dev_hac, se_ref_hac[1])

    print(f"  Ref White V   =\n{V_ref_white}")
    print(f"  Dev White V   =\n{V_dev_white[0]}")
    print(f"  Ref HAC meat  =\n{M_ref_hac}")
    print(f"  Dev HAC meat  =\n{M_dev_hac}")
    print(f"  Ref HAC V     =\n{V_ref_hac}")
    print(f"  Dev HAC V     =\n{V_dev_hac[0]}")
    print(f"  Ref White SE  = {se_ref_white}, Dev White SE = {se_dev_white}")
    print(f"  Ref HAC SE    = {se_ref_hac}, Dev HAC SE   = {se_dev_hac}")
    return V_dev_white[0], V_dev_hac[0], se_dev_white, se_dev_hac


# ============================================================================
# TEST 3 — Jacobian vs central finite differences on the ACTUAL score function
# ============================================================================
def test_jacobian_finite_differences(fix):
    """Central finite differences on the actual score function produced by
    DEV._t_irls_and_scores, compared against its returned Jacobian bread.

    Development function exercised: DEV._t_irls_and_scores (score + jac_bread).
    Failure detected: analytic Jacobian inconsistent with the score function
    (conditional on fixed scale and df; see nuisance limitation).
    """
    print("\n" + "=" * 78)
    print("TEST 3 — Jacobian vs central finite differences (actual score function)")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape
    X3 = X[None, :, :]
    u3 = u[None, :]
    sigma3 = np.full((1, n), np.sqrt(sigma2))
    df3 = np.full(1, df)

    beta_dev, u_dev, w_dev, score_dev, bread_irls_dev, jac_bread_dev = \
        DEV._t_irls_and_scores(u3, X3, sigma3, df3)
    S0 = score_dev[0]  # (n,k) score at the converged (plug-in) point

    # Actual score function: s(beta) = (df+1) * u(beta) * X / D(beta),
    # u(beta) = u_dev - X @ beta  (linear in beta around the converged point).
    def score_at_beta(bp):
        u_b = u_dev[0] - X @ np.asarray(bp, dtype=float)  # (n,)
        D_b = df * sigma2 + u_b ** 2                      # (n,)
        return (df + 1.0) * u_b[:, None] * X / D_b[:, None]  # (n,k)

    check("score_at_beta(0) == dev _t_irls_and_scores score",
          score_at_beta(np.zeros(k)), S0, tol=1e-10)

    eps = 1e-7
    J_fd = np.zeros((k, k))  # mean over obs of d s / d beta_j
    for j in range(k):
        eb = np.zeros(k); eb[j] = eps
        S_plus = score_at_beta(eb)
        S_minus = score_at_beta(-eb)
        J_fd[:, j] = ((S_plus - S_minus) / (2 * eps)).mean(axis=0)

    # jac_bread = - sum_t d s_t / d beta'  =>  mean ds/d beta' = -jac_bread / n
    check("FD mean d s / d beta' == -jac_bread / n",
          J_fd, -jac_bread_dev[0] / n, tol=1e-4)
    check("A from central FD == dev jac_bread",
          -n * J_fd, jac_bread_dev[0], tol=1e-4)
    check("Dev jac_bread is symmetric", jac_bread_dev[0], jac_bread_dev[0].T)

    print(f"  Dev jac_bread =\n{jac_bread_dev[0]}")
    print(f"  FD Jacobian   =\n{-n * J_fd}")
    print("  NOTE: Jacobian is conditional on fixed plug-in scale & df; the full")
    print("        nuisance-parameter Jacobian (sigma, df, BIC selection) is not")
    print("        established — documented limitation, not a claim of full validity.")
    return jac_bread_dev[0], J_fd


# ============================================================================
# TEST 4 — HAC meat and covariance symmetry + PSD
# ============================================================================
def test_hac_symmetry_and_psd(fix, lag=3):
    """HAC meat and HAC covariance: symmetry and positive semidefiniteness.

    Development functions exercised: DEV._hac_meat, DEV._hac_sandwich.
    Failure detected: asymmetry, non-finite entries, or materially negative
    eigenvalues (fail-closed).
    """
    print("\n" + "=" * 78)
    print(f"TEST 4 — HAC symmetry and positive semidefiniteness (lag={lag})")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_white, D = ref_components(u, X, df, sigma2)
    X3 = X[None, :, :]
    S3 = S[None, :, :]
    A3 = A[None, :, :]

    M_dev = DEV._hac_meat(S3, lag)[0]
    V_dev = DEV._hac_sandwich(X3, S3, A3, lag)[0]

    check("HAC meat M == M.T", M_dev, M_dev.T)
    check("HAC covariance V == V.T", V_dev, V_dev.T)
    check("HAC meat finite", bool(np.all(np.isfinite(M_dev))), True)
    check("HAC covariance finite", bool(np.all(np.isfinite(V_dev))), True)

    eig_m = np.linalg.eigvalsh(M_dev)
    eig_v = np.linalg.eigvalsh(V_dev)
    # Newey-West meat with Bartlett weights is PSD; allow small numerical tolerance.
    check("HAC meat PSD (eigenvalues >= -tol)",
          eig_m, np.maximum(eig_m, 0.0), tol=1e-9)
    check("HAC covariance PSD (eigenvalues >= -tol)",
          eig_v, np.maximum(eig_v, 0.0), tol=1e-9)
    print(f"  HAC meat eigenvalues:   {np.array2string(eig_m, precision=8)}")
    print(f"  HAC covariance eigenvalues: {np.array2string(eig_v, precision=8)}")
    return M_dev, V_dev, eig_m, eig_v


# ============================================================================
# TEST 5 — Replace the old tautology: ratio matrix is nonconstant
# ============================================================================
def test_ratio_matrix_nonconstant(fix):
    """Replaces the invalid `check("ratios", ratios, ratios)` tautology.

    The old/correct meat ratio matrix must be non-constant (verified by an
    explicit mathematical condition: max != min).  A constant ratio would mean
    the defect is just a global rescale, which it is not.
    """
    print("\n" + "=" * 78)
    print("TEST 5 — Ratio matrix nonconstant (replaces tautological assertion)")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_white, D = ref_components(u, X, df, sigma2)
    lag = 2
    M_correct = ref_hac_meat(S, lag)
    M_old = old_hac_meat(S, lag)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratios = np.where(np.abs(M_correct) > 1e-12, M_old / M_correct, np.nan)
    finite_r = ratios[np.isfinite(ratios)]
    r_min, r_max = float(np.min(finite_r)), float(np.max(finite_r))
    check_true("Ratio matrix has more than one distinct value (max != min)",
               finite_r.size > 1 and not np.allclose(r_max, r_min, rtol=1e-12, atol=1e-12))
    check_true("Ratio matrix is not identically 1.0",
               not np.allclose(finite_r, 1.0, rtol=1e-12, atol=1e-12))
    print(f"  ratio matrix =\n{ratios}")
    print(f"  min={r_min:.8f}  max={r_max:.8f}")
    return ratios


# ============================================================================
# TEST 6 — Old implementation fails the corrected HAC checks (regression)
# ============================================================================
def test_old_implementation_fails_corrected_checks(fix):
    """Demonstrate the previous implementation FAILS the corrected HAC checks.

    The regression fails because of the actual old formula (2*Gamma_l), not
    because of a shape or import error: old HAC covariance V is non-symmetric
    whereas the corrected construction is symmetric.
    """
    print("\n" + "=" * 78)
    print("TEST 6 — Old implementation fails the corrected HAC checks (regression)")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_white, D = ref_components(u, X, df, sigma2)
    lag = 2
    A_inv = np.linalg.inv(A)

    # Corrected V (what the fixed Dev produces) — symmetric.
    M_correct = ref_hac_meat(S, lag)
    V_correct = A_inv @ M_correct @ A_inv
    check("Corrected HAC covariance is symmetric", V_correct, V_correct.T)

    # Old V (what the previous 2*Gamma_l code produced) — non-symmetric.
    M_old = old_hac_meat(S, lag)
    V_old = A_inv @ M_old @ A_inv
    check_defect("Old HAC covariance V_old is NOT symmetric (old formula fails)",
                 V_old, V_old.T)
    check_defect("Old HAC covariance V_old != corrected V_correct", V_old, V_correct)
    print(f"  Old V (2*Gamma_l)   =\n{V_old}")
    print(f"  Corrected V         =\n{V_correct}")
    return V_old, V_correct


# ============================================================================
# TEST 7 — White covariance remains correct
# ============================================================================
def test_white_covariance_correct(fix):
    """White (HC0) covariance matches the independent reference.

    Development function exercised: DEV._white_sandwich.
    Failure detected: any deviation from the correct White meat S'S and
    Jacobian bread.
    """
    print("\n" + "=" * 78)
    print("TEST 7 — White covariance correctness")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_white, D = ref_components(u, X, df, sigma2)
    V_ref, se_ref, _, _, _ = ref_sandwich(u, X, df, sigma2)
    X3 = X[None, :, :]; S3 = S[None, :, :]; A3 = A[None, :, :]

    V_dev = DEV._white_sandwich(X3, S3, A3)[0]
    check("Dev White V == independent reference V", V_dev, V_ref)
    check("Dev White V symmetric", V_dev, V_dev.T)
    se_dev = float(DEV._se_slope_from_V(np.asarray([V_dev]))[0])
    check("Dev White slope SE == reference slope SE", se_dev, se_ref[1])
    print(f"  Ref White V =\n{V_ref}")
    print(f"  Dev White V =\n{V_dev}")
    print(f"  Ref SE = {se_ref}, Dev slope SE = {se_dev} (ref slope SE = {se_ref[1]})")
    return V_dev, se_dev


# ============================================================================
# TEST 8 — Output dimension coherence (beta (R,), se (R,))
# ============================================================================
def test_dimension_coherence(fix):
    """run_c06_feasible_core returns beta (R,) and se (R,) — coherent 1-D
    slope arrays that compute_core_metrics can consume without (R,) vs (R,k)
    mixing.

    Development functions exercised: DEV.run_c06_feasible_core (White and HAC),
    DEV.compute_core_metrics.
    Failure detected: shape mismatch between beta and se.
    """
    print("\n" + "=" * 78)
    print("TEST 8 — Output dimension coherence (beta (R,), se (R,))")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n = fix["n"]
    R = 1
    beta_true = np.array([0.5, 0.0])
    # Deterministic regressor + residuals; quasi-difference to get consistent
    # (R, n_star) y_star, (R, n_star, k) X_star, and (R, n_star) x_level.
    x = 2.0 * np.sin(0.4 * np.arange(n))
    Xr = np.tile(np.column_stack([np.ones(n), x])[None, :, :], (R, 1, 1))
    ur = np.tile(u[None, :], (R, 1))
    y = np.einsum("rnk,k->rn", Xr, beta_true) + ur
    rho = np.full(R, 0.3)
    y_star, X_star, x_level = DEV.quasi_difference(y, Xr, rho)
    n_star = X_star.shape[1]
    check("Fixture: y_star shape (R, n_star)", y_star.shape, (R, n_star))
    check("Fixture: X_star shape (R, n_star, k)", X_star.shape, (R, n_star, 2))
    check("Fixture: x_level shape (R, n_star)", x_level.shape, (R, n_star))

    for cov_method in ("white", "hac"):
        nw_lag = 2 if cov_method == "hac" else None
        res = DEV.run_c06_feasible_core(
            y_star, X_star, x_level, DEV.scale_parametric,
            df_t_fixed=df, cov_method=cov_method, nw_lag=nw_lag)
        check(f"{cov_method}: beta shape == (R,)", res["beta"].shape, (R,))
        check(f"{cov_method}: se shape == (R,)", res["se"].shape, (R,))
        check(f"{cov_method}: beta finite",
              bool(np.all(np.isfinite(res["beta"]))), True)
        check(f"{cov_method}: se finite",
              bool(np.all(np.isfinite(res["se"]))), True)
        check(f"{cov_method}: se > 0", bool(np.all(res["se"] > 0)), True)
        # compute_core_metrics must accept (R,), (R,) without shape error.
        m = DEV.compute_core_metrics(res["beta"], res["se"], DEV.DF_STAT, R)
        check(f"{cov_method}: compute_core_metrics runs",
              set(m.keys()) >= {"se_emp_sd_ratio", "t_sd", "type_i_error", "n_valid"}, True)
        print(f"  {cov_method}: beta={res['beta'].shape} se={res['se'].shape} "
              f"se[0]={float(res['se'][0]):.8f} n_valid={res['n_valid']}")

    print("  beta_slope and se_slope both shaped (R,): coherent.")
    return res


# ============================================================================
# TEST 9 — Fail-closed: singular / ill-conditioned bread raises
# ============================================================================
def test_fail_closed_bread(fix):
    """Singular or materially ill-conditioned bread raises (fail-closed);
    no silent pseudoinverse fallback.

    Development functions exercised: DEV._white_sandwich, DEV._hac_sandwich
    (via _validate_bread).
    Failure detected: silent acceptance of a singular bread.
    """
    print("\n" + "=" * 78)
    print("TEST 9 — Fail-closed: singular / ill-conditioned bread raises")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape
    X3 = X[None, :, :]
    S3 = np.ones((1, n, k))   # arbitrary score
    lag = 1

    # Zero bread -> singular.
    singular_A = np.zeros((1, k, k))
    raised = False
    try:
        DEV._hac_sandwich(X3, S3, singular_A, lag)
    except (np.linalg.LinAlgError, ValueError):
        raised = True
    check_true("Singular bread raises (no silent pinv fallback)", raised)

    # Near-singleton / ill-conditioned bread -> raises.
    ill_A = np.array([[[1.0, 1.0 - 1e-13], [1.0 - 1e-13, 1.0]]])  # cond ~ 1e13
    raised2 = False
    try:
        DEV._white_sandwich(X3, S3, ill_A)
    except ValueError:
        raised2 = True
    check_true("Materially ill-conditioned bread raises", raised2)

    # Well-conditioned bread -> no raise.
    ok_well = True
    try:
        DEV._white_sandwich(X3, S3, (A := np.eye(k))[None, :, :])
    except Exception:
        ok_well = False
    check_true("Well-conditioned bread does not raise", ok_well)
    return raised, raised2, ok_well


# ============================================================================
# TEST 10 — Fail-closed: materially negative covariance diagonal raises
# ============================================================================
def test_fail_closed_negative_variance(fix):
    """Materially negative covariance diagonal raises; never silently clipped
    to an arbitrary positive value.

    Development functions exercised: DEV._validate_covariance (via sandwich).
    Failure detected: silent clipping of negative variances.
    """
    print("\n" + "=" * 78)
    print("TEST 10 — Fail-closed: materially negative variance raises")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape
    X3 = X[None, :, :]
    S3 = np.ones((1, n, k))
    A3 = np.eye(k)[None, :, :]
    lag = 1

    # Construct V with a materially negative diagonal entry.
    M_bad = np.zeros((k, k)); M_bad[0, 0] = -5.0   # negative variance
    V_bad = np.linalg.inv(A3[0]) @ M_bad @ np.linalg.inv(A3[0])
    raised = False
    try:
        DEV._validate_covariance(V_bad[None, :, :])
    except ValueError:
        raised = True
    check_true("Materially negative diagonal variance raises", raised)

    # Within-tolerance tiny negative (numerical noise) is accepted.
    M_tiny = np.eye(k) * 1.0; M_tiny[1, 1] = -1e-13  # within tolerance
    V_tiny = np.linalg.inv(A3[0]) @ M_tiny @ np.linalg.inv(A3[0])
    accepted = True
    try:
        DEV._validate_covariance(V_tiny[None, :, :])
    except ValueError:
        accepted = False
    check_true("Within-tolerance tiny negative variance is accepted (not clipped)",
               accepted)
    return raised, accepted


# ============================================================================
# TEST 11 — End-to-end: all five complete pipelines on fixed synthetic arrays
# ============================================================================
def test_all_five_variants_end_to_end():
    """Each of the five variants executes its complete pipeline on fixed
    synthetic arrays and reaches FULL result assembly via assemble_result.

    For each variant:
      1. Execute the runner on deterministic fixed input.
      2. Validate returned beta (R,) and SE (R,).
      3. Execute metric computation (compute_core_metrics).
      4. Construct the OLS reference result structure.
      5. Invoke assemble_result with valid deterministic inputs.
      6. Verify the complete output schema and JSON serialization.
      7. Verify no shape mismatch or missing field.

    C06_ORACLE is the LEGACY_REFERENCE_NOT_CORRECTED comparator; it still
    executes end-to-end but is NOT counted as a corrected sandwich variant.

    Development functions exercised:
      run_c06_oracle, run_c06_simple_feasible, run_c06_a, run_c06_b, run_c06_c,
      run_c06_feasible_core, run_ols_reference, compute_core_metrics,
      assemble_result.
    Failure detected: any variant that crashes, returns incoherent (R,)
    shapes, or fails to assemble a complete, serializable result.
    """
    print("\n" + "=" * 78)
    print("TEST 11 — End-to-end: all five complete C06 pipelines (fixed fixtures)")
    print("=" * 78)
    R = 4
    n = 40
    k = 2
    t = np.arange(n, dtype=float)
    x = 2.0 * np.sin(0.4 * t) + 0.25 * np.cos(0.7 * t)
    X = np.empty((R, n, k))
    for r in range(R):
        X[r, :, 0] = 1.0
        X[r, :, 1] = x + 0.03 * r
    u = np.empty((R, n))
    for r in range(R):
        u[r] = 0.4 * np.sin(0.5 * t + r) - 0.2 * np.cos(0.3 * t - r)
    beta_true = np.array([0.5, 0.0])
    y = np.einsum("rnk,k->rn", X, beta_true) + u

    seed = 123456789
    runtime = 0.0

    variant_names = {
        "C06_ORACLE": "Oracle C06: sigma_t = 0.5+0.5|x_t| (oracle), df=5 fixed, White SE",
        "C06_SIMPLE": "Simple feasible C06: rolling |resid| (w=11), df=5 fixed, White SE",
        "C06_A": "C06-A: fully estimated parametric (log-linear) scale, df est. (MoM), White SE",
        "C06_B": "C06-B: flexible observable scale (features + forward sel. + BIC), df est., White SE",
        "C06_C": "C06-C: adaptive variance (Lasso + BIC), df est., HAC/Newey-West SE (L=7)",
    }
    runners = [
        ("C06_ORACLE",   DEV.run_c06_oracle,   dict(df_t=5.0)),
        ("C06_SIMPLE",   DEV.run_c06_simple_feasible, dict(df_t=5.0, window=11)),
        ("C06_A",        DEV.run_c06_a,        {}),
        ("C06_B",        DEV.run_c06_b,        {}),
        ("C06_C",        DEV.run_c06_c,        {}),
    ]

    expected_keys = {
        "candidate_id", "method", "seed", "base_seed", "dgp_tag", "method_tag",
        "n_rep", "n", "k", "df", "true_beta",
        "se_emp_sd_ratio", "t_sd", "type_i_error",
        "coverage_90", "coverage_95", "coverage_99",
        "mc_ci_90_lo", "mc_ci_90_hi", "mc_ci_95_lo", "mc_ci_95_hi",
        "mc_ci_99_lo", "mc_ci_99_hi",
        "mc_ci_pass_90", "mc_ci_pass_95", "mc_ci_pass_99",
        "failure_measure", "convergence_rate", "n_valid", "n_total",
        "df_estimate_mean", "df_estimate_sd", "df_true", "gamma_mean",
        "runtime_seconds", "ols_reference", "all_criteria_pass",
    }

    all_ok = True
    for cid, runner, kw in runners:
        method_name = variant_names[cid]
        oracle_legacy = (cid == "C06_ORACLE")

        # 1. Execute the runner on deterministic fixed input.
        res = runner(y, X, **kw)
        # 2. Validate returned beta and SE.
        beta_ok = res["beta"].shape == (R,)
        se_ok = res["se"].shape == (R,)
        finite_ok = bool(np.all(np.isfinite(res["beta"])) and np.all(np.isfinite(res["se"])))
        pos_ok = bool(np.all(res["se"] > 0))
        # OLS reference result structure.
        ols_res = DEV.run_ols_reference(y, X)
        # 3. Execute metric computation.
        m = DEV.compute_core_metrics(res["beta"], res["se"], DEV.DF_STAT, R)
        metrics_ok = set(m.keys()) >= {"se_emp_sd_ratio", "t_sd", "type_i_error", "coverage_95"}

        # 4-5. Construct the required result structure and invoke assemble_result.
        assembled_ok = False
        assembled = None
        try:
            assembled = DEV.assemble_result(
                cid, method_name, seed, y, X, res, ols_res, runtime,
            )
            assembled_ok = True
        except Exception as e:  # pragma: no cover - report and continue
            print(f"  {cid}: assemble_result raised: {e}", flush=True)

        # 6. Verify complete output schema and JSON serialization.
        schema_ok = False
        serialization_ok = False
        if assembled is not None:
            schema_ok = expected_keys.issubset(set(assembled.keys()))
            try:
                json.dumps(assembled, default=str)
                serialization_ok = True
            except (TypeError, ValueError):
                serialization_ok = False

        # 7. No shape mismatch or missing field.
        variant_ok = (beta_ok and se_ok and finite_ok and pos_ok and metrics_ok
                      and assembled_ok and schema_ok and serialization_ok)
        all_ok = all_ok and variant_ok
        check(f"{cid}: beta (R,), se (R,), finite, positive SE",
              beta_ok and se_ok and finite_ok and pos_ok, True)
        check(f"{cid}: compute_core_metrics produces metrics", metrics_ok, True)
        check(f"{cid}: assemble_result invoked", assembled_ok, True)
        check(f"{cid}: assembled output schema complete", schema_ok, True)
        check(f"{cid}: assembled output JSON-serializable", serialization_ok, True)

        # 8. Metadata correctness: assembled metadata must match the supplied
        #    fixture (R=4, n=40, k=2), NOT the production globals
        #    (N_REP=5000, N=300, K=2, DF_STAT=298).  Any contradiction fails.
        if assembled is not None:
            check(f"{cid}: assembled n_rep == fixture R ({R})",
                  assembled["n_rep"], R)
            check(f"{cid}: assembled n == fixture n ({n})",
                  assembled["n"], n)
            check(f"{cid}: assembled k == fixture k ({k})",
                  assembled["k"], k)
            check(f"{cid}: assembled n_total == fixture R ({R})",
                  assembled["n_total"], R)
            check(f"{cid}: assembled true_beta == TRUE_BETA ({DEV.TRUE_BETA})",
                  assembled["true_beta"], DEV.TRUE_BETA)
            check(f"{cid}: assembled df == DF_STAT ({DEV.DF_STAT})",
                  assembled["df"], DEV.DF_STAT)
            check(f"{cid}: assembled seed == supplied seed",
                  assembled["seed"], seed)
            check(f"{cid}: assembled base_seed == BASE_SEED",
                  assembled["base_seed"], DEV.BASE_SEED)
            # Metric calculations match compute_core_metrics on the same inputs.
            m = DEV.compute_core_metrics(res["beta"], res["se"], DEV.DF_STAT, R)
            check(f"{cid}: assembled se_emp_sd_ratio == metrics value",
                  assembled["se_emp_sd_ratio"], m["se_emp_sd_ratio"])
            check(f"{cid}: assembled t_sd == metrics value",
                  assembled["t_sd"], m["t_sd"])
            check(f"{cid}: assembled type_i_error == metrics value",
                  assembled["type_i_error"], m["type_i_error"])
            # OLS reference metrics match compute_core_metrics on ols_res.
            om = DEV.compute_core_metrics(ols_res["beta"], ols_res["se"], DEV.DF_STAT, R)
            check(f"{cid}: OLS ref se_emp_sd_ratio == metrics value",
                  assembled["ols_reference"]["se_emp_sd_ratio"], om["se_emp_sd_ratio"])
            check(f"{cid}: OLS ref t_sd == metrics value",
                  assembled["ols_reference"]["t_sd"], om["t_sd"])
            check(f"{cid}: OLS ref type_i_error == metrics value",
                  assembled["ols_reference"]["type_i_error"], om["type_i_error"])
            check(f"{cid}: OLS ref coverage_95 == metrics value",
                  assembled["ols_reference"]["coverage_95"], om["coverage_95"])
        print(f"  {cid}: beta {res['beta'].shape} se {res['se'].shape} "
              f"se_mean={float(np.mean(res['se'])):.6f} n_valid={res['n_valid']} "
              f"assembled={assembled_ok} schema={schema_ok} serialized={serialization_ok} "
              f"[{'LEGACY_REFERENCE_NOT_CORRECTED' if oracle_legacy else 'corrected'}]")

    check_true("All five variants complete end-to-end with assemble_result", all_ok)
    return all_ok


# ============================================================================
# TEST 12 — scale_flexible_bic: intercept recovery (mathematically correct intercept)
# ============================================================================
def test_scale_flexible_bic_intercept_recovery():
    """scale_flexible_bic estimates a GENUINE, FREE intercept.

    Design:
      - nonzero target mean (target = log(u^2) has a non-zero mean),
      - a constant feature (column 0 of the feature matrix),
      - nonconstant predictors (x varies in sign and magnitude),
      - known coefficients: target = 1.0 + 2.0*|x| exactly (no noise).

    The corrected implementation keeps the intercept as a raw column of ones
    (identified) and standardizes only non-constant features, so the fitted
    log-variance has a FREE mean equal to the target mean (NOT forced to zero).

    Checks:
      - fitted log(sigma^2) recovers the target (intercept + |x| selected),
      - mean(fitted log-variance) == mean(target) != 0 (intercept is free),
      - the intercept coefficient gamma[:, 0] is identified (not forced to make
        the fitted mean zero as in the defective standardized-constant design).
    """
    print("\n" + "=" * 78)
    print("TEST 12 — scale_flexible_bic intercept recovery (free intercept)")
    print("=" * 78)
    x = np.array([-3.0, -1.0, 0.5, 2.0, 4.0])          # varies in sign/magnitude
    gamma0_true, gamma1_true = 1.0, 2.0
    target = gamma0_true + gamma1_true * np.abs(x)     # log(u^2), nonzero mean
    u = np.exp(0.5 * target)                            # log(u^2) = target exactly
    u = u[None, :]                                      # (1, n)
    x = x[None, :]                                      # (1, n)

    sigma, gamma = DEV.scale_flexible_bic(u, x)
    fitted = np.log(np.maximum(sigma ** 2, 1e-12))[0]

    # Intercept + |x| should recover the target exactly (BIC picks the smallest
    # model with SSR ~ 0).
    check("fitted log(sigma^2) recovers known target", fitted, target, tol=1e-6)
    # Free intercept: fitted mean equals target mean (not forced to zero).
    target_mean = float(np.mean(target))
    fitted_mean = float(np.mean(fitted))
    check_true("target mean is non-zero", abs(target_mean) > 1e-9)
    check("fitted mean == target mean (free intercept, not forced to 0)",
          fitted_mean, target_mean, tol=1e-6)
    # Intercept coefficient on the const column is identified (free parameter).
    check_true("intercept coefficient gamma[:,0] is identified",
               bool(np.abs(float(gamma[0, 0])) > 1e-6))
    print(f"  target      = {np.array2string(target, precision=6)}")
    print(f"  fitted      = {np.array2string(fitted, precision=6)}")
    print(f"  target_mean = {target_mean:.8f}  fitted_mean = {fitted_mean:.8f}")
    print(f"  gamma[:,0] (intercept) = {np.array2string(gamma[0], precision=6)}")
    return fitted, target


# ============================================================================
# TEST 13 — scale_flexible_bic: predictor-scale invariance
# ============================================================================
def test_scale_flexible_bic_predictor_scale_invariance():
    """scale_flexible_bic is invariant to rescaling the predictor x.

    Because non-constant features are standardized per replication, multiplying
    x by a non-zero constant c must NOT change the fitted scale sigma.

    Design:
      - nonzero target mean, constant feature, nonconstant predictors,
        known coefficients.
      - Run with x and with c*x (c = 3.0 and c = 0.25).
      - Verify fitted log(sigma^2) identical across scales.
    """
    print("\n" + "=" * 78)
    print("TEST 13 — scale_flexible_bic predictor-scale invariance")
    print("=" * 78)
    x = np.array([-3.0, -1.0, 0.5, 2.0, 4.0])
    target = 1.0 + 2.0 * np.abs(x)
    u = np.exp(0.5 * target)[None, :]   # (1, n)

    sigma_ref, _ = DEV.scale_flexible_bic(u, x[None, :])
    fitted_ref = np.log(np.maximum(sigma_ref ** 2, 1e-12))[0]

    for c in (3.0, 0.25, -2.0):
        sigma_c, _ = DEV.scale_flexible_bic(u, (c * x)[None, :])
        fitted_c = np.log(np.maximum(sigma_c ** 2, 1e-12))[0]
        check(f"scale invariance: c={c} fitted == reference fitted",
              fitted_c, fitted_ref, tol=1e-9)
        print(f"  c={c}: max abs diff vs ref = {float(np.max(np.abs(fitted_c - fitted_ref))):.3e}")
    return fitted_ref


# ============================================================================
# TEST 14 — scale_flexible_bic: independent replication (no cross-replication pooling)
# ============================================================================
def test_scale_flexible_bic_independent_replication():
    """Replication A's selected features and coefficients must NOT depend on
    replication B's data (no cross-replication pooling over axis=0).

    Design:
      1. Run replication A alone -> selected features & coefficients.
      2. Run A together with B -> A's results must be identical to (1).
      3. Change only B's data -> A's results must still be identical.

    The corrected implementation computes feature entry order and forward
    selection independently per replication, so changing B cannot affect A.
    """
    print("\n" + "=" * 78)
    print("TEST 14 — scale_flexible_bic independent replication (no pooling)")
    print("=" * 78)

    # Replication A: nonzero target mean, constant feature, nonconstant predictors.
    x_A = np.array([-3.0, -1.0, 0.5, 2.0, 4.0])
    target_A = 1.0 + 2.0 * np.abs(x_A)
    u_A = np.exp(0.5 * target_A)[None, :]   # (1, n_A)

    # Replication B: different data, different scale, SAME length as A (5).
    x_B = np.array([0.2, 1.1, 2.5, 4.0, 6.2])
    target_B = 0.5 + 1.5 * np.abs(x_B) + 0.3 * x_B ** 2
    u_B = np.exp(0.5 * target_B)[None, :]   # (1, n_B)

    # 1. Run A alone.
    sigma_A_alone, gamma_A_alone = DEV.scale_flexible_bic(u_A, x_A[None, :])

    # 2. Run A together with B (stacked).
    x_both = np.vstack([x_A[None, :], x_B[None, :]])
    u_both = np.vstack([u_A, u_B])
    sigma_A_both, gamma_A_both = DEV.scale_flexible_bic(u_both, x_both)

    # A's results must be identical whether run alone or with B.
    check("A alone sigma == A with B sigma", sigma_A_alone[0], sigma_A_both[0], tol=1e-12)
    check("A alone gamma == A with B gamma", gamma_A_alone[0], gamma_A_both[0], tol=1e-12)

    # 3. Change only B's data -> A must be unchanged.
    x_B2 = np.array([10.0, 20.0, 30.0, 40.0, 50.0])  # completely different B, same length
    target_B2 = 5.0 - 0.1 * x_B2 + 0.05 * x_B2 ** 2
    u_B2 = np.exp(0.5 * target_B2)[None, :]
    x_both2 = np.vstack([x_A[None, :], x_B2[None, :]])
    u_both2 = np.vstack([u_A, u_B2])
    sigma_A_both2, gamma_A_both2 = DEV.scale_flexible_bic(u_both2, x_both2)

    check("A alone sigma == A with modified B sigma", sigma_A_alone[0], sigma_A_both2[0], tol=1e-12)
    check("A alone gamma == A with modified B gamma", gamma_A_alone[0], gamma_A_both2[0], tol=1e-12)

    # Selected non-intercept features (gamma[:, j] != 0 for j>=1) identical.
    sel_alone = np.where(np.abs(gamma_A_alone[0, 1:]) > 1e-8)[0] + 1
    sel_both = np.where(np.abs(gamma_A_both[0, 1:]) > 1e-8)[0] + 1
    sel_both2 = np.where(np.abs(gamma_A_both2[0, 1:]) > 1e-8)[0] + 1
    check_true("selected non-intercept features identical (alone vs with B)",
               np.array_equal(sel_alone, sel_both))
    check_true("selected non-intercept features identical (alone vs modified B)",
               np.array_equal(sel_alone, sel_both2))

    print(f"  A alone sigma   = {np.array2string(sigma_A_alone[0], precision=6)}")
    print(f"  A with B sigma  = {np.array2string(sigma_A_both[0], precision=6)}")
    print(f"  A with B' sigma = {np.array2string(sigma_A_both2[0], precision=6)}")
    print(f"  selected features (1-based, excl. intercept): alone={sel_alone.tolist()} "
          f"withB={sel_both.tolist()} withB2={sel_both2.tolist()}")
    return sigma_A_alone[0], sigma_A_both[0], sigma_A_both2[0]


# ============================================================================
# TEST 15 — C06-ORACLE is a LEGACY_REFERENCE_NOT_CORRECTED comparator
# ============================================================================
def test_c06_oracle_legacy_not_corrected():
    """C06-ORACLE is explicitly classified as a historical comparator, not a
    corrected sandwich variant.

    Checks:
      - C06_ORACLE_STATUS == "LEGACY_REFERENCE_NOT_CORRECTED".
      - C06_ORACLE is excluded from CORRECTED_SANDWICH_VARIANTS.
      - The corrected variants (C06_SIMPLE/C06_A/C06_B/C06_C) are in the
        corrected list.
    """
    print("\n" + "=" * 78)
    print("TEST 15 — C06-ORACLE legacy classification")
    print("=" * 78)
    check_true('C06_ORACLE_STATUS == "LEGACY_REFERENCE_NOT_CORRECTED"',
               DEV.C06_ORACLE_STATUS == "LEGACY_REFERENCE_NOT_CORRECTED")
    check("C06_ORACLE excluded from corrected sandwich variants",
          "C06_ORACLE" not in DEV.CORRECTED_SANDWICH_VARIANTS, True)
    for cid in ("C06_SIMPLE", "C06_A", "C06_B", "C06_C"):
        check(f"{cid} included in corrected sandwich variants",
              cid in DEV.CORRECTED_SANDWICH_VARIANTS, True)
    return DEV.C06_ORACLE_STATUS


# ============================================================================
# TEST 16 — HAC lag boundary handling (explicit validation, no silent skip)
# ============================================================================
def test_hac_boundary_cases():
    """HAC lag boundary handling: explicit validation, no silent skipping.

    Development function exercised: DEV._hac_meat.

    Verified against the independent first-principles reference ref_hac_meat
    (which never calls DEV._hac_meat).  The reference computes Gamma_l with
    zero rows for empty lags, so it is only used for the ALLOWED lags
    (0 .. n_star - 1); the DISALLOWED lags (lag >= n_star, lag < 0) must raise
    in the development implementation.

    Contract:
      - lag = 0: White meat (Gamma_0 only).
      - 1 <= lag <= n_star - 1: valid; exactly n_star - lag lagged pairs.
      - lag >= n_star or lag < 0: raises ValueError.
    """
    print("\n" + "=" * 78)
    print("TEST 16 — HAC lag boundary handling (explicit validation)")
    print("=" * 78)
    # Deterministic score with n_star = 6, k = 2, R = 1.
    score_2d = np.array([
        [1.0, 2.0],
        [0.5, -1.0],
        [-0.75, 0.25],
        [2.0, 1.5],
        [-1.25, 0.75],
        [0.0, -2.0],
    ])  # (6, 2)
    S = score_2d[None, :, :]  # (1, 6, 2)
    n_star = 6

    def dev_meat(lag):
        return DEV._hac_meat(S, lag)[0]

    # --- Allowed boundary cases, verified against independent reference ---
    for lag in (0, 1, n_star - 2, n_star - 1):
        M_dev = dev_meat(lag)
        M_ref = ref_hac_meat(score_2d, lag)
        check(f"HAC lag={lag}: dev meat == independent reference",
              M_dev, M_ref)
        check(f"HAC lag={lag}: meat symmetric", M_dev, M_dev.T)
        check(f"HAC lag={lag}: meat finite",
              bool(np.all(np.isfinite(M_dev))), True)

    # lag = 0 is the White meat (Gamma_0 only, no lagged pairs).
    check("HAC lag=0 equals White meat S'S", dev_meat(0), S[0].T @ S[0])

    # --- Disallowed edge cases raise (never silently skipped) ---
    for bad in (n_star, n_star + 1, -1, -3):
        raised = False
        try:
            dev_meat(bad)
        except ValueError:
            raised = True
        check_true(f"HAC lag={bad} raises ValueError (no silent skip)", raised)

    print(f"  n_star = {n_star}; allowed lags 0..{n_star - 1}; "
          f"lag >= {n_star} and lag < 0 raise ValueError.")
    return dev_meat


# ============================================================================
# MAIN
# ============================================================================
if __name__ == "__main__":
    print("=" * 78)
    print("AC11 C06 Sandwich — Independent Deterministic Test Suite")
    print("=" * 78)
    # Report the development module by name only (package-relative), never a
    # machine-specific absolute path (see defect #5: absolute-path removal).
    print(f"Development module: {Path(DEV.__file__).name}")
    print(f"Tolerance: {TOL}")
    print("No absolute paths. No Monte Carlo. No new seeds.")
    fix = FIXTURE_BASE
    test_old_hac_formula_defective(fix)
    test_corrected_matches_reference(fix, lag=2)
    test_jacobian_finite_differences(fix)
    test_hac_symmetry_and_psd(fix, lag=3)
    test_ratio_matrix_nonconstant(fix)
    test_old_implementation_fails_corrected_checks(fix)
    test_white_covariance_correct(fix)
    test_dimension_coherence(fix)
    test_fail_closed_bread(fix)
    test_fail_closed_negative_variance(fix)

    fix = FIXTURE_HAC
    test_corrected_matches_reference(fix, lag=3)
    test_hac_symmetry_and_psd(fix, lag=3)
    test_ratio_matrix_nonconstant(fix)
    test_old_implementation_fails_corrected_checks(fix)
    test_white_covariance_correct(fix)
    test_fail_closed_bread(fix)
    test_fail_closed_negative_variance(fix)

    test_all_five_variants_end_to_end()

    test_scale_flexible_bic_intercept_recovery()
    test_scale_flexible_bic_predictor_scale_invariance()
    test_scale_flexible_bic_independent_replication()
    test_c06_oracle_legacy_not_corrected()
    test_hac_boundary_cases()

    # Summary
    print("\n" + "=" * 78)
    print("SUMMARY")
    print("=" * 78)
    total = PASS_COUNT + FAIL_COUNT
    print(f"Total checks:       {total}")
    print(f"Passed:             {PASS_COUNT}")
    print(f"  (defect confirmed: {DEFECT_CONFIRMED})")
    print(f"Failed:             {FAIL_COUNT}")
    if FAILURES:
        print("\nFailures:")
        for name in FAILURES:
            print(f"  - {name}")
    overall = "ALL TESTS PASSED" if FAIL_COUNT == 0 else "SOME TESTS FAILED"
    print(f"\nOVERALL: {overall}")
    sys.exit(1 if FAIL_COUNT > 0 else 0)

    # Summary
    print("\n" + "=" * 78)
    print("SUMMARY")
    print("=" * 78)
    total = PASS_COUNT + FAIL_COUNT
    print(f"Total checks:       {total}")
    print(f"Passed:             {PASS_COUNT}")
    print(f"  (defect confirmed: {DEFECT_CONFIRMED})")
    print(f"Failed:             {FAIL_COUNT}")
    if FAILURES:
        print("\nFailures:")
        for name in FAILURES:
            print(f"  - {name}")
    overall = "ALL TESTS PASSED" if FAIL_COUNT == 0 else "SOME TESTS FAILED"
    print(f"\nOVERALL: {overall}")
    sys.exit(1 if FAIL_COUNT > 0 else 0)
