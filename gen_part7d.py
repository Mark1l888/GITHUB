import json, collections, hashlib, os, datetime
OUT = "/app/audit"
os.makedirs(OUT, exist_ok=True)
L7C = json.load(open("/tmp/audit/l.json"))
MATH = json.load(open("/tmp/audit/out/p3_05_math_audit_results.json"))
V2 = "/tmp/audit/v2"
SV = ["VERIFIED", "REFUTED", "PARTIALLY VERIFIED", "CONDITIONAL", "NOT VERIFIED",
      "NOT REVIEWABLE \u2014 SOURCE MATERIAL MISSING", "BLOCKED"]
GOV = {"research_status": "PAUSED", "stop": "PRESENT", "can_run_confirmatory": "NOT ALLOW",
       "ac11_pass": "NOT ESTABLISHED", "mode": "READ-ONLY static/mathematical audit"}

rc1_dir = V2 + "/07_TRACK_B_RC1_DOCUMENTS"
docs = [("01_PREREGISTRATION/AC11_PREREGISTRATION_V1_4_1_RC1_DRAFT.md", 330),
        ("04_GOVERNANCE/AC11_CRITICAL_REMEDIATION_REPORT.md", 10**9),
        ("04_GOVERNANCE/AC11_OWNER_DECISION_MEMO.md", 10**9),
        ("04_GOVERNANCE/AC11_MULTIPLE_TESTING_OPEN_DECISION.md", 420),
        ("04_GOVERNANCE/AC11_MULTIPLE_TESTING_POLICY.md", 380),
        ("04_GOVERNANCE/AC11_DEFECT_LEDGER.md", 10**9)]
rc1 = []
for rel, cut in docs:
    p = f"{rc1_dir}/{rel}"
    raw = open(p, "rb").read()
    lines = raw.decode("utf-8").replace("\r", "").split("\n")
    hidden = sum(max(0, len(l) - cut) for l in lines if l.strip())
    rc1.append({"file": os.path.basename(rel), "v2_path": "07_TRACK_B_RC1_DOCUMENTS/" + rel, "bytes": len(raw),
                "newline_count": raw.count(b"\n"), "sha256": hashlib.sha256(raw).hexdigest(),
                "read_in_7D": "ALL LINES DISPLAYED AND READ" + ("" if hidden == 0 else f" (display cut at {cut} columns hid {hidden} chars of long table-row/bullet tails; not individually verified)"),
                "hidden_tail_chars": hidden,
                "part7c_claimed": ("report text: canonical copy 'claimed read', handoff variants not reviewed; JSON document_read_status: fully_read; task text: 'by headings/evidence lines' (conflict)" if os.path.basename(rel) == "AC11_CRITICAL_REMEDIATION_REPORT.md" else "FULLY READ")})
variants = [
 {"file": "AC11_CRITICAL_REMEDIATION_REPORT.md", "sha256": "50f78a430578d7048a4b2847459c7acdbea2d3f0129c5ee8af49241cb1375071", "bytes": 16110, "lines": 333,
  "identity": "v1.4.2-RC2 'two-wave' remediation report (package AC11_AUTONOMOUS_RELEASE_v1.4.1-rc2); adds DEFECT-024..030 and manifest hash 8151fa99; NOT the V2 RC1 document",
  "handoff_paths": ["02_RC2_CANONICAL_BASELINE/NONCANONICAL_HISTORICAL/docs/", "16_PREVIOUS_AUDITS/"],
  "read_in_7D": "PARTIALLY READ: header, executive summary, full Wave-2 section (DEFECT-024..030), SHA table and test-results section displayed; Wave-1 section (lines ~25-138) seen only through grep hits; 'Open issues' heading to EOF not displayed"},
 {"file": "AC11_OWNER_DECISION_MEMO.md", "sha256": "ea90a85c2a1d321732d7e4eb75ca275712fc75e09284e41364450cbcf867bea1", "bytes": 7456, "lines": 146,
  "identity": "v1.4.2-RC2 owner memo (decisions D1''..D13''; manifest hash 8151fa99); NOT the V2 RC1 memo",
  "handoff_paths": ["02_RC2_CANONICAL_BASELINE/NONCANONICAL_HISTORICAL/docs/", "16_PREVIOUS_AUDITS/"],
  "read_in_7D": "PARTIALLY READ: lines 1-15 plus ~30 grep-matched lines; remaining body unread"},
 {"file": "AC11_DEFECT_LEDGER.md", "sha256": "f1a0c2381c644339de4b8e03d9d4d6fed0d64da3092a03c4c3b56d4f8bc41b9b", "bytes": 6580, "lines": 66,
  "identity": "v1.4.2-RC2 defect ledger (first-wave table + wave-2 additions); NOT the V2 RC1 ledger",
  "handoff_paths": ["02_RC2_CANONICAL_BASELINE/NONCANONICAL_HISTORICAL/docs/", "16_PREVIOUS_AUDITS/"],
  "read_in_7D": "PARTIALLY READ: lines 1-14 plus grep-matched lines; remaining rows unread"}]

