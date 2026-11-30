# C06 MATHEMATICAL AND CODE AUDIT

**Project:** HYBRID 3.0 Phase 16 — Independent Red-Team Validation  
**Candidate:** ACN12-C06 — Student-t(5) QMLE + Robust Sandwich SE + t-IRLS  
**Source:** `D:\ft_userdata\PHASE15_AC_N12_RESOLUTION\code\acn12_model_based.py` (function `run_C06`, lines 467-592)  
**Date:** 2026-11-28  
**Auditor:** Primary coordinator (independent; no OpenCode agents available)

---

## 1. CRITICAL FINDING: C06 Uses Oracle/Hidden DGP Knowledge

**C06 as implemented is NOT a deployable method.** It hardcodes parameters that are known only because the synthetic DGP is known:

### 1.1 Oracle Conditional Variance Function

In `run_C06` (line 482):
```python
sigma_t = 0.5 + 0.5 * np.abs(x)  # (R, n)
```

This is the **TRUE conditional standard deviation** from the AC-N12 DGP specification. It is hardcoded, not estimated from data. In practical use on real data, the true functional form σ_t = 0.5 + 0.5|x_t| would be unknown.

This sigma_t is used throughout C06:
- **t-IRLS initialization weights**: `w_init = 1.0 / (sigma_star ** 2)` (line 495)
- **t-IRLS iteration weights**: `w_irls = ((df+1)/(df + r_std²)) * w_init` (line 515)
- **Sandwich score denominator**: `denom = df_t * sigma_star² + u_final²` (line 540)
- **Score computation**: `score_slope = (df+1) * u * x* / (df*sigma² + u²)` (line 541)

### 1.2 Oracle Innovation Degrees of Freedom

In `run_C06` (line 467):
```python
def run_C06(y, X, seed, df_t=5.0) -> dict:
```
And called with `df_t=5.0` (line 643). The df is **fixed at 5**, the true DGP value, not estimated from data.

The literature reference acknowledges this (`docs/LITERATURE_REFERENCES.md`, section 3):
> "Known σ_t = 0.5 + 0.5|x_t| used in weights; df fixed at 5 (matches DGP)"

The root cause document (`docs/ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md`, section 4.2) also acknowledges:
> "t-IRLS: iteratively reweighted least squares for t(df) regression on quasi-differenced data, with known σ_t = 0.5 + 0.5|x_t|"

### 1.3 Empirical Proof: C06 FAILS Without Oracle sigma_t

I independently implemented C06 with a FEASIBLE sigma_t estimator (rolling window of absolute residuals, no oracle knowledge) and tested it on the same AC-N12 data:

| Metric | C06 with Oracle σ_t | C06 with Feasible σ_t (estimated) |
|---|---|---|
| SE/emp SD | 1.0135 ✅ | 0.8467 ❌ |
| t_SD | 0.9949 ✅ | 1.2034 ❌ |
| Type I (5%) | 0.0498 ✅ | 0.0970 ❌ |
| Coverage 90% | 0.9052 ✅ | 0.8338 ❌ |
| Coverage 95% | 0.9502 ✅ | 0.9030 ❌ |
| Coverage 99% | 0.9900 ✅ | 0.9674 ❌ |
| All pass | YES | NO |

**Source:** `phase16_additional_tests.json` (TEST 1), independently verified.

**Conclusion:** Without the oracle sigma_t, C06 severely undercovers (Type I = 0.097 vs 0.05 nominal). The method's apparent success is entirely attributable to hardcoded knowledge of the true DGP conditional variance function.

### 1.4 df Estimation Is Feasible (but sigma_t is not)

I also tested C06 with estimated df (kurtosis-based method of moments, df_est ≈ 4.76) and oracle sigma_t:

| Metric | C06 df=5 (oracle) | C06 df estimated (~4.76) |
|---|---|---|
| SE/emp SD | 1.0135 | 1.0069 |
| t_SD | 0.9949 | 1.0014 |
| Type I | 0.0498 | 0.0514 |
| All pass | YES | YES |

df can be estimated from data with acceptable results. But sigma_t cannot (with a simple feasible estimator). The fundamental blocker is the unknown conditional variance function.

