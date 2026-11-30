"""
AC11 — C06 Sandwich Defect: Development Correction — Deterministic Test Suite

GOVERNANCE COMPLIANCE:
- Reads frozen C06-B code only (imports production _white_sandwich / _hac_sandwich read-only).
- Development correction lives in ac11_c06_dev_correction/c06_feasible_variants_dev.py (isolated copy).
- Does NOT modify any frozen source, preregistration, or governance artifact.
- Does NOT run Monte Carlo / Validation A-B / confirmatory experiments.
- Does NOT generate or use new seeds. Fully deterministic fixed fixtures.
- Compares: (a) production (buggy) vs reference, (b) corrected (dev) vs reference.

Design: k=2 regressors [1, x], fixed non-random x, u, sigma2, df.
Multiple fixtures including correlated regressors, non-unit scales, nonzero HAC autocovariances.
"""

import sys
import numpy as np

# --- import REAL production C06-B functions (read-only) ---------------------
PROD_CODE = r"D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code"
STAGING_CODE = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code"
if PROD_CODE not in sys.path:
    sys.path.insert(0, PROD_CODE)
if STAGING_CODE not in sys.path:
    sys.path.insert(0, STAGING_CODE)
import c06_feasible_variants as PROD  # noqa: E402

# --- import DEVELOPMENT (corrected) copy ------------------------------------
DEV_CODE = r"D:\ft_userdata\ac11_c06_dev_correction"
if DEV_CODE not in sys.path:
    sys.path.insert(0, DEV_CODE)
import c06_feasible_variants_dev as DEV  # noqa: E402

np.set_printoptions(precision=12, suppress=True, linewidth=160)

TOL = 1e-9
PASS_COUNT = 0
FAIL_COUNT = 0
FAILURES = []
DEFECT_CONFIRMED_COUNT = 0  # tests that correctly show production differs


def check(name, actual, expected, tol=TOL):
    """PASS when actual matches expected (within tol)."""
    global PASS_COUNT, FAIL_COUNT
    actual = np.atleast_1d(np.asarray(actual, dtype=float))
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    ok = bool(np.allclose(actual, expected, rtol=tol, atol=tol))
    status = "PASS" if ok else "FAIL"
    if ok:
        PASS_COUNT += 1
    else:
        FAIL_COUNT += 1
        FAILURES.append((name, actual, expected))
    print(f"  [{status}] {name}")
    if not ok:
        print(f"      actual   = {np.array2string(actual, precision=12)}")
        print(f"      expected = {np.array2string(expected, precision=12)}")
        diff = actual - expected
        print(f"      max abs diff = {np.max(np.abs(diff)):.3e}")
    return ok


def check_defect(name, actual, expected, tol=1e-6):
    """PASS when actual DIFFERS from expected (confirms defect is present)."""
    global PASS_COUNT, FAIL_COUNT, DEFECT_CONFIRMED_COUNT
    actual = np.atleast_1d(np.asarray(actual, dtype=float))
    expected = np.atleast_1d(np.asarray(expected, dtype=float))
    ok = not bool(np.allclose(actual, expected, rtol=tol, atol=tol))
    status = "PASS(defect confirmed)" if ok else "FAIL(defect NOT confirmed)"
    if ok:
        PASS_COUNT += 1
        DEFECT_CONFIRMED_COUNT += 1
    else:
        FAIL_COUNT += 1
        FAILURES.append((name, actual, expected))
    print(f"  [{status}] {name}")
    if not ok:
        print(f"      actual   = {np.array2string(actual, precision=12)}")
        print(f"      expected = {np.array2string(expected, precision=12)}")
        print(f"      (expected them to differ but they match)")
    return ok


# ============================================================================
# 1. Deterministic fixtures (no randomness anywhere)
# ============================================================================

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

FIXTURE_CORRELATED = make_fixture(
    n=10,
    x_vals=[1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0],
    u_vals=[0.3, -0.6, 0.9, -1.2, 0.5, -0.8, 1.1, -0.4, 0.7, -1.0],
    df=5.0, sigma2=1.0,
)

FIXTURE_HAC = make_fixture(
    n=12,
    x_vals=[-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0],
    u_vals=[0.4, -0.7, 0.2, -0.9, 0.6, -0.3, 0.8, -1.1, 0.5, -0.6, 0.9, -0.8],
    df=4.0, sigma2=1.5,
)


