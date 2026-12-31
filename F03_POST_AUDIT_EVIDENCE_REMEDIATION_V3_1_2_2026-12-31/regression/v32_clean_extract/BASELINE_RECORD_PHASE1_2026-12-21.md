# Baseline Record — AC-11 Phase 1 (Post-Audit Reconciliation)
**Date:** 2026-12-21  
**Mode:** DOCUMENTATION AND EVIDENCE RECONCILIATION ONLY (NO confirmatory execution)  
**Research Status:** PAUSED | **STOP:** ACTIVE | **can_run_confirmatory:** NOT ALLOW | **Experiment Gate:** BLOCK | **D9:** PENDING | **VALID_LOCK:** NOT PROVISIONED

## 1. Repository baseline (pre-modification)

| Item | Value |
|------|-------|
| Repository path | `D:\ft_userdata\r4_work\evidence\r4_source` |
| Git branch | `ac11-governance-technical-remediation-2026-12-20` |
| HEAD SHA | `907b9ac988bae13f6c3898ddd52505e7e3ce3679` ("R4 remediation: fix all 12 confirmed defects") |
| Parent commit | `4745173` ("R3 source snapshot (archived, no genuine R3 Git commit existed)") |
| Working-tree status | DIRTY (2 modified, 9 untracked test files, untracked governance/) |

### 1.1 Modified files (pre-existing, NOT touched by this phase)

| File | Working-tree SHA-256 | Note |
|------|----------------------|------|
| `code/ac11_runner_common.py` | `27731495AD9A1C28564BD518B5ACA6DFBA063028F4458836E80C422EFCBAD9AE` | Differs from manifest-pinned `02be3980d4b39ab554713cb6dc5db34d03d56965dbacc117a78044bf43fd0924` |
| `gate/experiment_gate.py` | `ED50733678EE29CCAED35BA828868E9B41398C159337810F2691E87C46F9C8E7` | Not present in any source manifest (unmanifested Gate) |

These pre-existing modifications were preserved; no file was reset, cleaned, checked out over, or replaced.

### 1.2 Untracked files (pre-existing, preserved)

- `governance/` (entire directory, untracked; contains `rc2/` evidence extracts)
- `tests/test_ac11_od5b_od5c.py`
- `tests/test_ac11_rc2_od5_runtime_compatibility.py`
- `tests/test_ac11_v2_integration.ps1`
- `tests/test_ac11_v2_neg_simple.ps1`
- `tests/test_ac11_v2_negative.ps1`
- `tests/test_ac11_v2_prop_simple.ps1`
- `tests/test_ac11_v2_property_arithmetic.ps1`
- `tests/test_ac11_v2_unit_inventory.ps1`
- `tests/test_ac11_v2_unit_simple.ps1`

## 2. Controlling owner log (baseline)

| Item | Value |
|------|-------|
| Identity | `AC11_OWNER_DECISIONS_LOG.md` |
| Current SHA-256 | `0E07655EE85DA379D23FA65527E914F1E13C0DB9115AC1EE49DD1746A27B073F` |
| Locations (identical copies) | `governance/rc2/baseline_audit_2026_12_20/v2_extract/controlling_log/`<br>`governance/rc2/independent_review_v2/controlling_log/` |
| Canonical live path | NONE — log exists only inside evidence extracts; `governance/AC11_OWNER_DECISIONS_LOG.md` does not exist |
| Last recorded entries | D1–D10, OD-1–OD-7, M-13 ratification (appended 2026-12-06/2026-12-07) |
| Deferred questions | DQ-1 through DQ-5 OPEN / UNRESOLVED |
| Governance preconditions | Research Status = PAUSED; STOP = STOP; can_run_confirmatory = NOT ALLOW; critic signoff = PENDING |

## 3. Key evidence artifacts (baseline hashes)

| Artifact | Path | SHA-256 | Size | Status |
|----------|------|---------|------|--------|
| DQ1 task manifest | `DQ1_OWNER_APPROVAL/AC11_DQ1_TASK_MANIFEST.json` | `1E68D34E51EC762244E73B69511A3B84527BAFDB94A811DDC0EB41A2D5508D41` | 238,557 | EXISTS |
| DQ2 family membership | `AC11_DQ2_FAMILY_MEMBERSHIP_F.json` | `E3B0C44298FC1C149AFBF4C8996FB92427AE41E4649B934CA495991B7852B855` | 0 | EMPTY FILE (exists, not absent) |
| Release manifest | `AC11_RELEASE_MANIFEST_v1.4.0-AC11.json` | `8C2059B36862FB7455310A8B104692A7D08EA20BAF7BF286EE7DDEB843577A99` | 226 | EXISTS (minimal, 6 lines) |
| VALID_LOCK | `VALID_LOCK.json` | `664BCAD2691D953C5DAE9DD56568D7B1CDAF28181037AFA9D17721A79869125F` | — | UNSIGNED TEMPLATE (placeholders) |
| Code source manifest | `code/SHA256_MANIFEST.json` | — | — | Pins `stats_ac_ci.py`=`a9626f58...`; pins `ac11_runner_common.py`=`02be3980...` |
| stats_ac_ci.py | `code/stats_ac_ci.py` | `A9626F58828269AFC97EDDC8181C333D0ADED5B4B2CBC121178A5E2683D8F078` | 51,813 | Matches manifest pin |

## 4. DQ1 manifest (recomputed from primary source)

| Quantity | Value |
|----------|-------|
| task_identities | 211 (83 negative + 128 positive) |
| series_executions | 422 (211 Series A + 211 Series B) |
| Disposition (all identities) | PENDING_OWNER_DECISION |
| Disposition (all series) | PENDING_OWNER_DECISION |
| confirmatory_authorization | false |
| status | READY_FOR_GOVERNANCE_REVIEW |
| owner_decision_recorded | true (free-text claim in manifest) |
| Unique DGP IDs | 19 (AC-N1..N11, AC-P1..P8; N12, P9, P10 absent) |
| Unique (dgp_id, beta1) pairs | 27 (11×0.0 + 8×0.2 + 8×0.4) |
| Unique (dgp_id, method) [beta collapsed] | 147 (83 negative + 64 positive) |
| Unique methods | 12 |

## 5. Beta-equivalence evidence (primary source)

- Positive-control DGPs (`dgp_AC_P1_iid` … `dgp_AC_P8_iid`, `dgp_AC_P10_combination`) delegate to their `AC-N*` counterparts with the same `seed`.
- `dgp_AC_N1_iid`: `rng=_make_rng(seed); x=rng.standard_normal; eps=rng.standard_normal; y=beta0+beta1*x+eps` — same seed ⇒ identical x and eps.
- Therefore with the same seed: `y(0.40) = y(0.20) + 0.20*x`, identical X and residuals.
- `hac_confidence_intervals` validity mask: `(~np.isnan(se)) & (se > 0)` — **Inf SE passes** (Inf > 0 is true), so infinite CI bounds are counted as valid (potential silent-coverage bug).
- All CI methods are translation-equivariant in slope when se is finite and unchanged.

## 6. Restrictions observed (none crossed)

No confirmatory runner executed; no seeds generated/provisioned; no protected holdout accessed; no Series A/B; no VALID_LOCK created; no D9 signature; no governance state changed; no commit/push; v1.4.0-AC11 not modified; no historical report overwritten; no pre-existing changes reset/discarded.

## 7. Files created in this phase (to be appended to this record)

All Phase 1 deliverables listed in Section 13 of the mandate are created under `D:\ft_userdata\r4_work\evidence\r4_source/`.
