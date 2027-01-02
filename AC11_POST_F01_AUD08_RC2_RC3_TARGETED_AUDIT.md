# HYBRID AC-11 — POST F-01 CLOSURE: TARGETED AUD-08 + RC2/RC3 SOURCE RECONCILIATION AUDIT

**Assignment:** Targeted technical audit of two open items from the independent final F-01 V2 audit:
1. AUD-08 — handling of non-finite standard errors in hypothesis-testing masks (`stats_ac.py`).
2. AUD-11 — determination of the exact target source tree for possible F-01 fix adoption: D1-designated RC2 canonical code vs current RC3/staging root tree.

**Governance state (unchanged, not modified by this audit):** STOP = ACTIVE; Research Status = PAUSED; can_run_confirmatory = NOT ALLOW; owner approval = false; D9 formal owner-log status = PENDING; VALID_LOCK = NOT PROVISIONED; F-M02 V4 separate owner acceptance = PENDING.

**Scope discipline:** F-01 is technically closed (verdict: APPROVE WITH LIMITED NON-BLOCKING DOCUMENTATION NOTES). This audit does NOT reopen F-01, does not modify any F-01 candidate file, does not fix P-01/P-02/P-03, runs no AC-11 runner, no Monte Carlo, no confirmatory execution. All tests below are isolated synthetic calls with manually supplied arrays; no runner, no DGP, no seed, no Monte Carlo.

---

## Part A — AUD-08 verdict (hypothesis-testing masks, non-finite SE)

### A.1 Exact occurrences

All three occurrences below are in `stats_ac.py`. The identical expressions exist in the F-01 candidate, the RC2 canonical baseline, and the root `02_SOURCE_CODE/` tree (all three trees share blob `cdcf5795...` for `stats_ac.py` at commit `c37545c3`, SHA-256 `F0491342…`). The F-01 candidate modified `stats_ac.py` (Fix B: CI path only) but left all three t-statistic masks untouched.

| # | File | Line | Function | Mask expression | What it gates |
|---|------|------|----------|-----------------|---------------|
| 1 | `AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_2027-01-01/candidate/stats_ac.py` | 188 | `newey_west_regression` | `~np.isnan(se) & (se > 0)` | `t_stat[mask] = beta[mask] / se[mask]`; `p_val[mask] = _t_two_sided_p(...)` |
| 2 | same file | 1252 | `hc_robust_regression` | `~np.isnan(se) & (se > 0)` | `t_stat[mask] = beta[mask] / se[mask]`; `p_val[mask] = _t_two_sided_p(...)` |
| 3 | same file | 1350 | `hac_prewhiten_regression` | `(~np.isnan(se_recolored)) & (se_recolored > 0)` | `p_val_recolored[mask] = _t_two_sided_p(t_stat_recolored[mask], df)` |

Additional mask in the same file (already fixed by F-01 Fix B, listed for completeness):
- Line 1385, `hac_confidence_intervals`: `base_valid = np.isfinite(beta) & np.isfinite(se) & (se > 0) & np.isfinite(crit)` + `bounds_valid` re-check — `se = +Inf` is correctly excluded here.

Non-mask `isnan` uses in `stats_ac.py` (not AUD-08 subjects): line 94 (`_safe_se_from_var` variance-NaN handling), line 300 (KV null-sim cleanup), line 403 (`rejection_mask_from_t`, see data flow below), line 1308 (AR residual cleanup in prewhitening).

### A.2 Per-occurrence data-flow analysis

**Common input and SE generation:** All three functions compute SE via `_safe_se_from_var(var_diag, scale)` where `var_diag = diag(vcov)`, `vcov = XtX_inv @ S @ XtX_inv` (Newey-West / HC / prewhitened HAC). `_safe_se_from_var` (lines 78–107):
- NaN variance → NaN SE
- Negative variance, `|v| <= 1e-9*scale` → SE = 0.0
- Negative variance, materially invalid → NaN SE
- Positive variance → `sqrt(v)`; SE < 1e-10 → NaN, else SE
- **There is NO `np.isfinite`/`np.isinf` guard on the variance input or on the computed SE.** Synthetic test (Section A.4) confirms: variance `= +Inf` → SE `= +Inf` (sqrt of +Inf passes all checks).

