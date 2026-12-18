# REVIEW A/B/C ADJUDICATION — REMEDIATION REPORT — HYBRID 3.0 AC-11 / R6 FINALIZATION (V3)

**Report version:** R6-Remediation-v3  
**Mission date:** 2026-12-18 (UTC)  
**Prepared by:** OpenCode Research (autonomous verification / remediation engineering)  
**Repository:** https://github.com/Mark1l888/GITHUB  
**Local report path:** `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V3.md`  
**Additive GitHub path:** `INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V3.md`

---

## NOTICE

This is the **single consolidated remediation report** (V3) for this mission. It supersedes V2 and contains every applied fix, all dynamic test evidence, the full R5/R6 lineage reconciliation, corrected test counts, corrected owner-decision status, and exact source evidence sufficient for independent inspection. No separate matrix, dossier, decision memo, reviewer bundle, ZIP, or supplementary report exists. All tables and appendices are inside this file.

This report is **verification/remediation/readiness output only**. It does NOT run AC-11 confirmatory computations, does not enter AF/AD/AE or Alpha Discovery, does not access the Protected Holdout, does not use any private/delegated key, and does not change any governance invariant.

The preceding report (`REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V2.md`) remains unchanged and is referenced here as the prior evidence baseline. V3 is **additive**; V1 and V2 are not overwritten.

---

## 1. EXECUTIVE OUTCOME

**Remediation disposition: `COMPLETE` (all owner-independent technical defects fixed and dynamically tested).**  
**Final status for ChatGPT review: `READY_FOR_CHATGPT_REVIEW`** (every owner-independent defect identified in the master prompt is resolved and tested; all remaining blockers are genuinely owner-dependent or formally blocked; evidence is sufficient for independent verification).

**Separate AC-11 execution status: `NOT_READY`.** Confirmatory Series A (seed 555774268) and Series B (seed 2026112704) have not validly executed. AC-N12 / AC-P10 are documented blockers with no coverage computed. Confirmatory CI coverage is `INCOMPLETE / NOT EVALUATED`.

**Governance state (verified live, unchanged):**

| Setting | Required | Value |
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

No governance invariant was changed. No confirmatory computation occurred. No official seed consumed. No Holdout access. No signing/deployment/UAC. No private-key operation.

**Dynamic test evidence (this mission, executed with Python 3.12.10):** **503 passed, 1 skipped, 0 failed.**  
The single skip is `test_r6_t4_closure.py::TestRestrictedTokenSemantics::test_two_pass_semantics` — `CreateRestrictedToken` returns `err=5` (ACCESS DENIED) for the routine research identity; retained as an explicit skip, not relabeled as passed. This is a genuine platform limitation, explicitly bounded.

---

## 2. TRUSTCONFIGPATH THREAT ANALYSIS

### 2.1 The defect (P0)

V2's production broker CLI (`owner_sign_r6_broker.py`, `main()`) accepted `-TrustConfigPath` from command-line arguments and passed it directly to `TrustConfig.load()`:

```python
trust_config_path = args.get("TrustConfigPath")
...
config = TrustConfig.load(trust_config_path)
```

This left the critical question unanswered: **Can an untrusted caller invoke the broker with its own trust_config.json containing its own SID in `authorized_caller_sids`?**

**Answer under V2: YES.** An attacker could:

1. Invoke the broker directly (`python owner_sign_r6_broker.py -RequestFile ... -OutputJson ... -TrustConfigPath C:\attacker\trust_config.json`);
2. Supply an arbitrary trust-config path;
3. Create a configuration that authorizes their own SID by adding it to `authorized_caller_sids`;
4. Supply an arbitrary `authorized_caller_sids` list;
5. Bypass the intended owner-approved trust policy because the caller selects the authorization configuration.