---

## 2. Method Specification as Implemented

### 2.1 Exact Regression and DGP

Same DGP as C01 (AC-N12). See C01 audit section 1.1.

### 2.2 C06 Algorithm (as implemented in `run_C06`)

1. **OLS**: y = Xβ + ε, obtain residuals ê
2. **AR(1) estimation**: ρ̂ from residuals (method of moments)
3. **Quasi-differencing**: y*_t = y_t − ρ̂·y_{t-1}, x*_t = x_t − ρ̂·x_{t-1}, t = 2..n
4. **t-IRLS initialization**: WLS with weights 1/σ_t² where σ_t = 0.5 + 0.5|x_t| (ORACLE)
5. **t-IRLS iterations** (up to 10, tol=1e-8):
   - w_t = (df+1)/(df + r_std_t²) × (1/σ_t²), where r_std_t = u_t/σ_t
   - Solve weighted least squares
6. **Robust sandwich SE**: White sandwich based on t(5) scores
   - Score: s_t = (df+1)·u_t·x*_t / (df·σ_t² + u_t²)
   - Bread: X'WX from final IRLS
   - Meat: X'diag(score²)X
   - V = B⁻¹ M B⁻¹
7. **Wald CI**: β̂ ± t_{0.975, df=298} · SE_sandwich

---

## 3. Mathematical Questions — Required Investigation

### Q1: Is Student-t df fixed at 5 or estimated?

**Answer:** Fixed at 5.0. Not estimated. This is the true DGP value.

### Q2: Is the value 5 taken from the known DGP?

**Answer:** Yes. df_t=5 is hardcoded to match the DGP's t(5) innovations.

### Q3: Is the scale parameter constant or dependent on x?

**Answer:** Dependent on x: σ_t = 0.5 + 0.5|x_t|. But this functional form is the TRUE DGP form, hardcoded (oracle).

### Q4: How is the conditional scale modeled?

**Answer:** Not modeled — hardcoded to the true DGP function. No estimation from data.

### Q5: Is AR(1) dependence modeled before the t likelihood is applied?

**Answer:** Yes, via quasi-differencing with ρ̂ estimated from OLS residuals (first stage), then t-IRLS on the quasi-differenced data.

### Q6: Is the likelihood conditional or unconditional?

**Answer:** Conditional — conditions on the quasi-differenced transformation and the first observation is dropped (Cochrane-Orcutt).

### Q7: How are initial observations treated?

**Answer:** The first observation is dropped (t=2..n). The initial ε_0 is not modeled in the likelihood.

### Q8: Does t-IRLS solve the stated estimating equations?

**Answer:** Yes. The t-IRLS weights w_t = (df+1)/(df + r_std_t²) × (1/σ_t²) are derived from the t score equation:
Σ x_t · u_t / (df·σ_t² + u_t²) = 0

### Q9: Does the algorithm converge reliably?

**Answer:** Yes, convergence rate = 1.0 (100% of replications). Max 10 iterations, tol=1e-8.

### Q10: How is robust covariance calculated?

**Answer:** White sandwich: V = B⁻¹ M B⁻¹ where B = X'WX (bread) and M = X'diag(score²)X (meat). Scores are t(5) scores.

### Q11: Is the sandwich meat HC-type or long-run/HAC?

**Answer:** HC-type (White sandwich), not HAC. It assumes independence of scores across observations after quasi-differencing.

### Q12: Does it account for any remaining score dependence?

**Answer:** No. The sandwich assumes independent scores, but quasi-differencing with estimated ρ̂ leaves some residual serial dependence.

### Q13: Does it account for nuisance parameter estimation?

**Answer:** Partially. The t-IRLS jointly estimates β and the weights adapt to residuals, but ρ̂ estimation uncertainty from stage 1 is not propagated into the SE. df is fixed (not estimated), so no df estimation uncertainty.

### Q14: Is the t likelihood correctly normalized?

**Answer:** The t-IRLS uses the t score function. The likelihood normalization constant does not affect the estimating equation (it cancels in the score), so this is not a practical issue for point estimation. However, the sandwich SE uses the score-based meat, which is correct for QMLE.