DM = [
 dict(id="DEFECT-016", title="Series A seed = consumed 2026112703",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (static): RUNP:153 and RUNS:126 CONFIG confirm_A = 2026112703; frozen prereg v1.4.0 requires 555774268",
  rc1_documentary_remediation_claim="EXISTS (Remediation Report, Defect Ledger, Owner Memo D6', prereg 0.1/17): confirm_A=555774268, consumed seed rejected, 'tests 1-10 PASS'",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="YES (static): confirm_A = 555774268 in C RUNP:176 and RUNS:128 (also B RUNP:154, RUNS:126); does not make the seed procedure approved (seed provenance self-asserted)",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="Original defect established in Track A; fix present only in B/C code of unauthenticated identity; RC1 executable absent; no approved canonical identity."),
 dict(id="DEFECT-017", title="comp_seed has no beta1 component",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (static): RUNP:408-412 comp_seed(series_seed, dgp_id, method_name); derive_dgp_seed is also beta-free so raw data are shared across beta variants",
  rc1_documentary_remediation_claim="EXISTS: comp_seed(..., beta1_true) with btag=int(round(beta1*1000)); '0 collisions across 278 cells'",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="NO (static): C RUNP:511 and B RUNP:422 keep the three-argument signature",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="Even the documented RC1 formula would not remove shared data (derive_dgp_seed beta-free). Formula arithmetic collision-free under stated tag bounds (7C) - not a verification of unavailable code."),
 dict(id="DEFECT-018", title="Preregistration identity v1.3.0 vs frozen v1.4.0",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (static): RUNP:326 hashes AC11_PREREGISTRATION_V1_3_0_AC11.md; Gate call data_version 'v1.3.0-AC11', protocol V1_3_0 file",
  rc1_documentary_remediation_claim="EXISTS: v1.4.0 filename/version, CONFIG preregistration_sha256 F79AFAF6, 'test_provenance tests 5-7 PASS'",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="YES, partly (static): B/C reference AC11_PREREGISTRATION_V1_4_0_AC11.md and data_version v1.4.0-AC11; C adds PREREGISTRATION_PINNED_SHA256 F79AFAF6 (P-4). No execution evidence; lock/prereg hash normalisation inconsistent (N-32)",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="Defect present in A; partial static fix in B/C; RC1 executable unavailable."),
 dict(id="DEFECT-019", title="ExperimentGate() without Registry / critic identity",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (static): RUNP:1893 gate = ExperimentGate(); RUNP:1904-1905 critic_signoff=None, critic_id=None; permitted_data_sources not supplied",
  rc1_documentary_remediation_claim="EXISTS: real HypothesisRegistry, permitted_data_sources=['synthetic'], critic_id matched to APPROVED reviews, '7 gate tests PASS'. A Wave-2 variant (v1.4.2-RC2, DEFECT-025) states critic_signoff/critic_id are still passed as None in the runner path - documentary, unauthenticated",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="NO (static): C RUNP:2012 gate = ExperimentGate(), critic_signoff=None (2023); B RUNP:1907/1918",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="Call-site defect established statically in A/B/C. External Gate actually loaded is BLOCKED (see Gate matrix). No Gate result exists."),
 dict(id="DEFECT-020", title="HAC validity mask admits se=+Inf",
  original_defect_in_canonical_RC2="PRESENT as a logic defect - VERIFIED (static): stats_ac_ci.py:650 valid=(~isnan(se))&(se>0) admits +Inf; runner passes this mask to _coverage_from_ci (RUNP:857-861), bypassing the finite/order re-check that runs only when valid_mask is None (CI:151-156). Runtime reachability NOT ESTABLISHED (latent)",
  rc1_documentary_remediation_claim="EXISTS: finite beta/se/bounds, lo<=hi, independent re-validation in _coverage_from_ci; 'test_hac_invalid_ci PASS'",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="NO (static): stats_ac_ci.py SHA-256 c2840c37 identical in A, B and C; line 650 unchanged",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="Logic defect proven; empirical impact unknown (no run); fix absent in all available tracks."),
 dict(id="DEFECT-021", title="No runtime comparison of source with pinned code manifest",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (static; P-10/P3-11 trace): content hash is self-referential, source_hash() print-only, never compared with frozen 28913cf6",
  rc1_documentary_remediation_claim="EXISTS: fail-closed _verify_provenance_against_pinned_manifest() before workers (8 modules + Gate); manifest hash 517dc9f6",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="NO for code (static): C pins the frozen preregistration only, not code",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="CORRECTED from Part 7C ledger VERIFIED: original defect verified in A/B/C, but the claim spans tracks and its fix component rests on unavailable RC1 code. Same claim-level split as DEFECT-016..020,022."),
 dict(id="DEFECT-022", title="multiplicity_method='holm' metadata",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (static): RUNP:1910 multiplicity_method='holm', family_size_m=len(ci)+len(hac)=12 (RUNP:1911)",
  rc1_documentary_remediation_claim="EXISTS: CONFIG multiplicity_method='none'. Static interaction: packaged Gate accepts only 'holm'/'bh' (experiment_gate.py:693-697), so 'none' would fail that check; N-23 s7.6 and the Wave-2 variant (DEFECT-026) say the same",
  rc1_executable_fix="NOT VERIFIED / NOT AVAILABLE", fix_in_stage23_trackC="NO (static): C RUNP:2029 multiplicity_method='holm'",
  closed_across_all_tracks="NO", status="PARTIALLY VERIFIED",
  basis="Severity MEDIUM in ledger (remediation report counts 'seven critical'). A 'none' vs 'holm' change is metadata only and implements no multiplicity control (DEFECT-023)."),
 dict(id="DEFECT-023", title="Fixed MC band does not control false acceptance",
  original_defect_in_canonical_RC2="PRESENT - VERIFIED (deterministic arithmetic): code band = nominal +/-1.96*sqrt(p(1-p)/10000) (CI:187-189); existential family rule",
  rc1_documentary_remediation_claim="Documented OPEN (no delta, no TOST adopted); no fix claimed",
  rc1_executable_fix="NOT APPLICABLE (no fix claimed); RC1 executable also unavailable", fix_in_stage23_trackC="NO",
  closed_across_all_tracks="NO (OPEN, owner decision required)", status="VERIFIED",
  basis="Existence independent of RC1 executable. Numerical correction: for p=0.895 and the code's continuous band [0.89412,0.90588] (integer counts 8942..9058) exact binomial acceptance probability = 0.6105705842 (matches N-23 0.6106). Part 7C's 0.6230089888 is for 8941..9059, the 4-decimal rounded band, wider than the code band. RC1 Open Decision gives normal-approx 0.6139 but states '61.1%'. Qualitative conclusion unchanged. Closure OPEN."),
]
GATE = [
 dict(claim="1. Canonical RC2 call site constructs ExperimentGate() without a Registry", evidence="RUNP:1893 gate = ExperimentGate(); constructor default registry=None (experiment_gate.py:473-479); same pattern B RUNP:1907, C RUNP:2012", evidence_class="static source", status="VERIFIED"),
 dict(claim="2. Call site provides no critic signoff or critic ID", evidence="RUNP:1904-1905 critic_signoff=None, critic_id=None; B:1918, C:2023", evidence_class="static source", status="VERIFIED"),
 dict(claim="3. Packaged Gate static decision logic yields BLOCK for those arguments", evidence="Packaged V2 04_GOVERNANCE/experiment_gate.py (SHA-256 84312022F25BE588, 54,218 B): registry None => hypothesis_registered False (~L548); status check False; critic check requires hyp, APPROVED review, signoff=='APPROVED', non-empty critic_id (L562-582); ALLOW only if all checks pass (L720-722). File is the LF form of the tracked Gate d906f28b (CRLF reconstruction reproduces d906f28b; registry ae290d3c = LF of 77625706; gate_token 5dcd7a4a = LF of 173dbe49)", evidence_class="static source of the packaged file only", status="VERIFIED"),
 dict(claim="4. Identity of the external Gate actually loaded by the runtime", evidence="Runner loads D:\\ft_userdata\\research_platform\\experiment_engine\\experiment_gate.py by path (RUNP:62-92). Expected external SHA-256 4126F6A68C89DAEF (Registry 60D67909) appears only in Stage18-21 text. Packaged Gate differs (84312022 != 4126F6A6). The Gate reviewed in N-23 is also not the packaged one (cites can_run_diagnostic L733-812; packaged L733 is can_run_exploratory). External file not available.", evidence_class="documentary hash citations only", status="BLOCKED"),
 dict(claim="5. Actual Gate result", evidence="Gate never invoked in any session; no verdict exists. The static BLOCK prediction (claim 3) is not a result.", evidence_class="none", status="NOT VERIFIED"),
]
GATE_RECON = {"P-7": ("PARTIALLY VERIFIED", "7C JSON: NOT VERIFIED; 7C narrative: BLOCKED. Claims 1-3 VERIFIED statically, claim 4 BLOCKED, claim 5 nonexistent"),
              "P3-02": ("PARTIALLY VERIFIED", "unchanged: call site + packaged-Gate prediction established; no actual verdict; external Gate unidentified"),
              "P3-18": ("BLOCKED", "unchanged: external Gate/Registry/hypotheses.jsonl not supplied"),
              "N-20": ("BLOCKED", "unchanged: packaged Gate/Registry differ in hash from the cited external files"),
              "DEFECT-019": ("PARTIALLY VERIFIED", "call-site defect VERIFIED in A/B/C; RC1 fix NOT VERIFIED; external Gate BLOCKED")}

