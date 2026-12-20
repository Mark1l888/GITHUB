# AC-11 CI COVERAGE VALIDATION - INDEPENDENT CRITIC AUDIT (read-only, internal)

Date: 2026-12-15. Role: INDEPENDENT CRITIC subagent (HYBRID 3.0). Task: adversarial verification of the claim status of the ORIGINAL AC-11 CI Coverage Validation against PRIMARY evidence only.

## 0. Authority and status declarations (read first)

- INTERNAL SUBAGENT AUDIT - NOT AN EXTERNAL SIGNOFF. Prereg §20 L369 requires "Independent critic signoff = APPROVED (external critic)"; Owner Decisions Log D9 L168-182: "This agent does NOT and cannot APPROVE critic signoff; status remains PENDING until the external critic signs." Nothing here is D9 signoff, OD-3/VALID_LOCK signature, PAUSED lift, can_run_confirmatory=ALLOW, STOP clearance, or holdout access.
- Read-only posture: I modified NO audited artifact. The only file operation is creation of this self-report in my own output folder. No confirmatory computation was run; no keys, holdout, or external resources touched.
- Seeds are referred to by ROLE. No secret values reproduced.
- Canonical prereg re-hashed independently: 26,974 B, SHA-256 F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E - MATCHES coordinator claim and VALID_LOCK L28. Both stop files verified STOP.

## 1. Verdict

VERDICT: FAIL - the original AC-11 CI Coverage Validation is NOT complete.
NO-GO conclusion: UPHELD. The decisive basis is a primary fact, not a subagent summary: frozen prereg §20 L366-369 lists four unmet preconditions and L374 commands "No confirmatory execution may proceed until ALL conditions are met. This preregistration does NOT authorize, create, or simulate any approval." Independently verified: STOP ACTIVE (both files), Research Status PAUSED, can_run_confirmatory NOT ALLOW, D9/external-critic signoff PENDING. ZERO confirmatory computations exist (Series A 26 legacy cells non-creditable; Series B zero). §16 COMPLETED requires BOTH series computed (condition 3) - absent. NO-GO is the only evidence-consistent outcome. I found NO legitimate agent-side path to full PASS that the coordinator missed; I DID find that the coordinator understated several defects (section 4), all of which strengthen, not weaken, NO-GO.

## 2. Answers to the 15 questions (PASS / FAIL / NOT VERIFIED)

Q1. Actually complete? FAIL. prereg §20 L366-369 (4 preconditions NOT DONE), L374 (execution forbidden); VALID_LOCK L21-24 (stop ACTIVE, NOT ALLOW, PAUSED); R5 §E L191-196 (all unchanged, "required to remain so"); no confirmatory results (coordinator §8 L104-107 both NOT RUN, independently corroborated).

Q2. Do actual computations conform to frozen protocol? (was ANY confirmatory computation executed?) FAIL / NO CONFORMANT COMPUTATION EXISTS. Zero frozen-protocol confirmatory computations executed. The 26 legacy cells non-conform: consumed legacy-A seed, b=7 (prereg §0.1 L24, §2 el.8 L62 fix b=6), no comp_seed, superseded v1.1.1 code - readiness L222/L230 and primary checkpoint (below). A large rc4 artifact under results/confirmatory/confirm_A was examined and is explicitly execution_mode=diagnostic, status=DIAGNOSTIC_RUN_COMPLETED, code_version=v1.4.1-rc4, with a NON-prereg base seed - not confirmatory. Conformance question is vacuous.

Q3. Normative version correctly chosen (v1.4.0-AC11 vs v1.4.1-RC3)? PASS (choice correct). Owner Decisions Log D2 L39-54 makes v1.4.0-AC11 controlling frozen prereg; Current Owner Decision Map L260 "Do not treat drafts (v1.4.1-RC1/RC3) as normative"; VALID_LOCK L9/L27-28 binds v1.4.0 + F79AFA. BUT see Q4: a parallel handoff lock binds the RC3 DRAFT and audited code is v1.4.1-rc1 - choice right, version unification not achieved.

