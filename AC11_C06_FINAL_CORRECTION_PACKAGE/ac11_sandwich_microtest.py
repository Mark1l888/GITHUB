"""
AC11 — Independent deterministic microtest of the C06-B sandwich.

GOVERNANCE COMPLIANCE:
- Reads frozen C06-B code only (imports _white_sandwich / _hac_sandwich).
- Does NOT modify any source, preregistration, or governance artifact.
- Does NOT run Monte Carlo / Validation A-B / confirmatory experiments.
- Does NOT generate or use new seeds. Fully deterministic fixed fixture.
- Compares production implementation vs an independent reference derived from
  the score function by first principles.

Design matrix: X = [1, x], k=2, n=8. Fixed (non-random) x, u, sigma2, df.
"""
import sys
import numpy as np

# --- import REAL production C06-B functions (read-only) ---------------------
sys.path.insert(0, r"D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code")
sys.path.insert(0, r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING\code")
import c06_feasible_variants as PROD  # noqa: E402

np.set_printoptions(precision=10, suppress=True, linewidth=140)

# =====================================================================
# 1. Deterministic fixture (no randomness anywhere)
# =====================================================================
n = 8
k = 2
df = 5.0
sigma2 = 1.0
# slope regressor with variance clearly != 1 (so the "Var(x)~1 masks it" claim
# can be stressed later). Mean ~0, values spread over [-2.5, 3.0].
x = np.array([-2.5, -1.5, -0.5, 0.5, 1.0, 1.5, 2.0, 3.0], dtype=float)
X = np.column_stack([np.ones(n), x])            # (n, k)
u = np.array([0.5, -0.8, 0.3, -1.2, 0.7, -0.4, 1.1, -0.6], dtype=float)  # (n,)
assert u.shape == (n,)
assert np.all(u != 0.0)                         # non-zero residuals

print("=" * 78)
print("AC11 C06-B sandwich microtest — deterministic fixture")
print("=" * 78)
print(f"n={n}, k={k}, df={df}, sigma2={sigma2}")
print("x   =", np.array2string(x, precision=4))
print("u   =", np.array2string(u, precision=4))
print("Var(x) (population) =", float(np.mean((x - x.mean()) ** 2)), " (mean x^2 =", float(np.mean(x ** 2)), ")")

# =====================================================================
# 2. Reference implementation derived from the score (first principles)
# =====================================================================
# Score of one observation:  s_t = (df+1) * u_t * x*_t / D_t,   D_t = df*sigma2 + u_t^2
# full score vector s_t (k,), one per observation -> S (n, k)
D = df * sigma2 + u ** 2                        # (n,)
S = (df + 1.0) * u[:, None] * X / D[:, None]    # (n, k) full score s_t[j] = (df+1) u x_j / D

# score_slope as the production code computes it = slope COMPONENT s_t[:,1] (ALREADY contains x)
score_slope = S[:, 1].copy()                    # (n,)
print("\nscore_slope == S[:,1] (already contains x):", bool(np.allclose(score_slope, S[:, 1])))

# --- Correct Meat: M[j,l] = sum_t s_t[j] * s_t[l] = S.T @ S ---------------
M_correct = S.T @ S                             # (k, k)

# --- Production (buggy) Meat: M_bug[j,l] = sum_t score_slope_t^2 * X[j] * X[l]
# i.e. X' diag(score_slope^2) X  -- score_slope ALREADY contains x, then X multiplies again
score2 = score_slope ** 2                       # (n,)
M_bug = (X.T * score2[None, :]) @ X             # (k, k)  == X' diag(score2) X

# --- Bread (production): B = X' W X,  w_t = (df+1)/D  (IRLS final weight) --
# derived: w_final = ((df+1)/(df+r_std^2)) * (1/sigma2) = (df+1)/(df*sigma2+u^2) = (df+1)/D
w = (df + 1.0) / D                              # (n,)
B = (X.T * w[None, :]) @ X                      # (k, k)  == X' diag(w) X

# --- Jacobian / sensitivity: A = - sum_t d s_t / d beta' ------------------
# d s_t / d beta' = (df+1) * (u^2 - df*sigma2) / D^2 * x_t x_t'   (k,k per obs)
# A = -E[ds/d beta']  (observed / sample version) =
#     sum_t (df+1) * (df*sigma2 - u^2) / D^2 * x_t x_t'
coeff_A = (df + 1.0) * (df * sigma2 - u ** 2) / D ** 2   # (n,)
A = (X.T * coeff_A[None, :]) @ X                          # (k, k)  == - sum ds/d beta'

print("\n--- Dimensions ---")
print("X       :", X.shape, "  u:", u.shape, "  D:", D.shape)
print("S score :", S.shape, "  score_slope:", score_slope.shape)
print("M_correct:", M_correct.shape, "  M_bug:", M_bug.shape)
print("B (bread):", B.shape, "  A (Jacobian):", A.shape)

# =====================================================================
# 3. Compare meat matrices element-by-element
# =====================================================================
print("\n" + "=" * 78)
print("MEAT MATRIX COMPARISON (correct = S.T@S  vs  production = X'diag(score_slope^2)X)")
print("=" * 78)
print("\nCorrect meat M_correct = sum_t s_t s_t' :")
print(np.array2string(M_correct, precision=10))
print("\nProduction meat M_bug    = sum_t score_slope^2 * X_j * X_l :")
print(np.array2string(M_bug, precision=10))
print("\nElement-wise: correct vs production vs ratio (prod/correct):")
for j in range(k):
    for l in range(k):
        c = M_correct[j, l]
        b = M_bug[j, l]
        ratio = (b / c) if abs(c) > 1e-12 else float("nan")
        match = bool(np.allclose(c, b, rtol=1e-12, atol=1e-12))
        print(f"  M[{j},{l}]: correct={c:.10f}  production={b:.10f}  ratio={ratio:.6f}  MATCH={match}")

# Analytical check of WHY they differ:
# M_bug[j,l] = sum_t s_t[1]^2 * X_j * X_l = sum_t [(df+1)u/D]^2 * x^2 * X_j * X_l
# M_corr[j,l] = sum_t s_t[j] s_t[l]       = sum_t [(df+1)u/D]^2 * X_j * X_l
# => M_bug = M_corr * x^2  (extra x^2) AND uses s_t[1] instead of s_t[j],s_t[l].
print("\nDiagnostic: M_bug / M_correct is NOT a constant scalar -> not a mere rescale.")
ratios = np.where(np.abs(M_correct) > 1e-12, M_bug / np.where(np.abs(M_correct) > 1e-12, M_correct, np.nan), np.nan)
print("ratio matrix (prod/correct):", np.array2string(ratios, precision=6))

# =====================================================================
# 4. Bread vs Jacobian
# =====================================================================
print("\n" + "=" * 78)
print("BREAD vs JACOBIAN (production bread B = X'WX  vs  Jacobian A = -sum ds/d beta')")
print("=" * 78)
print("\nBread B (production, IRLS X'WX, w=(df+1)/D):")
print(np.array2string(B, precision=10))
print("\nJacobian A (= - sum d s/d beta', coeff=(df+1)(df*sigma2-u^2)/D^2):")
print(np.array2string(A, precision=10))
print("\nB == A ?", bool(np.allclose(B, A, rtol=1e-12, atol=1e-12)))
print("B proportional to A ? ratio B/A (elementwise):")
print(np.array2string(np.where(np.abs(A) > 1e-12, B / np.where(np.abs(A) > 1e-12, A, np.nan), np.nan), precision=6))
print("\n=> Bread is NOT the Jacobian and NOT proportional to it.")
print("   (ratio = (df*sigma2 - u^2)/D, observation-dependent, not constant.)")

# =====================================================================
# 5. Sandwich covariance and standard errors
# =====================================================================
def inv_sym(M):
    return np.linalg.inv(M)

Binv = inv_sym(B)
Ainv = inv_sym(A)

V_prod        = Binv @ M_bug @ Binv          # production: B^{-1} M_bug B^{-1}
V_ref         = Ainv @ M_correct @ Ainv      # reference:  A^{-1} M_correct A^{-1}  (fully correct)
V_meat_only   = Binv @ M_correct @ Binv      # production bread + correct meat  (isolates meat bug)
V_bread_only  = Ainv @ M_bug @ Ainv          # correct Jacobian bread + buggy meat (isolates bread bug)

print("\n" + "=" * 78)
print("SANDWICH COVARIANCE & STANDARD ERRORS")
print("=" * 78)
labels = {
    "V_prod        (production: B^{-1} M_bug B^{-1})": V_prod,
    "V_ref         (reference : A^{-1} M_correct A^{-1})": V_ref,
    "V_meat_only   (B bread + correct meat)": V_meat_only,
    "V_bread_only  (A bread + buggy meat)": V_bread_only,
}
for name, V in labels.items():
    print(f"\n{name}:")
    print(np.array2string(V, precision=10))
    print(f"  SE(intercept)=sqrt(V[0,0]) = {np.sqrt(max(V[0,0],0)):.10f}")
    print(f"  SE(slope)    =sqrt(V[1,1]) = {np.sqrt(max(V[1,1],0)):.10f}")

print("\nElement-wise SE comparison (production vs reference):")
for j in range(k):
    se_prod = np.sqrt(max(V_prod[j, j], 0.0))
    se_ref = np.sqrt(max(V_ref[j, j], 0.0))
    print(f"  SE[{j}]: production={se_prod:.10f}  reference={se_ref:.10f}  "
          f"ratio={se_prod/se_ref if se_ref>0 else float('nan'):.6f}  "
          f"MATCH={bool(np.allclose(se_prod, se_ref, rtol=1e-9, atol=1e-12))}")

# off-diagonal covariance
cov_prod = V_prod[0, 1]
cov_ref = V_ref[0, 1]
print(f"\nOff-diagonal Cov(intercept,slope): production={cov_prod:.10f}  reference={cov_ref:.10f}  "
      f"MATCH={bool(np.allclose(cov_prod, cov_ref, rtol=1e-9, atol=1e-12))}")

# =====================================================================
# 6. Call REAL production _white_sandwich / _hac_sandwich (3D batch input)
# =====================================================================
print("\n" + "=" * 78)
print("REAL PRODUCTION _white_sandwich / _hac_sandwich (imported from frozen source)")
print("=" * 78)
# Production expects (R, n_star, k) batches; use R=1.
X3 = X[None, :, :]                 # (1, n, k)
ss3 = score_slope[None, :]         # (1, n)
B3 = B[None, :, :]                 # (1, k, k)
se_prod_func = np.asarray(PROD._white_sandwich(X3, ss3, B3)).ravel()[0]
print(f"_white_sandwich(X, score_slope, bread) -> SE(slope) = {se_prod_func:.10f}")
print(f"V_prod[1,1] sqrt            -> SE(slope) = {np.sqrt(max(V_prod[1,1],0)):.10f}")
print("MATCH with reconstructed V_prod SE:", bool(np.allclose(se_prod_func, np.sqrt(max(V_prod[1,1],0)), rtol=1e-12, atol=1e-12)))

# HAC (lag=1): real production _hac_sandwich
lag = 1
se_hac_func = np.asarray(PROD._hac_sandwich(X3, ss3, B3, lag)).ravel()[0]
# Reconstruct production HAC meat in 2D for comparison
M_hac_bug = M_bug.copy()
for l in range(1, lag + 1):
    wl = 1.0 - l / (lag + 1)
    s_lag = score_slope[l:]          # s_t,   t=l..n-1
    s_lead = score_slope[: n - l]    # s_{t-l}
    w_ = s_lag * s_lead              # (n-l,)
    x_lag = X[l:, :]                 # x_t
    x_lead = X[: n - l, :]           # x_{t-l}
    M_l = (x_lag.T * w_[None, :]) @ x_lead   # (k,k)
    M_hac_bug = M_hac_bug + 2.0 * wl * M_l
Binv = np.linalg.inv(B)
V_hac_prod = Binv @ M_hac_bug @ Binv
print(f"\n_hac_sandwich (lag=1) -> SE(slope) = {se_hac_func:.10f}")
print(f"reconstructed HAC V[1,1] sqrt      -> SE(slope) = {np.sqrt(max(V_hac_prod[1,1],0)):.10f}")
print("HAC production matches reconstruction:", bool(np.allclose(se_hac_func, np.sqrt(max(V_hac_prod[1,1],0)), rtol=1e-12, atol=1e-12)))
print("HAC meat (lag=1) buggy (uses score_slope twice + x again):")
print(np.array2string(M_hac_bug, precision=10))

# =====================================================================
# 7. Finite-difference check of the analytic Jacobian
# =====================================================================
print("\n" + "=" * 78)
print("FINITE-DIFFERENCE CHECK of analytic Jacobian d s / d beta'")
print("=" * 78)

def score_at_beta(beta):
    """Full score S(beta) with u(beta) = u - X @ beta (current u is at beta=0)."""
    u_b = u - X @ beta                      # (n,)
    D_b = df * sigma2 + u_b ** 2            # (n,)
    return (df + 1.0) * u_b[:, None] * X / D_b[:, None]   # (n, k)

eps = 1e-7
J_fd = np.zeros((k, k))          # mean over obs of d s / d beta_j  (we'll compare per-obs too)
# Per-observation analytic Jacobian: d s_t / d beta' = coeff_A[t] * X[t] X[t]'  where coeff_A=(df+1)(u^2-df*sigma2)/D^2
coeff_ds = (df + 1.0) * (u ** 2 - df * sigma2) / D ** 2   # (n,)  multiplying x x'
J_analytic_per_obs = np.einsum('n,nj,nk->njk', coeff_ds, X, X)   # (n, k, k)
J_analytic_mean = J_analytic_per_obs.mean(axis=0)   # (k,k)

for j in range(k):
    eb = np.zeros(k); eb[j] = eps
    S_plus = score_at_beta(eb)          # (n,k)
    S_minus = score_at_beta(-eb)        # (n,k)
    J_fd[:, j] = ((S_plus - S_minus) / (2 * eps)).mean(axis=0)   # d s / d beta_j, mean over obs

print("\nAnalytic Jacobian mean (=-d s/d beta', coeff (df+1)(u^2-df*s2)/D^2 * xx'):")
print(np.array2string(J_analytic_mean, precision=10))
print("\nFinite-difference Jacobian mean:")
print(np.array2string(J_fd, precision=10))
print("\nElement-wise FD vs analytic:")
jac_match = True
for j in range(k):
    for l in range(k):
        a = J_analytic_mean[j, l]
        f = J_fd[j, l]
        m = bool(np.allclose(a, f, rtol=1e-4, atol=1e-6))
        jac_match = jac_match and m
        print(f"  d s[{j}] / d beta[{l}]: analytic={a:.10f}  FD={f:.10f}  MATCH={m}")
print("\nJacobian A (= -mean ds/d beta') used as bread:", np.array2string(-J_analytic_mean, precision=10))
print("Matches A computed directly?", bool(np.allclose(A, -J_analytic_mean, rtol=1e-9, atol=1e-12)))
print("FINITE-DIFFERENCE Jacobian VERIFIED:", jac_match)

# =====================================================================
# 8. Scaling test: does Var(x) ~ 1 mask the defect? (X -> c*X)
# =====================================================================
print("\n" + "=" * 78)
print("SCALE TEST: X slope scaled by c in {0.5, 1.0, 2.0}  (Var(x) changes)")
print("=" * 78)

def run_case(x_vec, label):
    Xc = np.column_stack([np.ones(n), x_vec])
    Dc = df * sigma2 + u ** 2
    Sc = (df + 1.0) * u[:, None] * Xc / Dc[:, None]
    score_slope_c = Sc[:, 1]
    M_corr_c = Sc.T @ Sc
    M_bug_c = (Xc.T * (score_slope_c ** 2)[None, :]) @ Xc
    w_c = (df + 1.0) / Dc
    B_c = (Xc.T * w_c[None, :]) @ Xc
    coeff_A_c = (df + 1.0) * (df * sigma2 - u ** 2) / Dc ** 2
    A_c = (Xc.T * coeff_A_c[None, :]) @ Xc
    Binv_c = np.linalg.inv(B_c); Ainv_c = np.linalg.inv(A_c)
    V_prod_c = Binv_c @ M_bug_c @ Binv_c
    V_ref_c = Ainv_c @ M_corr_c @ Ainv_c
    se_prod_c = np.sqrt(max(V_prod_c[1, 1], 0.0))
    se_ref_c = np.sqrt(max(V_ref_c[1, 1], 0.0))
    return se_prod_c, se_ref_c, V_prod_c, V_ref_c, M_bug_c, M_corr_c

base_se_prod, base_se_ref, _, _, _, _ = run_case(x, "c=1.0")
print(f"\nc=1.0 (base): SE_prod(slope)={base_se_prod:.10f}  SE_ref(slope)={base_se_ref:.10f}  ratio={base_se_prod/base_se_ref:.6f}")
for c in (0.5, 2.0):
    xc = c * x
    sp, sr, _, _, Mb, Mc = run_case(xc, f"c={c}")
    print(f"c={c}:  Var(x)={np.mean((xc-xc.mean())**2):.4f}  "
          f"SE_prod={sp:.10f}  SE_ref={sr:.10f}  prod/ref={sp/sr:.6f}  "
          f"prod change vs base={sp/base_se_prod:.6f}x  "
          f"(if only a scalar scale bug, SE would scale exactly by 1/c={1/c:.6f} for slope)")
print("\n=> If the defect were masked by Var(x)~1, scaling x would NOT change prod/ref ratio.")
print("   The ratio changes with c -> defect is NOT masked; it is a per-observation x^2 reweighting.")

print("\n" + "=" * 78)
print("END OF MICROTEST")
print("=" * 78)
