# AC11 PART 7D - EVIDENCE CONSISTENCY REPORT AND FINAL STATUS ADJUDICATION

Mode: READ-ONLY static / closed-form mathematical audit. No Gate invocation, no project import, no pytest/project tests, no confirmatory execution, no Monte Carlo, no RNG creation, no data generation, no checkpoint resumption, no holdout access, no source modification, no GitHub push. (Analysis scripts in this folder are pure closed-form linear algebra; they import no project code and draw no random numbers.)

Governance (preserved exactly):
- Research Status = PAUSED
- STOP = PRESENT
- can_run_confirmatory = NOT ALLOW
- AC-11 PASS = NOT ESTABLISHED

Allowed status vocabulary: VERIFIED, REFUTED, PARTIALLY VERIFIED, CONDITIONAL, NOT VERIFIED, NOT REVIEWABLE — SOURCE MATERIAL MISSING, BLOCKED.
Pinned commit fb1ff3a41f49b7eb9f1ecca08c8639d648471d25; handoff commit 655d72d35aed8d065610570f8fde09e4ca4afb9b. Machine-readable ledger: `AC11_PART7D_CANONICAL_EVIDENCE_LEDGER.json`.

Source authentication performed in 7D: V2 archive recomputed SHA-256 = 603be2c165fd484890e128f24c5f5f64b686411580e38852ddd7ddc0ebd8422a (equals expected); SHA256SUMS.txt 85 listed files OK, 0 failures; nine RC2 `.py` files and manifest hash 28913cf6... recomputed. RC1 release ZIP 4AA26D15AE4C...FBBA: none of the 7 ZIP files in the repository tree nor any nested ZIP matches it.

---

## 1. Executive conclusion

**Part 7D does not establish AC-11 PASS, does not authorise any run, and does not complete Part 7.** It reconciles statuses so that each one matches the exact claim and evidence class that supports it.

1. **The task description does not match the retrieved Part 7C artifacts in several places** (section 10, item list below). In the retrieved JSON the DEFECT-016..020 and 022 are already PARTIALLY VERIFIED and P-7 is NOT VERIFIED; the real contradictions are DEFECT-021 (VERIFIED among PARTIALLY VERIFIED siblings) and P-7 (NOT VERIFIED in JSON vs BLOCKED in narrative). Both are corrected.
2. **DEFECT-016..023** are now given a separate-field matrix (section 3). The original defects are all VERIFIED present in canonical RC2 (DEFECT-020 as a latent logic defect), RC1 remediation exists only as documentary claims, **RC1 executable fix = NOT VERIFIED / NOT AVAILABLE** for all, and **no defect is closed across all tracks**. Overall: DEFECT-016..022 = PARTIALLY VERIFIED; DEFECT-023 = VERIFIED (existence only; closure OPEN).
3. **P-7 / Gate** claims are split (section 4): call-site facts and packaged-Gate static logic VERIFIED; external Gate identity BLOCKED; actual Gate result does not exist. New static fact: the packaged V2 Gate (84312022...) is the LF form of the "tracked" Gate d906f28b... and is **not** the external Gate 4126F6A6... that the runtime is documented to load.
4. **P3-05** (section 5): the previously reported ratios 2.0000 / 1.6667 / 5.0473 are **asymptotic** ratios, not finite-sample implementation ratios. The covariance correction n/(n-k)=300/298 is applied exactly once (inside Newey-West on the pre-whitened data) and was not included. Finite-sample ratio (deterministic part) = asymptotic x 1.0033500931. Coverage conclusions (severe over-coverage) are unchanged; the Andrews-Monahan attribution remains NOT VERIFIED.
5. **RC1 read depth** (section 6): all six V2 RC1 documents were read line by line in 7D (small display-truncated tails noted); the three differing handoff versions are a different release line (v1.4.2-RC2) and are only partially read.
6. **N-23** (section 7): track attribution = RC4 (resolved); a line-level pass of all 806 lines was completed except about 5.7% display-truncated tails; reviewed artifacts cannot be authenticated; no new non-duplicative finding applicable to RC2. Status PARTIALLY VERIFIED.
7. **Ledger** (section 8): 77 inherited unique records confirmed (75 + NEW-P7-01 + NEW-P7-02; NEW-P7-03 merged into P-9). Totals recomputed from records match Part 7C's stated 34/34/4/3/2. After 7D corrections (DEFECT-021 V->PV, P-7 NV->PV) the inherited 77 are V 33 / PV 36 / NV 3 / NR 3 / B 2. One genuinely new record (NEW-P7D-01, LOW) brings the 7D ledger to **78** unique records: V 34 / PV 36 / NV 3 / NR 3 / B 2.

---

## 2. Method note and evidence classes
- "static" = read from source text at the pinned commit; "deterministic" = closed-form derivation; "documentary" = author statement in a document. None of these is an execution or empirical result. No Gate result exists; "impact" statements are mathematical or static predictions.
- An identified code defect is **not** an approved remediation; every `closure_status` in the ledger is OPEN or BLOCKED.

---

## 3. DEFECT-016 ... DEFECT-023 - corrected matrix (separate status fields)

RUNP = run_ac11_confirmatory_parallel.py, RUNS = run_ac11_confirmatory.py (canonical RC2 Track A, SHA-256 88e1d4f4... / f9601335...). RC1 executable = `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1` ZIP 4AA26D15...FBBA, NOT AVAILABLE.

