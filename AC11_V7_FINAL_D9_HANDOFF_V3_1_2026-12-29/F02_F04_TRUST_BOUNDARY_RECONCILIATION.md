# F-02 / F-04 Trust Boundary Reconciliation

**Project:** HYBRID 3.0 — AC-11 V7 Final Independent Post-Remediation Audit  
**Date:** 2026-12-29

---

## 1. Purpose

Verify that F-02 evidence demonstrates the exact technical pre-import behavior under TEST-ONLY conditions, and that F-02 PASS does NOT imply F-04 PASS. Keep the following strictly separate:

- Technical dependency authentication mechanism
- Synthetic test trust
- Production owner trust
- Owner signature
- Owner approval

## 2. F-02 — Pre-Import Authentication (Technical Mechanism)

### Original definition (ACCEPTANCE_CRITERIA_MATRIX.csv)

> "Authenticated launcher imports 'cryptography' trust engine under -I -S -B without ModuleNotFoundError; fails closed if cryptography absent from trusted location."

### Technical evidence (INDEPENDENTLY VERIFIED — TEST-ONLY)

`bootstrap_launcher.py` adds only the pinned Python installation's site-packages to `sys.path` under `-I -S -B`, then imports `cryptography`:

1. Derives `_TRUSTED_SITE_PACKAGES` from `sys.executable` (verified interpreter, not caller-controlled)
2. Appends only that directory to `sys.path` (not position 0, so stdlib retains precedence)
3. Checks `os.path.isdir(_TRUSTED_CRYPTOGRAPHY_DIR)` — fails closed with `RuntimeError` if absent
4. Only then imports `cryptography`

**test_f02_authenticated_launcher.py (6 tests, all PASS):**

| Test | Result | What it proves |
|---|---|---|
| test_f02_pos_trusted_site_packages_exists | PASS | Trusted site-packages directory exists on host |
| test_f02_pos_cryptography_at_trusted_location | PASS | cryptography 51.0.1 installed at trusted location |
| test_f02_pos_launcher_reaches_trust_stage_not_import_error | PASS | Launcher with -I -S -B does NOT fail with ModuleNotFoundError; reaches trust stage (exit 2) |
| test_f02_pos_trust_initialization_executes_with_valid_chain | PASS | With valid synthetic trust chain, launcher imports cryptography and reaches trust verification |
| test_f02_neg_missing_trusted_cryptography_fail_closed | PASS | Mutant launcher with bogus crypto dir fails closed with RuntimeError, not ModuleNotFoundError |
| test_f02_neg_forged_handoff_still_blocked | PASS | Forged handoff blocked at trust-chain verification, not at import |

### Production dependency authentication (Layer 2)

`bootstrap_launcher.py` `_verify_cryptography_dependency()` (lines 441-491) is designed to hash-verify each `cryptography` component (`__init__.py`, `.py` modules, `.pyd`/`.so`/`.dll`) against owner-provisioned `cryptography_sha256` pins in the authenticated bootstrap trust. **No such pins exist; none were fabricated.** The function returns without blocking when no pins are present, documenting the F-04 owner blocker.

Directory presence is the only available control until owner provisioning (F-04).

## 3. F-04 — Owner-Controlled Security Requirement

### Original definition (ACCEPTANCE_CRITERIA_MATRIX.csv)

> "Owner-controlled security requirement: owner trust anchor + root trust + bootstrap bundle + signed receipt must be provisioned by owner; not fabricatable."

### Status: BLOCKED — OWNER AUTHORIZATION

No owner trust material exists in the environment and none was generated, inferred, or fabricated:

| Required trust material | Status |
|---|---|
| Layer-0 trust anchor fingerprint (out-of-band) | NOT PROVISIONED |
| Signed root trust (`root_trust.json`, RSA-PKCS#1-v1.5, Layer-0 key) | NOT PROVISIONED |
| Signed bootstrap bundle (`bootstrap_trust.json`, RSA-PKCS#1-v1.5, Layer-1 key) | NOT PROVISIONED |
| Signed issuance receipt (external signing service) | NOT PROVISIONED |
| Pinned `AC11_PYTHON_EXE` exact interpreter SHA-256 | NOT PROVISIONED |
| `cryptography_sha256` pin (Layer 2, for F-02 production) | NOT PROVISIONED |

## 4. Four-Way Separation (Enforced)

| Concept | Status | Evidence |
|---|---|---|
| Technical dependency authentication mechanism | IMPLEMENTED + TESTED | `bootstrap_launcher.py` pre-import check; test_f02_authenticated_launcher.py (6 PASS) — TEST-ONLY |
| Synthetic test trust | TEST-ONLY FIXTURES | tmp_path RSA keys; disposable trust chains; never production |
| Production owner trust | BLOCKED | No owner trust material supplied; production trust root unauthenticated |
| Owner signature | NOT FABRICATED | No owner keys, fingerprints, or signatures generated or inferred |
| Owner approval | owner_approval = false | Governance preserved; not granted |

**F-02 PASS does NOT imply F-04 PASS.** F-02's technical pre-import mechanism is verified under TEST-ONLY synthetic conditions. F-04 (production owner trust) remains blocked until genuine owner-controlled trust material is supplied and verified.

## 5. File-Level Hashes (Not ZIP Hash as Launcher Hash)

The owner handoff must reference exact **file-level SHA-256 hashes** of the V3.1 Candidate contents (see `package_diff/V3_V3_1_PACKAGE_DIFF.md` and `candidate_identity/candidate_identity.json` in the Evidence ZIP). The Candidate ZIP hash (`b7243ff8...`) is the release artifact identity, NOT a launcher hash, and must not be substituted for file-level trust pins.

## 6. Residual Requirement (Owner Actions)

To unblock F-04 production trust (and thereby enable F-02 production dependency authentication), the owner must:

1. Provision a `cryptography_sha256` pin in the bootstrap trust (Layer 2)
2. Re-sign the bootstrap trust with the Layer 1 root key
3. Ensure the pinned `cryptography` package bytes match at production deployment time
4. Provide the full owner trust bundle (anchor, root trust, bootstrap bundle, signed receipt)

**Do not claim production trust is established.** Synthetic TEST-ONLY fixtures are not production authorization.

## 7. Governance Preserved

`STOP = ACTIVE`, `Research Status = PAUSED`, `can_run_confirmatory = NOT ALLOW`, `G-02 = BLOCKED BY OWNER`, `H-09 = BLOCKED BY OWNER`, `owner_approval = false`.