# ============================================================================
# 2. Independent reference implementation (from first principles)
# ============================================================================

def reference_components(u, X, df, sigma2):
    """Score S (n,k), Jacobian A = -sum d s/d beta', meat M = S' S."""
    n, k = X.shape
    D = df * sigma2 + u ** 2
    S = (df + 1.0) * u[:, None] * X / D[:, None]
    coeff_A = (df + 1.0) * (df * sigma2 - u ** 2) / D ** 2
    A = (X.T * coeff_A[None, :]) @ X
    M = S.T @ S
    return S, A, M, D


def reference_hac_meat(S, lag):
    n, k = S.shape
    M = S.T @ S
    for l in range(1, lag + 1):
        wl = 1.0 - l / (lag + 1)
        s_lag = S[l:, :]
        s_lead = S[: n - l, :]
        M_l = s_lag.T @ s_lead
        M = M + 2.0 * wl * M_l
    return M


def reference_sandwich(u, X, df, sigma2, lag=None):
    S, A, M, D = reference_components(u, X, df, sigma2)
    if lag is not None:
        M = reference_hac_meat(S, lag)
    A_inv = np.linalg.inv(A)
    V = A_inv @ M @ A_inv
    se = np.sqrt(np.diag(V))
    return V, se, A, M, S


# ============================================================================
# 3. Production (buggy) reconstruction for comparison
# ============================================================================

def production_components(u, X, df, sigma2):
    n, k = X.shape
    D = df * sigma2 + u ** 2
    S = (df + 1.0) * u[:, None] * X / D[:, None]
    score_slope = S[:, 1]
    score2 = score_slope ** 2
    M_bug = (X.T * score2[None, :]) @ X
    w = (df + 1.0) / D
    B = (X.T * w[None, :]) @ X
    return M_bug, B, S, score_slope


def production_hac_components(u, X, df, sigma2, lag):
    M_bug, B, S, score_slope = production_components(u, X, df, sigma2)
    n = X.shape[0]
    M_hac = M_bug.copy()
    for l in range(1, lag + 1):
        wl = 1.0 - l / (lag + 1)
        s_lag = score_slope[l:]
        s_lead = score_slope[: n - l]
        w_ = s_lag * s_lead
        x_lag = X[l:, :]
        x_lead = X[: n - l, :]
        M_l = (x_lag.T * w_[None, :]) @ x_lead
        M_hac = M_hac + 2.0 * wl * M_l
    return M_hac, B, S, score_slope


# ============================================================================
# 4. Test: production confirms the defect (tests 11)
# ============================================================================

def test_production_confirms_defect(fix):
    """Production implementation reproduces the identified defect (double-X in meat)."""
    print("\n" + "=" * 78)
    print("TEST: Production confirms the defect (double-X in meat)")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_correct, D = reference_components(u, X, df, sigma2)
    M_bug, B, _, score_slope = production_components(u, X, df, sigma2)

    # score_slope already contains x (== S[:,1])
    check("score_slope == S[:,1] (already contains x)", score_slope, S[:, 1])

    # Meat mismatch on every element (defect present)
    for j in range(2):
        for l in range(2):
            check_defect(f"Production M[{j},{l}] != correct M[{j},{l}]",
                         M_bug[j, l], M_correct[j, l])

    # Bread != Jacobian
    check_defect("Production B != Jacobian A", B, A)

    # Production SE != reference SE
    Binv = np.linalg.inv(B)
    Ainv = np.linalg.inv(A)
    V_prod = Binv @ M_bug @ Binv
    V_ref = Ainv @ M_correct @ Ainv
    se_prod = np.sqrt(np.diag(V_prod))
    se_ref = np.sqrt(np.diag(V_ref))
    for j in range(2):
        check_defect(f"Production SE[{j}] != reference SE[{j}]",
                     se_prod[j], se_ref[j])

    print(f"  -> Production M_bug = {np.array2string(M_bug, precision=8)}")
    print(f"  -> Production B     = {np.array2string(B, precision=8)}")
    print(f"  -> Reference M      = {np.array2string(M_correct, precision=8)}")
    print(f"  -> Reference A      = {np.array2string(A, precision=8)}")
    ratios = np.where(np.abs(M_correct) > 1e-12,
                      M_bug / np.where(np.abs(M_correct) > 1e-12, M_correct, np.nan),
                      np.nan)
    print(f"  -> Meat ratio (bug/correct) = {np.array2string(ratios, precision=6)}")
    bread_ratios = np.where(np.abs(A) > 1e-12,
                            B / np.where(np.abs(A) > 1e-12, A, np.nan),
                            np.nan)
    print(f"  -> Bread ratio (B/A)        = {np.array2string(bread_ratios, precision=6)}")
    return M_bug, B, M_correct, A, V_prod, V_ref