| ID | (a) Original defect in canonical RC2 | (b) RC1 documentary claim | (c) RC1 executable fix | (d) Fix in Stage23/Track C | (e) Closed across all tracks | Overall status |
|---|---|---|---|---|---|---|
| DEFECT-016 | PRESENT - VERIFIED (static) | EXISTS (Remediation Report, Defect Ledger, Owner Memo D6', prereg 0 | NOT VERIFIED / NOT AVAILABLE | YES (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-017 | PRESENT - VERIFIED (static) | EXISTS | NOT VERIFIED / NOT AVAILABLE | NO (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-018 | PRESENT - VERIFIED (static) | EXISTS | NOT VERIFIED / NOT AVAILABLE | YES, partly (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-019 | PRESENT - VERIFIED (static) | EXISTS | NOT VERIFIED / NOT AVAILABLE | NO (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-020 | PRESENT as a logic defect - VERIFIED (static) | EXISTS | NOT VERIFIED / NOT AVAILABLE | NO (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-021 | PRESENT - VERIFIED (static; P-10/P3-11 trace) | EXISTS | NOT VERIFIED / NOT AVAILABLE | NO for code (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-022 | PRESENT - VERIFIED (static) | EXISTS | NOT VERIFIED / NOT AVAILABLE | NO (static) | NO | **PARTIALLY VERIFIED** |
| DEFECT-023 | PRESENT - VERIFIED (deterministic arithmetic) | Documented OPEN (no delta, no TOST adopted); no fix claimed | NOT APPLICABLE | NO | NO (OPEN, owner decision required) | **VERIFIED** |

### DEFECT-016 - Series A seed = consumed 2026112703
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (static): RUNP:153 and RUNS:126 CONFIG confirm_A = 2026112703; frozen prereg v1.4.0 requires 555774268
- RC1 documentary remediation claim: EXISTS (Remediation Report, Defect Ledger, Owner Memo D6', prereg 0.1/17): confirm_A=555774268, consumed seed rejected, 'tests 1-10 PASS'
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: YES (static): confirm_A = 555774268 in C RUNP:176 and RUNS:128 (also B RUNP:154, RUNS:126); does not make the seed procedure approved (seed provenance self-asserted)
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: PARTIALLY VERIFIED)
- Basis: Original defect established in Track A; fix present only in B/C code of unauthenticated identity; RC1 executable absent; no approved canonical identity.

### DEFECT-017 - comp_seed has no beta1 component
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (static): RUNP:408-412 comp_seed(series_seed, dgp_id, method_name); derive_dgp_seed is also beta-free so raw data are shared across beta variants
- RC1 documentary remediation claim: EXISTS: comp_seed(..., beta1_true) with btag=int(round(beta1*1000)); '0 collisions across 278 cells'
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: NO (static): C RUNP:511 and B RUNP:422 keep the three-argument signature
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: PARTIALLY VERIFIED)
- Basis: Even the documented RC1 formula would not remove shared data (derive_dgp_seed beta-free). Formula arithmetic collision-free under stated tag bounds (7C) - not a verification of unavailable code.

### DEFECT-018 - Preregistration identity v1.3.0 vs frozen v1.4.0
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (static): RUNP:326 hashes AC11_PREREGISTRATION_V1_3_0_AC11.md; Gate call data_version 'v1.3.0-AC11', protocol V1_3_0 file
- RC1 documentary remediation claim: EXISTS: v1.4.0 filename/version, CONFIG preregistration_sha256 F79AFAF6, 'test_provenance tests 5-7 PASS'
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: YES, partly (static): B/C reference AC11_PREREGISTRATION_V1_4_0_AC11.md and data_version v1.4.0-AC11; C adds PREREGISTRATION_PINNED_SHA256 F79AFAF6 (P-4). No execution evidence; lock/prereg hash normalisation inconsistent (N-32)
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: PARTIALLY VERIFIED)
- Basis: Defect present in A; partial static fix in B/C; RC1 executable unavailable.

### DEFECT-019 - ExperimentGate() without Registry / critic identity
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (static): RUNP:1893 gate = ExperimentGate(); RUNP:1904-1905 critic_signoff=None, critic_id=None; permitted_data_sources not supplied
- RC1 documentary remediation claim: EXISTS: real HypothesisRegistry, permitted_data_sources=['synthetic'], critic_id matched to APPROVED reviews, '7 gate tests PASS'. A Wave-2 variant (v1.4.2-RC2, DEFECT-025) states critic_signoff/critic_id are still passed as None in the runner path - documentary, unauthenticated
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: NO (static): C RUNP:2012 gate = ExperimentGate(), critic_signoff=None (2023); B RUNP:1907/1918
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: PARTIALLY VERIFIED)
- Basis: Call-site defect established statically in A/B/C. External Gate actually loaded is BLOCKED (see Gate matrix). No Gate result exists.

### DEFECT-020 - HAC validity mask admits se=+Inf
- Original defect in canonical RC2 (Track A): PRESENT as a logic defect - VERIFIED (static): stats_ac_ci.py:650 valid=(~isnan(se))&(se>0) admits +Inf; runner passes this mask to _coverage_from_ci (RUNP:857-861), bypassing the finite/order re-check that runs only when valid_mask is None (CI:151-156). Runtime reachability NOT ESTABLISHED (latent)
- RC1 documentary remediation claim: EXISTS: finite beta/se/bounds, lo<=hi, independent re-validation in _coverage_from_ci; 'test_hac_invalid_ci PASS'
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: NO (static): stats_ac_ci.py SHA-256 c2840c37 identical in A, B and C; line 650 unchanged
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: PARTIALLY VERIFIED)
- Basis: Logic defect proven; empirical impact unknown (no run); fix absent in all available tracks.

### DEFECT-021 - No runtime comparison of source with pinned code manifest
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (static; P-10/P3-11 trace): content hash is self-referential, source_hash() print-only, never compared with frozen 28913cf6
- RC1 documentary remediation claim: EXISTS: fail-closed _verify_provenance_against_pinned_manifest() before workers (8 modules + Gate); manifest hash 517dc9f6
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: NO for code (static): C pins the frozen preregistration only, not code
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: VERIFIED)
- Basis: CORRECTED from Part 7C ledger VERIFIED: original defect verified in A/B/C, but the claim spans tracks and its fix component rests on unavailable RC1 code. Same claim-level split as DEFECT-016..020,022.

