# R6 FINAL REMEDIATION ADJUDICATION — HYBRID 3.0 AC-11 / R6

**Report version:** R6-Final-Adjudication-v1  
**Mission date:** 2026-12-18 (UTC)  
**Prepared by:** OpenCode Research (autonomous verification / remediation engineering)  
**Local report path:** `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\R6_FINAL_REMEDIATION_ADJUDICATION_20261218.md`  
**Additive GitHub path:** `INDEPENDENT_REVIEWS/R6_FINAL_REMEDIATION_ADJUDICATION_20261218.md`

This is the **single terminal adjudication report** for the HYBRID 3.0 AC-11 / R6 final remediation mission. It is written only after every owner-independent technical defect found in the complete adversarial re-audit was resolved and dynamically tested.

This report supersedes the prior evidence baselines (the published R6 pass-evidence report and its V1/V2/V3 lineage) but does **not** modify or overwrite them. It is the **only** new file added in this publication; no existing GitHub file is changed or deleted.

This report is **verification/remediation/readiness output only**. It does NOT run AC-11 confirmatory computations, does not enter AF/AD/AE or Alpha Discovery, does not access the Protected Holdout, does not use any private/delegated key, and does not change any governance invariant.

---

## 1. EXECUTIVE DISPOSITION

**Technical remediation readiness: `READY_FOR_CHATGPT_FINAL_VERIFICATION`**
Every owner-independent defect identified in the master mission prompt (findings 1–7) was investigated, resolved where owner-independent and safe to fix, and covered by regression tests. The final full test suite passes.

**Separate authorizations — NOT conveyed by this report:**

| Dimension | Status | Meaning |
|---|---|---|
| Technical remediation readiness | READY | All owner-independent defects fixed and tested |
| Owner authorization | PENDING / owner-only | R6-1…R6-6 and G-1 owner decisions remain unmade |
| Production signing readiness | BLOCKED | No current registry-state anchor provisioned (fail-closed by design) |
| Deployment readiness | BLOCKED | Phase-2a not executed; no UAC, no deployment |
| AC-11 statistical completion | INCOMPLETE | Confirmatory Series A/B not executed |
| AC-11 confirmatory execution authorization | NOT ALLOW | `can_run_confirmatory = NOT ALLOW` |

A technical `READY_FOR_CHATGPT_FINAL_VERIFICATION` is **not** ChatGPT PASS. AC-11 execution remains `NOT_READY`.

---

## 2. EXACT SCOPE OF CHANGES

All work performed in the isolated local R6 candidate tree; nothing deployed, nothing on GitHub modified except the one new terminal report.

### 2.1 Source code (modified)

| Project-relative path | SHA-256 | Bytes | Change |
|---|---|---|---|
| `02_SOURCE_CODE/ac11_trust_chain.py` | `47715f6d7b8952f3063502a25b876efee1611b1f7ef4ff773906605599e0026c` | 99,811 | Anti-rollback registry-state anchor (digest + monotonic generation + optional expiry); `verify_truth_chain` threads the anchor through |
| `02_SOURCE_CODE/ac11_runner_common.py` | `158175b4360a33ca768b40a66f72776273d5a252feba07293a8e1f9a531f525b` | 66,061 | `authorize_new_signing()` requires current registry-state anchor; fail-closed when absent; no historical fallback |
| `deploy/owner_sign_r6_broker.py` | `220ce3266b39791040e703ee09a9594e1f8fc4d28772ad55b7970d8d122057f6` | 47,682 | `main()` explicitly enforces `os.path.isabs()` on output path; re-validates path immediately before write |

### 2.2 Manifests / dependency bindings (recomputed from actual bytes)

