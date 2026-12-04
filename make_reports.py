import json, pickle
S = pickle.load(open("/tmp/audit/out/state.pkl", "rb"))
J = json.load(open("/app/audit/AC11_PART7D_CANONICAL_EVIDENCE_LEDGER.json"))
M = json.load(open("/app/audit/p3_05_math_audit_results.json"))
OUT = "/app/audit"
NRK = "NOT REVIEWABLE \u2014 SOURCE MATERIAL MISSING"
def sci(x): return f"{float(x):.6e}"
rows = M["coverage_rows"]
def cov_table(kinds):
    t = ["| Case | Ratio basis | SE ratio | Level | t-crit (df=298) | Miss prob. (normal numerator) | Coverage (normal numerator) | Coverage (t298 numerator, sensitivity) |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    lab = {"asym": "asymptotic (as in Part 7)", "fs": "asymptotic x sqrt(n/(n-k))", "fs_phihat": "fs + exact E[phi-hat] (R->inf)"}
    for r in rows:
        if r["ratio_kind"] not in kinds: continue
        lv = r["nominal"]; tc = M["t_crit_df298"][str(lv)]
        t.append(f"| {r['case']} | {lab[r['ratio_kind']]} | {r['ratio']:.10f} | {int(lv*100)}% | {tc:.10f} | {sci(r['miss_normal_numerator'])} | {float(r['coverage_normal_numerator']):.15f} | {float(r['coverage_t298_numerator']):.15f} |")
    return "\n".join(t)
T = J["status_totals_7D_all_78"]; Ti = J["status_totals_inherited_77_after_7D"]; T7 = J["status_totals_part7c_recomputed_from_records"]
def totrows(t):
    return "\n".join(f"| {k} | {t[k]} |" for k in J["allowed_status_vocabulary"])
dm = "\n".join(f"| {d['id']} | {d['original_defect_in_canonical_RC2'].split(':')[0]} | {d['rc1_documentary_remediation_claim'].split(':')[0].split('.')[0]} | {d['rc1_executable_fix'].split(' (')[0]} | {d['fix_in_stage23_trackC'].split(':')[0]} | {d['closed_across_all_tracks']} | **{d['status']}** |" for d in S["DM"])
dm_detail = "\n\n".join(f"### {d['id']} - {d['title']}\n- Original defect in canonical RC2 (Track A): {d['original_defect_in_canonical_RC2']}\n- RC1 documentary remediation claim: {d['rc1_documentary_remediation_claim']}\n- RC1 executable fix: {d['rc1_executable_fix']}\n- Fix in Stage23 / Track C: {d['fix_in_stage23_trackC']}\n- Closed across all relevant tracks: {d['closed_across_all_tracks']}\n- **Overall status: {d['status']}** (previous 7C JSON: {[r for r in J['records'] if r['id']==d['id']][0]['part7c_status']})\n- Basis: {d['basis']}" for d in S["DM"])
gate = "\n".join(f"| {g['claim']} | {g['evidence_class']} | **{g['status']}** | {g['evidence']} |" for g in S["GATE"])
grec = "\n".join(f"| {k} | **{v['status']}** | {v['note']} |" for k, v in J["gate_reconciliation"].items())
rc1 = "\n".join(f"| {r['file']} | {r['bytes']:,} | {r['newline_count']} | `{r['sha256']}` | {r['read_in_7D']} |" for r in S["rc1"])
var = "\n".join(f"| {r['file']} | {r['bytes']:,} | {r['lines']} | `{r['sha256']}` | {r['identity']} | {r['read_in_7D']} |" for r in S["variants"])
n23 = S["N23"]
chg = "\n".join(f"| {r['id']} | {r['part7c_status']} | {r['status']} | {r['status_change_reason']} |" for r in J["records"] if r["part7c_status"] != r["status"] or r["id"] == "NEW-P7D-01")
ledger_tbl = "\n".join(f"| {r['id']} | {r.get('severity','')} | {r['status']} | {r['finding_existence']} | {r['evidential_confidence']} | {r['closure_status'].split(' - ')[0]} |" for r in J["records"])
blk = "\n".join(f"{i+1}. {b}" for i, b in enumerate(S["blockers"]))
dis = "\n".join(f"{i+1}. {b}" for i, b in enumerate(S["discrep"]))
fs = M["fs_factor_on_se"]
md = f"""# AC11 PART 7D - EVIDENCE CONSISTENCY REPORT AND FINAL STATUS ADJUDICATION

Mode: READ-ONLY static / closed-form mathematical audit. No Gate invocation, no project import, no pytest/project tests, no confirmatory execution, no Monte Carlo, no RNG creation, no data generation, no checkpoint resumption, no holdout access, no source modification, no GitHub push. (Analysis scripts in this folder are pure closed-form linear algebra; they import no project code and draw no random numbers.)

Governance (preserved exactly):
- Research Status = PAUSED
- STOP = PRESENT
- can_run_confirmatory = NOT ALLOW
- AC-11 PASS = NOT ESTABLISHED

Allowed status vocabulary: {', '.join(J['allowed_status_vocabulary'])}.
Pinned commit fb1ff3a41f49b7eb9f1ecca08c8639d648471d25; handoff commit 655d72d35aed8d065610570f8fde09e4ca4afb9b. Machine-readable ledger: `AC11_PART7D_CANONICAL_EVIDENCE_LEDGER.json`.

Source authentication performed in 7D: V2 archive recomputed SHA-256 = 603be2c165fd484890e128f24c5f5f64b686411580e38852ddd7ddc0ebd8422a (equals expected); SHA256SUMS.txt 85 listed files OK, 0 failures; nine RC2 `.py` files and manifest hash 28913cf6... recomputed. RC1 release ZIP 4AA26D15AE4C...FBBA: none of the 7 ZIP files in the repository tree nor any nested ZIP matches it.

---

## 1. Executive conclusion

**Part 7D does not establish AC-11 PASS, does not authorise any run, and does not complete Part 7.** It reconciles statuses so that each one matches the exact claim and evidence class that supports it.

1. **The task description does not match the retrieved Part 7C artifacts in several places** (section 10, item list below). In the retrieved JSON the DEFECT-016..020 and 022 are already PARTIALLY VERIFIED and P-7 is NOT VERIFIED; the real contradictions are DEFECT-021 (VERIFIED among PARTIALLY VERIFIED siblings) and P-7 (NOT VERIFIED in JSON vs BLOCKED in narrative). Both are corrected.
2. **DEFECT-016..023** are now given a separate-field matrix (section 3). The original defects are all VERIFIED present in canonical RC2 (DEFECT-020 as a latent logic defect), RC1 remediation exists only as documentary claims, **RC1 executable fix = NOT VERIFIED / NOT AVAILABLE** for all, and **no defect is closed across all tracks**. Overall: DEFECT-016..022 = PARTIALLY VERIFIED; DEFECT-023 = VERIFIED (existence only; closure OPEN).
3. **P-7 / Gate** claims are split (section 4): call-site facts and packaged-Gate static logic VERIFIED; external Gate identity BLOCKED; actual Gate result does not exist. New static fact: the packaged V2 Gate (84312022...) is the LF form of the "tracked" Gate d906f28b... and is **not** the external Gate 4126F6A6... that the runtime is documented to load.
4. **P3-05** (section 5): the previously reported ratios 2.0000 / 1.6667 / 5.0473 are **asymptotic** ratios, not finite-sample implementation ratios. The covariance correction n/(n-k)=300/298 is applied exactly once (inside Newey-West on the pre-whitened data) and was not included. Finite-sample ratio (deterministic part) = asymptotic x {fs:.10f}. Coverage conclusions (severe over-coverage) are unchanged; the Andrews-Monahan attribution remains NOT VERIFIED.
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
{dm}

{dm_detail}

Remediation Report counts "seven critical technical defects (016-022)"; the Defect Ledger lists DEFECT-022 as MEDIUM (six critical + one medium). No broad VERIFIED is assigned to any defect whose closure depends on the unavailable RC1 executable.

---

## 4. P-7 / P3-02 / P3-18 / N-20 / DEFECT-019 reconciliation

| Claim | Evidence class | Status | Evidence |
|---|---|---|---|
{gate}

| ID | Reconciled status | Note |
|---|---|---|
{grec}

The static BLOCK prediction applies to the packaged file only and is not a Gate result. "Gate result" does not exist because the Gate was never invoked.

---

## 5. P3-05 - exact finite-sample SE ratios and coverage

### 5.1 What the canonical RC2 implementation does (stats_ac.py, SHA-256 f0491342...)
- `hac_prewhiten_regression` (L1269-1368) estimates one pooled phi from all replications' OLS residuals, quasi-differences y and every X column (first observation unscaled), and calls `newey_west_regression(y_pw, X_pw, lag=4, finite_sample_correction=...)`.
- The runner passes `finite_sample_correction=True`, `use_t=True` (RUNP:850-853). Inside `newey_west_regression` (L171-175) S is multiplied by n/(n-k) = 300/298 = {M['fs_factor_on_variance']:.12f} **once**, i.e. SE x {fs:.12f}. The recoloring step multiplies SE by sqrt(lr_factor)=1/(1-phi) only; the correction is not re-applied. The returned `df` is n-k = 298.
- The CI is built by `stats_ac_ci.hac_ci_from_stats(beta, se, df=out['df'], use_t=True)` (CI:638-656) with crit = t_(0.975, 298) etc.: 90%: {M['t_crit_df298']['0.9']:.12f}; 95%: {M['t_crit_df298']['0.95']:.12f}; 99%: {M['t_crit_df298']['0.99']:.12f}. This **matches** the CI implementation (same df, same quantile convention). The interval is centred on the pre-whitened slope, not on OLS.
- "Ratio" below means returned SE divided by the true sampling SD of the returned (pre-whitened) slope, for which the NW SE of the transformed regression is consistent.

### 5.2 Were the earlier numbers asymptotic?
Yes. Part 7's preliminary report section 6 (values 2.0000, 1.6667, 5.0473) uses population phi (0.5, 0.4, 0.8), the population Bartlett(L=4) NW expectation (1.0000, 1.0000, 1.00945) and no n/(n-k). Its coverage table (e.g. N2 0.999033/0.999917/0.99999978) is reproduced here to all printed digits as P(|Z| <= t_crit x asymptotic ratio). So the coverage table did **not** use finite-sample ratios.

### 5.3 Ratios
N10 score autocovariances (phi=0.8): Gamma_s(0)={M['N10_score_autocov'][0]:.5f}, Gamma_s(1)={M['N10_score_autocov'][1]:.5f}, higher = 0; true LRV {M['N10_true_lrv']:.5f}; NW(L=4) {M['N10_nw_lrv']:.6f}; NW/true SE ratio {M['N10_nw_over_true_asym']:.10f}.

| Case | Asymptotic ratio (Part 7 "returned") | Finite-sample, deterministic part (x sqrt(300/298)) | Finite-sample with exact E[phi-hat] (R->inf) |
|---|---:|---:|---:|
| AC-N2 (rho=0.5) | {M['asymptotic_returned_SE_ratio']['N2']:.10f} | {M['finite_sample_deterministic_ratio']['N2']:.10f} | {M['finite_sample_ratio_with_exact_expected_phihat']['N2']:.10f} (E[phi-hat]={M['expected_pooled_phihat_R_to_inf']['N2_actual_dgp_init_var_4/3']:.10f}) |
| AC-N6 (rho=0.4) | {M['asymptotic_returned_SE_ratio']['N6']:.10f} | {M['finite_sample_deterministic_ratio']['N6']:.10f} | NOT COMPUTED EXACTLY (x-dependent heteroskedasticity; d ln ratio / d phi = 1.667) |
| AC-N10 (H=5) | {M['asymptotic_returned_SE_ratio']['N10']:.10f} | {M['finite_sample_deterministic_ratio']['N10']:.10f} | {M['finite_sample_ratio_with_exact_expected_phihat']['N10']:.10f} (E[phi-hat]={M['expected_pooled_phihat_R_to_inf']['N10']:.10f}) |

Method for E[phi-hat]: with x independent of the errors (N2, N10), r = M eps, M = Q - uu', u uniform on the unit sphere of 1-perp; the exact identities E[uu']=Q/d and E[u_iu_ju_ku_l]=(delta delta + ...)/(d(d+2)) give E[r'Lr] and E[r'r] in closed form; pooled phi-hat -> E[r'Lr]/E[r'r] as R grows. The identity was validated deterministically (no RNG) on a 3x3 case by equispaced-angle quadrature (`p3_05_identity_check.py`, error 2e-16). For N2 the code's initial error variance is 4/3 (NEW-P7D-01) and is used exactly. The phi-hat-adjusted column holds the NW/true factor at its asymptotic value (second-order approximation) and is a ratio-of-expectations limit; R=10,000 is finite.

### 5.4 Implied coverage with full precision
Coverage = P(|Z| <= t_crit x ratio) treats SE as non-random and the numerator as normal; the last column replaces the numerator by t_298 as a sensitivity. **This is a mathematical consistency calculation, not a Monte Carlo prediction**; it ignores the sampling variability and kernel bias of the HAC SE.

{cov_table(['asym','fs','fs_phihat'])}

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
{rc1}

Notes: the Remediation Report, Owner Memo and Defect Ledger were displayed without any column cut; the preregistration (cut 330; its long row 6 was viewed separately), Open Decision (cut 420) and Policy (cut 380, conservative upper bound) had a few long lines clipped, so a few table-row tails are "not individually verified". The Remediation Report contradiction in Part 7C (JSON fully_read vs report 'claimed read' vs task text 'headings only') is resolved for 7D: the V2 canonical copy was read in full; 7C's own depth cannot be re-established.

### 6.2 Differing handoff versions (identified separately; different release line v1.4.2-RC2)
Located in handoff ZIP `AC11_EXTERNAL_CRITIC_HANDOFF_20261202_v2.zip` (SHA-256 02e28c8b...d17a) at `02_RC2_CANONICAL_BASELINE/NONCANONICAL_HISTORICAL/docs/` and `16_PREVIOUS_AUDITS/` (identical copies).

| Document | Bytes | Lines | SHA-256 | Identity | Read in 7D |
|---|---:|---:|---|---|---|
{var}

The other three RC1 documents (prereg draft, Open Decision, Policy) are byte-identical in the handoff copies. The variants introduce defect IDs DEFECT-024..030 (documentary claims about an unavailable v1.4.2-RC2 executable, manifest hash 8151fa99...). They are listed in a side list in the ledger (NOT REVIEWABLE - SOURCE MATERIAL MISSING) and are not counted as audit findings. Unread exact parts: see the "Read in 7D" column.

---

## 7. N-23 - final review status
- File: `{n23['file']}`, {n23['lines']} lines, {n23['bytes']:,} bytes, SHA-256 `{n23['sha256']}`.
- 7C depth: {n23['read_depth_7C']}. 7D depth: {n23['read_depth_7D']}
- Track identity: {n23['track_identity']}.
- Artifacts actually examined by the reviewer: {'; '.join(n23['artifacts_examined_by_reviewer'])}.
- Full-hash identification: **not possible**. {n23['full_hash_identification']['detail']}
- RC4-specific findings (not transferable): {'; '.join(n23['rc4_specific'])}.
- Genuinely cross-track claims transferable at claim level to canonical RC2 (each independently re-checked against the packaged/RC2 source where noted): {'; '.join(n23['cross_track_transferable_claims'])}.
- Not transferable: {n23['not_transferable_to_RC2']}.
- New non-duplicative findings: {n23['new_non_duplicative_findings']}
- **N-23 status: {n23['status']}.** {n23['status_basis']} Resolving track attribution is not the same as completing or authenticating the review.

---

## 8. Evidence ledger reconciliation

### 8.1 ID and count verification
- Part 7C JSON: 77 records, 77 unique IDs. Groups: DEFECT 8, N 38, P 10, P3 19, NEW-P7 2 (report reports "P: 29" = P 10 + P3 19).
- 75 originals (N-01..N-38 = 38; P-1..P-10 = 10; P3-01..P3-19 = 19; DEFECT-016..023 = 8) + NEW-P7-01 + NEW-P7-02 = 77; NEW-P7-03 merged into P-9 (Stage25 s6.3).
- 7D adds NEW-P7D-01 (section 9) = 78 unique records.

### 8.2 Status totals recomputed from records
| Status | 7C JSON recomputed (77) | Inherited 77 after 7D | 7D ledger (78) |
|---|---:|---:|---:|
""" + "\n".join(f"| {k} | {T7[k]} | {Ti[k]} | {T[k]} |" for k in J["allowed_status_vocabulary"]) + f"""

7C's stated totals (34/34/4/3/2) are reproduced exactly from its records. The earlier "snapshot" totals (43/28/3/2/1 CONDITIONAL) are not reproducible and are discarded.

### 8.3 Status changes made in 7D
| ID | 7C status | 7D status | Reason |
|---|---|---|---|
{chg}

All other records retain their 7C status as provisional evidence; they were not re-derived record by record. The ledger fields separate `finding_existence`, `track_specific_implementation_status`, `evidential_confidence` and `closure_status`; the confidence rule is mechanical (VERIFIED+static/deterministic = HIGH; other VERIFIED/PARTIALLY = MEDIUM; NOT VERIFIED = LOW; BLOCKED/NR = NOT ASSESSABLE) and flagged as such. No record is CLOSED.

### 8.4 Compact ledger view
| ID | Severity | Status | Finding existence | Evidential confidence | Closure |
|---|---|---|---|---|---|
{ledger_tbl}

---

## 9. New finding NEW-P7D-01 (LOW, VERIFIED)
AC-N2 (`dgp_ac.py:94-105`, identical SHA-256 dd2aa58c... in Tracks A/B/C): the initial error is drawn with variance sigma^2/(1-rho^2)=4/3 (L102), whereas the docstring promises "stationary unit unconditional variance". Var(eps_t) = 1 + (1/3)rho^(2t) decays geometrically; effect on E[phi-hat] about 1e-5. Documentation/code mismatch; no coverage consequence identified. Non-duplication: searched PART_123.txt (N, P3), the Part 7 preliminary report/ledger and the 7C ledger - no entry on N2 initial conditions (N-38 covers N4 docstring, N9 indexing, t5 helper only; P3-05 concerns hac_prewhiten). N3/N7/N6/N12 initial draws checked consistent. No remediation is proposed.

---

## 10. Discrepancies between the task description and the retrieved artifacts
{dis}

---

## 11. Remaining blockers
{blk}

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
"""
open(f"{OUT}/AC11_PART7D_EVIDENCE_CONSISTENCY_REPORT.md", "w", encoding="utf-8").write(md)

txt = f"""ОТЧЁТ AC-11 PART 7D - СОГЛАСОВАННОСТЬ ДОКАЗАТЕЛЬСТВ И ФИНАЛЬНАЯ АДЪЮДИКАЦИЯ СТАТУСОВ
==============================================================================
Режим: READ-ONLY (статический + замкнутый математический анализ). Gate не вызывался, тесты/pytest/Monte Carlo/RNG/генерация данных не запускались, исходники не менялись, push в GitHub не делался.
Pinned commit: fb1ff3a41f49b7eb9f1ecca08c8639d648471d25 | handoff: 655d72d35aed8d065610570f8fde09e4ca4afb9b
V2 SHA-256 пересчитан: 603be2c165fd484890e128f24c5f5f64b686411580e38852ddd7ddc0ebd8422a (совпадает). SHA256SUMS: 85 файлов OK, 0 ошибок.

ГОВЕРНАНС (сохранён): Research Status = PAUSED | STOP = PRESENT | can_run_confirmatory = NOT ALLOW | AC-11 PASS = NOT ESTABLISHED

1. ГЛАВНЫЙ ВЫВОД
 - Part 7 в целом НЕ завершён; PASS не установлен; запуск не разрешён. Вердикт: NOT APPROVED.
 - Описание задачи не совпадает с полученными артефактами 7C: в реальном JSON DEFECT-016..020 и 022 уже PARTIALLY VERIFIED, P-7 = NOT VERIFIED. Реальные противоречия: DEFECT-021 (VERIFIED среди PARTIALLY VERIFIED) и P-7 (NOT VERIFIED в JSON, BLOCKED в тексте). Оба исправлены.

2. DEFECT-016..023 (раздельные поля; исполняемый код RC1 = NOT VERIFIED / NOT AVAILABLE, ZIP 4AA26D15...FBBA не найден)
"""
for d in S["DM"]:
    txt += f" {d['id']}: дефект в RC2 = PRESENT (static); RC1 док. заявление = есть{' (не заявлено исправление)' if d['id']=='DEFECT-023' else ''}; RC1 exec = NOT VERIFIED/NOT AVAILABLE; Stage23 = {d['fix_in_stage23_trackC'].split(':')[0].split(' (')[0]}; закрыт по всем трекам = НЕТ; ИТОГ = {d['status']}\n"
txt += f"""   (DEFECT-021: VERIFIED -> PARTIALLY VERIFIED. DEFECT-023: VERIFIED только как существование; closure OPEN.)

3. P-7 / GATE
 - Call site: ExperimentGate() без Registry (RUNP:1893) = VERIFIED (static); critic_signoff/critic_id = None (RUNP:1904-1905) = VERIFIED (static).
 - Статическая логика упакованного Gate (SHA-256 84312022F25BE588...) даёт BLOCK = VERIFIED (только для этого файла). Он = LF-версия "tracked" Gate d906f28b..., и НЕ равен внешнему Gate 4126F6A6... .
 - Идентичность внешнего Gate, реально загружаемого рантаймом = BLOCKED. Фактический результат Gate = не существует (Gate не вызывался).
 - Итог: P-7 = PARTIALLY VERIFIED (было NOT VERIFIED), P3-02 = PARTIALLY VERIFIED, P3-18 = BLOCKED, N-20 = BLOCKED, DEFECT-019 = PARTIALLY VERIFIED.

4. P3-05 (точная конечная выборка)
 - n/(n-k)=300/298 применяется ОДИН раз (внутри newey_west_regression на предбелённых данных), множитель на SE = {M['fs_factor_on_se']:.10f}; при рекраске повторно не применяется. df=298 и t-квантиль совпадают с реализацией CI.
 - Ранее "returned" 2.0000 / 1.6667 / 5.0473 - АСИМПТОТИЧЕСКИЕ (без n/(n-k) и без смещения phi-hat); покрытие считалось по ним.
 - Конечная выборка (детерм. часть): N2 {M['finite_sample_deterministic_ratio']['N2']:.6f}, N6 {M['finite_sample_deterministic_ratio']['N6']:.6f}, N10 {M['finite_sample_deterministic_ratio']['N10']:.6f}; с точным E[phi-hat]: N2 {M['finite_sample_ratio_with_exact_expected_phihat']['N2']:.6f}, N10 {M['finite_sample_ratio_with_exact_expected_phihat']['N10']:.6f}, N6 - точно не вычислено.
 - Покрытие (miss, нормальный числитель, fs-коэффициент): см. таблицу в MD-отчёте; все три случая сильно консервативны при любой конвенции. Вывод о дефекте кода не меняется; атрибуция Andrews-Monahan (1992) = NOT VERIFIED. Статус P3-05 = PARTIALLY VERIFIED.

5. ГЛУБИНА ЧТЕНИЯ RC1-ДОКУМЕНТОВ
"""
for r in S["rc1"]:
    txt += f" - {r['file']}: {r['bytes']} B, {r['newline_count']} строк, SHA-256 {r['sha256']}; {r['read_in_7D'].split(' (')[0]}\n"
txt += " Отличающиеся версии handoff (другая линия v1.4.2-RC2, DEFECT-024..030) - прочитаны ЧАСТИЧНО:\n"
for r in S["variants"]:
    txt += f" - {r['file']}: {r['bytes']} B, {r['lines']} строк, SHA-256 {r['sha256']}; {r['read_in_7D']}\n"
txt += f"""
6. N-23: атрибуция трека = RC4 (решено); просмотрены все 806 строк, ~5.7% хвостов длинных строк не отображено; артефакты рецензента по полным хешам НЕ идентифицируются; новых неповторяющихся находок для RC2 нет. Статус = PARTIALLY VERIFIED.

7. РЕЕСТР
 - 77 уникальных записей подтверждены (75 + NEW-P7-01 + NEW-P7-02; NEW-P7-03 влит в P-9). Итоги 7C пересчитаны по записям: V34/PV34/NV4/NR3/B2.
 - После правок 7D (77): VERIFIED {Ti['VERIFIED']} / PARTIALLY VERIFIED {Ti['PARTIALLY VERIFIED']} / NOT VERIFIED {Ti['NOT VERIFIED']} / NOT REVIEWABLE {Ti[NRK]} / BLOCKED {Ti['BLOCKED']}.
 - Новая запись NEW-P7D-01 (LOW, VERIFIED): AC-N2 инициализация ошибок с дисперсией 4/3 вместо стационарной 1 (docstring). Итого 78: VERIFIED {T['VERIFIED']} / PARTIALLY VERIFIED {T['PARTIALLY VERIFIED']} / NOT VERIFIED {T['NOT VERIFIED']} / NOT REVIEWABLE {T[NRK]} / BLOCKED {T['BLOCKED']}.
 - Поправка к 7C: "точный биномиальный 0.6230" - для округлённой полосы 8941..9059; для полосы кода (8942..9058) = 0.6105705842.

8. ОСТАВШИЕСЯ БЛОКЕРЫ
{blk}

9. ФАЙЛЫ
 AC11_PART7D_EVIDENCE_CONSISTENCY_REPORT.md; AC11_PART7D_CANONICAL_EVIDENCE_LEDGER.json; AC11_PART7D_REPORT.txt; p3_05_math_audit.py (+results.json, identity_check.py); gen_part7d.py, make_reports.py.

ФИНАЛЬНЫЙ ГОВЕРНАНС: Research Status = PAUSED | STOP = PRESENT | can_run_confirmatory = NOT ALLOW | AC-11 PASS = NOT ESTABLISHED
Статический анализ - не результат Gate. Отчёт ничего не разрешает.
"""
open(f"{OUT}/AC11_PART7D_REPORT.txt", "w", encoding="utf-8").write(txt)
print(len(md), len(txt))