### DEFECT-022 - multiplicity_method='holm' metadata
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (static): RUNP:1910 multiplicity_method='holm', family_size_m=len(ci)+len(hac)=12 (RUNP:1911)
- RC1 documentary remediation claim: EXISTS: CONFIG multiplicity_method='none'. Static interaction: packaged Gate accepts only 'holm'/'bh' (experiment_gate.py:693-697), so 'none' would fail that check; N-23 s7.6 and the Wave-2 variant (DEFECT-026) say the same
- RC1 executable fix: NOT VERIFIED / NOT AVAILABLE
- Fix in Stage23 / Track C: NO (static): C RUNP:2029 multiplicity_method='holm'
- Closed across all relevant tracks: NO
- **Overall status: PARTIALLY VERIFIED** (previous 7C JSON: PARTIALLY VERIFIED)
- Basis: Severity MEDIUM in ledger (remediation report counts 'seven critical'). A 'none' vs 'holm' change is metadata only and implements no multiplicity control (DEFECT-023).

### DEFECT-023 - Fixed MC band does not control false acceptance
- Original defect in canonical RC2 (Track A): PRESENT - VERIFIED (deterministic arithmetic): code band = nominal +/-1.96*sqrt(p(1-p)/10000) (CI:187-189); existential family rule
- RC1 documentary remediation claim: Documented OPEN (no delta, no TOST adopted); no fix claimed
- RC1 executable fix: NOT APPLICABLE (no fix claimed); RC1 executable also unavailable
- Fix in Stage23 / Track C: NO
- Closed across all relevant tracks: NO (OPEN, owner decision required)
- **Overall status: VERIFIED** (previous 7C JSON: VERIFIED)
- Basis: Existence independent of RC1 executable. Numerical correction: for p=0.895 and the code's continuous band [0.89412,0.90588] (integer counts 8942..9058) exact binomial acceptance probability = 0.6105705842 (matches N-23 0.6106). Part 7C's 0.6230089888 is for 8941..9059, the 4-decimal rounded band, wider than the code band. RC1 Open Decision gives normal-approx 0.6139 but states '61.1%'. Qualitative conclusion unchanged. Closure OPEN.

Remediation Report counts "seven critical technical defects (016-022)"; the Defect Ledger lists DEFECT-022 as MEDIUM (six critical + one medium). No broad VERIFIED is assigned to any defect whose closure depends on the unavailable RC1 executable.

---

## 4. P-7 / P3-02 / P3-18 / N-20 / DEFECT-019 reconciliation

| Claim | Evidence class | Status | Evidence |
|---|---|---|---|
| 1. Canonical RC2 call site constructs ExperimentGate() without a Registry | static source | **VERIFIED** | RUNP:1893 gate = ExperimentGate(); constructor default registry=None (experiment_gate.py:473-479); same pattern B RUNP:1907, C RUNP:2012 |
| 2. Call site provides no critic signoff or critic ID | static source | **VERIFIED** | RUNP:1904-1905 critic_signoff=None, critic_id=None; B:1918, C:2023 |
| 3. Packaged Gate static decision logic yields BLOCK for those arguments | static source of the packaged file only | **VERIFIED** | Packaged V2 04_GOVERNANCE/experiment_gate.py (SHA-256 84312022F25BE588, 54,218 B): registry None => hypothesis_registered False (~L548); status check False; critic check requires hyp, APPROVED review, signoff=='APPROVED', non-empty critic_id (L562-582); ALLOW only if all checks pass (L720-722). File is the LF form of the tracked Gate d906f28b (CRLF reconstruction reproduces d906f28b; registry ae290d3c = LF of 77625706; gate_token 5dcd7a4a = LF of 173dbe49) |
| 4. Identity of the external Gate actually loaded by the runtime | documentary hash citations only | **BLOCKED** | Runner loads D:\ft_userdata\research_platform\experiment_engine\experiment_gate.py by path (RUNP:62-92). Expected external SHA-256 4126F6A68C89DAEF (Registry 60D67909) appears only in Stage18-21 text. Packaged Gate differs (84312022 != 4126F6A6). The Gate reviewed in N-23 is also not the packaged one (cites can_run_diagnostic L733-812; packaged L733 is can_run_exploratory). External file not available. |
| 5. Actual Gate result | none | **NOT VERIFIED** | Gate never invoked in any session; no verdict exists. The static BLOCK prediction (claim 3) is not a result. |

| ID | Reconciled status | Note |
|---|---|---|
| P-7 | **PARTIALLY VERIFIED** | 7C JSON: NOT VERIFIED; 7C narrative: BLOCKED. Claims 1-3 VERIFIED statically, claim 4 BLOCKED, claim 5 nonexistent |
| P3-02 | **PARTIALLY VERIFIED** | unchanged: call site + packaged-Gate prediction established; no actual verdict; external Gate unidentified |
| P3-18 | **BLOCKED** | unchanged: external Gate/Registry/hypotheses.jsonl not supplied |
| N-20 | **BLOCKED** | unchanged: packaged Gate/Registry differ in hash from the cited external files |
| DEFECT-019 | **PARTIALLY VERIFIED** | call-site defect VERIFIED in A/B/C; RC1 fix NOT VERIFIED; external Gate BLOCKED |

The static BLOCK prediction applies to the packaged file only and is not a Gate result. "Gate result" does not exist because the Gate was never invoked.

---

## 5. P3-05 - exact finite-sample SE ratios and coverage