OV = {"DEFECT-021": ("PARTIALLY VERIFIED", "7D: VERIFIED->PARTIALLY VERIFIED; defect existence verified, remediation claim depends on unavailable RC1 executable; consistent with DEFECT-016..020,022"),
      "P-7": ("PARTIALLY VERIFIED", "7D: NOT VERIFIED->PARTIALLY VERIFIED after splitting claims; closure BLOCKED by external Gate identity")}
DEF_MAP = {d["id"]: d for d in DM}
REOPEN = set(DEF_MAP) | {"P-7", "P3-02", "P3-18", "N-20", "P3-05", "N-23"}
CROSS = {"N-12": "7D cross-check: exact band integers 8942..9058 (0.61057) vs rounded 8941..9059 (0.62301)",
         "N-13": "7D cross-check: prereg 4-decimal bands admit counts 8941 and 9059 that the code band excludes"}
def existence(s):
    return {"VERIFIED": "ESTABLISHED", "PARTIALLY VERIFIED": "PARTIALLY ESTABLISHED", "NOT VERIFIED": "NOT ESTABLISHED",
            "BLOCKED": "UNDETERMINABLE (source unavailable)", "CONDITIONAL": "CONDITIONAL",
            "NOT REVIEWABLE \u2014 SOURCE MATERIAL MISSING": "NOT REVIEWABLE (source missing)", "REFUTED": "REFUTED"}[s]