**Mask semantics (`~np.isnan(se) & (se > 0)`):**
| se value | `~np.isnan(se)` | `se > 0` | Mask | Consequence |
|---|---|---|---|---|
| NaN | False | False | False | excluded (t_stat remains NaN) |
| +Inf | True | True | **TRUE** ← defect | t = beta / +Inf = 0.0; p = 1.0 |
| -Inf | True | False | False | excluded |
| 0.0 | True | False | False | excluded |
| finite > 0 | True | True | True | normal path |

**Consequence when se = +Inf (beta finite):** `t_stat = 0.0`, `p_val = _t_two_sided_p(0.0, df) = 1.0` exactly (verified synthetically). `rejection_mask_from_t` (line 396–403, `(~np.isnan(col)) & (np.abs(col) > crit)`) returns False for t = 0.0 → counted as a **valid non-rejection**. In `newey_west_regression_fixedb_kv` (line 367), `abs_t_obs = |t_stat[:, 1]|` = 0 → KV p-value ≈ 1.0 → non-rejection. The invalid replication is silently treated as a valid non-rejection in size/power summaries; invalidity is NOT recorded anywhere.

**Occurrence 3 (prewhiten/recolor):** `se_recolored = se_pw * sqrt(lr_factor)`, `lr_factor = 1 / max(1e-12, (1-phi)^2)` with phi clamped to [-0.99, 0.99] → lr_factor ∈ [1, 1e4]. If `se_pw = +Inf`, `se_recolored = +Inf`, passes the line-1350 mask, same silent non-rejection consequence.

**Downstream consumers of t_stat/p_val from these functions:** `rejection_mask_from_t` (line 396–403) and `newey_west_regression_fixedb_kv` (line 367–382). Neither applies an `np.isfinite` guard on `t_stat` before rejection counting. The CI path (`hac_ci_from_stats`, `hac_confidence_intervals`, `_coverage_from_ci`) IS guarded by F-01 Fixes A/B/C — but the hypothesis-testing (t-statistic) path is not.

### A.3 Upstream reachability trace

| Question | Answer |
|---|---|
| Can variance/covariance produce +Inf? | Yes, via floating-point overflow: `XtX_inv = np.linalg.inv(XtX)` raises `LinAlgError` only for exactly singular matrices; near-singular XtX yields large finite inverse entries, and `vcov = XtX_inv @ S @ XtX_inv` can overflow to +Finite→+Inf when entries exceed ~1e308. `S` overflows if residuals or X are huge. |
| Is +Inf merely theoretical or reachable under actual code? | Theoretically possible; reachable only under extreme / ill-conditioned inputs (huge-magnitude X or y, near-perfect collinearity). Under normal synthetic DGPs (standardized regressors, n = 300) `var_diag` is O(1) and SE is finite — not reachable in practice. |
| Overflow/invalid arithmetic handled upstream? | No. `_safe_se_from_var` checks NaN and negative variance but not +Inf. `np.linalg.inv` has no overflow guard. |
| Downstream quality validation of invalid results? | CI path: yes (F-01 Fixes A/B/C). t-test path: no — no function validates `t_stat`/`p_val` finiteness before aggregation. |
| Separate invalid-fraction accounting? | `_coverage_from_ci` tracks `invalid_fraction` for CI coverage, but no equivalent accounting exists for t-test/p-value rejections. |
| Runner stops/flags on such values? | Not applicable to this audit (runners not executed; static inspection only). No such guard found in the inspected source. |

### A.4 Synthetic test evidence (isolated, non-confirmatory)

Script: `aud08_synthetic_check.py` (deterministic, manually supplied arrays, no runner/DGP/seed/Monte Carlo; scipy available). Results:

