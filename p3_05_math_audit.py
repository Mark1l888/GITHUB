"""AC-11 Part 7D - P3-05 deterministic mathematical consistency audit.
No data generation, no RNG, no project import. Pure closed-form / linear-algebra expectations."""
import json, math
import numpy as np
from scipy import stats
import mpmath as mp
mp.mp.dps = 60
n, k = 300, 2
df = n - k
fs_S = n / (n - k)              # applied ONCE to S inside newey_west_regression (stats_ac.py:171-175)
fs_se = math.sqrt(fs_S)
out = {"n": n, "k": k, "df": df, "fs_factor_on_variance": fs_S, "fs_factor_on_se": fs_se}

# --- asymptotic population quantities --------------------------------------------------
def nw_ratio_from_score_autocov(G, L=4):
    true = G[0] + 2*sum(G[1:])
    nw = G[0] + 2*sum((1 - l/(L+1.0))*G[l] for l in range(1, len(G)))
    return math.sqrt(nw/true), true, nw
# N2 and N6: score is white -> NW consistent (ratio 1 exactly in the population limit)
# N10: e = MA(4) with gamma(h)=(5-h)/25; u=e-phi*e_{-1}; x*=x-phi*x_{-1}; score autocov = gamma_x*(h) * gamma_u(h)
phi10 = 0.8
H = 5
ge = lambda h: max(H-abs(h), 0)/H**2
gu = lambda h: (1+phi10**2)*ge(h) - phi10*(ge(h-1)+ge(h+1))
gx = lambda h: (1+phi10**2) if h == 0 else (-phi10 if abs(h) == 1 else 0.0)
G10 = [gx(h)*gu(h) for h in range(0, 6)]
r10, true10, nw10 = nw_ratio_from_score_autocov(G10[:5], 4)  # lags 0..4 enter NW; lag5 weight=0 and G10[5]=0 anyway
out["N10_score_autocov"] = G10
out["N10_nw_over_true_asym"] = r10
out["N10_true_lrv"] = true10; out["N10_nw_lrv"] = nw10

asym = {"N2": 1/(1-0.5)*1.0, "N6": 1/(1-0.4)*1.0, "N10": 1/(1-phi10)*r10}
out["asymptotic_returned_SE_ratio"] = asym
out["finite_sample_deterministic_ratio"] = {c: v*fs_se for c, v in asym.items()}

# --- exact expected pooled phi-hat for DGPs with x independent of eps (N2, N10) ------------
def expected_phihat(Sigma):
    I = np.eye(n); Q = I - np.ones((n, n))/n
    d = n - 1
    L = np.zeros((n, n)); 
    for t in range(1, n): L[t, t-1] = 1.0   # r'Lr = sum_t r_t r_{t-1}
    def Eq(B):
        Bt = Q@B@Q; St = Q@Sigma@Q
        t1 = np.trace(Q@B@Q@Sigma)
        # E[u'BQSigma u] and E[u'Sigma Q B u] with u uniform on range(Q):  tr(Q A Q)/d
        t2 = np.trace(Q@(B@Q@Sigma)@Q)/d
        t3 = np.trace(Q@(Sigma@Q@B)@Q)/d
        t4 = (np.trace(Bt)*np.trace(St) + np.trace(Bt@St) + np.trace(Bt@St.T))/(d*(d+2))
        return t1 - t2 - t3 + t4
    num, den = Eq(L), Eq(I)
    return num/den, num, den
rho = 0.5
V = np.array([1 + (1/3)*rho**(2*t) for t in range(n)])   # init var = 1/(1-rho^2)=4/3 (dgp_ac.py:101), not 1
S2 = np.array([[rho**abs(i-j)*V[min(i, j)] for j in range(n)] for i in range(n)])
S2_stat = np.array([[rho**abs(i-j) for j in range(n)] for i in range(n)])  # stationary unit-variance reference
Sm = np.array([[ge(i-j) for j in range(n)] for i in range(n)])
ph2, _, _ = expected_phihat(S2)
ph2s, _, _ = expected_phihat(S2_stat)
ph10, _, _ = expected_phihat(Sm)
out["expected_pooled_phihat_R_to_inf"] = {"N2_actual_dgp_init_var_4/3": ph2, "N2_if_stationary_init": ph2s, "N10": ph10,
    "N6": "NOT COMPUTED EXACTLY: sigma_t=0.5+|x_t| makes eps depend on x; isotropy identity not applicable (population phi->rho=0.4)"}
out["finite_sample_ratio_with_exact_expected_phihat"] = {
    "N2": (1/(1-ph2))*fs_se, "N10": (1/(1-ph10))*r10*fs_se,
    "N6": "NOT COMPUTED EXACTLY"}
# sensitivity for N6: ratio=1/(1-phi); phi shift of |delta| gives relative change delta/(1-phi)
out["N6_sensitivity_dlogratio_per_unit_phi"] = 1/(1-0.4)

# --- coverage -------------------------------------------------------------------------------
levels = [0.90, 0.95, 0.99]
crit = {c: float(stats.t.ppf(1-(1-c)/2, df)) for c in levels}
crit_norm = {c: float(stats.norm.ppf(1-(1-c)/2)) for c in levels}
out["t_crit_df298"] = crit; out["z_crit"] = crit_norm
def miss_norm(x):  # P(|Z|>x) high precision
    return float(2*mp.ncdf(-mp.mpf(x)))
def miss_norm_mp(x): return 2*mp.ncdf(-mp.mpf(x))
def miss_t(x): return mp.mpf(2)*mp.mpf(stats.t.sf(x, df))
rows = []
cases = {
 "N2":  {"asym": asym["N2"],  "fs": asym["N2"]*fs_se,  "fs_phihat": (1/(1-ph2))*fs_se},
 "N6":  {"asym": asym["N6"],  "fs": asym["N6"]*fs_se,  "fs_phihat": None},
 "N10": {"asym": asym["N10"], "fs": asym["N10"]*fs_se, "fs_phihat": (1/(1-ph10))*r10*fs_se},
}
for cs, d in cases.items():
    for label in ("asym", "fs", "fs_phihat"):
        R = d[label]
        if R is None: continue
        for c in levels:
            tc = mp.mpf(stats.t.ppf(1-(1-c)/2, df))
            x = tc*mp.mpf(R)
            # normal numerator: P(|Z| <= t_crit * ratio)
            mz = 2*mp.ncdf(-x)
            # t_298 numerator (convention used in Part 7 prelim report)
            mt = 2*mp.mpf(stats.t.sf(float(x), df))
            rows.append({"case": cs, "ratio_kind": label, "ratio": R, "nominal": c,
                         "miss_normal_numerator": mp.nstr(mz, 20), "coverage_normal_numerator": mp.nstr(1-mz, 20),
                         "miss_t298_numerator": mp.nstr(mt, 20), "coverage_t298_numerator": mp.nstr(1-mt, 20)})
out["coverage_rows"] = rows
print(json.dumps(out, indent=1, default=str))
json.dump(out, open("/tmp/audit/out/p3_05_math_audit_results.json", "w"), indent=1, default=str)