def confidence(r, s):
    ec = r.get("evidence_class", "").lower()
    if s in ("BLOCKED", "NOT REVIEWABLE \u2014 SOURCE MATERIAL MISSING"): return "NOT ASSESSABLE"
    if s == "NOT VERIFIED": return "LOW"
    if s == "VERIFIED": return "HIGH" if ("static" in ec or "deterministic" in ec) else "MEDIUM"
    return "MEDIUM"
CL = "OPEN - no approved remediation; an identified defect is not a remediation decision"
recs = []
for r in L7C["records"]:
    rid = r["id"]; prior = r["status"]
    s, why = OV.get(rid, (prior, "unchanged from Part 7C"))
    n = dict(r); n.pop("status_changed", None)
    n.update({"group": rid.split("-")[0] if not rid.startswith("NEW") else "NEW-P7",
              "part7c_status": prior, "status": s, "status_change_reason": why,
              "reopened_in_7D": rid in REOPEN, "cross_check_note_7D": CROSS.get(rid),
              "finding_existence": existence(s),
              "track_specific_implementation_status": ({"canonical_RC2_TrackA": DEF_MAP[rid]["original_defect_in_canonical_RC2"],
                   "stage23_TrackC": DEF_MAP[rid]["fix_in_stage23_trackC"], "RC1_executable": "NOT VERIFIED / NOT AVAILABLE"}
                   if rid in DEF_MAP else {"track_scope_per_7C": r.get("track"), "note": "recorded by Part 7C; not re-derived in 7D unless reopened_in_7D"}),
              "evidential_confidence": confidence(r, s),
              "closure_status": ("BLOCKED" if s == "BLOCKED" else "NOT REVIEWABLE (source missing)" if s.startswith("NOT REVIEWABLE") else CL)})
    recs.append(n)