1. `mask = ~np.isnan(se) & (se > 0)` for `se = [+Inf, -Inf, NaN, 0.0, 0.1, -0.1]` → `[True, False, False, False, True, False]`. **+Inf passes the mask.**
2. `beta = 0.5, se = +Inf` → `t = 0.0`, `p = 1.0` exactly → counted as non-rejection.
3. `rejection_mask_from_t(t = [0.0, 2.5, NaN], crit = 1.96)` → `[False, True, False]` — t = 0 not rejected.
4. `_safe_se_from_var(var = [+Inf, 1e-8, -1.0, NaN])` → `[inf, 1e-04, nan, nan]` — **+Inf variance passes through to SE = +Inf; no isinf guard.**

### A.5 Reachability assessment (AUD-08 item E)

Classified per the required distinction:
1. **Reachable material defect under actual code?** Not under normal DGPs. Requires upstream overflow.
2. **Theoretically possible but unreachable input under realistic conditions?** **Yes.** `se = +Inf` requires `var_diag = +Inf` (floating-point overflow in `XtX_inv @ S @ XtX_inv`), reachable only with extreme/ill-conditioned inputs. The code path exists, no upstream validation rejects it, and no downstream consumer guards against it.
3. **Condition already rejected by upstream validation?** No — `_safe_se_from_var` has no `np.isfinite` check.
4. **Owner decision rather than code modification?** The classification itself is technical; the decision whether to fix before confirmatory use is an owner decision (Part D).

### A.6 Statistical consequences

- An invalid replication (SE = +Inf, i.e. an uncomputable standard error) yields `t = 0`, `p = 1.0`, `|t| < crit` → counted as a **valid non-rejection** in size/power summaries.
- Effect: anti-conservative bias masked as validity — invalid results inflate the non-rejection count and can flatter size/power metrics if such inputs ever occur.
- The defect is latent under normal inputs (no overflow), but the silent-failure mode is real and unguarded.

### A.7 Minimum conceptual correction (not implemented — per assignment, no code change)

Do **not** blindly apply `np.isfinite` everywhere. Minimum conceptual fix scoped to the actual semantics:
- Add `np.isfinite(se)` (with `np.isfinite(beta)` where beta enters the statistic) to the three masks at lines 188, 1252, 1350 of `stats_ac.py`, mirroring the already-applied Fix B/C pattern in `hac_ci_from_stats` / `hac_confidence_intervals` / `_coverage_from_ci`.
- Optionally guard `_safe_se_from_var` to return NaN for `+Inf` / `-Inf` variance input (currently sqrt(+Inf) → +Inf passes through).
- Add invalid-fraction accounting for t-test/p-value rejections mirroring `_coverage_from_ci`, so invalid replications are never silently counted as valid.

### A.8 Does AUD-08 block future confirmatory authorization?

**Not automatically.** It is a latent, input-contingent defect: silent conversion of an invalid SE into t = 0, p = 1.0 non-rejection, present in all three trees (candidate, RC2 baseline, root 02_SOURCE_CODE). The CI path is already guarded by F-01; the t-test path is not. Whether it must be resolved before any future confirmatory authorization is an **owner decision** (no code change is made in this assignment; see Part D).

---

## Part B — AUD-11 verdict (RC2 vs RC3 source-tree reconciliation)

### B.1 Exact D1 authority and evidence