### 5.1 What the canonical RC2 implementation does (stats_ac.py, SHA-256 f0491342...)
- `hac_prewhiten_regression` (L1269-1368) estimates one pooled phi from all replications' OLS residuals, quasi-differences y and every X column (first observation unscaled), and calls `newey_west_regression(y_pw, X_pw, lag=4, finite_sample_correction=...)`.
- The runner passes `finite_sample_correction=True`, `use_t=True` (RUNP:850-853). Inside `newey_west_regression` (L171-175) S is multiplied by n/(n-k) = 300/298 = 1.006711409396 **once**, i.e. SE x 1.003350093136. The recoloring step multiplies SE by sqrt(lr_factor)=1/(1-phi) only; the correction is not re-applied. The returned `df` is n-k = 298.
- The CI is built by `stats_ac_ci.hac_ci_from_stats(beta, se, df=out['df'], use_t=True)` (CI:638-656) with crit = t_(0.975, 298) etc.: 90%: 1.649982975996; 95%: 1.967956506497; 99%: 2.592427731944. This **matches** the CI implementation (same df, same quantile convention). The interval is centred on the pre-whitened slope, not on OLS.
- "Ratio" below means returned SE divided by the true sampling SD of the returned (pre-whitened) slope, for which the NW SE of the transformed regression is consistent.

### 5.2 Were the earlier numbers asymptotic?
Yes. Part 7's preliminary report section 6 (values 2.0000, 1.6667, 5.0473) uses population phi (0.5, 0.4, 0.8), the population Bartlett(L=4) NW expectation (1.0000, 1.0000, 1.00945) and no n/(n-k). Its coverage table (e.g. N2 0.999033/0.999917/0.99999978) is reproduced here to all printed digits as P(|Z| <= t_crit x asymptotic ratio). So the coverage table did **not** use finite-sample ratios.

### 5.3 Ratios
N10 score autocovariances (phi=0.8): Gamma_s(0)=0.11808, Gamma_s(1)=-0.00512, higher = 0; true LRV 0.10784; NW(L=4) 0.109888; NW/true SE ratio 1.0094508893.

| Case | Asymptotic ratio (Part 7 "returned") | Finite-sample, deterministic part (x sqrt(300/298)) | Finite-sample with exact E[phi-hat] (R->inf) |
|---|---:|---:|---:|
| AC-N2 (rho=0.5) | 2.0000000000 | 2.0067001863 | 1.9737560657 (E[phi-hat]=0.4916544599) |
| AC-N6 (rho=0.4) | 1.6666666667 | 1.6722501552 | NOT COMPUTED EXACTLY (x-dependent heteroskedasticity; d ln ratio / d phi = 1.667) |
| AC-N10 (H=5) | 5.0472544465 | 5.0641632190 | 4.8523795360 (E[phi-hat]=0.7912709350) |

Method for E[phi-hat]: with x independent of the errors (N2, N10), r = M eps, M = Q - uu', u uniform on the unit sphere of 1-perp; the exact identities E[uu']=Q/d and E[u_iu_ju_ku_l]=(delta delta + ...)/(d(d+2)) give E[r'Lr] and E[r'r] in closed form; pooled phi-hat -> E[r'Lr]/E[r'r] as R grows. The identity was validated deterministically (no RNG) on a 3x3 case by equispaced-angle quadrature (`p3_05_identity_check.py`, error 2e-16). For N2 the code's initial error variance is 4/3 (NEW-P7D-01) and is used exactly. The phi-hat-adjusted column holds the NW/true factor at its asymptotic value (second-order approximation) and is a ratio-of-expectations limit; R=10,000 is finite.

### 5.4 Implied coverage with full precision
Coverage = P(|Z| <= t_crit x ratio) treats SE as non-random and the numerator as normal; the last column replaces the numerator by t_298 as a sensitivity. **This is a mathematical consistency calculation, not a Monte Carlo prediction**; it ignores the sampling variability and kernel bias of the HAC SE.

| Case | Ratio basis | SE ratio | Level | t-crit (df=298) | Miss prob. (normal numerator) | Coverage (normal numerator) | Coverage (t298 numerator, sensitivity) |
|---|---|---:|---:|---:|---:|---:|---:|
| N2 | asymptotic (as in Part 7) | 2.0000000000 | 90% | 1.6499829760 | 9.669656e-04 | 0.999033034408558 | 0.998915619735705 |
| N2 | asymptotic (as in Part 7) | 2.0000000000 | 95% | 1.9679565065 | 8.288099e-05 | 0.999917119008023 | 0.999896785406692 |
| N2 | asymptotic (as in Part 7) | 2.0000000000 | 99% | 2.5924277319 | 2.161825e-07 | 0.999999783817546 | 0.999999600274314 |
| N2 | asymptotic x sqrt(n/(n-k)) | 2.0067001863 | 90% | 1.6499829760 | 9.295618e-04 | 0.999070438158755 | 0.998956095196134 |
| N2 | asymptotic x sqrt(n/(n-k)) | 2.0067001863 | 95% | 1.9679565065 | 7.844601e-05 | 0.999921553992492 | 0.999902040259033 |
| N2 | asymptotic x sqrt(n/(n-k)) | 2.0067001863 | 99% | 2.5924277319 | 1.969164e-07 | 0.999999803083610 | 0.999999633059724 |
| N2 | fs + exact E[phi-hat] (R->inf) | 1.9737560657 | 90% | 1.6499829760 | 1.127298e-03 | 0.998872701754390 | 0.998742620958419 |
| N2 | fs + exact E[phi-hat] (R->inf) | 1.9737560657 | 95% | 1.9679565065 | 1.026395e-04 | 0.999897360548676 | 0.999873513928063 |
| N2 | fs + exact E[phi-hat] (R->inf) | 1.9737560657 | 99% | 2.5924277319 | 3.107300e-07 | 0.999999689270037 | 0.999999442281685 |
| N6 | asymptotic (as in Part 7) | 1.6666666667 | 90% | 1.6499829760 | 5.960043e-03 | 0.994039957480265 | 0.993675669651117 |
| N6 | asymptotic (as in Part 7) | 1.6666666667 | 95% | 1.9679565065 | 1.038338e-03 | 0.998961662381420 | 0.998838513424286 |
| N6 | asymptotic (as in Part 7) | 1.6666666667 | 99% | 2.5924277319 | 1.555259e-05 | 0.999984447407176 | 0.999978784354768 |
| N6 | asymptotic x sqrt(n/(n-k)) | 1.6722501552 | 90% | 1.6499829760 | 5.794585e-03 | 0.994205415267934 | 0.993846864050058 |
| N6 | asymptotic x sqrt(n/(n-k)) | 1.6722501552 | 95% | 1.9679565065 | 9.986188e-04 | 0.999001381208567 | 0.998881403422311 |
| N6 | asymptotic x sqrt(n/(n-k)) | 1.6722501552 | 99% | 2.5924277319 | 1.456358e-05 | 0.999985436418446 | 0.999980055829156 |
| N10 | asymptotic (as in Part 7) | 5.0472544465 | 90% | 1.6499829760 | 8.230016e-17 | 1.000000000000000 | 0.999999999999997 |
| N10 | asymptotic (as in Part 7) | 5.0472544465 | 95% | 1.9679565065 | 2.997873e-23 | 1.000000000000000 | 1.000000000000000 |
| N10 | asymptotic (as in Part 7) | 5.0472544465 | 99% | 2.5924277319 | 4.030526e-39 | 1.000000000000000 | 1.000000000000000 |
| N10 | asymptotic x sqrt(n/(n-k)) | 5.0641632190 | 90% | 1.6499829760 | 6.500005e-17 | 1.000000000000000 | 0.999999999999997 |
| N10 | asymptotic x sqrt(n/(n-k)) | 5.0641632190 | 95% | 1.9679565065 | 2.145878e-23 | 1.000000000000000 | 1.000000000000000 |
| N10 | asymptotic x sqrt(n/(n-k)) | 5.0641632190 | 99% | 2.5924277319 | 2.261588e-39 | 1.000000000000000 | 1.000000000000000 |
| N10 | fs + exact E[phi-hat] (R->inf) | 4.8523795360 | 90% | 1.6499829760 | 1.181692e-15 | 0.999999999999999 | 0.999999999999973 |
| N10 | fs + exact E[phi-hat] (R->inf) | 4.8523795360 | 95% | 1.9679565065 | 1.306110e-21 | 1.000000000000000 | 1.000000000000000 |
| N10 | fs + exact E[phi-hat] (R->inf) | 4.8523795360 | 99% | 2.5924277319 | 2.739537e-36 | 1.000000000000000 | 1.000000000000000 |