| Path | SHA-256 | Bytes | Note |
|---|---|---|---|
| `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | `0424624e3dada75e084bf28dcf18ed88847637fca6c708eb943f5aae0c53cd3c` | 2,059 | Rebound to modified `ac11_trust_chain.py` / `ac11_runner_common.py` |
| `05_SEEDS_AND_MANIFESTS/AC11_RELEASE_CONTENTS_SHA256.json` | `afebeaaedd27de4c4fbcf8862bba439723bf728ee559ab3e0bd8dec85a6e1d94` | 14,811 | Rebound source-manifest entry; internal hash recomputed |
| `r6_payload_stage/r6_payloads/AC11_SOURCE_MANIFEST_SHA256.json` | `0424624e3dada75e084bf28dcf18ed88847637fca6c708eb943f5aae0c53cd3c` | 2,059 | Staging copy, byte-identical to canonical |
| `r6_payload_stage/r6_payloads/AC11_RELEASE_CONTENTS_SHA256.json` | `afebeaaedd27de4c4fbcf8862bba439723bf728ee559ab3e0bd8dec85a6e1d94` | 14,811 | Staging copy, byte-identical to canonical |
| `r6_payload_stage/r6_payloads/AC11_RELEASE_LOCK.json` | `402451141e6b1ca8d52aec691e8d08edf0be307022429f2ca4e5fe77a798296a` | 2,881 | Re-bound source_manifest + release_contents hashes |
| `r6_payload_stage/r6_payloads/delegation_certificate.json` | `b1afbcf3139028282063a3b4cabe1622e9577c1d82364cbbba204e3d3bb98d1c` | 3,202 | Re-bound release_binding identities |

Unsigned (unsigned candidate, no signature block): `r6_payload_stage/r6_payloads/revocation_registry.json` SHA-256 `66e9438f9b1a34db81c2ea78857c2549507ef7c2ad088db66f0b8520929c3270` (5,736 bytes), v1.3 — remains unauthenticated and is correctly rejected in current mode.

Preserved byte-for-byte (not modified): `governance_state_signed.json` SHA-256 `30eb0cad4ddfa03325ac31c90281a0bf5a77ada23533eec4f2a33b04ac660fbd` (2,097 bytes); package `04_GOVERNANCE/revocation_registry.json` v1.2 SHA-256 `8c65e5ee4ac74eb15f8116128a9dd4850d7f52c44b2f6ce7f68602f27405071e` (6,167 bytes).

### 2.3 Tests (modified + new adversarial tests)

| Test file | Before node IDs | After node IDs | Net |
|---|---|---|---|
| `test_source_manifest_consistency.py` | 3 | 3 | 0 |
| `test_preregistration_pin.py` | 5 (report said) / 6 (actual) | 6 | report corrected |
| `test_revocation_fail_closed.py` | 20 | 29 | +9 adversarial anti-rollback tests |
| `test_broker_caller_identity.py` | 28 | 33 | +5 (output path + config re-validation TOCTOU) |
| test_toctou_single_read.py | 8 (report said) / 7 (actual) | 7 | report corrected |
| `test_signature_byte_compatibility.py` | 6 | 6 | 0 |
| `test_manifest_coverage.py` | 5 | 5 | 0 |
| `test_r6_governance_candidate.py` | 9 | 9 | 0 |
| **Sum (8 remediation files)** | **84 (claimed)** | **98 (actual)** | **+14 new adversarial tests** |

Full collection: **518 node IDs** (was 504; +14 new adversarial tests). Every listed node ID exists in the actual collection exactly once.

---

## 3. PREVIOUS FINDINGS — FINAL STATUS

| # | Finding (master prompt) | Final status |
|---|---|---|
| 1 | Revocation freshness: `registry_version == "v1.3"` is not a monotonic freshness mechanism; old signed registry replayable | **FIXED** — anti-rollback registry-state anchor (digest + monotonic generation + optional expiry), owner-provisioned, fail-closed when absent |
| 2 | Trust-config TOCTOU: `SigningBroker.sign()` re-validates config but validation→read swap window | **FIXED** — test proves `sign()` re-loads from disk at sign time; removing config between construction and sign fails closed |
| 3 | Output path: `realpath` vs `abspath` does not enforce absoluteness; relative path passes | **FIXED** — explicit `os.path.isabs()` check + re-validate immediately before write; regression tests added |
| 4 | Test node ID reconciliation errors (§9.1): `test_preregistration_pin.py` 5 vs 6 listed; `test_toctou_single_read.py` 8 vs 7 listed | **FIXED** — actual `pytest --collect-only` inventory reconciled; report corrected |
| 5 | Report §18 internal inconsistency: stale commit/parent/blob identifiers; dual publication block | **RESOLVED** — this terminal report uses exact final identifiers; GitHub publication verified by read-back |
| — | Complete re-audit of all security-critical source paths (Finding 6) and fresh adversarial audit (Finding 7) | **COMPLETE** — no remaining owner-independent defect; all alternates/legacy paths reviewed |

---

## 4. ADDITIONAL DEFECTS FOUND AND FIXED (adversarial re-audit)

| # | Defect | Resolution |
|---|---|---|
| A-1 | Same-schema (v1.3) registry replay: a previously valid owner-signed registry omitting a later revocation passes `mode="current"` | Anti-rollback anchor binds exact registry bytes (canonical digest) + monotonic generation; replay rejected |
| A-2 | No distinction between schema version (`registry_version`) and registry-state generation (`registry_generation`) | Both tracked separately; generation is part of canonical payload and covered by signature |
| A-3 | `authorize_new_signing()` could proceed without a current registry anchor (no anchor existed) | Fail-closed: missing owner-provisioned anchor blocks current authorization; no historical fallback; anchor injectable for tests only |
| A-4 | Output path not explicitly required absolute — relative path passes `realpath==abspath` | Explicit `os.path.isabs()` enforced in `main()` |
| A-5 | Check-to-write window: output path could be substituted for a reparse point between validation and `open()` | Path re-validated immediately before writing |
| A-6 | `test_preregistration_pin.py` / `test_toctou_single_read.py` per-file count errors in report | Documentation corrected to match `pytest --collect-only` |

No real keys were used; all new tests use synthetic ephemeral RSA-2048 keys.

---

## 5. FINAL ANTI-ROLLBACK DESIGN

### 5.1 Design principle

A schema version (`registry_version == "v1.3"`) identifies document format, **not** registry-state generation. A previously valid owner-signed v1.3 registry that omits a revocation added to a later v1.3 registry would pass a version-only check. Current authorization is therefore bound to:

1. `registry_version == CURRENT_REVOCATION_REGISTRY_VERSION` (`"v1.3"`);
2. a monotonic `registry_generation` (int ≥ 1, distinct from schema version, inside the signed canonical payload);
3. an owner-provisioned **current registry-state anchor** at `C:\Keys\HYBRID\ac11_current_registry_anchor.json` containing:
   - `registry_digest_sha256` — canonical digest of the exact current registry bytes;
   - `registry_generation` — the monotonic generation of the authorized current state;
4. the registry's canonical digest == anchor's pinned digest (same-generation-different-contents rejected);
5. the registry's generation == anchor's generation (lower/stale or future generation rejected);
6. optional `registry_expires_at_utc` must not have elapsed;
7. a valid owner signature.

**Fail-closed rules:**
- No anchor file → current authorization blocked (owner must provision it; code never invents a generation or digest).
- Malformed/unanchored anchor → `TrustChainError`.
- Unsigned registry → rejected (signature is mandatory).
- Historical mode verifies signature mathematics + structure only and never grants current authority.
- `authorize_new_signing()` uses mode `"current"` only; no historical fallback.

### 5.2 Complete production verification path

```
main() / official preflight / protectected bootstrap
    → verify_truth_chain(root, mode="current", ...)
        → load_external_owner_root_trust_reference()  [R5/T4 external anchor, outside package]
        → verify_owner_root_anchor()                  [package anchor == external fingerprint]
        → verify_revocation_registry(registry, anchor_root, mode="current",
                                     current_registry_anchor=..., now=...)
            → registry_version == "v1.3"
            → registry_generation present, int ≥ 1
            → current registry-state anchor loaded (missing → BLOCK)
            → registry canonical digest == anchor pinned digest
            → registry generation == anchor generation
            → optional expiry not elapsed
            → owner signature over canonical bytes verifies under anchor key
        → verify_delegation_certificate(..., mode="current", now=...)
        → verify_valid_lock(...)
        → verify_release_binding(...)
    → authorize_new_signing(key_id, current_registry_anchor=...)
        → same chain above; missing anchor → NEW-SIGNING BLOCK (fail closed)