| Evidence | Location | Content |
|---|---|---|
| Preregistration §20 row 6 | Cited by `AC11_60MIN_CANDIDATES\agentE\launch_preflight.md` line 22 | "Canonical code RC2 designated | PASS | Prereg §20 row 6; D1 owner decision | RC2 `code/` directory present; code manifest hash `28913cf6…`" |
| Owner Log D1 line 27 | Referenced in AC11_D10_* audit documents (e.g. `AC11_D10_INDEPENDENT_PARALLEL_RUNNER_IDENTITY_AUDIT.md`) | Names an identity inside the D1-designated RC2 folder |
| Code manifest hash | `launch_preflight.md` line 22; `SHA256_MANIFEST.json` | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` (8-module manifest) |

**D1 designation established:** D1 owner decision designated the RC2 `code/` directory (preregistration §20 row 6; Owner Log D1 line 27), bound to manifest hash `28913cf6…`. **No broader canonicality is established:** prior forensic audits (AC11_D10_M13_FORENSIC_RECONSTRUCTION_REPORT, AC11_D10_FORENSIC_AUDIT_REPORT G21) explicitly caution that the folder name `rc2_canonical_code` does not by itself establish canonical status for any specific file identity, and that no canonical runner identity was designated (OD-1 = B). This audit does not declare RC2 or RC3 canonical; the owner must confirm the scope of the D1 designation.

### B.2 RC2 canonical tree — provenance

- **Path:** `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\`
- **Git location (commit `c37545c3`):** `AC11_PASS_RECOVERY_AUDIT_PACKAGE/D_code_technical/rc2_canonical_code/`
- **Manifest:** `SHA256_MANIFEST.json`, `_manifest_hash = 28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba`, 8 module entries (matches launch_preflight evidence).
- **Baseline revision:** F-01 candidate `SOURCE_BASELINE_IDENTITIES.csv` and `F01_ROOT_CAUSE_AND_REMEDIATION.md` identify baseline commit `d2ab82175bac9b627cfbc2919ad9b48f469b6ea0` (RC2 canonical code); original git blob identities `cdcf5795…` (stats_ac.py) and `d312ea43…` (stats_ac_ci.py).

### B.3 Root `02_SOURCE_CODE/` tree — provenance

- **Path:** `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\` (there is no `D:\ft_userdata\02_SOURCE_CODE` at workspace root; the review-handoff copy is the root-tree instance).
- **Git location (commit `c37545c3`):** `02_SOURCE_CODE/`
- **Baseline revision:** same commit `c37545c3` (reviewed F-01 HEAD). Represents the RC3/staging source state per the 2027-01-01 reconciliation cited in the assignment.
- **Critic claims confirmed:** `02_SOURCE_CODE/stats_ac_ci.py` differs from the RC2 baseline; the root file already contains a different F-01-like correction; `02_SOURCE_CODE/stats_ac.py` still matches the defective RC2 baseline.

### B.4 File-by-file comparison

| File | Path | Git blob SHA-1 (c37545c3) | SHA-256 (file bytes) | Baseline / source revision | Material differences | Relevant to F-01 or AUD-08? |
|---|---|---|---|---|---|---|
| `stats_ac.py` | RC2 canonical `…/rc2_canonical_code/stats_ac.py` | `cdcf5795c295e4c821200e4898752369162050af` | `F04913420CF597217C52A53ECAB2780C296D9304D3E9CDD827A0FCFB1EC1DACE` | RC2 baseline (commit d2ab8217…; git blob cdcf5795 at c37545c3) | — (baseline) | YES — defective baseline; contains all 3 AUD-08 masks unchanged |
| `stats_ac.py` | Root `02_SOURCE_CODE/stats_ac.py` | `cdcf5795c295e4c821200e4898752369162050af` | `F04913420CF597217C52A53ECAB2780C296D9304D3E9CDD827A0FCFB1EC1DACE` | RC2 baseline (identical blob to RC2 canonical) | None vs RC2 canonical — byte-identical | YES — still defective; AUD-08 masks present; `hac_confidence_intervals` still uses the naive `(~np.isnan(se)) & (se > 0)` at line 1383 |
| `stats_ac.py` | F-01 candidate `candidate/stats_ac.py` | n/a (candidate copy, not in repo tree) | `F7A4E09DCDAA1DCF09FFA7BC02B8AF735DF89292589D79EA36BE8BF974638835` | RC2 baseline + F-01 Fix B | `hac_confidence_intervals` re-written with `np.isfinite` checks (Fix B). **The 3 AUD-08 t-stat masks at lines 188/1252/1350 are UNCHANGED vs baseline.** | YES — F-01 did not fix AUD-08 masks |
| `stats_ac_ci.py` | RC2 canonical `…/rc2_canonical_code/stats_ac_ci.py` | `d312ea43c93aea8ae66245c4734394ade0998f58` | `C2840C370518109C43D58E69A2AC214D32C8469E58C9DBD9AE82C8C0E6C2436E` | RC2 baseline (commit d2ab8217…; git blob d312ea43 at c37545c3) | — (baseline; naive `(~np.isnan(se)) & (se > 0)` in `hac_ci_from_stats`) | YES — defective baseline fixed by F-01 Fix A/C in candidate |
| `stats_ac_ci.py` | Root `02_SOURCE_CODE/stats_ac_ci.py` | `95ed1e24ad1a15560f2722d6e1bf3930a5809cac` | `E242A2947C577787141F5135ABC2B3605E5DF48FEFD31819EF5301140027F` | RC3/staging (a distinct third variant) | Differs from both RC2 baseline (C2840C37…) and F-01 candidate (931C702E…). Contains its own F-01-like fix: `base_valid = np.isfinite(beta) & np.isfinite(se) & (se > 0)` + `_validate_ci_bounds` re-validation, defensive `_coverage_from_ci` (no `np.isfinite(crit)` in base_valid; helper-based bounds validation) | YES — CI path guarded, but a different fix variant than the candidate |
| `stats_ac_ci.py` | F-01 candidate `candidate/stats_ac_ci.py` | n/a | `931C702EA9CBD0158C7FC894645B1F8F7AFADCF23BC69C01651C0F86764F7246` | RC2 baseline + F-01 Fix A + Fix C | `hac_ci_from_stats` and `_coverage_from_ci` re-written (Fix A/C) | YES — F-01 remediated file |
| Manifest | RC2 `SHA256_MANIFEST.json` | `0aefbcf6fc41d51870408435f7aff50a0d642714` | n/a | RC2 canonical | `_manifest_hash = 28913cf6…`; lists `stats_ac.py = f0491342…`, `stats_ac_ci.py = c2840c37…` (matches actual file bytes) | YES — anchors D1 designation |

Additional context trees (not part of the comparison, listed to avoid confusion):
- Candidate baseline copies `rc2_baseline_stats_ac.py` (SHA-256 `F0491342…`) and `rc2_baseline_stats_ac_ci.py` (SHA-256 `C2840C37…`) are byte-identical to the RC2 canonical files — they are reference copies, not modification targets.
- `tests/test_f01_hac_finite_ci.py` (SHA-256 `13D0A384F877D52200455FCD2C7F9811EBEEA2DF784A6859D853D2544BEE115A`): frozen F-01 test file; tests only the CI path (`hac_ci_from_stats`, `_coverage_from_ci`, `hac_confidence_intervals`), **not** the three AUD-08 t-stat masks.

### B.5 Hash verification summary

All SHA-256 values computed from actual file bytes via `Get-FileHash -Algorithm SHA256`; git blob SHA-1 values via `git ls-tree c37545c3` in the local GITHUB clone (`origin = https://github.com/Mark1l888/GITHUB.git`, HEAD = `c37545c3`, the exact reviewed F-01 commit). Manifest entry hashes (`f0491342…`, `c2840c37…`) match the actual file bytes of the RC2 canonical files, confirming the manifest is consistent with the RC2 tree at `c37545c3`.