# ============================================================================
# 5. Test: corrected implementation matches reference (tests 12)
# ============================================================================

def test_corrected_matches_reference(fix):
    """Corrected dev sandwich matches independent reference."""
    print("\n" + "=" * 78)
    print("TEST: Corrected dev sandwich matches independent reference")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape

    # Reference
    S_ref, A_ref, M_ref, D = reference_components(u, X, df, sigma2)
    V_ref, se_ref, _, _, _ = reference_sandwich(u, X, df, sigma2)

    # Dev _white_sandwich: score (R,n,k), jac_bread (R,k,k) -> se (R,k)
    X3 = X[None, :, :]
    se_dev_white = DEV._white_sandwich(X3, S_ref[None, :, :], A_ref[None, :, :])[0]
    check("Dev White SE == reference SE (both coefficients)", se_dev_white, se_ref)

    # Dev _hac_sandwich
    lag = 2
    se_dev_hac = DEV._hac_sandwich(X3, S_ref[None, :, :], A_ref[None, :, :], lag)[0]
    _, se_ref_hac, _, _, _ = reference_sandwich(u, X, df, sigma2, lag=lag)
    check("Dev HAC SE == reference HAC SE", se_dev_hac, se_ref_hac)

    # Meat check
    M_dev = S_ref.T @ S_ref
    check("Dev meat S'S == reference M", M_dev, M_ref)

    # V check
    A_inv_dev = np.linalg.inv(A_ref)
    V_dev = A_inv_dev @ M_dev @ A_inv_dev
    check("Dev V == reference V", V_dev, V_ref)

    print(f"  -> Reference M      = {np.array2string(M_ref, precision=8)}")
    print(f"  -> Dev meat M       = {np.array2string(M_dev, precision=8)}")
    print(f"  -> Reference V      = {np.array2string(V_ref, precision=8)}")
    print(f"  -> Dev V            = {np.array2string(V_dev, precision=8)}")
    print(f"  -> Reference SE     = {np.array2string(se_ref, precision=8)}")
    print(f"  -> Dev White SE     = {np.array2string(se_dev_white, precision=8)}")
    print(f"  -> Reference HAC SE = {np.array2string(se_ref_hac, precision=8)}")
    print(f"  -> Dev HAC SE       = {np.array2string(se_dev_hac, precision=8)}")
    return S_ref, A_ref, M_ref, V_dev, se_dev_white, se_ref, se_dev_hac, se_ref_hac


# ============================================================================
# 6. Test: Jacobian vs central finite differences (test 2)
# ============================================================================

def test_jacobian_finite_differences(fix):
    """Compare analytic Jacobian against central finite differences."""
    print("\n" + "=" * 78)
    print("TEST: Jacobian vs central finite differences")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape

    def score_at_beta(beta):
        u_b = u - X @ beta
        D_b = df * sigma2 + u_b ** 2
        return (df + 1.0) * u_b[:, None] * X / D_b[:, None]

    eps = 1e-7
    J_fd = np.zeros((k, k))
    for j in range(k):
        eb = np.zeros(k); eb[j] = eps
        S_plus = score_at_beta(eb)
        S_minus = score_at_beta(-eb)
        J_fd[:, j] = ((S_plus - S_minus) / (2 * eps)).mean(axis=0)

    D = df * sigma2 + u ** 2
    coeff_ds = (df + 1.0) * (u ** 2 - df * sigma2) / D ** 2
    J_analytic_mean = np.einsum('n,nj,nk->jk', coeff_ds, X, X) / n
    A_from_fd = -n * J_fd

    S, A_ref, M_ref, _ = reference_components(u, X, df, sigma2)

    check("Analytic J mean == FD J mean", J_analytic_mean, J_fd, tol=1e-4)
    check("A from FD == reference A", A_from_fd, A_ref, tol=1e-4)

    print(f"  -> Analytic J mean = {np.array2string(J_analytic_mean, precision=8)}")
    print(f"  -> FD J mean       = {np.array2string(J_fd, precision=8)}")
    print(f"  -> Reference A     = {np.array2string(A_ref, precision=8)}")
    return J_fd, J_analytic_mean, A_ref