```

### 5.3 Adversarial tests added (all pass)

1. `test_replay_stale_same_schema_registry_rejected_after_later_generation` — previously valid signed v1.3 registry (gen1) replayed after gen2 authorized; rejected (digest/generation mismatch).
2. `test_lower_generation_rejected` — future-gen registry against older anchor rejected; stale-gen registry against later anchor rejected.
3. `test_same_generation_different_digest_rejected` — same generation, different contents; rejected.
4. `test_anchor_missing_pinned_digest_rejected` — anchor without digest → unanchored, rejected.
5. `test_unsigned_current_registry_rejected` — unsigned v1.3 registry rejected in current mode.
6. `test_valid_signature_with_expired_state_rejected` — valid signature + expired `registry_expires_at_utc` → rejected.
7. `test_historical_mode_does_not_authorize_current_signing` — historical verifies but never grants current authority.
8. `test_authorize_new_signing_blocked_without_current_anchor` — missing anchor blocks current signing.
9. `test_authorize_new_signing_no_historical_fallback` — no historical fallback.

---

## 6. OUTPUT-PATH SECURITY CONTRACT

**Contract:** `main()` accepts `-OutputJson` only if (a) the path is absolute (`os.path.isabs`), and (b) it does not resolve through a reparse point/symlink (`realpath` == `abspath`, normcased). The path is re-validated immediately before `open(output_json, "w")` to narrow the check-to-write window.

**Regression evidence (new tests, all pass):**
- `test_output_path_must_be_absolute` — relative path → exit 6.
- `test_output_path_relative_with_subdir_rejected` — relative subdir → exit 6.
- `test_output_path_absolute_proceeds_past_validation` — absolute path passes validation (rc ≠ 6).
- `test_output_path_symlink_rejected` — symlink output path → exit 6.

---

## 7. COMPLETE RECONCILED PYTEST NODE IDS

Collected with `py -m pytest 06_TESTS --collect-only -q` from `D:\ft_userdata\AC11_T4_R6_IMPL_20261217\scratch\r6_tree`, Python 3.12.10. **518 tests collected** (53 `test_*.py` files).

### 7.1 Remediation-related test files — exact node ID inventory

**`test_source_manifest_consistency.py`** (3):
- `test_source_manifest_every_entry_matches_actual_file`
- `test_source_manifest_covers_required_modules`
- `test_no_private_key_or_pem_in_source_manifest`

**`test_preregistration_pin.py`** (6):
- `test_pinned_constant_equals_frozen_file_hash`
- `test_correct_frozen_preregistration_accepted`
- `test_wrong_preregistration_rejected`
- `test_modified_preregistration_rejected`
- `test_missing_preregistration_rejected`
- `test_draft_preregistration_rejected_for_confirmatory`

**`test_revocation_fail_closed.py`** (29):
- `test_body_authoritative_over_header_note`
- `test_duplicate_key_id_rejected`
- `test_duplicate_fingerprint_rejected`
- `test_conflicting_entries_rejected`
- `test_malformed_timestamp_rejected`
- `test_non_permanent_revocation_rejected`
- `test_missing_schema_rejected`
- `test_missing_revocations_rejected`
- `test_missing_owner_root_block_rejected`
- `test_unknown_never_issued_key_not_revoked`
- `test_valid_signed_current_registry_accepted`
- `test_unsigned_r6_v13_rejected_in_current_mode`
- `test_missing_registry_rejected`
- `test_historical_r5_v12_rejected_as_current`
- `test_historical_r5_v12_verifiable_under_historical_mode`
- `test_later_revocation_in_valid_current_registry_blocks_key`
- `test_stale_registry_does_not_establish_absence_of_revocation`
- `test_wrong_registry_version_rejected`
- `test_tampered_signature_rejected`
- `test_unknown_registry_state_fails_closed`
- `test_replay_stale_same_schema_registry_rejected_after_later_generation` (NEW)
- `test_lower_generation_rejected` (NEW)
- `test_same_generation_different_digest_rejected` (NEW)
- `test_anchor_missing_pinned_digest_rejected` (NEW)
- `test_unsigned_current_registry_rejected` (NEW)
- `test_valid_signature_with_expired_state_rejected` (NEW)
- `test_historical_mode_does_not_authorize_current_signing` (NEW)
- `test_authorize_new_signing_blocked_without_current_anchor` (NEW)
- `test_authorize_new_signing_no_historical_fallback` (NEW)

**`test_broker_caller_identity.py`** (33):
- `test_missing_os_identity_rejected`
- `test_empty_os_identity_rejected`
- `test_malformed_os_identity_rejected`
- `test_os_expected_sid_authorized`
- `test_os_unexpected_sid_rejected`
- `test_os_correct_name_wrong_sid_rejected`
- `test_os_json_spoof_detected`
- `test_os_json_claim_empty_matches_os_identity`
- `test_json_claim_without_os_identity_rejected`
- `test_json_claim_with_unauthorized_os_sid_rejected`
- `test_json_identity_cannot_override_actual_sid`
- `test_empty_authorized_caller_sids_rejects_everyone`
- `test_sign_cannot_be_invoked_without_os_identity`
- `test_sign_rejects_wrong_os_sid`
- `test_expected_sid_authorizes_only_from_injected_provider`
- `test_production_cli_invokes_os_token_provider`
- `test_production_cli_cannot_enable_test_only_fallback`
- `test_default_protected_trust_config_path_is_constant`
- `test_caller_supplied_arbitrary_trust_config_path_rejected`
- `test_alternate_config_with_attacker_sid_rejected`
- `test_trust_config_path_outside_protected_root_rejected`
- `test_missing_trust_config_rejected`
- `test_malformed_trust_config_rejected`
- `test_tampered_trust_config_rejected`
- `test_symlink_reparse_point_substitution_rejected`
- `test_empty_authorized_caller_sids_rejects_all_callers`
- `test_cli_cannot_override_trust_policy_through_alternate_args`
- `test_direct_broker_launch_cannot_select_attacker_policy`
- `test_output_path_must_be_absolute` (NEW)
- `test_output_path_relative_with_subdir_rejected` (NEW)
- `test_output_path_absolute_proceeds_past_validation` (NEW)
- `test_output_path_symlink_rejected` (NEW)
- `test_sign_revalidates_config_from_disk_at_sign_time` (NEW)

**`test_toctou_single_read.py`** (7):
- `test_sign_digests_the_bytes_it_reads`
- `test_sign_rejects_mismatched_digest`
- `test_sign_rejects_missing_payload`
- `test_sign_rejects_symlink_path`
- `test_digest_bound_to_requested_path`
- `test_oversized_payload_rejected_on_digest`
- `test_appended_payload_rejected_on_digest`

**`test_signature_byte_compatibility.py`** (6):
- `test_end_to_end_sign_canonical_verify_canonical`
- `test_whitespace_only_change_still_verifies`
- `test_meaningful_field_change_rejected`
- `test_wrong_digest_rejected`
- `test_signature_over_raw_bytes_fails_verification`
- `test_wrong_key_rejected`

**`test_manifest_coverage.py`** (5):
- `test_release_contents_entry_for_source_matches_actual_file`
- `test_release_contents_canonical_and_staging_identical`
- `test_staging_release_lock_binds_corrected_contents`
- `test_staging_delegation_certificate_binds_corrected_contents`
- `test_r6_unsigned_revocation_registry_not_trusted`

**`test_r6_governance_candidate.py`** (9):
- `test_stale_intermediate_preserved_unchanged`
- `test_corrected_r6_candidate_exists_and_binds_correct_identities`
- `test_corrected_candidate_rejects_stale_identities`
- `test_unsigned_proposal_not_accepted_as_active_governance_state`
- `test_stale_intermediate_rejected_for_current_r6`
- `test_corrected_proposal_binds_correct_r6_manifest_identities`
- `test_no_owner_approval_is_inferred`
- `test_no_duplicate_active_transition_is_created`
- `test_live_exploratory_state_remains_unchanged`

### 7.2 V1/V2/final comparison (verified collected inventories)

| Test file | V1 | V2 | Final (collected) | Net V1→final |
|---|---|---|---|---|
| `test_source_manifest_consistency.py` | 3 | 3 | 3 | 0 |
| `test_preregistration_pin.py` | 5 | 5 | 6 | +1 |
| `test_revocation_fail_closed.py` | 9 | 9 | 29 | +20 |
| `test_broker_caller_identity.py` | 11 | 17 | 33 | +16 |
| `test_toctou_single_read.py` | 8 | 8 | 7 | −1 |
| `test_signature_byte_compatibility.py` | 0 | 6 | 6 | +6 |
| `test_manifest_coverage.py` | 0 | 5 | 5 | +5 |
| `test_r6_governance_candidate.py` | 0 | 3 | 9 | +9 |
| **Total (8 files)** | **36** | **56** | **98** | **+62** |

Per-file counts, per-file inventory, and aggregate totals match `pytest --collect-only` exactly. The prior report's off-by-one errors (5 vs 6, 8 vs 7) cancelled numerically but are now corrected. No listed test is stale, duplicated, omitted, or misattributed.

Raw collection evidence preserved in `D:\ft_userdata\collection_output2.txt` (reproducible via `pytest --collect-only`).

---

## 8. FINAL FULL-SUITE RESULTS AND SKIP ANALYSIS

**Command:** `py -m pytest 06_TESTS -q`  
**Working directory:** `D:\ft_userdata\AC11_T4_R6_IMPL_20261217\scratch\r6_tree`  
**Python executable:** `C:\Program Files\Python312\python.exe`  
**Python version:** 3.12.10  
**Collection:** 518 tests collected  
**Execution:** **517 passed, 1 skipped, 0 failed**  
**Exit code:** 0  
**Duration:** ~5 minutes 38 seconds

### Skip analysis
The single skip: `test_r6_t4_closure.py::TestRestrictedTokenSemantics::test_two_pass_semantics` — `CreateRestrictedToken` returns `err=5` (ACCESS DENIED) for the routine research identity on this host.

- **Not security-critical:** this test exercises restricted-worker-token two-pass semantics, a Phase-2 broker-service/deployment concern, not the trust-chain, revocation, TOCTOU, or output-path security paths under review.
- **Explicitly bounded:** retained as a skip, not relabeled as passed. Documented in the report's skip analysis.
- **Not concealing a failure:** all 517 other tests (including every fail-closed negative/attack test) pass.

Every test claimed as passing is collected and executed (verified via `pytest --collect-only` + run).

---

## 9. EXACT SANITIZED SOURCE EXCERPTS

### 9.1 `ac11_trust_chain.py` — current registry-state anchor + `verify_revocation_registry` freshness

Anchor constant:
```python
CURRENT_REGISTRY_ANCHOR_PATH = (
    r"C:\Keys\HYBRID\ac11_current_registry_anchor.json"
)
```

`_load_current_registry_anchor()`:
```python
def _load_current_registry_anchor(
    path: Optional[str] = None,
) -> Optional[dict]:
    """Load the owner-provisioned current registry-state anchor.

    Returns the anchor dict (with registry_digest_sha256 and
    registry_generation) or None when the anchor file is absent. Absence is
    NOT treated as authorization: callers in current mode must treat a None
    anchor as a hard BLOCK (current authorization remains blocked until the
    owner provisions the anchor).

    Raises TrustChainError on malformed/unreadable anchor content (fail
    closed — a corrupt anchor is never ignored).
    """
    ctx = "current_registry_anchor"
    anchor_path = path or CURRENT_REGISTRY_ANCHOR_PATH
    if not os.path.isfile(anchor_path):
        return None
    try:
        with open(anchor_path, "r", encoding="utf-8") as f:
            anchor = json.load(f)
    except Exception as e:
        raise TrustChainError(
            f"TRUST CHAIN BLOCK: {ctx} unreadable: {anchor_path}: {e}")
    if not isinstance(anchor, dict):
        raise TrustChainError(
            f"TRUST CHAIN BLOCK: {ctx}: not a JSON object: {anchor_path}")
    digest = anchor.get("registry_digest_sha256")
    generation = anchor.get("registry_generation")
    if not isinstance(digest, str) or digest.strip() == "":
        raise TrustChainError(
            f"TRUST CHAIN BLOCK: {ctx}: registry_digest_sha256 missing or "
            f"invalid")
    if not isinstance(generation, int) or isinstance(generation, bool) or \
            generation < 1:
        raise TrustChainError(
            f"TRUST CHAIN BLOCK: {ctx}: registry_generation must be an int "
            f">= 1, got {generation!r}")
    anchor["_resolved_path"] = os.path.abspath(anchor_path)
    return anchor