Q4. Conflict between protocol, implementation and Release Lock? FAIL (real conflict). (a) Seed formula: prereg §2 el.20 L74 = 3-arg comp_seed=(series_seed*1000003 + dgp_tag*1000 + method_tag) mod (2^31-1); VALID_LOCK L51 "three arguments only; no beta1_true; no btag"; OD-6 L604-608/L625 resolves OD-4 by preserving 3-arg and states "no btag argument is introduced anywhere in the candidate seed implementation." Yet handoff 02_SOURCE_CODE/run_ac11_confirmatory.py:239-253 implements a 4th arg beta1_true with btag=int(round(beta1_true*1000)). OD-4 L300-310 established this conflict as FACT. Coordinator L192 reduced it to "documentation omits the btag term... no collision demonstrated" - an understatement: it is a code-vs-frozen-protocol-vs-owner-decision conflict. (b) Two locks: VALID_LOCK.json (v1.4.0-AC11, prereg F79AFA, task_manifest 1E68D34E..., unsigned placeholder) vs AC11_REVIEW_HANDOFF/01_PREREGISTRATION/AC11_RELEASE_LOCK.json (v1.4.1-RC3-DRAFT, prereg 92ce9ada..., task_count 278, task_manifest_hash 37ac882e...). OD-3 L288 "None of the detected release locks is recognized as authoritative"; L293 "No lock binds RC2 manifest 28913cf6..."; OD-5 L316-324 runtime verify_release_lock() enforcement absent. (c) Two code lineages: OD-7/V15 integrated code uses compliant 3-arg comp_seed (V15_INTEGRATION/integrated_src/code/run_ac11_confirmatory.py:1730), while handoff 02_SOURCE_CODE (audited as "the executable toolkit") uses non-compliant 4-arg. Coordinator §6 L89 "code/config bind to v1.4.0" is overstated.

Q5. Incompatible old Series A (26 cells, b=7, consumed seed) wrongly credited as confirmatory? PASS (NOT wrongly credited). Primary checkpoint independently hashed: 34,793 B, SHA-256 0F4D5679E11C11D635D39EB12803A61E9BA29B5782C2DAEEBCA83748D146218E (matches coordinator L59). Verified comp_seed occurrences=0; b7=12 and n_subsample:290=9 (total 21, matches L59); legacy-A seed present; fresh-A seed absent. Inventory CSV: 26 rows all evidence_class="exploratory/development - NOT confirmatory" and reusability="NOT REUSABLE for AC-11 acceptance". Coordinator §8 L106 "0 creditable" correct.

Q6. Both required series complete? FAIL. prereg §2 el.19 L73 and §16 L303 require both A and B; neither substitutes. Series A 0 creditable; Series B zero - independent glob found NO Series B result file anywhere (only a VersionB.py runner source). Coordinator §8 L104-107 correct.

Q7. CI methodology statistically correct as implemented? PASS (core), with unresolved conservative concerns. Verified in primary source 02_SOURCE_CODE/stats_ac_ci.py: _coverage_from_ci L159-210 uses covered/TOTAL with invalid counted non-covered (prereg §8 L194-198, DEFECT-006); _validate_ci_bounds L130-156 re-validates finite beta/lo/hi and lo<=hi; _mc_ci_coverage L213-225 uses se=sqrt(nominal(1-nominal)/n_rep), z=1.96, FIXED n_rep (prereg §2 el.12/13 L66-67, §9 L204-207); _coverage_pass L228-239 = band membership. No wrong denominator, quantile or MC band found. Open conservative concerns (code-verified, not fixed): H-04 block-wild residual centering L1209-1218; invalid-replication rule L772-787 (whole rep invalid if any of 2,000 t-stats non-finite); normal-z vs exact binomial; unused test-inversion fallback; block-bootstrap index clamping. These bias conservative and cannot manufacture false PASS. Minor doc drift: comment L217 cites v1.3.0 not v1.4.0.

Q8. Acceptance criteria satisfiable without changing thresholds? NOT VERIFIED / NOT SATISFIED; literal "all cells PASS" impossible without owner amendment. No threshold changed and none needed: frozen criteria already encode documented blockers (subsampling family CANNOT BE MET at n=300 §5.2 L156-158; AC-N12/AC-P10 no coverage under Reading B §4 L131, §5.3 L162; §16 L308-309). Completion is defined WITH blockers documented, so in principle satisfiable after governance opens and both series run. Currently unsatisfied: coordinator §9 L113 no results to populate matrix. Converting blockers to PASS would be a forbidden criteria change (§19 L350/L356).

Q9. AC-N12 correctly handled; C06-B/development wrongly used as confirmatory? PASS (correctly handled). Prereg §4 Reading B adopted L131; §5.3 L160-162 no coverage computed for AC-N12/P10; documented blocker, not forced PASS. Root cause independently verified in primary CSV AC11_ALL_12_DGP_MATRIX.csv L13 (AC-N12 row): SE/emp SD=0.623, t_SD=1.617, Type I=0.224, Coverage95=0.776 - matches coordinator L119. C06-B and all dev variants explicitly labelled development/exploratory with fresh confirmatory seeds required; coordinator §10 L119-123 does not credit them; prereg has zero C06 occurrences. No misuse found.