### B.6 Integration risks (AUD-11 item F)

**Simply copying the F-01 candidate files into `02_SOURCE_CODE/` would overwrite unrelated RC3/staging changes — YES.**

- `stats_ac_ci.py`: root tree holds `E242A294…` (RC3 staging variant with its own F-01-like fix). Candidate holds `931C702E…` (Fix A/C variant). Copying the candidate over the root tree would replace the staging variant with the candidate variant, discarding whatever staging-specific work differentiates `E242A294…` (e.g. `_validate_ci_bounds` helper structure, docstring staging framing).
- `stats_ac.py`: root tree holds the defective baseline `F0491342…`; candidate `F7A4E09D…` applies Fix B to `hac_confidence_intervals` but **leaves all three AUD-08 t-stat masks defective**. Copying the candidate would partially remediate the CI path while importing a file that still contains the AUD-08 defect.
- Both trees diverge on `stats_ac_ci.py`; a blind overwrite is not a safe integration.

### B.7 Exact owner decision needed (AUD-11 item G)

The owner must decide, **before any integration**, one of:

1. **Select RC2** — adopt `AC11_PASS_RECOVERY_AUDIT_PACKAGE/…/rc2_canonical_code/` as the target. Requires confirming D1 scope (folder/manifest vs specific file identities) and accepting that RC2 `stats_ac.py` carries the unremediated AUD-08 t-stat masks.
2. **Select RC3** — adopt the root `02_SOURCE_CODE/` tree. Requires confirming the RC3 tree's authority and accepting its divergent `stats_ac_ci.py` variant (`E242A294…`, neither the RC2 baseline nor the F-01 candidate).
3. **Reconcile RC2 and RC3 into a separately designated target** — e.g. a new designated tree combining RC2 `stats_ac.py` (defective, AUD-08 open) with a resolved `stats_ac_ci.py`, with AUD-08 addressed conceptually first.
4. **Defer integration pending missing canonical evidence** — D1 scope ambiguity (folder vs file identity) and the absent RC2 ZIP (not located in earlier search) mean the canonical evidence is incomplete; defer until the owner clarifies D1 line 27 / prereg §20 row 6 scope.