(Normal-numerator miss probabilities for N10 are 1e-16..1e-39; coverage prints as 1 to double precision. See the JSON `p3_05.math_results.coverage_rows` for 20-digit strings.)

### 5.5 Conclusion
- n/(n-k): applied **once**, **not** included in the earlier ratios, **not** double-counted in recoloring.
- Earlier "returned" ratios are asymptotic; finite-sample ratios differ by +0.335% (deterministic part) and by -1.3% (N2) / -3.9% (N10) when the exact E[phi-hat] is used.
- t critical values and df match the actual CI code (298; t quantile).
- All three cases remain far above 1 (about 2, 1.67, 4.9-5.1): intervals are strongly over-conservative (AC-N2 miss about 1e-3 at 90%, 1e-4 at 95%, 2e-7 at 99%; AC-N6 6e-3, 1e-3, 1.5e-5; AC-N10 about 1e-15 or less). This holds under every convention shown, so the **code-defect conclusion (double recolouring of an already quasi-differenced regression) is unchanged and independent of the Andrews-Monahan (1992) attribution, which stays NOT VERIFIED** (primary text unavailable). P3-05 overall: **PARTIALLY VERIFIED**.
- Open: exact AC-N6 finite-sample ratio; NW kernel bias and SE randomness (need simulation, prohibited).

---

## 6. RC1 document read-depth reconciliation

### 6.1 The six canonical V2 RC1 documents (07_TRACK_B_RC1_DOCUMENTS)
Byte size, newline count (`wc -l`), full SHA-256 recomputed from the pinned archive. "Read in 7D" refers to this session.

| Document | Bytes | Newlines | SHA-256 | Read in 7D |
|---|---:|---:|---|---|
| AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md | 13,973 | 243 | `af11818ccfda0548bb422d1d8c83a2b57a72661deab56d4d85ad7bcb9ea0566f` | ALL LINES DISPLAYED AND READ (display cut at 330 columns hid 207 chars of long table-row/bullet tails; not individually verified) |
| AC11_CRITICAL_REMEDIATION_REPORT.md | 10,072 | 218 | `1547e1d7a8413f439f115ef91a33fb3aa5397bd8eca83ab86e63df597a3f6bc0` | ALL LINES DISPLAYED AND READ |
| AC11_OWNER_DECISION_MEMO.md | 4,744 | 111 | `2453965797064611a81b2414485ae40990e2a30c8a24e39d9a2a1e500a3588a8` | ALL LINES DISPLAYED AND READ |
| AC11_MULTIPLE_TESTING_OPEN_DECISION.md | 6,571 | 151 | `a1f8385af2c8dfa9b8cc91a3e9716fbecdf3b10efff5c839c21d49b0fb15a54a` | ALL LINES DISPLAYED AND READ |
| AC11_MULTIPLE_TESTING_POLICY.md | 11,628 | 150 | `c2d4a9c594f8902ccfa53930973bc880341bb10d201a75fcf3bee11a2edf5245` | ALL LINES DISPLAYED AND READ (display cut at 380 columns hid 91 chars of long table-row/bullet tails; not individually verified) |
| AC11_DEFECT_LEDGER.md | 4,158 | 53 | `5cc682dd626848e4247dd2224da61edd7d63ebf9cfab1bb13e76f02b3cbe2097` | ALL LINES DISPLAYED AND READ |