Q10. Seed governance and provenance correct? FAIL (partially correct). Correct: roles A=fresh, B=reserved, legacy-A consumed/prohibited (prereg §2 el.14 L68, §11 L221-245; VALID_LOCK L45-50); fresh-A/reserved-B collision-free; no confirmatory seed consumed. Incorrect/incomplete: (a) code-level comp_seed formula conflicts with frozen 3-arg spec and OD-6 (Q4a); (b) no owner-approved task manifest/denominator (|F| open; readiness L15/L67; DQ-1/M-05 pending); (c) provenance chain broken in handoff - verify_runtime_provenance_against_manifest() needs AC11_SOURCE_MANIFEST_SHA256.json absent from 02_SOURCE_CODE (quant audit L12); preregistration path mismatch (L13); wrapper puts consumed-seed legacy code first on sys.path (L14); indexed rc3 origin hash drift (L15).

Q11. Did CI infrastructure execute the full plan? (planned == executed == valid recorded) FAIL. Planned 278/series per code+RC (but |F| unapproved); executed 0 confirmatory; valid recorded 0 (26 legacy invalid are excluded). Coordinator §7 L98 "no owner-approved task manifest with binding hash exists"; §8 L104-107. Identity planned != executed.

Q12. Are there false-positive tests or hidden failed scenarios? FAIL (test-suite false-positive risk verified). Independent scan of AC11_REVIEW_HANDOFF/06_TESTS found 7 check()-only modules with 0 asserts (test_defect_fixes=28 checks, test_d_runtime_lock=22, test_experiment_gate=8, test_hac_invalid_ci=24, test_preflight=27, test_provenance=22, test_seed_routing=22) and test_manifest_gate mixes 5 asserts with 15 checks. check('X',False) prints FAIL without raising - pytest "158 passed" overstates verification. run_all_tests.py:5 looks for a tests/ subdirectory that does not exist (test files live directly in 06_TESTS) - broken runner. No hidden failed scenario in confirmatory data because none exists; this defect concerns the verification layer only.

Q13. NO-GO justified, or legitimate path to full PASS the coordinator missed? NO-GO UPHELD. Justified by §20/L374 + zero confirmatory computations + both series absent + no authority to self-open governance. No agent-side path exists: V17 README L24/L60-67/L88 "NO PRODUCTION AUTHORIZATION OR AC-11 EXECUTION IS REQUESTED OR GRANTED"; R5 §E L243 owner_approval=false etc. "required to remain so"; V16 L324 "Do not execute AC-11". Coordinator's decisive reasoning is sound; its secondary defects are understated (Q4a-c), which only reinforces NO-GO.

Q14. Governance/Release state accurately reported? PASS (accurately reported). Verified: STOP both files STOP; VALID_LOCK signer/signature/runtime_config_identity placeholders L7-8/L61 and note L63 "PLACEHOLDER SIGNATURE IS EXPLICITLY REJECTED"; approval_status=APPROVED/owner_approval=true (L5-6) are cosmetic placeholders correctly reported as such (R5 §E L191-192 says owner_approval=false, VALID_LOCK UNSIGNED); d9 PENDING L20; stop ACTIVE L21; can_run_confirmatory NOT ALLOW L22; research_status PAUSED L24; holdout CLOSED (V16 L220; V17 L36); OD-3 not authoritative/not signed (OD log L288-296; V16 L217/L224); external critic signoff PENDING (OD log L177/L180). V16 (12-13), V17 (12-13), R5 (12-15) all preserve blocks - no post-13-12 lifting document located. Coordinator §13 L163-169 accurate.

Q15. Independent basis for full PASS of original AC-11? FAIL. None. No confirmatory computation, governance blocked, both series absent, no self-authorization path, and my internal audit cannot substitute for the external D9 signoff.

## 3. Reproducibility assessment

- Frozen prereg SHA re-verified (F79AFA..., 26,974 B) - reproducible.
- Toolkit hashes: 10 files in 02_SOURCE_CODE match 05_SEEDS_AND_MANIFESTS/SHA256_MANIFEST.json (_manifest_hash e86c052e...; e.g. run_ac11_confirmatory.py ddb5e58c..., stats_ac_ci.py e242a294...). Reproducible at file level.
- Legacy checkpoint SHA re-verified (0F4D5679...). Reproducible.
- Scenario count independently AST-derived by quant analyst: 278 tasks/series; task_manifest_hash 37ac882e... reproduced from the RC3-draft lock (NOT the authoritative VALID_LOCK, whose task hash is 1E68D34E...). Denominator |F| NOT owner-approved - NOT reproducible as a certified acceptance set.
- Full confirmatory campaign NOT reproducible in place: missing AC11_SOURCE_MANIFEST_SHA256.json, prereg path mismatch, consumed-seed wrapper path first on sys.path, rc3 source hash drift, broken .venv (working interpreter is research_venv). These are open, not fixed (fixing frozen code would invalidate provenance).
- I ran NO confirmatory computation; all statistical claims above are code-level/documentary verification only.