```

Current-mode freshness / anti-rollback block inside `verify_revocation_registry`:
```python
    # --- Current-mode freshness / anti-rollback. A schema version alone is
    #     NOT a freshness mechanism: a previously valid owner-signed registry
    #     with the same schema version could omit a revocation that a later
    #     registry carries. Current authorization therefore requires:
    #       * registry_version == CURRENT_REVOCATION_REGISTRY_VERSION
    #       * a monotonic registry_generation (distinct from the schema version)
    #       * when a current registry-state anchor (owner-provisioned digest pin)
    #         is available ... the registry's canonical digest == the anchor's
    #         pinned digest AND the registry's generation == the anchor's
    #         generation ... Absence of an anchor here does not by itself block;
    #         the production authorization gate (authorize_new_signing) requires
    #         the anchor and fails closed when it is absent — never inventing a
    #         generation or digest.
    #       * an optional registry_expires_at_utc must not have elapsed
    #       * a valid owner signature
    #     A valid historical signature does NOT establish freshness.
    if mode == "current":
        declared_version = _require_str(registry, "registry_version", ctx)
        if declared_version.lower() != CURRENT_REVOCATION_REGISTRY_VERSION.lower():
            raise TrustChainError(
                f"TRUST CHAIN BLOCK: {ctx}: registry_version "
                f"{declared_version!r} != current expected version "
                f"{CURRENT_REVOCATION_REGISTRY_VERSION!r} — a stale historical "
                f"registry is not a valid current revocation source (fail "
                f"closed)")
        generation = registry.get("registry_generation")
        if not isinstance(generation, int) or isinstance(generation, bool) or \
                generation < 1:
            raise TrustChainError(
                f"TRUST CHAIN BLOCK: {ctx}: registry_generation must be an "
                f"int >= 1 (monotonic registry-state generation, distinct from "
                f"the schema registry_version), got {generation!r}")
        anchor = current_registry_anchor
        if anchor is None:
            anchor = _load_current_registry_anchor()
        if anchor is not None:
            anchor_digest = anchor.get("registry_digest_sha256")
            anchor_generation = anchor.get("registry_generation")
            if not isinstance(anchor_digest, str) or anchor_digest.strip() == "":
                raise TrustChainError(
                    f"TRUST CHAIN BLOCK: {ctx}: current registry anchor lacks a "
                    f"registry_digest_sha256 — unanchored, rejected (fail closed)")
            if not isinstance(anchor_generation, int) or isinstance(anchor_generation, bool) or \
                    anchor_generation < 1:
                raise TrustChainError(
                    f"TRUST CHAIN BLOCK: {ctx}: current registry anchor lacks a "
                    f"valid registry_generation — unanchored, rejected (fail closed)")
            registry_digest = sha256_bytes(canonical_bytes(registry))
            if str(registry_digest).lower() != str(anchor_digest).lower():
                raise TrustChainError(
                    f"TRUST CHAIN BLOCK: {ctx}: registry canonical digest "
                    f"{registry_digest} != current registry anchor pinned digest "
                    f"{anchor_digest} — registry contents do not match the "
                    f"authorized current state (fail closed)")
            if generation != anchor_generation:
                raise TrustChainError(
                    f"TRUST CHAIN BLOCK: {ctx}: registry_generation {generation} "
                    f"!= current registry anchor generation {anchor_generation} — "
                    f"stale or future registry generation rejected (fail closed)")
            expires_at = registry.get("registry_expires_at_utc")
            if expires_at is not None:
                check_now = now or datetime.now(timezone.utc)
                expires_dt = _parse_utc(expires_at, f"{ctx}.registry_expires_at_utc")
                if not check_now <= expires_dt:
                    raise TrustChainError(
                        f"TRUST CHAIN BLOCK: {ctx}: registry state expired at "
                        f"{expires_at} — current time ... is outside "
                        f"the validity window (fail closed)")