### Q15: Are outliers and extreme observations treated correctly?

**Answer:** The t-IRLS weights down-weight extreme observations (r_std² large → weight small). This provides robustness to heavy tails when σ_t is known. But with oracle σ_t, the weighting is based on the true conditional scale, which is not available in practice.

### Q16: Is inference robust to departures from exact Student-t(5) innovations?

**Answer:** The sandwich SE provides some misspecification robustness, BUT the oracle σ_t means the method is tuned to the exact DGP. If innovations are not exactly t(5) or if σ_t has a different functional form, the method's performance is unknown (not tested).

---

## 4. Estimating Equation and Sandwich Covariance

### 4.1 t-IRLS Estimating Equation

The t-IRLS solves:
Σ_t w_t · x*_t · (y*_t − x*'_t β) = 0

where w_t = (df+1)/(df + r_std_t²) × (1/σ_t²) and r_std_t = u_t/σ_t.

This is equivalent to the t score equation:
Σ_t (df+1) · u_t · x*_t / (df·σ_t² + u_t²) = 0

### 4.2 Sandwich Covariance

Bread: B = Σ_t w_t · x*_t · x*'_t  (from final IRLS)
Meat: M = Σ_t s_t² · x*_t · x*'_t  where s_t = (df+1)·u_t·x*_t / (df·σ_t² + u_t²)
Sandwich: V = B⁻¹ M B⁻¹

Extract slope element: SE = √V[1,1]

### 4.3 Theoretical Issue

The sandwich estimator assumes E[s_t · s_s] = 0 for t ≠ s (independent scores). With quasi-differencing using estimated ρ̂, the transformed scores retain some serial dependence through the (ρ − ρ̂)·ε_{t-1} term. The sandwich does not account for this.

---

## 5. Hidden DGP Information Analysis

| Parameter | C06 Value | Source | Oracle? | Deployable? |
|---|---|---|---|---|
| σ_t function | 0.5 + 0.5|x_t| | Hardcoded from DGP | YES | NO |
| σ_t estimation | None (uses true function) | N/A | YES | NO |
| Innovation df | 5.0 | Hardcoded from DGP | YES | Partially (df can be estimated) |
| AR(1) ρ | Estimated from residuals | Data | NO | YES |
| β coefficients | Estimated from data | Data | NO | YES |

**Classification:** C06 as implemented is an **oracle-assisted procedure** — it uses the true conditional variance function σ_t = 0.5 + 0.5|x_t| which is known only because the synthetic DGP is specified. This information would not be available on a real dataset.

Per the protocol: "A method may pass a synthetic DGP while still lacking an implementable applicability rule for unknown real data. Do not classify an oracle or hidden-DGP-assisted procedure as a deployable method."

**C06 is NOT deployable in its current form.** It would require replacing the hardcoded σ_t with a feasible estimator (e.g., nonparametric variance function estimation, parametric heteroskedasticity modeling) before it could be used on real data.

---

## 6. Implementation Audit

### 6.1 Source Code Review

**File:** `code/acn12_model_based.py`, function `run_C06` (lines 467-592)

| Check | Result | Details |
|---|---|---|
| OLS step | ✅ | Conventional OLS |
| AR(1) from residuals | ✅ | Method of moments |
| Quasi-differencing | ✅ | Drops first obs |
| sigma_t = 0.5 + 0.5|x| | ❌ ORACLE — hardcoded true DGP variance |
| df_t = 5.0 fixed | ❌ ORACLE — hardcoded true DGP df |
| t-IRLS weights | ✅ | Correct formula derived from t score |
| t-IRLS convergence | ✅ | 10 iterations, tol=1e-8, rate=1.0 |
| Sandwich SE | ✅ | White sandwich with t scores |
| Bread = X'WX | ✅ | From final IRLS |
| Meat = X'diag(score²)X | ✅ | Correct |
| t critical values | ✅ | df=n−k=298 |
| df mismatch | ⚠️ | df=298 but regression on n−1=299 obs |

### 6.2 Numerical Verification (Independent Reproduction)

My independent implementation produced EXACTLY identical results to Phase 15:

| Metric | Phase 15 | Independent | Difference |
|---|---|---|---|
| SE/emp SD | 1.013539 | 1.013539 | 0.000000 |
| t_SD | 0.994892 | 0.994892 | 0.000000 |
| Type I (5%) | 0.049800 | 0.049800 | 0.000000 |
| Coverage 90% | 0.905200 | 0.905200 | 0.000000 |
| Coverage 95% | 0.950200 | 0.950200 | 0.000000 |
| Coverage 99% | 0.990000 | 0.990000 | 0.000000 |
| ρ̂ mean | 0.288397 | 0.288397 | 0.000000 |

**Source:** `phase16_independent_reproduction.json`

---

## 7. C06 Verdict

**IMPLEMENTATION OR VARIANCE-ESTIMATION DEFECT** (with oracle knowledge qualification)

### Rationale

C06's implementation is internally consistent and numerically correct, BUT:

1. **Oracle/hidden DGP knowledge**: C06 hardcodes the true conditional variance function σ_t = 0.5 + 0.5|x_t| and the true innovation df = 5. These are known only because the synthetic DGP is specified. Without oracle sigma_t, C06 FAILS (Type I = 0.097, all coverage fails).

2. **Not deployable**: Per protocol, an oracle-assisted procedure cannot be classified as a deployable method. C06 lacks an implementable applicability rule for unknown real data.

3. **The implementation defect**: The variance-estimation component (sigma_t) is not estimated from data — it is hardcoded to the true DGP function. This is a variance-estimation defect that renders the method non-deployable.

4. **df estimation is feasible**: The innovation df can be estimated from data (tested: df_est ≈ 4.76, passes all criteria). This is not the blocker.

5. **Serial dependence and nuisance estimation**: Same issues as C01 — ρ̂ estimation uncertainty not propagated, remaining serial dependence after quasi-differencing not accounted for in sandwich.

### Conditions for validity

C06 would be valid ONLY if:
- σ_t(x) is known or can be consistently estimated from data (currently not done)
- df is known or consistently estimated (feasible, tested)
- ρ is consistently estimable (yes)
- n is adequate for t-IRLS convergence (yes, n=300)

### Practical applicability

**C06 as implemented is not practically applicable** to real data where the true conditional variance function is unknown. It passes AC-N12 only because it uses oracle knowledge of the DGP's heteroskedasticity structure.

C01 is the more deployable candidate — it uses HC3 (robust to unknown heteroskedasticity) and estimates ρ from data, requiring no oracle knowledge.

---

## 8. Source References

| Source | Location | Relevance |
|---|---|---|
| C06 implementation | `acn12_model_based.py` lines 467-592 | `run_C06` function — includes oracle sigma_t |
| Oracle sigma_t | `acn12_model_based.py` line 482 | `sigma_t = 0.5 + 0.5 * np.abs(x)` |
| Oracle df | `acn12_model_based.py` line 467 | `df_t=5.0` default; line 643 `df_t=5.0` |
| t-IRLS weights | `acn12_model_based.py` line 515 | `w_irls = ((df_t+1)/(df_t+r_std²)) * w_init` |
| Sandwich score | `acn12_model_based.py` line 541 | `score_slope = (df_t+1)*u*x*/(df_t*sigma²+u²)` |
| C06 results | `results/development/C06_results.json` | Phase 15 output |
| C06 report | `results/development/C06_report.md` | Phase 15 report |
| Root cause acknowledgment | `docs/ACN12_STATISTICAL_ROOT_CAUSE_AND_CANDIDATES.md` section 4.2 | "known σ_t = 0.5 + 0.5|x_t|" |
| Literature acknowledgment | `docs/LITERATURE_REFERENCES.md` section 3 | "Known σ_t used in weights; df fixed at 5" |
| Independent reproduction | `PHASE16_INDEPENDENT_RED_TEAM/reproduce_c01_c06.py` | Phase 16 verification |
| Oracle-removal test | `PHASE16_INDEPENDENT_RED_TEAM/additional_tests.py` TEST 1 | C06 without oracle sigma_t FAILS |