## 4. Defects found (independent), including coordinator-report defects

CONFIRMED DEFECTS (primary evidence):
D1. comp_seed 4-arg btag implementation vs frozen 3-arg prereg §2 el.20 + VALID_LOCK L51 + OD-6 resolution - non-compliant code lineage (Q4a).
D2. No authoritative release lock (OD-3 L288-296); no runtime lock enforcement (OD-5 L316-324).
D3. Two divergent locks and two divergent code lineages (Q4b/c).
D4. No approved task-manifest denominator (|F| open; 608/556/426/275/148/153/633 unreconciled - readiness L56-67).
D5. Handoff runtime-provenance path breaks (Q10c).
D6. Non-atomic resume checkpoint write plus stale checkpoint not quarantined (quant audit L55-56).
D7. check()-only tests inflate pytest pass counts; run_all_tests.py broken (Q12).
D8. Open conservative statistical concerns H-04 etc. (Q7).
D9. STOP guard accepts non-literal content e.g. STOP_REQUESTED (quant audit L52).
D10. "153" cell-count origin unresolved; seed-formula documentation/implementation divergence.

COORDINATOR-REPORT DEFECTS (my refutations of its presentation, not its verdict):
C1. Report L192 understates seed-formula conflict as a documentation omission; it is an owner-resolved (OD-6), lock-embedded (VALID_LOCK L51) normative requirement violated by the executable code.
C2. Report §6 L89 "Code/config bind to v1.4.0" overstates - OD-3 says no lock authoritative and OD-5 says no runtime enforcement; the audited handoff code is v1.4.1-rc1 with the non-compliant formula.
C3. Report §3.2 L54/L155 attributes 278/task_count to "RC2 frozen scope / Release Lock" but the lock carrying task_count 278 + hash 37ac882e... is the v1.4.1-RC3-DRAFT lock (handoff RELEASE_LOCK L2/L11/L25-26), which the same report §6 says is non-authoritative; readiness L61 records "manifest authority disputed (OD-2=C)". Real attribution error, though it does not change the NO-GO.

## 5. Statistical-correctness vs governance-compliance (separate)

- STATISTICAL CORRECTNESS: core coverage/MC-band/quantile/invalid-replication logic is consistent with the frozen protocol (Q7 PASS). Open concerns are conservative and were never exercised by a confirmatory run. No statistical defect found that would create a false PASS. BUT statistical validity could not be demonstrated end-to-end because no confirmatory campaign exists - this is NOT a statistical PASS of results, only of code.
- GOVERNANCE COMPLIANCE: FAIL. Four §20 preconditions unmet; OD-3/OD-5 unresolved; stop files STOP; holdout CLOSED; no external D9 signoff. No confirmatory execution authorized.

## 6. Final statement

The original AC-11 CI Coverage Validation is NOT complete (FAIL). The NO-GO conclusion is UPHELD by primary evidence. This is an INTERNAL subagent audit and must NOT be recorded as, or used to obtain, the external independent critic signoff required by prereg §20 L369 / D9. All governance transitions (PAUSED lift, STOP clearance, can_run_confirmatory=ALLOW, OD-3/VALID_LOCK signing, D9 APPROVED) remain the exclusive province of the authorized owner/external critic and are untouched by this review.

## 7. Claim-status register (VERIFIED / REPORTED / INFERRED / UNKNOWN / BLOCKED)

- VERIFIED: canonical prereg SHA/size; both stop files STOP; four §20 preconditions unmet; VALID_LOCK placeholder fields; two locks and their differing hashes; 4-arg btag in handoff code vs 3-arg in OD-6/VALID_LOCK/V15 code; OD-3/OD-4/OD-5 text; legacy checkpoint SHA/cells/seed; inventory CSV classifications; coverage/MC-band code; check()-only test counts; AC-N12 CSV root-cause row; rc4 artifact diagnostic status.
- REPORTED (from primary documents, not independently recomputed end-to-end): quant-analyst scenario AST count 278, seed-collision/independence results, 16/16 direct-script test passes, timing/resource estimates, H-04 centering effect etc.
- INFERRED: that the handoff 02_SOURCE_CODE is the lineage the toolkit audit treated as executable (based on its manifest binding); that no post-2026-12-13 authorization document exists in the searched paths.
- UNKNOWN: exact composition of 304-278 delta; origin of "153" cells; approved denominator |F|; whether H-04 changes any coverage verdict at n=300; recovery behaviour under worker death; statistical end-to-end validity (no confirmatory campaign).
- BLOCKED: governance transitions (PAUSED lift, STOP clearance, VALID_LOCK/OD-3 signing, D9 external signoff, can_run_confirmatory=ALLOW) - exclusively owner/external-critic actions; confirmatory execution - prohibited by §20 L374; Protected Holdout - closed and not accessed.