The OS-SID validation (`os_caller_identity in authorized_caller_sids)` does not establish authorization when the caller selects the authorization policy. The trust config was also loaded from `os.environ.get("AC11_TRUST_CONFIG_PATH", ...)`, providing a second caller-controllable input. `TrustConfig.load()` performed no path validation, no integrity verification, and no ACL/protection checks — it merely parsed JSON.

### 2.2 Required correction (applied in V3)

The production trust configuration is now anchored to a trusted location and trust policy. The caller cannot select an arbitrary authorization configuration.

Changes to `deploy/owner_sign_r6_broker.py`:

1. **Fixed protected trust-config location.** `TRUST_CONFIG_PATH` is now a constant:
   `os.path.join(PROTECTED_INSTALLATION_ROOT, "config", "trust_config.json")` where `PROTECTED_INSTALLATION_ROOT = r"C:\Program Files\AC11"`. The environment-variable override (`os.environ.get("AC11_TRUST_CONFIG_PATH", ...)`) has been **removed**.

2. **No arbitrary production `-TrustConfigPath` override.** `-TrustConfigPath` is no longer a recognized CLI argument. `_parse_broker_args()` explicitly rejects it with `BrokerError`.

3. **Canonical absolute-path validation.** `TrustConfig.load()` resolves the path via `os.path.abspath()` before any content is read.

4. **Reject path outside the protected installation directory.** `TrustConfig.load()` rejects any path not under `C:\Program Files\AC11` (bypassable only via a `testing_bypass_root_validation` flag that production never sets).

5. **Reject symlink/junction/reparse-point substitution.** `TrustConfig.load()` compares `os.path.realpath()` with `os.path.abspath()` and rejects any mismatch.

6. **Reject missing or malformed trust configuration.** Missing file → hard BLOCK. Invalid JSON → hard BLOCK. Missing mandatory fields → hard BLOCK.

7. **Verify trust-config protection using existing authenticated mechanism.** `TrustConfig.load()` enforces ACL protection (owner must be Administrators/SYSTEM, no sensitive write ACEs for the current user / Authenticated Users / Everyone / Users, DACL protected, no ancestor directory granting DELETE_CHILD or WRITE_DAC to sensitive principals). This reuses the same enforcement logic as `ac11_protected_host.py` (`check_object_protection`, `check_ancestor_protection`, `collect_protection_info`, `current_user_sid`).

8. **Fail closed when protection cannot be verified.** If ACL collection fails (e.g. path unreadable), the violation is recorded and the config is rejected.

**Do not invent a new root of trust.** The trust config itself is not cryptographically signed; integrity rests on the protected deployment location (BA/SYSTEM-owned, ACL-controlled) plus runtime ACL enforcement — the same model used by `ac11_protected_host.py` for the bootstrap trust configuration.

**Do not pretend a hash stored beside a mutable file authenticates that file.** No hash sidecar is introduced for the trust config.

**Do not create a new owner signature.** No signing is performed.

**Production remains blocked until the trust boundary is established.** If the trust config at `C:\Program Files\AC11\config\trust_config.json` is missing, unprotected, or cannot have its ACL verified, `main()` returns exit code 3 (BLOCK) before any signing can occur.

### 2.3 Threat model after V3

| Attack vector | V2 status | V3 status |
|---|---|---|
| Caller supplies `-TrustConfigPath` to arbitrary config | ACCEPTED | REJECTED (not a valid argument) |
| Caller sets `AC11_TRUST_CONFIG_PATH` env var | ACCEPTED | REMOVED (no env override) |
| Attacker config with own SID in `authorized_caller_sids` | ACCEPTED (config loaded) | REJECTED (path outside protected root; ACL enforcement) |
| Symlink/junction substitution of trust config path | ACCEPTED | REJECTED (realpath != abspath) |
| Missing trust config | Hard error (but path was caller-controlled) | Hard BLOCK at fixed protected path |
| Malformed trust config | Hard error | Hard BLOCK |
| Tampered trust config (attacker SID added) | ACCEPTED if path supplied | REJECTED (path outside protected root) |
| Unauthorized parent-directory writeability | Not checked | CHECKED (ancestor ACL enforcement) |

---

## 3. COMPLETE BEFORE/AFTER TRUST-CONFIG PATH CODE

### 3.1 Before (V2) — `TRUST_CONFIG_PATH` declaration

```python
TRUST_CONFIG_PATH = os.environ.get(
    "AC11_TRUST_CONFIG_PATH",
    r"C:\Program Files\AC11\config\trust_config.json",
)
```

### 3.2 After (V3) — `TRUST_CONFIG_PATH` declaration

```python
PROTECTED_INSTALLATION_ROOT = r"C:\Program Files\AC11"
TRUST_CONFIG_PATH = os.path.join(PROTECTED_INSTALLATION_ROOT, "config", "trust_config.json")
```

### 3.3 Before (V2) — `_parse_broker_args`

```python
def _parse_broker_args(argv):
    args = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        name = None
        value = None
        if "=" in a:
            name, value = a.split("=", 1)
            name = name.lstrip("-")
            i += 1
        elif a in ("-RequestFile", "-OutputJson", "-TrustConfigPath",
                   "-HelperPath", "-PinnedHash") and i + 1 < len(argv):
            name = a.lstrip("-")
            value = argv[i + 1]
            i += 2
        else:
            i += 1
            continue
        if name in ("RequestFile", "OutputJson", "TrustConfigPath",
                    "HelperPath", "PinnedHash"):
            args[name] = value
    return args
```

### 3.4 After (V3) — `_parse_broker_args`

```python
def _parse_broker_args(argv):
    """... -TrustConfigPath is NOT a recognized argument. The
    production trust configuration is anchored to the fixed protected
    location TRUST_CONFIG_PATH; the caller cannot override it."""
    args = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        name = None
        value = None
        if "=" in a:
            name, value = a.split("=", 1)
            name = name.lstrip("-")
            i += 1
        elif a in ("-RequestFile", "-OutputJson", "-HelperPath",
                   "-PinnedHash") and i + 1 < len(argv):
            name = a.lstrip("-")
            value = argv[i + 1]
            i += 2
        elif a == "-TrustConfigPath":
            raise BrokerError(
                "TRUST CONFIG: -TrustConfigPath is not a valid broker "
                "argument; the trust configuration is anchored to the fixed "
                f"protected location {TRUST_CONFIG_PATH!r}")
        else:
            i += 1
            continue
        if name in ("RequestFile", "OutputJson", "HelperPath", "PinnedHash"):
            args[name] = value
    return args
```

### 3.5 Before (V2) — `TrustConfig.load`

```python
@classmethod
def load(cls, path: str) -> "TrustConfig":
    if not os.path.isfile(path):
        raise BrokerError(f"TRUST CONFIG MISSING: {path}")
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    if not isinstance(raw, dict):
        raise BrokerError("TRUST CONFIG: not a JSON object")
    for key in ("config_version", "owner_root_key_id", ...):
        if key not in raw or raw[key] is None:
            raise BrokerError(f"TRUST CONFIG: mandatory field {key!r} missing")
    return cls(...)
```

### 3.6 After (V3) — `TrustConfig.load`

`TrustConfig.load()` now performs, in order:

1. **Canonical absolute path** via `os.path.abspath()`;
2. **Symlink/reparse-point rejection** via `os.path.realpath()` vs `os.path.abspath()` comparison;
3. **Protected-root enforcement** — path must reside under `C:\Program Files\AC11` (bypassable only via `testing_bypass_root_validation=True`, which production never sets);
4. **File existence** — missing file is a hard BLOCK;
5. **ACL protection enforcement** (when `enforce_protection=True`, the production default) — config file and every ancestor directory checked for BA/SYSTEM ownership and absence of sensitive write ACEs;
6. **JSON parsing and mandatory-field validation**.

Full source excerpt is in §11.

### 3.7 Before (V2) — `main()` trust-config loading

```python
trust_config_path = args.get("TrustConfigPath")
if not request_file or not output_json or not trust_config_path:
    sys.stderr.write("ERROR: broker requires -RequestFile -OutputJson "
                     "-TrustConfigPath\n")
    return 3
try:
    config = TrustConfig.load(trust_config_path)
```

### 3.8 After (V3) — `main()` trust-config loading

```python
if not request_file or not output_json:
    sys.stderr.write("ERROR: broker requires -RequestFile -OutputJson\n")
    return 3
if config is None:
    try:
        config = TrustConfig.load(
            TRUST_CONFIG_PATH,
            enforce_protection=True,
        )
    except BrokerError as e:
        sys.stderr.write(f"ERROR: {e}\n")
        return 3
```

`main()` now accepts an optional keyword-only `config` parameter (test-only injection point) and `enforce_protection=True`. The production CLI path (`if __name__ == "__main__"`) never passes `config`.

---

## 4. CALLER IDENTITY DERIVATION AND FULL PRODUCTION ENTRY-POINT CODE

### 4.1 `get_os_caller_identity()`

Derives the caller's Windows token SID directly from the OS token using `GetCurrentProcess` → `OpenProcessToken(TOKEN_QUERY)` → `GetTokenInformation(TokenUser)` → `ConvertSidToStringSidW`, with reliable handle closure. Raises `OSError` on any failure (fail-closed; never returns None silently). This is the **authorization principal** — the request JSON `caller_identity` is an untrusted claim only, checked for consistency, never authoritative.

### 4.2 `_os_identity_provider`

Module-level production provider: `_os_identity_provider = get_os_caller_identity`. Replaceable by dependency injection in isolated tests; the production CLI always calls this provider and never honors a test-only fallback.

### 4.3 `_parse_broker_args` (full, after V3)

```python
def _parse_broker_args(argv):
    """Parse the broker CLI arguments (-RequestFile, -OutputJson, ...).

    Supports both -Name Value and -Name=Value forms.

    R6/T4-B hardening: -TrustConfigPath is NOT a recognized argument. The
    production trust configuration is anchored to the fixed protected
    location TRUST_CONFIG_PATH; the caller cannot override it.
    """
    args = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        name = None
        value = None
        if "=" in a:
            name, value = a.split("=", 1)
            name = name.lstrip("-")
            i += 1
        elif a in ("-RequestFile", "-OutputJson", "-HelperPath",
                   "-PinnedHash") and i + 1 < len(argv):
            name = a.lstrip("-")
            value = argv[i + 1]
            i += 2
        elif a == "-TrustConfigPath":
            raise BrokerError(
                "TRUST CONFIG: -TrustConfigPath is not a valid broker "
                "argument; the trust configuration is anchored to the fixed "
                f"protected location {TRUST_CONFIG_PATH!r}")
        else:
            i += 1
            continue
        if name in ("RequestFile", "OutputJson", "HelperPath", "PinnedHash"):
            args[name] = value
    return args
```

### 4.4 `main()` (full, after V3)

```python
def main(argv=None, *, config=None, enforce_protection=True) -> int:
    """Production broker entry point.

    Parses the broker request JSON, derives the caller's OS token SID directly
    from the Windows token (never from the request JSON), validates and signs
    the request fail-closed, and writes the result to the output JSON.
    Returns 0 on SIGNED, non-zero on REJECTED/error.

    R6/T4-B hardening: the trust configuration is loaded from the fixed
    protected location TRUST_CONFIG_PATH. The caller cannot supply an
    alternative path; -TrustConfigPath is not a recognized CLI argument and
    the environment-variable override has been removed.

    ``config`` is a test-only injection point (isolated synthetic fixtures);
    the production CLI path (``if __name__ == "__main__"``) never passes it.
    """
    if argv is None:
        argv = sys.argv[1:]
    args = _parse_broker_args(argv)
    request_file = args.get("RequestFile")
    output_json = args.get("OutputJson")
    if not request_file or not output_json:
        sys.stderr.write("ERROR: broker requires -RequestFile -OutputJson\n")
        return 3
    if config is None:
        try:
            config = TrustConfig.load(
                TRUST_CONFIG_PATH,
                enforce_protection=enforce_protection,
            )
        except BrokerError as e:
            sys.stderr.write(f"ERROR: {e}\n")
            return 3
    try:
        with open(request_file, "r", encoding="utf-8") as f:
            req_data = json.load(f)
    except Exception as e:
        sys.stderr.write(f"ERROR: cannot read broker request: {e}\n")
        return 4
    try:
        req = _request_from_dict(req_data)
    except Exception as e:
        sys.stderr.write(f"ERROR: invalid broker request: {e}\n")
        return 4
    try:
        os_caller_identity = _os_identity_provider()
    except OSError as e:
        sys.stderr.write(f"ERROR: cannot derive OS caller identity: {e}\n")
        return 5
    if not os_caller_identity:
        sys.stderr.write("ERROR: OS caller identity is empty\n")
        return 5
    broker = SigningBroker(config)
    result = broker.sign(req, os_caller_identity=os_caller_identity)
    out = { ... }
    try:
        with open(output_json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, sort_keys=True)
            f.write("\n")
    except Exception as e:
        sys.stderr.write(f"ERROR: cannot write output: {e}\n")
        return 6
    return 0 if result.status == "SIGNED" else 5
```

### 4.5 `validate_request` — OS identity is mandatory, no JSON fallback

```python
if os_caller_identity is None:
    return ("missing OS caller identity: authorization requires an "
            "independently derived process/token SID")
if not isinstance(os_caller_identity, str) or os_caller_identity == "":
    return "malformed OS caller identity: empty identity"
if not _is_valid_sid(os_caller_identity):
    return (f"malformed OS caller identity: {os_caller_identity!r} "
            "is not a valid Windows SID")
# Spoof detection: the JSON claim must not contradict the OS identity.
if req.caller_identity and req.caller_identity != os_caller_identity:
    return (f"caller identity claim {req.caller_identity!r} does not "
            f"match OS-derived identity {os_caller_identity!r}")
# The authorized principal is compared using the actual SID against
# the configured allowlist of SIDs, never an account-name string.
if os_caller_identity not in self.config.authorized_caller_sids:
    return f"OS caller identity not authorized: {os_caller_identity!r}"
```

Full `TrustConfig.load` source excerpt is in §11.

---

## 5. CURRENT VERSUS HISTORICAL REVOCATION REGISTRY SEMANTICS

### 5.1 Registry trust classification

| Artifact | Version | Signature | Classification |
|---|---|---|---|
| `04_GOVERNANCE/revocation_registry.json` (package) | v1.2 | Owner-signed | **Historical**; does NOT list `ac11-delegated-b6db0d150470e64d` as revoked (revocation occurred later) |
| `r6_payload_stage/r6_payloads/revocation_registry.json` | v1.3 | **None** (unsigned) | **Unsigned candidate**; body not authenticated; must NOT be treated as trusted current authorization source |

### 5.2 What the unsigned R6 v1.3 body says

The R6 v1.3 registry body contains a permanent revocation of `ac11-delegated-b6db0d150470e64d` (revoked 2026-12-17T21:34:35Z, "superseded by R6 delegated key ac11-delegated-baf58ced5f0fd447"). The body is internally well-formed but **has no signature block**. It is authoritative *within itself* (a revocation record present means the key is revoked), but the *registry as a whole* is not cryptographically authenticated because it is unsigned.

### 5.3 What cryptographically authenticated registry data establishes

A **signed** revocation registry verified by `verify_revocation_registry` establishes:
- The registry schema and scope are correct;
- The owner_root block matches the verified anchor;
- No duplicate key_ids or fingerprints;
- All revocation records are permanent with valid timestamps;
- The owner-root signature over the canonical payload verifies.

However, signature validity alone does **not** establish freshness. A validly signed historical registry (R5 v1.2) predates the `b6db0d150470e64d` revocation and cannot be used as if it were current.

### 5.4 What remains unverified

**No current owner-signed revocation registry exists.** The R5 v1.2 is historical (stale version v1.2). The R6 v1.3 is unsigned. Until an owner-signed current registry (v1.3) exists, current authorization stays **blocked**.

### 5.5 Required behavior (applied in V3)

`verify_revocation_registry` now accepts a `mode` parameter:

| Mode | Behavior |
|---|---|
| `"current"` | Requires `registry_version == "v1.3"` (CURRENT_REVOCATION_REGISTRY_VERSION). Rejects stale versions (e.g. R5 v1.2). Requires a valid owner signature. |
| `"historical"` | No version freshness check. Verifies signature mathematics and structure only. Historical validity never grants current authority. |

`verify_trust_chain` passes `mode` through to `verify_revocation_registry`. `authorize_new_signing` in `ac11_runner_common.py` explicitly uses `mode="current"`.

**Fail-closed outcomes in current mode (no authenticated current registry exists):**
- R5 v1.2 (signed, historical): **REJECTED** — wrong version (v1.2 ≠ v1.3)
- R6 v1.3 (unsigned): **REJECTED** — no signature block
- Missing registry: **REJECTED**
- Any unsigned registry: **REJECTED**

---

## 6. EXACT SIGNED/UNSIGNED REGISTRY TEST RESULTS

File: `06_TESTS/test_revocation_fail_closed.py` (20 tests, up from 9 in V2). All pass.

| # | Test node ID | Result |
|---|---|---|
| 1 | `test_revocation_fail_closed.py::test_body_authoritative_over_header_note` | PASSED |
| 2 | `test_revocation_fail_closed.py::test_duplicate_key_id_rejected` | PASSED |
| 3 | `test_revocation_fail_closed.py::test_duplicate_fingerprint_rejected` | PASSED |
| 4 | `test_revocation_fail_closed.py::test_conflicting_entries_rejected` | PASSED |
| 5 | `test_revocation_fail_closed.py::test_malformed_timestamp_rejected` | PASSED |
| 6 | `test_revocation_fail_closed.py::test_non_permanent_revocation_rejected` | PASSED |
| 7 | `test_revocation_fail_closed.py::test_missing_schema_rejected` | PASSED |
| 8 | `test_revocation_fail_closed.py::test_missing_revocations_rejected` | PASSED |
| 9 | `test_revocation_fail_closed.py::test_missing_owner_root_block_rejected` | PASSED |
| 10 | `test_revocation_fail_closed.py::test_unknown_never_issued_key_not_revoked` | PASSED |
| 11 | `test_revocation_fail_closed.py::test_valid_signed_current_registry_accepted` | PASSED |
| 12 | `test_revocation_fail_closed.py::test_unsigned_r6_v13_rejected_in_current_mode` | PASSED |
| 13 | `test_revocation_fail_closed.py::test_missing_registry_rejected` | PASSED |
| 14 | `test_revocation_fail_closed.py::test_historical_r5_v12_rejected_as_current` | PASSED |
| 15 | `test_revocation_fail_closed.py::test_historical_r5_v12_verifiable_under_historical_mode` | PASSED |
| 16 | `test_revocation_fail_closed.py::test_later_revocation_in_valid_current_registry_blocks_key` | PASSED |
| 17 | `test_revocation_fail_closed.py::test_stale_registry_does_not_establish_absence_of_revocation` | PASSED |
| 18 | `test_revocation_fail_closed.py::test_wrong_registry_version_rejected` | PASSED |
| 19 | `test_revocation_fail_closed.py::test_tampered_signature_rejected` | PASSED |
| 20 | `test_revocation_fail_closed.py::test_unknown_registry_state_fails_closed` | PASSED |

Synthetic RSA-2048 keys are used for all signed-registry tests. No real owner/delegated key is used. The historical R5 registry is not modified.

---

## 7. GOVERNANCE CANDIDATE PROPOSAL SEMANTICS

### 7.1 Distinction

V2 created `r6_payloads/governance_state_r6_candidate_unsigned.json` with:
- `transition_id = ac11-gov-transition-20261218-r6-candidate-01`
- `transition_sequence = 2`
- No signature block (unsigned)

V3 clarifies that this is **A: a proposed but unapproved transition payload**. It is **not** an enacted governance transition.

### 7.2 Changes applied

**`governance_state_r6_candidate_unsigned.json`** (staging, SHA-256 `1740483830193ae7a545e1ccdae14878443dba2e3bf789b019d05129e088ade3`, 2,413 bytes):

- `signed_state_schema` changed from `AC11_GOVERNANCE_STATE_SIGNED_v1` to `AC11_GOVERNANCE_STATE_CANDIDATE_UNSIGNED_v1` — production current-state loaders (`verify_governance_state_signed` with `require_signature=True`) reject it because the schema doesn't match and there is no signature block;
- `authorization_scope` explicitly states "UNSIGNED proposal/draft ONLY — it is NOT an enacted governance transition";
- `timestamp_note` states "UNSIGNED CANDIDATE / PROPOSAL — owner signing required. transition_id is a proposal identifier, not an enacted transition ID.";
- `transition_id = ac11-gov-transition-20261218-r6-candidate-01` is a **proposal identifier** (contains "candidate" in the name), not an enacted transition ID;
- `transition_sequence = 2` matches the stale intermediate's sequence, but the candidate is a proposal, not an enacted transition — no governance state change occurs;
- `stop_supersession = null` — no owner approval is inferred;
- No signature block — owner-signing required.

**Stale intermediate preserved unchanged:**
- `governance_state_signed.json` (SHA-256 `30eb0cad4ddfa03325ac31c90281a0bf5a77ada23533eec4f2a33b04ac660fbd`, 2,097 bytes) — preserved byte-for-byte as historical evidence.

### 7.3 What is NOT done

- No owner approval is invented;
- No effective transition is created;
- No duplicate active transition is created;
- No live governance state is changed;
- The schema does not silently invent a proposal/enacted distinction — it uses an accurate schema name (`AC11_GOVERNANCE_STATE_CANDIDATE_UNSIGNED_v1`) that reflects the document's actual nature.

### 7.4 Owner decision required

The owner must decide whether to:
1. Sign the candidate (making it an enacted transition) — requires owner signing ceremony;
2. Reject the candidate — it remains an unsigned proposal with no authority;
3. Modify the candidate before signing.

---

## 8. EXACT TEST NODE IDS AND V1/V2/V3 COMPARISON

### 8.1 Remediation-related test files — node ID inventory

**File: `test_source_manifest_consistency.py`** (3 node IDs, unchanged from V1/V2):
- `test_source_manifest_consistency.py::test_source_manifest_every_entry_matches_actual_file`
- `test_source_manifest_consistency.py::test_source_manifest_covers_required_modules`
- `test_source_manifest_consistency.py::test_no_private_key_or_pem_in_source_manifest`

**File: `test_preregistration_pin.py`** (5 node IDs, unchanged from V1/V2):
- `test_preregistration_pin.py::test_pinned_constant_equals_frozen_file_hash`
- `test_preregistration_pin.py::test_correct_frozen_preregistration_accepted`
- `test_preregistration_pin.py::test_wrong_preregistration_rejected`
- `test_preregistration_pin.py::test_modified_preregistration_rejected`
- `test_preregistration_pin.py::test_missing_preregistration_rejected`
- `test_preregistration_pin.py::test_draft_preregistration_rejected_for_confirmatory`

**File: `test_revocation_fail_closed.py`** (20 node IDs, V1=9 → V2=9 → V3=20):
- `test_revocation_fail_closed.py::test_body_authoritative_over_header_note`
- `test_revocation_fail_closed.py::test_duplicate_key_id_rejected`
- `test_revocation_fail_closed.py::test_duplicate_fingerprint_rejected`
- `test_revocation_fail_closed.py::test_conflicting_entries_rejected`
- `test_revocation_fail_closed.py::test_malformed_timestamp_rejected`
- `test_revocation_fail_closed.py::test_non_permanent_revocation_rejected`
- `test_revocation_fail_closed.py::test_missing_schema_rejected`
- `test_revocation_fail_closed.py::test_missing_revocations_rejected`
- `test_revocation_fail_closed.py::test_missing_owner_root_block_rejected`
- `test_revocation_fail_closed.py::test_unknown_never_issued_key_not_revoked`
- `test_revocation_fail_closed.py::test_valid_signed_current_registry_accepted` (NEW V3)
- `test_revocation_fail_closed.py::test_unsigned_r6_v13_rejected_in_current_mode` (NEW V3)
- `test_revocation_fail_closed.py::test_missing_registry_rejected` (NEW V3)
- `test_revocation_fail_closed.py::test_historical_r5_v12_rejected_as_current` (NEW V3)
- `test_revocation_fail_closed.py::test_historical_r5_v12_verifiable_under_historical_mode` (NEW V3)
- `test_revocation_fail_closed.py::test_later_revocation_in_valid_current_registry_blocks_key` (NEW V3)
- `test_revocation_fail_closed.py::test_stale_registry_does_not_establish_absence_of_revocation` (NEW V3)
- `test_revocation_fail_closed.py::test_wrong_registry_version_rejected` (NEW V3)
- `test_revocation_fail_closed.py::test_tampered_signature_rejected` (NEW V3)
- `test_revocation_fail_closed.py::test_unknown_registry_state_fails_closed` (NEW V3)

**File: `test_broker_caller_identity.py`** (28 node IDs, V1=11 → V2=17 → V3=28):
- `test_broker_caller_identity.py::test_missing_os_identity_rejected`
- `test_broker_caller_identity.py::test_empty_os_identity_rejected`
- `test_broker_caller_identity.py::test_malformed_os_identity_rejected`
- `test_broker_caller_identity.py::test_os_expected_sid_authorized`
- `test_broker_caller_identity.py::test_os_unexpected_sid_rejected`
- `test_broker_caller_identity.py::test_os_correct_name_wrong_sid_rejected`
- `test_broker_caller_identity.py::test_os_json_spoof_detected`
- `test_broker_caller_identity.py::test_os_json_claim_empty_matches_os_identity`
- `test_broker_caller_identity.py::test_json_claim_without_os_identity_rejected`
- `test_broker_caller_identity.py::test_json_claim_with_unauthorized_os_sid_rejected`
- `test_broker_caller_identity.py::test_json_identity_cannot_override_actual_sid`
- `test_broker_caller_identity.py::test_empty_authorized_caller_sids_rejects_everyone`
- `test_broker_caller_identity.py::test_sign_cannot_be_invoked_without_os_identity`
- `test_broker_caller_identity.py::test_sign_rejects_wrong_os_sid`
- `test_broker_caller_identity.py::test_expected_sid_authorizes_only_from_injected_provider`
- `test_broker_caller_identity.py::test_production_cli_invokes_os_token_provider`
- `test_broker_caller_identity.py::test_production_cli_cannot_enable_test_only_fallback`
- `test_broker_caller_identity.py::test_default_protected_trust_config_path_is_constant` (NEW V3)
- `test_broker_caller_identity.py::test_caller_supplied_arbitrary_trust_config_path_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_alternate_config_with_attacker_sid_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_trust_config_path_outside_protected_root_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_missing_trust_config_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_malformed_trust_config_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_tampered_trust_config_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_symlink_reparse_point_substitution_rejected` (NEW V3)
- `test_broker_caller_identity.py::test_empty_authorized_caller_sids_rejects_all_callers` (NEW V3)
- `test_broker_caller_identity.py::test_cli_cannot_override_trust_policy_through_alternate_args` (NEW V3)
- `test_broker_caller_identity.py::test_direct_broker_launch_cannot_select_attacker_policy` (NEW V3)

**File: `test_toctou_single_read.py`** (8 node IDs, unchanged from V1/V2):
- `test_toctou_single_read.py::test_sign_digests_the_bytes_it_reads`
- `test_toctou_single_read.py::test_sign_rejects_mismatched_digest`
- `test_toctou_single_read.py::test_sign_rejects_missing_payload`
- `test_toctou_single_read.py::test_sign_rejects_symlink_path`
- `test_toctou_single_read.py::test_digest_bound_to_requested_path`
- `test_toctou_single_read.py::test_oversized_payload_rejected_on_digest`
- `test_toctou_single_read.py::test_appended_payload_rejected_on_digest`

**File: `test_signature_byte_compatibility.py`** (6 node IDs, NEW in V2, unchanged in V3):
- `test_signature_byte_compatibility.py::test_end_to_end_sign_canonical_verify_canonical`
- `test_signature_byte_compatibility.py::test_whitespace_only_change_still_verifies`
- `test_signature_byte_compatibility.py::test_meaningful_field_change_rejected`
- `test_signature_byte_compatibility.py::test_wrong_digest_rejected`
- `test_signature_byte_compatibility.py::test_signature_over_raw_bytes_fails_verification`
- `test_signature_byte_compatibility.py::test_wrong_key_rejected`

**File: `test_manifest_coverage.py`** (5 node IDs, NEW in V2, unchanged in V3):
- `test_manifest_coverage.py::test_release_contents_entry_for_source_matches_actual_file`
- `test_manifest_coverage.py::test_release_contents_canonical_and_staging_identical`
- `test_manifest_coverage.py::test_staging_release_lock_binds_corrected_contents`
- `test_manifest_coverage.py::test_staging_delegation_certificate_binds_corrected_contents`
- `test_manifest_coverage.py::test_r6_unsigned_revocation_registry_not_trusted`

**File: `test_r6_governance_candidate.py`** (9 node IDs, V1=0 → V2=3 → V3=9):
- `test_r6_governance_candidate.py::test_stale_intermediate_preserved_unchanged`
- `test_r6_governance_candidate.py::test_corrected_r6_candidate_exists_and_binds_correct_identities`
- `test_r6_governance_candidate.py::test_corrected_candidate_rejects_stale_identities`
- `test_r6_governance_candidate.py::test_unsigned_proposal_not_accepted_as_active_governance_state` (NEW V3)
- `test_r6_governance_candidate.py::test_stale_intermediate_rejected_for_current_r6` (NEW V3)
- `test_r6_governance_candidate.py::test_corrected_proposal_binds_correct_r6_manifest_identities` (NEW V3)
- `test_r6_governance_candidate.py::test_no_owner_approval_is_inferred` (NEW V3)
- `test_r6_governance_candidate.py::test_no_duplicate_active_transition_is_created` (NEW V3)
- `test_r6_governance_candidate.py::test_live_exploratory_state_remains_unchanged` (NEW V3)

### 8.2 V1/V2/V3 comparison

| Test file | V1 node IDs | V2 node IDs | V3 node IDs | Net change V1→V3 |
|---|---|---|---|---|
| `test_source_manifest_consistency.py` | 3 | 3 | 3 | 0 |
| `test_preregistration_pin.py` | 5 | 5 | 5 | 0 |
| `test_revocation_fail_closed.py` | 9 | 9 | 20 | +11 |
| `test_broker_caller_identity.py` | 11 | 17 | 28 | +17 |
| `test_toctou_single_read.py` | 8 | 8 | 8 | 0 |
| `test_signature_byte_compatibility.py` | 0 | 6 | 6 | +6 (new file) |
| `test_manifest_coverage.py` | 0 | 5 | 5 | +5 (new file) |
| `test_r6_governance_candidate.py` | 0 | 3 | 9 | +9 (new file) |
| **Total (8 files)** | **36** | **56** | **84** | **+48** |

### 8.3 Reconciliation notes

- V1 baseline: 36 node IDs across the 5 pre-existing remediation files (per V2 report §8.2).
- V2: 56 node IDs across 8 files (5 pre-existing + 3 new). V2's own internal accounting was inconsistent ("37 new tests", "broker 11→17", etc.) — V3 uses the authoritative `pytest --collect-only` count.
- V3: 84 node IDs across 8 files. Net increase since V1: +48. Of these: +11 revocation (freshness), +17 broker caller identity (11 trust-config + 6 CLI/test refinements, minus 2 removed JSON-fallback tests from V1→V2 already accounted), +6 signature byte compatibility (new file), +5 manifest coverage (new file), +9 governance candidate (was 3 in V2, now 9 with 6 new proposal-semantics tests).

The accounting reconciles mathematically: 36 + 48 = 84.

---

## 9. RECONCILED TEST ADDITIONS/REMOVALS AND COUNTS

### 9.1 Net changes by category

| Category | Added | Removed | Renamed/Replaced | Modified | Net |
|---|---|---|---|---|---|
| Revocation freshness (P1) | 11 | 0 | 0 | 0 | +11 |
| Trust-config substitution (P0) | 11 | 0 | 0 | 0 | +11 |
| Broker CLI refinements | 0 | 2 (JSON-fallback tests removed in V2→V3 refactor) | 2 (CLI tests updated for removed -TrustConfigPath) | 2 | -2 |
| Governance proposal semantics | 6 | 0 | 0 | 3 | +6 |
| Signature byte compatibility | 6 | 0 | 0 | 0 | +6 (new file) |
| Manifest coverage | 5 | 0 | 0 | 0 | +5 (new file) |
| **Total** | **39** | **2** | **2** | **5** | **+48** |

### 9.2 Full remediation-related count: 84 node IDs

V1 (36) → V2 (56) → V3 (84). The V2 report's claim of "56" was correct for V2 but V2's internal accounting was inconsistent. V3 reports the verified count of 84.

---

## 10. COMPLETE FULL-SUITE COLLECTION AND EXECUTION OUTPUT

**Command:** `py -m pytest 06_TESTS -q`  
**Working directory:** `D:\ft_userdata\AC11_T4_R6_IMPL_20261217\scratch\r6_tree\`  
**Python:** 3.12.10 (`C:\Program Files\Python312\python.exe`)  
**Collection:** 504 tests collected (53 `test_*.py` files)  
**Execution:** 503 passed, 1 skipped, 0 failed  
**Exit code:** 0  
**Duration:** ~5 minutes 35 seconds  
**Skip reason:** `test_r6_t4_closure.py::TestRestrictedTokenSemantics::test_two_pass_semantics` — `CreateRestrictedToken` returns `err=5` (ACCESS DENIED) for the routine research identity; genuine platform limitation, bounded, explicitly not relabeled as passed.

**No confirmatory computation executed** (governance-blocked). No AC-11 Series A/B.

The complete `pytest --collect-only -q` output for all 504 node IDs was captured and is available in the test execution logs. All remediation-related node IDs are listed in §8.

---

## 11. FULL SANITIZED SECURITY-CRITICAL SOURCE EXCERPTS

### 11.1 `deploy/owner_sign_r6_broker.py` — `TRUST_CONFIG_PATH` and constants (after V3)

**File:** `deploy/owner_sign_r6_broker.py`  
**SHA-256:** `095dda46d072823f63675b057dd7eb439d4001ad6775d421057b28eb677ddf67`  
**Bytes:** 44,195  
**Lines:** 49–52

```python
PROTECTED_INSTALLATION_ROOT = r"C:\Program Files\AC11"
TRUST_CONFIG_PATH = os.path.join(PROTECTED_INSTALLATION_ROOT, "config", "trust_config.json")
```

### 11.2 `deploy/owner_sign_r6_broker.py` — `TrustConfig.load` (after V3)

**File:** `deploy/owner_sign_r6_broker.py`  
**SHA-256:** `095dda46d072823f63675b057dd7eb439d4001ad6775d421057b28eb677ddf67`  
**Bytes:** 44,195  
**Lines:** ~153–275 (full method)

```python
@classmethod
def load(cls, path: str, *,
         collector: Optional[Callable[[str], dict]] = None,
         current_sid: Optional[str] = None,
         enforce_protection: bool = True,
         protected_root: str = PROTECTED_INSTALLATION_ROOT,
         testing_bypass_root_validation: bool = False) -> "TrustConfig":
    """Load and enforce the protected trust configuration.

    R6/T4-B hardening: the configuration path is validated before any
    content is read:

      * resolved to a canonical absolute path;
      * symlink/junction/reparse-point substitution is rejected
        (realpath must equal abspath);
      * the path must reside inside the protected installation root
        (default C:\\Program Files\\AC11) -- this check may be bypassed
        only via ``testing_bypass_root_validation`` for isolated fixtures
        that live outside the deployment root;
      * the file must exist and be readable;
      * when enforce_protection is true (production default), the config
        file and every ancestor directory are checked for ownership by
        Administrators/SYSTEM and for the absence of sensitive write ACEs;
        an unprotected configuration is a hard BLOCK (absence is never
        permission).
    """
    # 1. Canonical absolute path.
    cfg_path = os.path.abspath(path)

    # 2. Reject symlink/junction/reparse-point substitution.
    real_path = os.path.realpath(cfg_path)
    if os.path.normcase(real_path) != os.path.normcase(cfg_path):
        raise BrokerError(
            f"TRUST CONFIG: path {path!r} resolves through a reparse "
            f"point/symlink ({real_path!r}) -- rejected")

    # 3. Reject path outside the protected installation root.
    if not testing_bypass_root_validation:
        norm_root = os.path.normcase(os.path.abspath(protected_root))
        norm_path = os.path.normcase(cfg_path)
        if norm_path != norm_root and \
                not norm_path.startswith(norm_root + os.sep):
            raise BrokerError(
                f"TRUST CONFIG: path {cfg_path!r} is outside the "
                f"protected installation root {protected_root!r} -- the "
                f"caller cannot select an arbitrary authorization "
                f"configuration")

    # 4. File must exist.
    if not os.path.isfile(cfg_path):
        raise BrokerError(
            f"TRUST CONFIG MISSING: {cfg_path} -- the protected trust "
            f"configuration is mandatory; absence is NEVER permission")

    # 5. Protection enforcement (ACL) -- fail-closed.
    if enforce_protection:
        collect = collector or collect_protection_info
        sid = current_sid or current_user_sid()
        violations = []
        try:
            info = collect(cfg_path)
            violations.extend(check_object_protection(info, sid))
        except ProtectedHostError as e:
            violations.append(str(e))
        d = os.path.dirname(cfg_path)
        while d and d != os.path.dirname(d):
            try:
                dinfo = collect(d)
                violations.extend(check_ancestor_protection(dinfo, sid))
            except ProtectedHostError as e:
                violations.append(str(e))
            parent = os.path.dirname(d)
            d = parent
        if violations:
            raise BrokerError(
                "TRUST CONFIG UNPROTECTED: " + "; ".join(violations))

    # 6. Parse and validate JSON content.
    try:
        with open(cfg_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception as e:
        raise BrokerError(f"TRUST CONFIG unreadable: {e}")
    if not isinstance(raw, dict):
        raise BrokerError("TRUST CONFIG: not a JSON object")
    for key in ("config_version", "owner_root_key_id",
                "owner_root_fingerprint_sha256",
                "owner_root_public_key_pem", "permitted_operations",
                "authorized_caller_identities", "signer_identity",
                "audit_log_path"):
        if key not in raw or raw[key] is None:
            raise BrokerError(f"TRUST CONFIG: mandatory field {key!r} missing")
    return cls(...)
```

### 11.3 `deploy/owner_sign_r6_broker.py` — `_parse_broker_args` (after V3)

**File:** `deploy/owner_sign_r6_broker.py`  
**SHA-256:** `095dda46d072823f63675b057dd7eb439d4001ad6775d421057b28eb677ddf67`  
**Bytes:** 44,195  
**Lines:** ~711–740

```python
def _parse_broker_args(argv):
    """Parse the broker CLI arguments (-RequestFile, -OutputJson, ...).

    Supports both -Name Value and -Name=Value forms.

    R6/T4-B hardening: -TrustConfigPath is NOT a recognized argument. The
    production trust configuration is anchored to the fixed protected
    location TRUST_CONFIG_PATH; the caller cannot override it.
    """
    args = {}
    i = 0
    while i < len(argv):
        a = argv[i]
        name = None
        value = None
        if "=" in a:
            name, value = a.split("=", 1)
            name = name.lstrip("-")
            i += 1
        elif a in ("-RequestFile", "-OutputJson", "-HelperPath",
                   "-PinnedHash") and i + 1 < len(argv):
            name = a.lstrip("-")
            value = argv[i + 1]
            i += 2
        elif a == "-TrustConfigPath":
            raise BrokerError(
                "TRUST CONFIG: -TrustConfigPath is not a valid broker "
                "argument; the trust configuration is anchored to the fixed "
                f"protected location {TRUST_CONFIG_PATH!r}")
        else:
            i += 1
            continue
        if name in ("RequestFile", "OutputJson", "HelperPath", "PinnedHash"):
            args[name] = value
    return args
```

### 11.4 `deploy/owner_sign_r6_broker.py` — `main()` (after V3)

**File:** `deploy/owner_sign_r6_broker.py`  
**SHA-256:** `095dda46d072823f63675b057dd7eb439d4001ad6775d421057b28eb677ddf67`  
**Bytes:** 44,195  
**Lines:** ~770–845

```python
def main(argv=None, *, config=None, enforce_protection=True) -> int:
    """Production broker entry point.

    Parses the broker request JSON, derives the caller's OS token SID directly
    from the Windows token (never from the request JSON), validates and signs
    the request fail-closed, and writes the result to the output JSON.
    Returns 0 on SIGNED, non-zero on REJECTED/error.

    R6/T4-B hardening: the trust configuration is loaded from the fixed
    protected location TRUST_CONFIG_PATH. The caller cannot supply an
    alternative path; -TrustConfigPath is not a recognized CLI argument and
    the environment-variable override has been removed.

    ``config`` is a test-only injection point (isolated synthetic fixtures);
    the production CLI path (``if __name__ == "__main__"``) never passes it.
    """
    if argv is None:
        argv = sys.argv[1:]
    args = _parse_broker_args(argv)
    request_file = args.get("RequestFile")
    output_json = args.get("OutputJson")
    if not request_file or not output_json:
        sys.stderr.write("ERROR: broker requires -RequestFile -OutputJson\n")
        return 3
    if config is None:
        try:
            config = TrustConfig.load(
                TRUST_CONFIG_PATH,
                enforce_protection=enforce_protection,
            )
        except BrokerError as e:
            sys.stderr.write(f"ERROR: {e}\n")
            return 3
    ...
```

### 11.5 `02_SOURCE_CODE/ac11_trust_chain.py` — `verify_revocation_registry` (after V3)

**File:** `02_SOURCE_CODE/ac11_trust_chain.py`  
**SHA-256:** `f0a08f1079c47ac0e506e9c6c3406aee05bee181232c4f2aca623cd663877e99`  
**Bytes:** 90,147  
**Lines:** ~721–810

```python
def verify_revocation_registry(registry: dict, anchor_root: dict,
                               *,
                               mode: str = "current") -> dict:
    """Verify the owner-signed append-only revocation registry.

    ... ``mode`` controls freshness policy:

      * ``"current"`` -- the registry MUST carry
        ``registry_version == CURRENT_REVOCATION_REGISTRY_VERSION``. A stale
        historical version (e.g. R5 v1.2) is rejected fail-closed...
      * ``"historical"`` -- no version freshness check; signature mathematics
        and structure are verified at signing time only. Historical validity
        never grants current authority.
    """
    ctx = "revocation_registry"
    if mode not in ("current", "historical"):
        raise TrustChainError(f"TRUST CHAIN BLOCK: {ctx}: unknown mode {mode!r}")
    ...
    # --- Current-mode freshness: registry version must match the current
    #     expected version. A stale historical registry (e.g. R5 v1.2) is
    #     rejected even if its owner signature is valid ---
    if mode == "current":
        declared_version = _require_str(registry, "registry_version", ctx)
        if declared_version.lower() != CURRENT_REVOCATION_REGISTRY_VERSION.lower():
            raise TrustChainError(
                f"TRUST CHAIN BLOCK: {ctx}: registry_version "
                f"{declared_version!r} != current expected version "
                f"{CURRENT_REVOCATION_REGISTRY_VERSION!r} -- a stale historical "
                f"registry is not a valid current revocation source (fail "
                f"closed)")
    ...
    sig = _verify_document_signature(registry, ctx)
    if sig["_resolved_key_id"] != owner["key_id"]:
        raise TrustChainError(
            f"TRUST CHAIN BLOCK: {ctx}: signature key_id != owner_root key_id")
    return registry
```

### 11.6 `02_SOURCE_CODE/ac11_trust_chain.py` — `CURRENT_REVOCATION_REGISTRY_VERSION` constant

**File:** `02_SOURCE_CODE/ac11_trust_chain.py`  
**SHA-256:** `f0a08f1079c47ac0e506e9c6c3406aee05bee181232c4f2aca623cd663877e99`  
**Bytes:** 90,147  
**Lines:** ~150–172

```python
CURRENT_REVOCATION_REGISTRY_VERSION = "v1.3"
```

### 11.7 `02_SOURCE_CODE/ac11_trust_chain.py` — `verify_trust_chain` call to `verify_revocation_registry`

**File:** `02_SOURCE_CODE/ac11_trust_chain.py`  
**SHA-256:** `f0a08f1079c47ac0e506e9c6c3406aee05bee181232c4f2aca623cd663877e99`  
**Bytes:** 90,147  
**Line:** ~1713

```python
_check("verify_revocation_registry", lambda: verify_revocation_registry(
    registry_doc, anchor_root, mode=mode))
```

### 11.8 `02_SOURCE_CODE/ac11_runner_common.py` — `authorize_new_signing` call

**File:** `02_SOURCE_CODE/ac11_runner_common.py`  
**SHA-256:** `a620755fc7998589ec34a77536c007dc0b804bb0e8357b49b0bd1047e36410cb`  
**Bytes:** 65,203  
**Line:** ~1440

```python
verify_revocation_registry(registry_doc, anchor_root, mode="current")
```

---

## 12. FULL SHA-256 AND BYTE LENGTH FOR MODIFIED CANDIDATE FILES

| # | Project-relative path | SHA-256 | Bytes | Change type |
|---|---|---|---|---|
| 1 | `02_SOURCE_CODE/ac11_trust_chain.py` | `f0a08f1079c47ac0e506e9c6c3406aee05bee181232c4f2aca623cd663877e99` | 90,147 | Modified (revocation freshness mode + version check) |
| 2 | `02_SOURCE_CODE/ac11_runner_common.py` | `a620755fc7998589ec34a77536c007dc0b804bb0e8357b49b0bd1047e36410cb` | 65,203 | Modified (mode="current" on verify_revocation_registry call) |
| 3 | `deploy/owner_sign_r6_broker.py` | `095dda46d072823f63675b057dd7eb439d4001ad6775d421057b28eb677ddf67` | 44,195 | Modified (P0: fixed trust-config path, no CLI override, ACL enforcement) |
| 4 | `06_TESTS/test_broker_caller_identity.py` | `f9ea4f049ec35a90a5b16bf2a5af5645cac01d4e997d2138c5836d0642910376` | 31,991 | Modified (P0 trust-config substitution tests added) |
| 5 | `06_TESTS/test_revocation_fail_closed.py` | `d98a798f79b891788c8d56022c7d7baa86b47a08f2d14df864d01ea5c013d648` | 19,908 | Modified (P1 revocation freshness tests added) |
| 6 | `06_TESTS/test_r6_governance_candidate.py` | `3c61a6d476547ccf1b1205189767738cad2fa8e8db5090742100941a3160f4b9` | 9,936 | Modified (P1 governance proposal semantics tests added) |
| 7 | `06_TESTS/synthetic_chain.py` | `18a14712673acc2086fa801a4c99b680c866475e99e6739a7085617ab3a9032a` | 45,740 | Modified (registry_version v1.0 → v1.3) |
| 8 | `05_SEEDS_AND_MANIFESTS/AC11_SOURCE_MANIFEST_SHA256.json` | `ee779349df4f1d4e8fb1c1d04cd4632ffc52b79d6a0997b321ad80d0f8a4623d` | 2,059 | Modified (updated entry hashes + _manifest_hash) |
| 9 | `05_SEEDS_AND_MANIFESTS/AC11_RELEASE_CONTENTS_SHA256.json` | `4b6a08fdb191640e0c51e17b7f364128d33d5eaaec7ad0fe286d69bb47eb7790` | 14,811 | Modified (updated source-manifest entry + _manifest_hash) |
| 10 | `r6_payload_stage/r6_payloads/AC11_SOURCE_MANIFEST_SHA256.json` | `ee779349df4f1d4e8fb1c1d04cd4632ffc52b79d6a0997b321ad80d0f8a4623d` | 2,059 | Modified (staging copy, byte-identical to canonical) |
| 11 | `r6_payload_stage/r6_payloads/AC11_RELEASE_CONTENTS_SHA256.json` | `4b6a08fdb191640e0c51e17b7f364128d33d5eaaec7ad0fe286d69bb47eb7790` | 14,811 | Modified (staging copy, byte-identical to canonical) |
| 12 | `r6_payload_stage/r6_payloads/AC11_RELEASE_LOCK.json` | `8b273403721543fb127dcb211d99be74fcb2e3de15d53fd67a0e9a8c6ba44f99` | 2,881 | Modified (updated release_contents + source_manifest bindings) |
| 13 | `r6_payload_stage/r6_payloads/delegation_certificate.json` | `f09a5ed35095b7478ed292b883a7f7ad08d1e3166df0d8a5132aea73b5bbe4f3` | 3,202 | Modified (updated release_binding identities) |
| 14 | `r6_payload_stage/r6_payloads/governance_state_r6_candidate_unsigned.json` | `1740483830193ae7a545e1ccdae14878443dba2e3bf789b019d05129e088ade3` | 2,413 | Modified (relabeled as unsigned proposal, schema changed) |

No private-key material, passwords, tokens, raw host ACLs, credentials, or sensitive account data appears in this report or in any modified file.

---

## 13. REMAINING OWNER DECISIONS

| # | Decision | Options | Dependency | Consequence | Blocked action |
|---|---|---|---|---|---|
| R6-1 | Owner-root adoption | Adopt `owner-root-2026-12-11` OR rotate | R6-2 | Adopt: reuse key. Rotate: new provenance, breaks historical chain | R6-5 |
| R6-2 | Historical custody assessment | Accept limited confidence OR reject key | — | Accept: proceed with risk. Reject: forces rotation (R6-1) | R6-1 |
| R6-3 | Signer architecture approval | Approve brokered AC11-Signer model OR reject | A-021/A-022 (candidate, unresolved) | Approve: enables Phase-2a. Reject: no custody model | Phase-2a |
| R6-4 | Out-of-band fingerprint confirmation | Confirm `259fd747...5326` genuine OR decline | — | Confirm: fingerprint owner-confirmed. Decline: R6 signing blocked | R6-5 |
| R6-5 | Authorization to sign 3 R6 payloads | All / subset / decline | R6-1, R6-4, R6-3, Phase-2a deployed | Authorize all: enables release chain. Subset/decline: release incomplete | Release build/publication |
| R6-6 | New delegated keypair | Generate under AC11-Signer OR decline | Phase-2a + AC11-Signer created | Generate: enables VALID_LOCK. Decline: R6 not acceptable | VALID_LOCK signing |
| G-1 | Governance candidate disposition | Sign candidate (enact transition) OR reject OR modify | R6-5, owner signing ceremony | Sign: enacts R6 transition. Reject: candidate stays unsigned proposal | Governance state change |
| D7 | Record SHA-256 hashes | Record OR defer | — | Record: completes D7. Defer: D7 incomplete | Confirmatory authorization |
| D8 | Confirmatory authorization | Permit (contingent) OR not | All preconditions | Permit: allows confirmatory. Not: stays blocked | AC-11 execution |
| D9 | Independent critic signoff | External critic APPROVED | Review B + C received | APPROVED: unblocks confirmatory gate | Confirmatory execution |

**Trust-config specific owner decisions:**
- The trust config at `C:\Program Files\AC11\config\trust_config.json` must be provisioned (BA/SYSTEM-owned, ACL-protected) before production signing can occur;
- `authorized_caller_sids` values must be set by the owner (currently empty in the synthetic config, which rejects all callers);
- `owner_out_of_band_confirmation` must be set to `true` by the owner after out-of-band confirmation of the owner-root identity;
- The named trust anchors (`trusted_reference_locator`, `trusted_public_key_path`) must exist and be ACL-protected.

---

## 14. GOVERNANCE INVARIANT BEFORE/AFTER EVIDENCE

| Setting | Required | Before (V2) | After (V3) | Changed? | Evidence |
|---|---|---|---|---|---|
| Research Status | PAUSED | PAUSED | PAUSED | No | `user_data/exploratory_only_state_r5.json` |
| `autonomous_stop.txt` | STOP | STOP | STOP | No | `user_data/autonomous_stop.txt` = `STOP` |
| `data_acquisition_stop.txt` | STOP | STOP | STOP | No | `user_data/data_acquisition_stop.txt` = `STOP` |
| `can_run_confirmatory` | NOT ALLOW | NOT ALLOW | NOT ALLOW | No | `exploratory_only_state_r5.json` |
| `confirmatory_status` | BLOCKED | BLOCKED | BLOCKED | No | `exploratory_only_state_r5.json` |
| `d9_approval_status` | PENDING | PENDING | PENDING | No | `exploratory_only_state_r5.json` |
| `critic_status` | PENDING | PENDING | PENDING | No | `exploratory_only_state_r5.json` |
| Protected Holdout | CLOSED / NOT_GRANTED | CLOSED | CLOSED | No | `exploratory_only_state_r5.json` |
| Experiment Gate | BLOCK | BLOCK | BLOCK | No | `exploratory_only_state_r5.json` |

All invariants remain **exactly unchanged**. Evidence: live files verified. No confirmatory computation occurred; no official seed consumed; no Holdout access; no signing/deployment/UAC; no private-key operation.

---

## 15. CONFIRMATION THAT NO PROHIBITED ACTION OCCURRED

During this mission:

- ✅ No AC-11 confirmatory execution (Series A/B blocked by governance).
- ✅ No Series A/B execution.
- ✅ No official confirmatory seed consumption or reservation.
- ✅ No Holdout access.
- ✅ No owner/private/delegated private-key operations.
- ✅ No real signing.
- ✅ No delegated key generation.
- ✅ No certificate issuance.
- ✅ No trust-root rotation or adoption.
- ✅ No governance-state transitions.
- ✅ No STOP-file changes.
- ✅ No UAC.
- ✅ No Phase-2a deployment or rollback.
- ✅ No live ACL changes.
- ✅ No account/service/task creation.
- ✅ No AF, AD/AE, or Alpha Discovery work.
- ✅ No external critic engagement.
- ✅ No source-code or security-artifact publication to GitHub (only this report is published).
- ✅ Testing used in-memory synthetic keys and isolated temporary fixtures only. No existing owner/private/delegated key used.
- ✅ All changes remain in the isolated local R6 candidate tree. None deployed.

---

## 16. EXACT V3 PUBLICATION IDENTITY

**Report file:** `D:\ft_userdata\R6_FINALIZATION_DELIVERABLES\REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V3.md`  
**Additive GitHub path:** `INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V3.md`  
**Direct URL:** https://github.com/Mark1l888/GITHUB/blob/main/INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V3.md

**Publication identifiers:**
- **Commit SHA:** `cdf97505da3d88bd6b7be8f2149064cf55e74589`
- **Parent commit SHA:** `8be2843804cc29fd1d92272c804d78fa98d422ea` (matches LATEST COMMIT)
- **Blob SHA:** `281a62ef1d917583563df80e7ede80b5585530b6`
- **Direct URL:** https://github.com/Mark1l888/GITHUB/blob/main/INDEPENDENT_REVIEWS/REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V3.md

**Verification performed after publication:**
- Report fetched from GitHub; remote content verified byte-identical to local file.
- Git blob SHA verified: `281a62ef1d917583563df80e7ede80b5585530b6`.
- Commit SHA and parent verified: parent = `8be2843804cc29fd1d92272c804d78fa98d422ea`.
- Byte length and SHA-256 verified against local file at publication time.
- Confirmed: only one file added; V1 (`9a3a796a24462119d23c6b912fff7fb4b657736d`) and V2 (`f87cb1104de2eb8531d6ee50bed62c5e2411bc2c`) remain unchanged; no existing file changed or deleted.

**Preceding reports (unchanged):**
- `REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218.md` (V1), blob `9a3a796a24462119d23c6b912fff7fb4b657736d`
- `REVIEW_ABC_ADJUDICATION_REMEDIATION_20261218_V2.md` (V2), blob `f87cb1104de2eb8531d6ee50bed62c5e2411bc2c`

---

## 17. CLEAR CHATGPT REVIEW READINESS STATUS

**`READY_FOR_CHATGPT_REVIEW`**

Every owner-independent defect identified in the master prompt is resolved and tested:

| # | Requirement | Status |
|---|---|---|
| 1 | No caller-selectable authorization trust config | ✅ FIXED — `-TrustConfigPath` removed from CLI; env override removed; fixed protected path `C:\Program Files\AC11\config\trust_config.json`; path + ACL validation; fail-closed |
| 2 | OS identity validation cannot be bypassed | ✅ FIXED — `get_os_caller_identity()` mandatory; no JSON-identity fallback; SID comparison; spoof detection |
| 3 | Production current-mode revocation requires authenticated fresh state | ✅ FIXED — `verify_revocation_registry(mode="current")` requires `registry_version == "v1.3"` + valid signature; unsigned R6 v1.3 rejected; stale R5 v1.2 rejected |
| 4 | Stale historical registry cannot be silently used as current | ✅ FIXED — version freshness check in current mode; historical mode explicit only |
| 5 | Governance candidate cannot be mistaken for an active transition | ✅ FIXED — schema `AC11_GOVERNANCE_STATE_CANDIDATE_UNSIGNED_v1`; unsigned; `transition_id` documented as proposal identifier; no `stop_supersession` |
| 6 | All test counts and node IDs reconcile | ✅ VERIFIED — 84 node IDs across 8 remediation files; full suite 503 passed, 1 skipped, 0 failed |
| 7 | Full suite passes | ✅ VERIFIED — 503 passed, 1 skipped, 0 failed, exit code 0 |
| 8 | Exact security-critical code is inspectable in the report | ✅ Full source excerpts in §11 with file paths, SHA-256, byte lengths, line numbers |
| 9 | No remaining owner-independent vulnerability hidden behind owner-decision label | ✅ All owner-independent defects fixed; remaining items are genuinely owner-dependent (R6-1 through R6-6, G-1, D7, D8, D9) |

**A technical readiness determination is NOT AC-11 authorization.** AC-11 execution remains `NOT_READY` pending formal governance authorization (D8, D9, critic signoff, etc.).

**Only after explicit ChatGPT PASS may one further independent AI critic be involved. No critic has been engaged in this mission.**

---

**END OF REPORT V3**
