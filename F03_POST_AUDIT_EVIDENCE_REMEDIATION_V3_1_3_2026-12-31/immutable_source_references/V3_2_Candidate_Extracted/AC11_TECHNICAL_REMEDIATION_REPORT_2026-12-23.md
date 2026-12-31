# AC-11 Technical Remediation Report — Current Cycle (2026-12-23)

**Project:** HYBRID 3.0 — AC-11  
**Candidate:** `AC11_PHASE2_3_2_4_2_D9_REMEDIATION_REVIEW_PACKAGE_CONTRACT_RECONCILED.zip`  
**Candidate SHA-256:** `16e7e7a80119e32cc9dfdc9ed24e5ae706c002d6714873d2b6ff8b0a01e18034`  
**Candidate size:** 480,321 bytes  
**Candidate ZIP members:** 81  
**Report date:** 2026-12-23  
**Remediation cycle:** Second technical remediation cycle (post-D9 independent audit)

## Governance state (unchanged, owner-dependent)

- Research Status = PAUSED
- STOP = ACTIVE
- `can_run_confirmatory` = NOT ALLOW
- DQ2 successor = DRAFT (NOT APPROVED, NOT EXECUTABLE)
- Release lock = UNSIGNED CANDIDATE
- OD-12 delta = UNRESOLVED
- Global power = NOT DEMONSTRATED / UNRESOLVED
- Dependence/IID = UNRESOLVED
- OD-11 = DEFINED / NOT FROZEN
- D9 = PENDING

No confirmatory Series A/B execution. No protected seeds or holdouts accessed. No owner signatures, keys, or trust anchors fabricated.

## Findings register (F-01 through F-13)

| Finding | Title | Status | Disposition |
|---|---|---|---|
| F-01 | Package-profile / phase downgrade paths | REMEDIATED | Caller-controlled profile/phase omitted, unknown, downgraded, or conflicting now fail; `.pyc`/`.pyo`/`__pycache__`/hidden exemptions removed from unexpected-file checks; exact file-set comparison enforced; production package-layout verification wired into the release/bootstrap path. |
| F-02 | Component p-value specification blocker | OPEN (owner-dependent) | No frozen authoritative specification for `n_rep`, delta/OD-12, null threshold, output-to-p-value mapping, provenance, result-artifact inventory/hash binding, or approved execution-to-claim path. Execution-to-claim path remains inert and fail-closed (`authenticate_result_artifacts([], {}, [])` BLOCKs). Awaits owner specification. |
| F-03 | DQ2 hash and membership digest | PARTIAL | DQ2 file-byte SHA-256 `4511f3b5...` independently reproducible. Membership digest `5c997107...` NOT reproducible from candidate contents; no authoritative canonicalization algorithm recovered. Kept unresolved and documented (not fabricated). |
| F-04 | Authenticate security-relevant data files | REMEDIATED | `code/method_implementation_dependencies.json`, `code/runtime_environment.json`, `code/prospective_implementation.json` added to the authenticated module set (`PACKAGE_MODULES`) and `code/SHA256_MANIFEST.json`; verified by `authenticate_package_dependencies()` in the bootstrap path. |
| F-05 / F-10 | Clean-extraction suite | REMEDIATED | No unshipped sidecar dependency; expected archive SHA-256 passed as explicit required test argument; full suite runnable from a clean extraction in the target environment. |
| F-06 | AC-11ClaimPolicy wired into runner | REMEDIATED | `code/run_ac11_confirmatory.py` constructs the AC-11 production Gate via `build_ac11_production_gate()` bound to an immutable `AC11ClaimPolicy` derived from the DQ1/OD-9 universe (19 cells, 147 witnesses, 83 negative + 64 positive). Generic `ExperimentGate` construction no longer used for AC-11. Strict `validate_p_value()` scalar allowlist enforced. |
| F-07 | Runtime fingerprint target environment | REMEDIATED | Canonical fingerprint `b2ec1655...` preserved; runtime fingerprint logic bound by authenticated code-level pin; `runtime_environment.json` bytes covered by authenticated manifest (F-04). Target-environment match/mismatch behavior verified. |
| F-08 | OD-9 misattribution | REMEDIATED | `DQ2_EQUIVALENCE_AUDIT.md`, `tests/test_ac11_implementation.py`, `tests/test_dq2_equivalence_audit.py` corrected: OD-9 owner determinations separated from implementation interpretation; AC-P9 equivalence-not-established preserved; HAC Inf-SE mask correctly represented. Frozen `AC11_DQ2_SUCCESSOR_DRAFT.json` retains its pre-existing rule statement (cannot be altered without changing its pinned SHA-256). |
| F-09 | Package counts and stale report | REMEDIATED | `PACKAGE_MANIFEST.json` counts reconciled to actual bytes (zip_member_count = 81). In-package prior report labeled HISTORICAL/SUPERSEDED; new current report is this document. |
| F-11 | Misleading authorization defaults | REMEDIATED | `_LOCK_GOVERNANCE_BASELINE` defaults are now non-authorizing (DRAFT/RECORDED/PENDING/UNSIGNED/PAUSED/NOT ALLOW); no default APPROVED governance state. Legacy `VALID_LOCK.json` remains non-authorizing and rejected by the production verifier. |
| F-12 | Independent dependency closure | REMEDIATED | `code/dependency_graph.py` derives the transitive local dependency graph from AST import analysis (independent of `code/method_implementation_identity.py`); `verify_dependency_identity.py` cross-checks; `build_verified_bootstrap_plan()` enforces closure in the release/launcher path. |
| F-13 | Historical implementation hash discrepancy | DOCUMENTED | Current hashes independently reproducible from final source bytes (HAC `2b887053...`, bootstrap `346c91fd...` post-remediation). Historical discrepancies not reconciled to a single cause; labeled as superseded/unexplained historical claims, not current identity. |