**This audit does not declare RC2 or RC3 canonical** and does not merge, copy, cherry-pick, or overwrite anything.

---

## Part C — F-01 disposition

- **F-01 independent verdict:** APPROVE WITH LIMITED NON-BLOCKING DOCUMENTATION NOTES (verdict B). Acknowledged; no further F-01 remediation cycle is opened.
- **No further F-01 implementation iteration recommended.** Candidate files `candidate/stats_ac.py`, `candidate/stats_ac_ci.py`, and `tests/test_f01_hac_finite_ci.py` are frozen for this assignment; none were modified.
- **P-01 / P-02 / P-03:** non-blocking documentation notes; can be acknowledged by the owner without republishing the package. Not fixed in this assignment.
- **F-01 technical closure is not canonical adoption or confirmatory authorization.** F-01's remediation scope was the CI-path finite-SE validity bypass (Fixes A/B/C). It deliberately did not touch the hypothesis-testing t-statistic masks examined in AUD-08, and it does not resolve the RC2/RC3 source-target question in AUD-11.

---

## Part D — Recommended next step

**One precise action:** The owner should make the AUD-11 source-tree decision (select RC2 / select RC3 / reconcile into a separately designated target / defer pending canonical D1 evidence) **before** any integration of the F-01 fix into `02_SOURCE_CODE/`, with AUD-08 recorded as a latent, input-contingent defect whose minimum conceptual correction (`np.isfinite(se)` in the three t-statistic masks at `stats_ac.py` lines 188/1252/1350, plus optional `_safe_se_from_var` +Inf guard) is a prerequisite for clean confirmatory use of whichever tree is selected.

- **Owner decision:** RC2 vs RC3 vs reconcile vs defer (requires clarifying D1 designation scope; no code change by this audit).
- **Technical action (post-decision, not performed here):** apply the minimum conceptual correction to the selected tree's `stats_ac.py` masks; document the decision.

---

## Evidence index