recs.append({"id": "NEW-P7D-01", "group": "NEW-P7D", "part7c_status": None, "status": "VERIFIED", "status_change_reason": "new in 7D",
  "severity": "LOW", "track": "A/B/C (dgp_ac.py SHA-256 dd2aa58c identical in all three)", "evidence_class": "static source + closed-form derivation",
  "path_lines": "dgp_ac.py:94-105 (dgp_AC_N2_ar1_errors), :102 init", "primary_source": "canonical V2 dgp_ac.py", "reopened_in_7D": True,
  "impact": "AC-N2 initial error draw has variance sigma^2/(1-rho^2)=4/3, not the stationary sigma^2=1 stated in the docstring; Var(eps_t)=1+(1/3)rho^(2t) decays geometrically. Effect on E[phi-hat] about 1e-5 (0.491654 vs 0.491645). Docstring/code mismatch; no coverage consequence identified.",
  "closure_requires": "Author clarification of intended initial condition (no remediation proposed).",
  "non_duplication_rationale": "Searched PART_123.txt (N-01..N-38, P3-01..P3-19), Part 7 preliminary report/ledger and Part 7C ledger for N2 initial variance / stationarity: no match. N-38 covers only N4 docstring, N9 indexing, t5 helper; P3-05 concerns hac_prewhiten, not DGP initial conditions. N3/N7 init (var 1, stationary for innovation sd sqrt(1-rho^2)) and N6 init (E sigma^2 = stationary variance) checked consistent.",
  "finding_existence": "ESTABLISHED", "track_specific_implementation_status": {"A": "present", "B": "present", "C": "present"},
  "evidential_confidence": "HIGH", "closure_status": CL})
