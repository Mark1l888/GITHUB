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
    synthetic arrays and reaches result assembly + metric computation.

    Development functions exercised:
      run_c06_oracle, run_c06_simple_feasible, run_c06_a, run_c06_b, run_c06_c,
      run_c06_feasible_core, compute_core_metrics, assemble_result.
    Failure detected: any variant that crashes, returns incoherent (R,)
    shapes, or fails to produce metrics.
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

    runners = [
        ("C06_ORACLE",   DEV.run_c06_oracle,   dict(df_t=5.0)),
        ("C06_SIMPLE",   DEV.run_c06_simple_feasible, dict(df_t=5.0, window=11)),
        ("C06_A",        DEV.run_c06_a,        {}),
        ("C06_B",        DEV.run_c06_b,        {}),
        ("C06_C",        DEV.run_c06_c,        {}),
    ]
    all_ok = True
    for cid, runner, kw in runners:
        res = runner(y, X, **kw)
        beta_ok = res["beta"].shape == (R,)
        se_ok = res["se"].shape == (R,)
        finite_ok = bool(np.all(np.isfinite(res["beta"])) and np.all(np.isfinite(res["se"])))
        pos_ok = bool(np.all(res["se"] > 0))
        # Reach metric computation.
        m = DEV.compute_core_metrics(res["beta"], res["se"], DEV.DF_STAT, R)
        metrics_ok = set(m.keys()) >= {"se_emp_sd_ratio", "t_sd", "type_i_error", "coverage_95"}
        variant_ok = beta_ok and se_ok and finite_ok and pos_ok and metrics_ok
        all_ok = all_ok and variant_ok
        check(f"{cid}: complete pipeline, beta (R,), se (R,), metrics", variant_ok, True)
        print(f"  {cid}: beta {res['beta'].shape} se {res['se'].shape} "
              f"se_mean={float(np.mean(res['se'])):.6f} n_valid={res['n_valid']}")
    check_true("All five variants complete end-to-end", all_ok)
    return all_ok


# ============================================================================
# MAIN
# ============================================================================
if __name__ == "__main__":
    print("=" * 78)
    print("AC11 C06 Sandwich — Independent Deterministic Test Suite")
    print("=" * 78)
    print(f"Development module: {DEV.__file__}")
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