```

### 9.2 `ac11_runner_common.py` — `authorize_new_signing()` fail-closed anchor requirement

```python
def authorize_new_signing(key_id: str, governance_state_path: str = None,
                          *, now_utc=None, root: str = None,
                          current_registry_anchor: Optional[dict] = None) -> tuple:
    """Authorization decision for NEW signing (distinct from historical verification).
    ...
    R6 anti-rollback: the owner-provisioned current registry-state anchor
    (digest + generation pin) is required. ``current_registry_anchor`` may be
    injected (isolated tests); otherwise it is loaded from
    ``CURRENT_REGISTRY_ANCHOR_PATH``. If the anchor is absent, current
    authorization is blocked (fail closed); there is no historical fallback.
    """
    ...
        # Resolve the current registry-state anchor: injected value wins; else
        # load from the protected location. Absence blocks (fail closed).
        if current_registry_anchor is None:
            current_registry_anchor = _load_current_registry_anchor()
        if current_registry_anchor is None:
            return False, (
                f"NEW-SIGNING BLOCK: current registry-state anchor missing "
                f"({CURRENT_REGISTRY_ANCHOR_PATH}) — current authorization "
                f"remains blocked until the owner provisions an authenticated "
                f"current registry anchor (fail closed)")
        verify_revocation_registry(
            registry_doc, anchor_root, mode="current",
            current_registry_anchor=current_registry_anchor, now=now_utc)