ids = [r["id"] for r in recs]
assert len(ids) == len(set(ids)) == 78
tot7c = collections.Counter(r["status"] for r in L7C["records"])
tot_inh = collections.Counter(r["status"] for r in recs if r["id"] != "NEW-P7D-01")
tot_all = collections.Counter(r["status"] for r in recs)
grp = collections.Counter(r["group"] for r in recs)
for k in SV:
    tot_all.setdefault(k, 0); tot_inh.setdefault(k, 0); tot7c.setdefault(k, 0)
print(dict(tot7c), dict(tot_inh), dict(tot_all), dict(grp))

N23 = {"file": "05_HISTORICAL_INDEPENDENT_CRITIC_REVIEW/AC11_INDEPENDENT_FINAL_METHODOLOGICAL_REVIEW.md", "bytes": 75480, "lines": 806,
 "sha256": "f32668cc2fed5b2f71fd6e082ca18bb9a2d199b6c365078c63928ff64b7bef9b",
 "read_depth_7C": "header, s0, s1.1-1.4, s9 table, s11, headings",
 "read_depth_7D": "Line-level pass over all 806 lines. The viewer truncated 96 lines longer than 190 columns; about 4.3 KB (5.7% of bytes) of long table-row/paragraph tails were NOT displayed. Not claimed as byte-complete.",
 "track_identity": "RC4 line (branch ac11-rc4-remediation): RC4 runtime, RC4-DRAFT prereg 663BE968, task_count 275, task manifest 959504f0; explicitly NOT canonical RC2 (278 tasks)",
 "artifacts_examined_by_reviewer": ["HYBRID_AC11_INDEPENDENT_AUDIT.zip (unpacked under D:\\ft_userdata/tmp_ac11_primary/)", "AC11_REVIEW_HANDOFF/ (code, governance, tests, 01_PREREGISTRATION, 07_existing_validation_results)", "RC4 canonical ac11_runner_common.py (cited lines 190-194, 217-218, 782-805, 840-929)", "experiment_gate.py (cites can_run_confirmatory L486-719, Phase A L622-707, can_run_diagnostic L733-812)", "Diagnostic Variant A log ac11_diagnostic_run_275_tasks.log, checkpoint ci_coverage_confirm_A_resume_checkpoint.json (615,057 B), confirmatory_run_304_tasks.log", "supplement 01/07 (hypotheses.jsonl AC-11-CI-DIAGNOSTIC), Owner Decision Log/Package, MISSING_EVIDENCE.md, COMPUTATION_MATRIX.md"],
 "full_hash_identification": {"possible": False, "detail": "Only prefixes are cited: prereg F79AFAF6 (full value known from V2), AF11818C (= V2 RC1 draft af11818c), 92ce9ada (= RC3 prereg per 7C), 663BE968 (= RC4 LF-normalised per 7C), 635182FC, 7346062D, 51F7EA46, C5E2F722, D59428C0 (not found), STOP 61178bce, task manifest 959504f0. No hash is given for the runner, Gate, logs or checkpoint examined; its Gate cannot be the V2 packaged Gate (can_run_diagnostic absent there). Cited RC4 line numbers do not match the available snapshot (7C)."},
 "rc4_specific": ["two-level prereg identification misalignment (verify_preregistration_identity F79AFAF6 vs RC4 release lock 663BE968)", "task_count / DGP_SIZE_VALID_CI = 275 (83 null + 3x64) vs RC2 278", "RC4 CONFIG multiplicity_method='none' (RC2 call site passes 'holm')", "Diagnostic Variant A run (seed 5449285038804078282, 275 tasks) and STOP-timestamp contradiction", "RC4 release lock fields; RC1/RC2/RC4 version alignment (GOV-04)"],
 "cross_track_transferable_claims": ["S-01 / DEFECT-023 false acceptance: exact integer-band value 0.61057 reproduced in 7D (also N-12, P3-16)", "Gate Phase A advisory/fail-open and 'none' not in {'holm','bh'}: statically consistent with packaged Gate L693-697 (packaged file only)", "family_size_m = number of methods (12), not |F|: RC2 call site RUNP:1911", "beta1=0.10 in claim-bearing task map without report-only flag (cf. N-24)", "governance state: critic PENDING, can_run_confirmatory NOT ALLOW, PAUSED, STOP"],
 "not_transferable_to_RC2": "RC4 line numbers, task counts, release-lock hashes, CONFIG values and the Variant A diagnostic run",
 "new_non_duplicative_findings": "NONE applicable to canonical RC2: S-01=DEFECT-023/P3-16/N-12; beta1=0.10=N-24; Gate advisory=N-10/P3-02; 'none' invalid for Gate = DEFECT-022 interaction already in review s7.6. ID-namespace note: the review's DEFECT-001..011 and GOV-01..05 are a different numbering from Track-B ledger DEFECT-001..023; do not conflate.",
 "status": "PARTIALLY VERIFIED",
 "status_basis": "Track attribution RC4 resolved; line-level pass completed except ~5.7% display-truncated tails; reviewed artifacts not authenticated by full hashes; reviewer independence self-declared only."}