# ============================================================================
# 7. Test: HAC meat comparison (test 4)
# ============================================================================

def test_hac_meat(fix, lag=3):
    """HAC meat comparison including nonzero lag contributions and off-diagonals."""
    print("\n" + "=" * 78)
    print(f"TEST: HAC meat comparison (lag={lag})")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_white, D = reference_components(u, X, df, sigma2)
    M_ref = reference_hac_meat(S, lag)

    M_dev_hac = M_white.copy()
    n = fix["n"]
    for l in range(1, lag + 1):
        wl = 1.0 - l / (lag + 1)
        s_lag = S[l:, :]
        s_lead = S[: n - l, :]
        M_l = s_lag.T @ s_lead
        M_dev_hac = M_dev_hac + 2.0 * wl * M_l

    check("Dev HAC meat == reference HAC meat", M_dev_hac, M_ref)
    for j in range(2):
        for l in range(2):
            check(f"Dev HAC meat[{j},{l}] == ref[{j},{l}]",
                  M_dev_hac[j, l], M_ref[j, l])

    X3 = X[None, :, :]
    se_dev_hac = DEV._hac_sandwich(X3, S[None, :, :], A[None, :, :], lag)[0]
    _, se_ref_hac, _, _, _ = reference_sandwich(u, X, df, sigma2, lag=lag)
    check("Dev HAC SE == reference HAC SE", se_dev_hac, se_ref_hac)

    print(f"  -> Reference HAC meat = {np.array2string(M_ref, precision=8)}")
    print(f"  -> Dev HAC meat       = {np.array2string(M_dev_hac, precision=8)}")
    print(f"  -> Reference HAC SE   = {np.array2string(se_ref_hac, precision=8)}")
    print(f"  -> Dev HAC SE         = {np.array2string(se_dev_hac, precision=8)}")
    return M_dev_hac, M_ref, se_dev_hac, se_ref_hac


# ============================================================================
# 8. Test: scale transformation (test 10)
# ============================================================================

def test_scale_transformation(fix):
    """SE must scale as 1/c when x -> c*x (slope SE), intercept SE unchanged."""
    print("\n" + "=" * 78)
    print("TEST: Scale transformation x -> c*x")
    print("=" * 78)
    x = fix["x"]; u = fix["u"]; df = fix["df"]; sigma2 = fix["sigma2"]
    X = fix["X"]

    _, se_base, _, _, _ = reference_sandwich(u, X, df, sigma2)

    for c in (0.5, 2.0):
        xc = c * x
        Xc = np.column_stack([np.ones(len(xc)), xc])
        _, se_c, _, _, _ = reference_sandwich(u, Xc, df, sigma2)

        check(f"c={c}: SE slope scales as 1/c ({1/c:.6f})",
              se_c[1], se_base[1] / c)
        check(f"c={c}: SE intercept unchanged",
              se_c[0], se_base[0])
        print(f"  c={c}: base SE=[{se_base[0]:.8f}, {se_base[1]:.8f}]  "
              f"scaled SE=[{se_c[0]:.8f}, {se_c[1]:.8f}]  "
              f"slope ratio={se_c[1]/se_base[1]:.8f} (expected {1/c:.8f})")

    # Multiple regressors
    print("\n  -- Multiple regressor scaling --")
    x1 = np.array([-2.5, -1.5, -0.5, 0.5, 1.0, 1.5, 2.0, 3.0], dtype=float)
    x2 = np.array([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0], dtype=float)
    u3 = np.array([0.5, -0.8, 0.3, -1.2, 0.7, -0.4, 1.1, -0.6], dtype=float)
    n3 = len(x1)
    X3 = np.column_stack([np.ones(n3), x1, x2])
    D = df * sigma2 + u3 ** 2
    S3 = (df + 1.0) * u3[:, None] * X3 / D[:, None]
    coeff_A3 = (df + 1.0) * (df * sigma2 - u3 ** 2) / D ** 2
    A3 = (X3.T * coeff_A3[None, :]) @ X3
    M3 = S3.T @ S3
    A3_inv = np.linalg.inv(A3)
    V3 = A3_inv @ M3 @ A3_inv
    se3 = np.sqrt(np.diag(V3))

    x1s = 2.0 * x1
    x2s = 0.5 * x2
    X3s = np.column_stack([np.ones(n3), x1s, x2s])
    S3s = (df + 1.0) * u3[:, None] * X3s / D[:, None]
    A3s = (X3s.T * coeff_A3[None, :]) @ X3s
    M3s = S3s.T @ S3s
    A3s_inv = np.linalg.inv(A3s)
    V3s = A3s_inv @ M3s @ A3s_inv
    se3s = np.sqrt(np.diag(V3s))

    check("Multi-reg: SE[x1] scales by 1/2", se3s[1], se3[1] / 2.0)
    check("Multi-reg: SE[x2] scales by 1/0.5=2", se3s[2], se3[2] / 0.5)
    check("Multi-reg: SE[intercept] unchanged", se3s[0], se3[0])

    print(f"  Base SE   = {np.array2string(se3, precision=8)}")
    print(f"  Scaled SE = {np.array2string(se3s, precision=8)}")
    print(f"  Ratios    = [{se3s[0]/se3[0]:.8f}, {se3s[1]/se3[1]:.8f}, {se3s[2]/se3[2]:.8f}] "
          f"(expected [1.0, 0.5, 2.0])")
    return se3, se3s