## DQ2 and witness universe (preserved)

- DQ2 canonical file SHA-256: `4511f3b5ec1ebb6b4d4c5f7ea805f09b4e44c66f027d06dbcb9d965aaa2f24f7`
- DQ1 manifest SHA-256: `1e68d34e51ec762244e73b69511a3b84527bafdb94a811ddc0eb41a2d5508d41`
- Owner addendum SHA-256: `50c4b87fc021e5d52da4361430cc8d5e12983e7e119ad30b9dad42433d2990e0`
- 19 DGP cells (11 negative, 8 positive); negative E_cell sum 83; positive beta-collapsed E_cell sum 64; grand total 147.
- 12 eligible methods (3 HAC + 9 bootstrap/wild/subsampling).
- AC-P9 equivalence NOT established; AC-P9 excluded from universe.

## Runtime fingerprint (preserved, pinned)

- Canonical fingerprint: `b2ec1655e6b924d976b0dd179d84c9edc047023eb2e7716a33ec20d5ee535b01`
- Target environment: Windows 11 AMD64, CPython 3.12.10, NumPy 2.5.4, SciPy 1.18.1.
- Fingerprint is bound by the authenticated code-level pin (`RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256` in `code/ac11_release_lock.py`), never by the mutable `runtime_environment.json` report.

## Frozen v1.4.0 integrity (preserved)

- Frozen `stats_ac.py` SHA-256: `0314f36e658641d20f21f0cea3313f73d6777e1e6d6e0d8bb976f5f9c3a821f4`
- Frozen `stats_ac_ci.py` SHA-256: `a9626f58828269afc97eddc8181c333d0aded5b4b2cbc121178a5e2683d8f078`
- Corrected prospective implementation version label: `v1.4.0-AC11-corrected-prospective`
- Inf-SE validity-mask fix preserved (`np.isfinite(se) & (se > 0)`).

## Production trust

Production bootstrapping remains fail-closed without owner-provisioned trust material (trust anchor, root trust, signed bootstrap bundle). Test-only synthetic trust fixtures are never provisioned as production trust. The package-layout contract verifier and dependency-closure check are invoked by the release/bootstrap verification path.

## Method implementation identities (post-remediation, reproducible)

Per-method aggregate SHA-256 over the result-affecting dependency closure (schema `ac11-method-impl-identity-v1`, implementation version `v1.4.0-AC11-corrected-prospective`):

- HAC methods (`hac_fixed_lag`, `hac_andrews`, `hac_prewhiten`):
  `2b887053fb6342eb5208143bea6091161672f2aef28f0b6a60358888ba42469f`
- Bootstrap/wild/subsampling methods (9 methods):
  `346c91fd1a87b4ffc5ab9376cd02bba16a34ac6dda216a04912e5ffd7ee554e9`

These differ from the pre-remediation values recorded in the pinned DQ2 artifact
(`9580afd4...` / `f17a77ee...`) because F-06 remediated `run_ac11_confirmatory.py`,
which is part of the shared dependency closure. DQ2 remains pinned at its
pre-remediation SHA-256; the divergence is the correct fail-closed signal that
DQ2 (DRAFT) requires owner regeneration before confirmatory execution.

## Seed allocation classification

Cleartext seed-allocation constants appear in `code/ac11_release_lock.py`,
`governance/AC11_OWNER_DECISIONS_LOG.md`, and a test. Owner classification is
unresolved. No raw values are reproduced here; no protected seed files or
holdouts were accessed; the original files are preserved unchanged pending
owner classification. See `SEED_ALLOCATION_CLASSIFICATION_OWNER_QUERY.md`.

## Test evidence

Full test suite executed from a clean extraction of this exact candidate in the
target environment (Windows 11 AMD64, CPython 3.12.10, NumPy 2.5.4, SciPy
1.18.1). See `CLEAN_EXTRACTION_REPRODUCTION.md` for the exact command,
counts, exit code, and timestamp.

Three V16-profile tests remain skipped (V16-only contract, not AC-11 coverage).
The three DQ2 hash-consistency tests report expected post-remediation
divergence (see F-03 / F-13 discussion above) and are not regressions.

## Conclusion

All technically remediable findings (F-01, F-04, F-05/F-10, F-06, F-07, F-08,
F-09, F-11, F-12) are corrected and enforced in the production path. F-02
remains an explicit owner-dependent blocker. F-03 membership digest and F-13
historical hash discrepancy are documented as unresolved, not fabricated.