blockers = ["RC1 executable ZIP 4AA26D15AE4C...FBBA (code manifest 517dc9f6...) - not recovered (no repository or nested ZIP matches); v1.4.2-RC2 'Wave-2' executable also unavailable",
 "External Gate/Registry actually loaded (expected 4126F6A6... / 60D67909..., hypotheses.jsonl e4f031c3...) - files not supplied; no Gate result exists",
 "Primary texts: Andrews-Monahan 1992, Andrews 1991 final, Politis-Romano-Wolf, Kunsch 1989, Shao 2010 (P3-04/P3-05/P3-17 attribution)",
 "Original bodies of N-19, N-21, N-33; Part 5/Part 6/Appendix C (Addendum A)",
 "Validation A/B runner_ac.py 2f7e1ee6... and focused configs",
 "Unread: ~5.7% display-truncated tails of N-23; Wave-2 variants of Remediation Report/Owner Memo/Defect Ledger (partial); Stage18-20 bodies; Stage21-25 beyond selected sections; per-function bodies of test_defect_fixes.py and test_e2e_dev_serial.py",
 "Exact finite-sample SE ratio for AC-N6 (x-dependent heteroskedasticity prevents the closed-form E[phi-hat]); Newey-West kernel finite-sample bias and SE randomness for all three cases (would need simulation - prohibited)",
 "External trusted timestamp; origin of the '153 cells' figure"]
discrep = [
 "Task text says Part 7C Section 4 marks DEFECT-016..022 VERIFIED. The retrieved 7C report (commit 655d72d, 473 lines) marks the RC1 documentary claims for DEFECT-016..023 'NOT VERIFIED' in its executable column and has no per-defect VERIFIED marks in section 4; no 'final claim-level summary' marking 016-020,022 PARTIALLY VERIFIED exists in the retrieved text (only section 11 for P3-04/05/17).",
 "Task text says the 7C JSON marks DEFECT-016,017,018,019,022 VERIFIED and P-7 VERIFIED. The retrieved JSON (identical in commits 97c23be and 655d72d) marks DEFECT-016..020 and 022 PARTIALLY VERIFIED, DEFECT-021 and DEFECT-023 VERIFIED, P-7 NOT VERIFIED. Contradictions actually found: DEFECT-021 VERIFIED vs its PARTIALLY VERIFIED siblings; P-7 NOT VERIFIED (JSON) vs BLOCKED (report sections 5 and 13).",
 "7C report says the canonical Remediation Report copy was 'claimed read' while its JSON lists it as fully_read; the handoff variants were not read by 7C and belong to a different release line (v1.4.2-RC2).",
 "7C 'exact binomial 0.6230' uses the 4-decimal rounded band (8941..9059); the code band gives 8942..9058 and 0.61057.",
 "P3-05 ratios named 'returned' (2.0000/1.6667/5.0473) come from the preliminary Part 7 report section 6, not from the 7C report; they are asymptotic and exclude n/(n-k) and phi-hat bias; the coverage table used them unchanged.",
 "7C says V2 has 86 entries and SHA256SUMS fully matched: 7D recomputed 85 hashed files OK plus SHA256SUMS.txt itself = 86 entries, 0 failures."]