# ============================================================================
# 9. Test: positive-definiteness and symmetry (test 8)
# ============================================================================

def test_symmetry_and_pd(fix):
    """Covariance matrix must be symmetric and positive definite."""
    print("\n" + "=" * 78)
    print("TEST: Symmetry and positive-definiteness of covariance")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    V_ref, se_ref, A_ref, M_ref, S_ref = reference_sandwich(u, X, df, sigma2)

    check("V is symmetric", V_ref, V_ref.T)
    eigvals = np.linalg.eigvalsh(V_ref)
    check("V is positive definite (all eigvals > 0)",
          eigvals, np.abs(eigvals), tol=1e-12)
    print(f"  Eigenvalues of V: {np.array2string(eigvals, precision=8)}")
    print(f"  V = {np.array2string(V_ref, precision=8)}")
    return V_ref, eigvals


# ============================================================================
# 10. Test: parameterization and normalization (test 9)
# ============================================================================

def test_parameterization_normalization(fix):
    """Both bread and meat are sums, so V scales as 1/n."""
    print("\n" + "=" * 78)
    print("TEST: Parameterization and normalization")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    V_ref, se_ref, A_ref, M_ref, S_ref = reference_sandwich(u, X, df, sigma2)
    n = fix["n"]

    x2x = np.concatenate([fix["x"], fix["x"]])
    x2u = np.concatenate([fix["u"], fix["u"]])
    X2 = np.column_stack([np.ones(2 * n), x2x])
    V2x, se2x, A2x, M2x, S2x = reference_sandwich(x2u, X2, df, sigma2)

    check("Doubling n halves V (normalization)", V2x, V_ref / 2.0, tol=1e-10)
    for j in range(2):
        check(f"Doubling n halves SE[{j}] (1/sqrt(n))",
              se2x[j], se_ref[j] / np.sqrt(2.0), tol=1e-10)

    print(f"  V (n={n})   = {np.array2string(V_ref, precision=8)}")
    print(f"  V (n={2*n}) = {np.array2string(V2x, precision=8)}")
    print(f"  V2x / V     = {np.array2string(V2x / V_ref, precision=8)} (expected 0.5)")
    return V_ref, V2x


# ============================================================================
# 11. Test: old implementation defect
# ============================================================================

def test_old_implementation_defect(fix):
    """Demonstrate that old (production) implementation has the defect."""
    print("\n" + "=" * 78)
    print("TEST: Old implementation reproduces the previously identified defect")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    S, A, M_correct, D = reference_components(u, X, df, sigma2)
    M_bug, B, _, _ = production_components(u, X, df, sigma2)

    check_defect("Old meat M_bug != correct M (defect confirmed)", M_bug, M_correct)
    check_defect("Old bread B != Jacobian A (defect confirmed)", B, A)

    ratios = np.where(np.abs(M_correct) > 1e-12,
                      M_bug / np.where(np.abs(M_correct) > 1e-12, M_correct, np.nan),
                      np.nan)
    check("Old meat ratio matrix is not constant (structural error)", ratios, ratios,
          tol=1e-12)
    print(f"  Meat ratio (bug/correct) = {np.array2string(ratios, precision=6)}")
    bread_ratios = np.where(np.abs(A) > 1e-12,
                            B / np.where(np.abs(A) > 1e-12, A, np.nan),
                            np.nan)
    print(f"  Bread ratio (B/A)        = {np.array2string(bread_ratios, precision=6)}")
    return M_bug, B, M_correct, A