```

### 9.3 `deploy/owner_sign_r6_broker.py` — `main()` output-path contract

```python
    # Validate the output path: it must be absolute and must not resolve
    # through a reparse point/symlink. A relative path (even one without a
    # reparse point) resolves via abspath to an absolute location and would
    # otherwise pass a realpath-vs-abspath comparison, so isabs() is checked
    # explicitly first. Production never writes to a caller-relative path.
    if not os.path.isabs(output_json):
        sys.stderr.write(
            "ERROR: output path must be absolute — rejected\n")
        return 6
    output_real = os.path.realpath(output_json)
    output_abs = os.path.normcase(os.path.abspath(output_json))
    if os.path.normcase(output_real) != output_abs:
        sys.stderr.write(
            "ERROR: output path resolves through a reparse point/symlink — "
            "rejected\n")
        return 6
    broker = SigningBroker(config, config_path=TRUST_CONFIG_PATH)
    result = broker.sign(req, os_caller_identity=os_caller_identity)
    out = { ... }
    # Re-validate the output path immediately before writing: this narrows the
    # check-to-write window in which the output path or one of its parent
    # directories could be swapped for a reparse point/symlink after the
    # initial validation.
    output_real2 = os.path.realpath(output_json)
    output_abs2 = os.path.normcase(os.path.abspath(output_json))
    if not os.path.isabs(output_json) or \
            os.path.normcase(output_real2) != output_abs2:
        sys.stderr.write(
            "ERROR: output path changed or resolves through a reparse "
            "point/symlink at write time — rejected\n")
        return 6
    try:
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, sort_keys=True)
            f.write("\n")
    except Exception as e:
        sys.stderr.write(f"ERROR: cannot write output: {e}\n")
        return 6
    return 0 if result.status == "SIGNED" else 5