J = {"audit": "AC11 PART 7D - Evidence consistency and final status adjudication", "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "governance": GOV, "allowed_status_vocabulary": SV, "pinned_commit": "fb1ff3a41f49b7eb9f1ecca08c8639d648471d25", "handoff_commit": "655d72d35aed8d065610570f8fde09e4ca4afb9b",
 "source_verification": {"v2_archive_sha256": "603be2c165fd484890e128f24c5f5f64b686411580e38852ddd7ddc0ebd8422a", "v2_computed_equals_expected": True,
   "v2_SHA256SUMS": "85 listed files OK, 0 failures (+ SHA256SUMS.txt itself = 86 entries)", "rc2_code_files": "9 .py files SHA-256 recomputed; _manifest_hash 28913cf6 matches manifest",
   "handoff_zip_sha256": "02e28c8b6bdcf5c3b93c0ef93a0889eac6b0a9069c0f2c11a8c4c3470d85d17a", "repo_zip_files_hashed_for_RC1": 7, "rc1_zip_match": False},
 "premise_discrepancies": discrep, "record_count_inherited_77": 77, "record_count_7D": len(recs),
 "status_totals_part7c_recomputed_from_records": dict(tot7c), "status_totals_inherited_77_after_7D": dict(tot_inh), "status_totals_7D_all_78": dict(tot_all),
 "group_counts_7D": dict(grp), "id_checks": {"unique_ids": True, "original_75": 75, "NEW-P7-01": "accepted", "NEW-P7-02": "accepted (DOCUMENTARY normalised to PARTIALLY VERIFIED)", "NEW-P7-03": "merged into P-9", "NEW-P7D-01": "new in 7D"},
 "status_changes_7D": {"DEFECT-021": "VERIFIED -> PARTIALLY VERIFIED", "P-7": "NOT VERIFIED -> PARTIALLY VERIFIED", "added": "NEW-P7D-01 VERIFIED"},
 "defect_016_023_matrix": DM, "gate_claim_split": GATE, "gate_reconciliation": {k: {"status": v[0], "note": v[1]} for k, v in GATE_RECON.items()},
 "p3_05": {"math_results": MATH, "attribution_to_Andrews_Monahan_1992": "NOT VERIFIED (primary text unavailable); code-defect conclusion independent of attribution", "status": "PARTIALLY VERIFIED"},
 "rc1_documents_v2_canonical": rc1, "rc1_handoff_variants_v142_rc2": variants, "n23": N23,
 "side_list_not_ledgered": {"DEFECT-024..030": "author-claimed IDs appearing only in Wave-2 handoff variants; executable unavailable; documentary claims, not audit findings; NOT REVIEWABLE - SOURCE MATERIAL MISSING; not counted in the 78"},
 "remaining_blockers": blockers, "records": recs}
json.dump(J, open(f"{OUT}/AC11_PART7D_CANONICAL_EVIDENCE_LEDGER.json", "w"), ensure_ascii=False, indent=1)
import pickle
pickle.dump({"rc1": rc1, "variants": variants, "DM": DM, "GATE": GATE, "GATE_RECON": GATE_RECON, "N23": N23, "blockers": blockers, "discrep": discrep,
             "tot7c": dict(tot7c), "tot_inh": dict(tot_inh), "tot_all": dict(tot_all), "grp": dict(grp)}, open("/tmp/audit/out/state.pkl", "wb"))
print("ok", [(r["file"], r["bytes"], r["newline_count"], r["hidden_tail_chars"]) for r in rc1])