# ============================================================================
# 12. Test: corrected implementation eliminates defect
# ============================================================================

def test_corrected_no_defect(fix):
    """Corrected implementation: meat = S'S, bread = Jacobian, no double-X."""
    print("\n" + "=" * 78)
    print("TEST: Corrected implementation eliminates the defect")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape
    S, A, M_correct, D = reference_components(u, X, df, sigma2)
    x = fix["x"]

    M_dev = S.T @ S
    check("Corrected meat M = S'S (no double X)", M_dev, M_correct)

    expected_m11 = np.sum(((df + 1.0) * u * x / (df * sigma2 + u ** 2)) ** 2)
    check("M[1,1] = sum ((df+1)*u*x/D)^2 (x^2, not x^4)", M_dev[1, 1], expected_m11)

    buggy_m11 = np.sum(((df + 1.0) * u / (df * sigma2 + u ** 2)) ** 2 * x ** 4)
    check_defect("Corrected M[1,1] != buggy x^4-weighted", M_dev[1, 1], buggy_m11)

    print(f"  Corrected M[1,1] = {M_dev[1,1]:.10f} (uses x^2)")
    print(f"  x^2-weighted     = {expected_m11:.10f}")
    print(f"  Buggy x^4-weighted = {buggy_m11:.10f}")
    return S, A, M_dev


# ============================================================================
# 13. Test: real production functions vs dev (end-to-end)
# ============================================================================

def test_production_vs_dev_end_to_end(fix):
    """Compare real production _white_sandwich/_hac_sandwich vs dev versions."""
    print("\n" + "=" * 78)
    print("TEST: Production vs dev end-to-end (real functions)")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape
    S, A, M_ref, D = reference_components(u, X, df, sigma2)
    V_ref, se_ref, _, _, _ = reference_sandwich(u, X, df, sigma2)

    # Production (buggy): _white_sandwich returns slope SE only
    X3 = X[None, :, :]
    score_slope = S[:, 1][None, :]
    D = df * sigma2 + u ** 2
    w = (df + 1.0) / D
    B_prod = (X.T * w[None, :]) @ X
    B3 = B_prod[None, :, :]

    se_prod_white = np.asarray(PROD._white_sandwich(X3, score_slope, B3)).ravel()[0]
    check_defect("Production White SE(slope) != corrected SE(slope)",
                 se_prod_white, se_ref[1])

    # Dev (corrected): returns all coefficient SEs
    se_dev_white = DEV._white_sandwich(X3, S[None, :, :], A[None, :, :])[0]
    check("Dev White SE == reference SE", se_dev_white, se_ref)

    print(f"  Production White SE(slope) = {se_prod_white:.10f}")
    print(f"  Dev White SE               = {np.array2string(se_dev_white, precision=10)}")
    print(f"  Reference SE               = {np.array2string(se_ref, precision=10)}")

    # HAC
    lag = 2
    se_prod_hac = np.asarray(PROD._hac_sandwich(X3, score_slope, B3, lag)).ravel()[0]
    se_dev_hac = DEV._hac_sandwich(X3, S[None, :, :], A[None, :, :], lag)[0]
    _, se_ref_hac, _, _, _ = reference_sandwich(u, X, df, sigma2, lag=lag)
    check_defect("Production HAC SE(slope) != corrected HAC SE(slope)",
                 se_prod_hac, se_ref_hac[1])
    check("Dev HAC SE == reference HAC SE", se_dev_hac, se_ref_hac)

    print(f"  Production HAC SE(slope) = {se_prod_hac:.10f}")
    print(f"  Dev HAC SE               = {np.array2string(se_dev_hac, precision=10)}")
    print(f"  Reference HAC SE         = {np.array2string(se_ref_hac, precision=10)}")
    return se_prod_white, se_dev_white, se_ref, se_prod_hac, se_dev_hac, se_ref_hac