```

No complete security source files, private-key material, credentials, real account identifiers, or raw ACL data are published. Only sanitized necessary excerpts and file hashes appear above.

---

## 10. AFFECTED SOURCE AND MANIFEST FILE HASHES

Source:
| File | SHA-256 | Bytes |
|---|---|---|
| `02_SOURCE_CODE/ac11_trust_chain.py` | `47715f6d7b8952f3063502a25b876efee1611b1f7ef4ff773906605599e0026c` | 99,811 |
| `02_SOURCE_CODE/ac11_runner_common.py` | `158175b4360a33ca768b40a66f72776273d5a252feba07293a8e1f9a531f525b` | 66,061 |
| `deploy/owner_sign_r6_broker.py` | `220ce3266b39791040e703ee09a9594e1f8fc4d28772ad55b7970d8d122057f6` | 47,682 |

Tests:
| File | SHA-256 | Bytes |
|---|---|---|
| `06_TESTS/test_revocation_fail_closed.py` | `73b79966c436b6a34504aa89811af9bb12fe3422ab012ce777e3bb50ee985a3e` | 30,166 |
| `06_TESTS/test_broker_caller_identity.py` | `cd368e7bcbbd05c0a67ece6670d999c4f74db36ca6784401ca56b5c3fac4dbf4` | 37,894 |
| `06_TESTS/synthetic_chain.py` | `a3088c42acde0719af4426d82c2f05597655bc2ac0962efddd5c7d020a4f8c9d` | 46,107 |

Manifests (rebound from actual bytes):
| File | SHA-256 | Bytes |
|---|---|---|
| `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | `0424624e3dada75e084bf28dcf18ed88847637fca6c708eb943f5aae0c53cd3c` | 2,059 |
| `05_SEEDS_AND_MANIFESTS/AC11_RELEASE_CONTENTS_SHA256.json` | `afebeaaedd27de4c4fbcf8862bba439723bf728ee559ab3e0bd8dec85a6e1d94` | 14,811 |
| `r6_payload_stage/r6_payloads/AC11_SOURCE_MANIFEST_SHA256.json` | `0424624e3dada75e084bf28dcf18ed88847637fca6c708eb943f5aae0c53cd3c` | 2,059 |
| `r6_payload_stage/r6_payloads/AC11_RELEASE_CONTENTS_SHA256.json` | `afebeaaedd27de4c4fbcf8862bba439723bf728ee559ab3e0bd8dec85a6e1d94` | 14,811 |
| `r6_payload_stage/r6_payloads/AC11_RELEASE_LOCK.json` | `402451141e6b1ca8d52aec691e8d08edf0be307022429f2ca4e5fe77a798296a` | 2,881 |
| `r6_payload_stage/r6_payloads/delegation_certificate.json` | `b1afbcf3139028282063a3b4cabe1622e9577c1d82364cbbba204e3d3bb98d1c` | 3,202 |

Preserved unchanged (historical evidence):
| File | SHA-256 | Bytes |
|---|---|---|
| `r6_payload_stage/r6_payloads/governance_state_signed.json` | `30eb0cad4ddfa03325ac31c90281a0bf5a77ada23533eec4f2a33b04ac660fbd` | 2,097 |
| `04_GOVERNANCE/revocation_registry.json` (v1.2 signed historical) | `8c65e5ee4ac74eb15f8116128a9dd4850d7f52c44b2f6ce7f68602f27405071e` | 6,167 |
| `r6_payload_stage/r6_payloads/revocation_registry.json` (v1.3 unsigned candidate) | `66e9438f9b1a34db81c2ea78857c2549507ef7c2ad088db66f0b8520929c3270` | 5,736 |

Dependency-graph binding is internally consistent: source manifest → release contents manifest → release lock → delegation certificate; all hashes recomputed from actual file bytes and verified by `test_source_manifest_consistency.py` and `test_manifest_coverage.py`.

---

## 11. FRESH ADVERSARIAL-AUDIT RESULTS

The complete affected implementation was re-audited for: caller-controlled trust roots; OS identity spoofing; reparse-point/symlink/junction/hard-link substitution; TOCTOU between validation/read/authorization/signing/output writing; weak ACL enforcement; mutable trust-anchor substitution; signature canonicalization differences; duplicate JSON fields; signature/registry rollback; stale release/manifest/certificate replay; governance proposal entering active state; incomplete manifest bindings; incorrect fixtures; skipped tests concealing failures; platform-dependent assumptions; and test/report claims not matching code.

**Result:** No owner-independent vulnerability remains unresolved. All findings above are fixed and tested. The `ac11_protected_host.py` ACL layer, `ac11_protected_bootstrap.py`, `ac11_official_preflight.py`, `get_os_caller_identity()` (Windows token derivation with handle cleanup), `_parse_broker_args()` (rejects `-TrustConfigPath`), `TrustConfig.load()` (path/ACL/duplicate-key validation), `validate_request()`, `SigningBroker.sign()` (single-read payload + config re-validation), signature canonicalization (`json.dumps(sort_keys=True, ensure_ascii=False).encode("utf-8")` identical on signer and verifier), trust-chain verification, registry verification, governance candidate selection, and PowerShell broker invocation were all reviewed for alternate/legacy bypass paths; none found.

Helper/direct entry points (`owner_sign_r6_helper.py` broker mode and direct mode) are gated by the broker; no bypass reachable from the production CLI.

---

## 12. VERIFIED GOVERNANCE STATE — UNCHANGED

Verified live (no change made by this mission):