Notes: the Remediation Report, Owner Memo and Defect Ledger were displayed without any column cut; the preregistration (cut 330; its long row 6 was viewed separately), Open Decision (cut 420) and Policy (cut 380, conservative upper bound) had a few long lines clipped, so a few table-row tails are "not individually verified". The Remediation Report contradiction in Part 7C (JSON fully_read vs report 'claimed read' vs task text 'headings only') is resolved for 7D: the V2 canonical copy was read in full; 7C's own depth cannot be re-established.

### 6.2 Differing handoff versions (identified separately; different release line v1.4.2-RC2)
Located in handoff ZIP `AC11_EXTERNAL_CRITIC_HANDOFF_20261202_v2.zip` (SHA-256 02e28c8b...d17a) at `02_RC2_CANONICAL_BASELINE/NONCANONICAL_HISTORICAL/docs/` and `16_PREVIOUS_AUDITS/` (identical copies).

| Document | Bytes | Lines | SHA-256 | Identity | Read in 7D |
|---|---:|---:|---|---|---|
| AC11_CRITICAL_REMEDIATION_REPORT.md | 16,110 | 333 | `50f78a430578d7048a4b2847459c7acdbea2d3f0129c5ee8af49241cb1375071` | v1.4.2-RC2 'two-wave' remediation report (package AC11_AUTONOMOUS_RELEASE_v1.4.1-rc2); adds DEFECT-024..030 and manifest hash 8151fa99; NOT the V2 RC1 document | PARTIALLY READ: header, executive summary, full Wave-2 section (DEFECT-024..030), SHA table and test-results section displayed; Wave-1 section (lines ~25-138) seen only through grep hits; 'Open issues' heading to EOF not displayed |
| AC11_OWNER_DECISION_MEMO.md | 7,456 | 146 | `ea90a85c2a1d321732d7e4eb75ca275712fc75e09284e41364450cbcf867bea1` | v1.4.2-RC2 owner memo (decisions D1''..D13''; manifest hash 8151fa99); NOT the V2 RC1 memo | PARTIALLY READ: lines 1-15 plus ~30 grep-matched lines; remaining body unread |
| AC11_DEFECT_LEDGER.md | 6,580 | 66 | `f1a0c2381c644339de4b8e03d9d4d6fed0d64da3092a03c4c3b56d4f8bc41b9b` | v1.4.2-RC2 defect ledger (first-wave table + wave-2 additions); NOT the V2 RC1 ledger | PARTIALLY READ: lines 1-14 plus grep-matched lines; remaining rows unread |

The other three RC1 documents (prereg draft, Open Decision, Policy) are byte-identical in the handoff copies. The variants introduce defect IDs DEFECT-024..030 (documentary claims about an unavailable v1.4.2-RC2 executable, manifest hash 8151fa99...). They are listed in a side list in the ledger (NOT REVIEWABLE - SOURCE MATERIAL MISSING) and are not counted as audit findings. Unread exact parts: see the "Read in 7D" column.

---

## 7. N-23 - final review status
- File: `05_HISTORICAL_INDEPENDENT_CRITIC_REVIEW/AC11_INDEPENDENT_FINAL_METHODOLOGICAL_REVIEW.md`, 806 lines, 75,480 bytes, SHA-256 `f32668cc2fed5b2f71fd6e082ca18bb9a2d199b6c365078c63928ff64b7bef9b`.
- 7C depth: header, s0, s1.1-1.4, s9 table, s11, headings. 7D depth: Line-level pass over all 806 lines. The viewer truncated 96 lines longer than 190 columns; about 4.3 KB (5.7% of bytes) of long table-row/paragraph tails were NOT displayed. Not claimed as byte-complete.
- Track identity: RC4 line (branch ac11-rc4-remediation): RC4 runtime, RC4-DRAFT prereg 663BE968, task_count 275, task manifest 959504f0; explicitly NOT canonical RC2 (278 tasks).
- Artifacts actually examined by the reviewer: HYBRID_AC11_INDEPENDENT_AUDIT.zip (unpacked under D:\ft_userdata/tmp_ac11_primary/); AC11_REVIEW_HANDOFF/ (code, governance, tests, 01_PREREGISTRATION, 07_existing_validation_results); RC4 canonical ac11_runner_common.py (cited lines 190-194, 217-218, 782-805, 840-929); experiment_gate.py (cites can_run_confirmatory L486-719, Phase A L622-707, can_run_diagnostic L733-812); Diagnostic Variant A log ac11_diagnostic_run_275_tasks.log, checkpoint ci_coverage_confirm_A_resume_checkpoint.json (615,057 B), confirmatory_run_304_tasks.log; supplement 01/07 (hypotheses.jsonl AC-11-CI-DIAGNOSTIC), Owner Decision Log/Package, MISSING_EVIDENCE.md, COMPUTATION_MATRIX.md.
- Full-hash identification: **not possible**. Only prefixes are cited: prereg F79AFAF6 (full value known from V2), AF11818C (= V2 RC1 draft af11818c), 92ce9ada (= RC3 prereg per 7C), 663BE968 (= RC4 LF-normalised per 7C), 635182FC, 7346062D, 51F7EA46, C5E2F722, D59428C0 (not found), STOP 61178bce, task manifest 959504f0. No hash is given for the runner, Gate, logs or checkpoint examined; its Gate cannot be the V2 packaged Gate (can_run_diagnostic absent there). Cited RC4 line numbers do not match the available snapshot (7C).
- RC4-specific findings (not transferable): two-level prereg identification misalignment (verify_preregistration_identity F79AFAF6 vs RC4 release lock 663BE968); task_count / DGP_SIZE_VALID_CI = 275 (83 null + 3x64) vs RC2 278; RC4 CONFIG multiplicity_method='none' (RC2 call site passes 'holm'); Diagnostic Variant A run (seed 5449285038804078282, 275 tasks) and STOP-timestamp contradiction; RC4 release lock fields; RC1/RC2/RC4 version alignment (GOV-04).
- Genuinely cross-track claims transferable at claim level to canonical RC2 (each independently re-checked against the packaged/RC2 source where noted): S-01 / DEFECT-023 false acceptance: exact integer-band value 0.61057 reproduced in 7D (also N-12, P3-16); Gate Phase A advisory/fail-open and 'none' not in {'holm','bh'}: statically consistent with packaged Gate L693-697 (packaged file only); family_size_m = number of methods (12), not |F|: RC2 call site RUNP:1911; beta1=0.10 in claim-bearing task map without report-only flag (cf. N-24); governance state: critic PENDING, can_run_confirmatory NOT ALLOW, PAUSED, STOP.
- Not transferable: RC4 line numbers, task counts, release-lock hashes, CONFIG values and the Variant A diagnostic run.
- New non-duplicative findings: NONE applicable to canonical RC2: S-01=DEFECT-023/P3-16/N-12; beta1=0.10=N-24; Gate advisory=N-10/P3-02; 'none' invalid for Gate = DEFECT-022 interaction already in review s7.6. ID-namespace note: the review's DEFECT-001..011 and GOV-01..05 are a different numbering from Track-B ledger DEFECT-001..023; do not conflate.
- **N-23 status: PARTIALLY VERIFIED.** Track attribution RC4 resolved; line-level pass completed except ~5.7% display-truncated tails; reviewed artifacts not authenticated by full hashes; reviewer independence self-declared only. Resolving track attribution is not the same as completing or authenticating the review.