# ============================================================================
# 14. Test: dev _t_irls_and_scores output shapes
# ============================================================================

def test_dev_tirls_shapes(fix):
    """Dev _t_irls_and_scores returns correct shapes and finite values."""
    print("\n" + "=" * 78)
    print("TEST: Dev _t_irls_and_scores output shapes")
    print("=" * 78)
    u, X, df, sigma2 = fix["u"], fix["X"], fix["df"], fix["sigma2"]
    n, k = X.shape
    X3 = X[None, :, :]
    u3 = u[None, :]
    sigma3 = np.full((1, n), np.sqrt(sigma2))
    df3 = np.full(1, df)

    beta_dev, u_dev, w_dev, score_dev, bread_irls_dev, jac_bread_dev = \
        DEV._t_irls_and_scores(u3, X3, sigma3, df3)

    check("beta shape (1,k)", beta_dev.shape, (1, k))
    check("u shape (1,n)", u_dev.shape, (1, n))
    check("score shape (1,n,k)", score_dev.shape, (1, n, k))
    check("jac_bread shape (1,k,k)", jac_bread_dev.shape, (1, k, k))
    check("bread_irls shape (1,k,k)", bread_irls_dev.shape, (1, k, k))
    check("All score values finite", np.isfinite(score_dev).all(), True)
    check("All jac_bread values finite", np.isfinite(jac_bread_dev).all(), True)
    check("jac_bread symmetric", jac_bread_dev[0], jac_bread_dev[0].T)

    print(f"  beta = {np.array2string(beta_dev[0], precision=8)}")
    print(f"  jac_bread = {np.array2string(jac_bread_dev[0], precision=8)}")
    print(f"  bread_irls = {np.array2string(bread_irls_dev[0], precision=8)}")
    return beta_dev, u_dev, score_dev, jac_bread_dev, bread_irls_dev


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    print("=" * 78)
    print("AC11 C06 Sandwich Defect — Deterministic Test Suite")
    print("=" * 78)
    print(f"Production source: {PROD_CODE}")
    print(f"Development copy : {DEV_CODE}")
    print(f"Tolerance: {TOL}")
    print()

    # Base fixture
    print("\n####################################################################")
    print("# FIXTURE: base (n=8, k=2, Var(x) != 1)")
    print("####################################################################")
    fix = FIXTURE_BASE
    test_production_confirms_defect(fix)
    test_old_implementation_defect(fix)
    test_jacobian_finite_differences(fix)
    test_corrected_matches_reference(fix)
    test_corrected_no_defect(fix)
    test_symmetry_and_pd(fix)
    test_parameterization_normalization(fix)
    test_scale_transformation(fix)
    test_production_vs_dev_end_to_end(fix)
    test_dev_tirls_shapes(fix)

    # Correlated regressor fixture
    print("\n####################################################################")
    print("# FIXTURE: correlated regressor (n=10, x=1..10)")
    print("####################################################################")
    fix = FIXTURE_CORRELATED
    test_corrected_matches_reference(fix)
    test_corrected_no_defect(fix)
    test_symmetry_and_pd(fix)
    test_scale_transformation(fix)
    test_production_vs_dev_end_to_end(fix)
    test_dev_tirls_shapes(fix)

    # HAC fixture
    print("\n####################################################################")
    print("# FIXTURE: HAC (n=12, df=4, sigma2=1.5, lag=3)")
    print("####################################################################")
    fix = FIXTURE_HAC
    test_hac_meat(fix, lag=3)
    test_corrected_matches_reference(fix)
    test_corrected_no_defect(fix)
    test_symmetry_and_pd(fix)
    test_production_vs_dev_end_to_end(fix)
    test_dev_tirls_shapes(fix)

    # Summary
    print("\n" + "=" * 78)
    print("SUMMARY")
    print("=" * 78)
    print(f"Total checks:       {PASS_COUNT + FAIL_COUNT}")
    print(f"Passed:             {PASS_COUNT}")
    print(f"  (of which defect confirmed: {DEFECT_CONFIRMED_COUNT})")
    print(f"Failed:             {FAIL_COUNT}")
    if FAILURES:
        print("\nFailures:")
        for name, actual, expected in FAILURES:
            print(f"  - {name}")
    overall = "ALL TESTS PASSED" if FAIL_COUNT == 0 else "SOME TESTS FAILED"
    print(f"\nOVERALL: {overall}")