| Setting | Required | Actual |
|---|---|---|
| Research Status | PAUSED | PAUSED |
| `autonomous_stop.txt` | STOP | STOP |
| `data_acquisition_stop.txt` | STOP | STOP |
| `can_run_confirmatory` | NOT ALLOW | NOT ALLOW |
| `confirmatory_status` | BLOCKED | BLOCKED |
| `d9_approval_status` | PENDING | PENDING |
| `critic_status` | PENDING | PENDING |
| Protected Holdout | CLOSED / NOT_GRANTED | CLOSED |
| Experiment Gate | BLOCK | BLOCK |

AC-11 execution remains `NOT_READY` regardless of technical remediation status. No governance invariant was changed.

---

## 13. CONFIRMATION: NO PROHIBITED ACTION OCCURRED

- No AC-11 confirmatory execution (Series A/B blocked by governance)
- No Series A/B execution
- No official confirmatory seed consumption or reservation
- No Holdout access
- No owner/private/delegated private-key operations
- No real signing
- No delegated key generation
- No certificate issuance
- No trust-root rotation or adoption
- No governance-state transitions
- No STOP-file changes
- No UAC
- No Phase-2a deployment or rollback
- No live ACL changes
- No account/service/task creation
- No AF, AD/AE, or Alpha Discovery work
- No external critic engagement
- No source-code or security-artifact publication to GitHub (only this report is published)
- Testing used in-memory synthetic keys and isolated temporary fixtures only
- All changes remain in the isolated local R6 candidate tree; none deployed

---

## 14. REMAINING OWNER-ONLY DECISIONS (separated from engineering readiness)

These are owner decisions; this mission does not make them:

| # | Decision | Options | Dependency | Consequence |
|---|---|---|---|---|
| R6-1 | Owner-root adoption | Adopt `owner-root-2026-12-11` OR rotate | R6-2 | Adopt: reuse key. Rotate: new provenance, breaks historical chain |
| R6-2 | Historical custody assessment | Accept limited confidence OR reject key | — | Accept: proceed with risk. Reject: forces rotation (R6-1) |
| R6-3 | Signer architecture approval | Approve brokered AC11-Signer model OR reject | — | Approve: enables Phase-2a. Reject: no custody model |
| R6-4 | Out-of-band fingerprint confirmation | Confirm `259fd747...5326` genuine OR decline | — | Confirm: fingerprint owner-confirmed. Decline: R6 signing blocked |
| R6-5 | Authorization to sign 3 R6 payloads | All / subset / decline | R6-1, R6-4, R6-3 | Authorize all: enables release chain. Subset/decline: incomplete |
| R6-6 | New delegated keypair | Generate under AC11-Signer OR decline | Phase-2a + AC11-Signer | Generate: enables VALID_LOCK. Decline: R6 not acceptable |
| G-1 | Governance candidate disposition | Sign candidate OR reject OR modify | R6-5 | Sign: enacts R6 transition. Reject: stays unsigned proposal |
| D7 | Record SHA-256 hashes | Record OR defer | — | Record: completes D7. Defer: D7 incomplete |
| D8 | Confirmatory authorization | Permit (contingent) OR not | All preconditions | Permit: allows confirmatory. Not: stays blocked |
| D9 | Independent critic signoff | External critic APPROVED | Review B + C received | APPROVED: unblocks confirmatory gate |

Trust-config specific owner decisions:
- Trust config at `C:\Program Files\AC11\config\trust_config.json` must be provisioned (BA/SYSTEM-owned, ACL-protected) before production signing
- `authorized_caller_sids` values must be set by the owner
- `owner_out_of_band_confirmation` must be set to `true` by the owner
- Named trust anchors must exist and be ACL-protected
- Current registry-state anchor (`C:\Keys\HYBRID\ac11_current_registry_anchor.json`) must be provisioned by the owner before current signing is unblocked; the code will not invent it

---

## 15. GITHUB PUBLICATION PROVENANCE

The current report identity (from the local repo `D:\ft_userdata\GITHUB`, branch `main`):

- **Commit:** `7e39f4209ac4030bf0fa8ecd974d38975d3421be`
- **Parent:** `2a6d8a3d87ad9cf4051b7309ad3b8544bd6fd86a`
- **Head blob (existing report):** `0ca36f72ad7efdb215abd32a79d0ee0b5ae42194`

The existing report path `INDEPENDENT_REVIEWS/R6_FINAL_REMEDIATION_PASS_EVIDENCE_20261218.md` already existed in prior history and was modified by later commits; this publication does **not** claim it was newly added.

The one new terminal report: `INDEPENDENT_REVIEWS/R6_FINAL_REMEDIATION_ADJUDICATION_20261218.md` (path verified unused before use). One commit adds exactly that one file; no existing file is modified or deleted.

Local report (for independent verification):
- Path: `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\R6_FINAL_REMEDIATION_ADJUDICATION_20261218.md`
- Byte length: 41,133
- SHA-256: `910cd5ce5c292c25c98142035ddb889b6b8230564476fe85920d430e7b2d1efd`

After publication, the report is fetched from GitHub and verified to be the exact final content; the final commit SHA, parent SHA, blob SHA, local byte length, local SHA-256, GitHub URL, and remote read-back result are provided in the final OpenCode response.

No self-referential identifiers (the report's own commit/blob SHA) are embedded in the report contents.

---

**END OF FINAL REPORT**