---

## 8. Evidence ledger reconciliation

### 8.1 ID and count verification
- Part 7C JSON: 77 records, 77 unique IDs. Groups: DEFECT 8, N 38, P 10, P3 19, NEW-P7 2 (report reports "P: 29" = P 10 + P3 19).
- 75 originals (N-01..N-38 = 38; P-1..P-10 = 10; P3-01..P3-19 = 19; DEFECT-016..023 = 8) + NEW-P7-01 + NEW-P7-02 = 77; NEW-P7-03 merged into P-9 (Stage25 s6.3).
- 7D adds NEW-P7D-01 (section 9) = 78 unique records.

### 8.2 Status totals recomputed from records
| Status | 7C JSON recomputed (77) | Inherited 77 after 7D | 7D ledger (78) |
|---|---:|---:|---:|
| VERIFIED | 34 | 33 | 34 |
| REFUTED | 0 | 0 | 0 |
| PARTIALLY VERIFIED | 34 | 36 | 36 |
| CONDITIONAL | 0 | 0 | 0 |
| NOT VERIFIED | 4 | 3 | 3 |
| NOT REVIEWABLE — SOURCE MATERIAL MISSING | 3 | 3 | 3 |
| BLOCKED | 2 | 2 | 2 |

7C's stated totals (34/34/4/3/2) are reproduced exactly from its records. The earlier "snapshot" totals (43/28/3/2/1 CONDITIONAL) are not reproducible and are discarded.

### 8.3 Status changes made in 7D
| ID | 7C status | 7D status | Reason |
|---|---|---|---|
| P-7 | NOT VERIFIED | PARTIALLY VERIFIED | 7D: NOT VERIFIED->PARTIALLY VERIFIED after splitting claims; closure BLOCKED by external Gate identity |
| DEFECT-021 | VERIFIED | PARTIALLY VERIFIED | 7D: VERIFIED->PARTIALLY VERIFIED; defect existence verified, remediation claim depends on unavailable RC1 executable; consistent with DEFECT-016..020,022 |
| NEW-P7D-01 | None | VERIFIED | new in 7D |

All other records retain their 7C status as provisional evidence; they were not re-derived record by record. The ledger fields separate `finding_existence`, `track_specific_implementation_status`, `evidential_confidence` and `closure_status`; the confidence rule is mechanical (VERIFIED+static/deterministic = HIGH; other VERIFIED/PARTIALLY = MEDIUM; NOT VERIFIED = LOW; BLOCKED/NR = NOT ASSESSABLE) and flagged as such. No record is CLOSED.

### 8.4 Compact ledger view
| ID | Severity | Status | Finding existence | Evidential confidence | Closure |
|---|---|---|---|---|---|
| P3-01 | CRITICAL | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-02 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-03 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-04 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-05 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-06 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-07 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-08 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-09 | HIGH | NOT VERIFIED | NOT ESTABLISHED | LOW | OPEN |
| P3-10 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-11 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-12 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-13 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-14 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-15 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-16 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P3-17 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P3-18 | BLOCKED | BLOCKED | UNDETERMINABLE (source unavailable) | NOT ASSESSABLE | BLOCKED |
| P3-19 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-01 | CRITICAL | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-02 | CRITICAL | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-03 | CRITICAL | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-04 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-05 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-06 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-07 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-08 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-09 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-10 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-11 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-12 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-13 | LOW | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-14 | HIGH | VERIFIED | ESTABLISHED | MEDIUM | OPEN |
| N-15 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-16 | LOW | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-17 | LOW | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-18 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-19 | HIGH | NOT REVIEWABLE — SOURCE MATERIAL MISSING | NOT REVIEWABLE (source missing) | NOT ASSESSABLE | NOT REVIEWABLE (source missing) |
| N-20 | CRITICAL | BLOCKED | UNDETERMINABLE (source unavailable) | NOT ASSESSABLE | BLOCKED |
| N-21 | HIGH | NOT REVIEWABLE — SOURCE MATERIAL MISSING | NOT REVIEWABLE (source missing) | NOT ASSESSABLE | NOT REVIEWABLE (source missing) |
| N-22 | HIGH | NOT VERIFIED | NOT ESTABLISHED | LOW | OPEN |
| N-23 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-24 | HIGH | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-25 | HIGH | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-26 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-27 | HIGH | NOT VERIFIED | NOT ESTABLISHED | LOW | OPEN |
| N-28 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-29 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-30 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-31 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-32 | LOW | VERIFIED | ESTABLISHED | MEDIUM | OPEN |
| N-33 | LOW | NOT REVIEWABLE — SOURCE MATERIAL MISSING | NOT REVIEWABLE (source missing) | NOT ASSESSABLE | NOT REVIEWABLE (source missing) |
| N-34 | LOW | VERIFIED | ESTABLISHED | HIGH | OPEN |
| N-35 | LOW | VERIFIED | ESTABLISHED | MEDIUM | OPEN |
| N-36 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-37 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| N-38 | LOW | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P-1 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-2 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-3 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-4 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-5 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-6 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-7 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-8 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| P-9 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| P-10 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| DEFECT-016 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-017 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-018 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-019 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-020 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-021 | CRITICAL | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-022 | MEDIUM | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| DEFECT-023 | MEDIUM | VERIFIED | ESTABLISHED | HIGH | OPEN |
| NEW-P7-01 | LOW | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| NEW-P7-02 | LOW | PARTIALLY VERIFIED | PARTIALLY ESTABLISHED | MEDIUM | OPEN |
| NEW-P7D-01 | LOW | VERIFIED | ESTABLISHED | HIGH | OPEN |