| Evidence | Path |
|---|---|
| F-01 candidate (frozen, read-only) | `D:\ft_userdata\AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_2027-01-01\` |
| Candidate `stats_ac.py` (SHA-256 F7A4E09D…) | `…\candidate\stats_ac.py` |
| Candidate `stats_ac_ci.py` (SHA-256 931C702E…) | `…\candidate\stats_ac_ci.py` |
| RC2 baseline copies (SHA-256 F0491342… / C2840C37…) | `…\candidate\rc2_baseline_stats_ac.py`, `…\candidate\rc2_baseline_stats_ac_ci.py` |
| F-01 tests (SHA-256 13D0A384…) | `…\tests\test_f01_hac_finite_ci.py` |
| F-01 remediation diff | `…\F01_REMEDIATION.diff` |
| F-01 root cause & remediation | `…\F01_ROOT_CAUSE_AND_REMEDIATION.md` |
| Source baseline identities | `…\SOURCE_BASELINE_IDENTITIES.csv` |
| Candidate manifest | `…\CANDIDATE_MANIFEST_SHA256.txt` |
| RC2 canonical tree | `D:\ft_userdata\AC11_PASS_RECOVERY_AUDIT_PACKAGE\D_code_technical\rc2_canonical_code\` |
| RC2 manifest | `…\rc2_canonical_code\SHA256_MANIFEST.json` (_manifest_hash 28913cf6…) |
| RC2 canonical `stats_ac.py` / `stats_ac_ci.py` (SHA-256 F0491342… / C2840C37…) | `…\rc2_canonical_code\stats_ac.py`, `…\rc2_canonical_code\stats_ac_ci.py` |
| Root `02_SOURCE_CODE/` tree | `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\` |
| Root `stats_ac.py` (SHA-256 F0491342… = RC2 baseline) | `…\02_SOURCE_CODE\stats_ac.py` |
| Root `stats_ac_ci.py` (SHA-256 E242A294… = RC3 staging variant) | `…\02_SOURCE_CODE\stats_ac_ci.py` |
| D1 designation evidence | `D:\ft_userdata\AC11_60MIN_CANDIDATES\agentE\launch_preflight.md` (line 22); AC11_D10_* forensic/audit documents |
| Git repo (reviewed F-01 HEAD `c37545c3`) | `D:\ft_userdata\GITHUB\` (origin https://github.com/Mark1l888/GITHUB.git) |
| Synthetic AUD-08 check script | `D:\ft_userdata\aud08_synthetic_check.py` (temporary evidence; not a deliverable) |

**Checks performed and checkable:** static source inspection; file-byte SHA-256 of all nine relevant files; git blob SHA-1 at commit `c37545c3` for both trees; manifest-vs-bytes consistency; isolated synthetic execution of mask semantics; upstream/downstream data-flow tracing by source reading.
**Checks NOT performed (prohibited or out of scope):** AC-11 runner execution; Monte Carlo/calibration/power simulations; Experiment Gate/Registry/HoldoutGuard; confirmatory seeds; any execution of `run_ac11_confirmatory.py` or `run_ac11_confirmatory_parallel.py`; reachability testing with overflow inputs beyond the isolated synthetic demonstration; GitHub publication (see below).

---

## GitHub publication and verification

Target repository: `https://github.com/Mark1l888/GITHUB.git`
Base commit (reviewed F-01 HEAD): `c37545c317be20436be8940a4b0d8723a71a2cc5`
Suggested branch: `ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`
Local clone: `D:\ft_userdata\GITHUB\` (HEAD verified = `c37545c3`; remote `origin` = `https://github.com/Mark1l888/GITHUB.git`, fetch+push).

**Publication status: NOT PERFORMED.** No `git checkout -b`, commit, or push was executed in this session, and no fetch-back verification was performed. Reason: this assignment is a read-only targeted audit; publishing a new branch/commit to GitHub is a write operation that was not authorized as part of the audit task, and network availability/authentication for `gh` or `git push` were not confirmed. The report and all evidence remain available locally at the paths listed above.

If the owner authorizes publication, the steps are: (1) `git -C D:\ft_userdata\GITHUB checkout -b ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102 c37545c317be20436be8940a4b0d8723a71a2cc5`, (2) add only this report (and directly necessary evidence, not the entire F-01 package), (3) commit, (4) push to origin, (5) fetch back and byte-compare, (6) verify the new commit's parent is `c37545c3`, (7) record branch + commit SHA and provide GitHub links. Until then, no publication claim is made.