---

## 9. New finding NEW-P7D-01 (LOW, VERIFIED)
AC-N2 (`dgp_ac.py:94-105`, identical SHA-256 dd2aa58c... in Tracks A/B/C): the initial error is drawn with variance sigma^2/(1-rho^2)=4/3 (L102), whereas the docstring promises "stationary unit unconditional variance". Var(eps_t) = 1 + (1/3)rho^(2t) decays geometrically; effect on E[phi-hat] about 1e-5. Documentation/code mismatch; no coverage consequence identified. Non-duplication: searched PART_123.txt (N, P3), the Part 7 preliminary report/ledger and the 7C ledger - no entry on N2 initial conditions (N-38 covers N4 docstring, N9 indexing, t5 helper only; P3-05 concerns hac_prewhiten). N3/N7/N6/N12 initial draws checked consistent. No remediation is proposed.

---

## 10. Discrepancies between the task description and the retrieved artifacts
1. Task text says Part 7C Section 4 marks DEFECT-016..022 VERIFIED. The retrieved 7C report (commit 655d72d, 473 lines) marks the RC1 documentary claims for DEFECT-016..023 'NOT VERIFIED' in its executable column and has no per-defect VERIFIED marks in section 4; no 'final claim-level summary' marking 016-020,022 PARTIALLY VERIFIED exists in the retrieved text (only section 11 for P3-04/05/17).
2. Task text says the 7C JSON marks DEFECT-016,017,018,019,022 VERIFIED and P-7 VERIFIED. The retrieved JSON (identical in commits 97c23be and 655d72d) marks DEFECT-016..020 and 022 PARTIALLY VERIFIED, DEFECT-021 and DEFECT-023 VERIFIED, P-7 NOT VERIFIED. Contradictions actually found: DEFECT-021 VERIFIED vs its PARTIALLY VERIFIED siblings; P-7 NOT VERIFIED (JSON) vs BLOCKED (report sections 5 and 13).
3. 7C report says the canonical Remediation Report copy was 'claimed read' while its JSON lists it as fully_read; the handoff variants were not read by 7C and belong to a different release line (v1.4.2-RC2).
4. 7C 'exact binomial 0.6230' uses the 4-decimal rounded band (8941..9059); the code band gives 8942..9058 and 0.61057.
5. P3-05 ratios named 'returned' (2.0000/1.6667/5.0473) come from the preliminary Part 7 report section 6, not from the 7C report; they are asymptotic and exclude n/(n-k) and phi-hat bias; the coverage table used them unchanged.
6. 7C says V2 has 86 entries and SHA256SUMS fully matched: 7D recomputed 85 hashed files OK plus SHA256SUMS.txt itself = 86 entries, 0 failures.

---

## 11. Remaining blockers
1. RC1 executable ZIP 4AA26D15AE4C...FBBA (code manifest 517dc9f6...) - not recovered (no repository or nested ZIP matches); v1.4.2-RC2 'Wave-2' executable also unavailable
2. External Gate/Registry actually loaded (expected 4126F6A6... / 60D67909..., hypotheses.jsonl e4f031c3...) - files not supplied; no Gate result exists
3. Primary texts: Andrews-Monahan 1992, Andrews 1991 final, Politis-Romano-Wolf, Kunsch 1989, Shao 2010 (P3-04/P3-05/P3-17 attribution)
4. Original bodies of N-19, N-21, N-33; Part 5/Part 6/Appendix C (Addendum A)
5. Validation A/B runner_ac.py 2f7e1ee6... and focused configs
6. Unread: ~5.7% display-truncated tails of N-23; Wave-2 variants of Remediation Report/Owner Memo/Defect Ledger (partial); Stage18-20 bodies; Stage21-25 beyond selected sections; per-function bodies of test_defect_fixes.py and test_e2e_dev_serial.py
7. Exact finite-sample SE ratio for AC-N6 (x-dependent heteroskedasticity prevents the closed-form E[phi-hat]); Newey-West kernel finite-sample bias and SE randomness for all three cases (would need simulation - prohibited)
8. External trusted timestamp; origin of the '153 cells' figure

---

## 12. Final governance status

Part 7 as a whole is **not** complete: RC1 executable source and the external Gate are unavailable, primary literature is unread, and several documents remain partially read. Reconciling these inconsistencies does not close any finding.

Established statically (not empirical, not a Gate result): pinned source/V2 identity; canonical RC2 seed defect; call-site Gate arguments; packaged-Gate BLOCK prediction; STOP/resume/merge validation defects recorded in the ledger; the hac_prewhiten SE inflation derivation.

**Final verdict: NOT APPROVED. No positive verdict is given.**

Research Status = PAUSED
STOP = PRESENT
can_run_confirmatory = NOT ALLOW
AC-11 PASS = NOT ESTABLISHED

Static inspection is not a Gate result. Nothing in this report authorises any run, remediation or governance change.
