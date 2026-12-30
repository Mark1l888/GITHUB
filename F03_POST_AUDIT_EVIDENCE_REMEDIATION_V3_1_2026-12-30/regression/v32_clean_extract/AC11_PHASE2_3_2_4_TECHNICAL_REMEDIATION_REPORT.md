# AC-11 Phase 2.3.2.4 Technical Remediation Report

## ⚠ HISTORICAL DOCUMENT — SUPERSEDED — NOT AUTHORITATIVE FOR THE CURRENT CANDIDATE

This file is the technical remediation report from the PREVIOUS D9 remediation
cycle (the contract-reconciled candidate whose SHA-256 is
`16e7e7a80119e32cc9dfdc9ed24e5ae706c002d6714873d2b6ff8b0a01e18034`). It is
retained in this package as historical evidence only.

It is NOT authoritative for the current remediation candidate. Several of its
claims describe the prior implementation state and are superseded or
contradicted by the current runner (for example, its M-1 claim that the
production runner passes real result artifacts through `authenticate_result_artifacts`
is contradicted by the current fail-closed, empty-inventory execution path;
its M-6 claim about a "corrected DQ2 pin" references hashes that do not match
the pinned `AC11_DQ2_SUCCESSOR_DRAFT.json` SHA-256
`4511f3b5ec1ebb6b4d4c5f7ea805f09b4e44c66f027d06dbcb9d965aaa2f24f7`).

The current, authoritative technical remediation report for this candidate is
`AC11_TECHNICAL_REMEDIATION_REPORT_2026-12-23.md`. The final, comprehensive
evidence report is `FINAL_REMEDIATION_REPORT.md` (delivered alongside the
candidate package outside the archive).

## Status (historical, reflects the prior cycle)
- D9 remediation for Phase 2.3.2.4 (comprehensive D9 fail remediation).
- Research Status = PAUSED; STOP = ACTIVE; can_run_confirmatory = NOT ALLOW.
- DQ2 successor = DRAFT; release lock = UNSIGNED CANDIDATE; OD-12 delta = UNRESOLVED.
- Global power = NOT DEMONSTRATED/UNRESOLVED; dependence/IID = UNRESOLVED. D9 = PENDING.
- No confirmatory Series A/B execution; no protected seeds/holdouts accessed.

## M-1 — Post-execution runner result integration
`run_ac11_confirmatory.py` now wires `decide_statistical_claim()` through a real
post-execution result adapter (`authenticate_result_artifacts`) that reads
actual persisted artifact bytes, computes their SHA-256 hashes, validates the
complete artifact inventory (no missing/extra/substituted/malformed files),
binds component results and provenance to complete cell/witness/method/
implementation identities, and passes validated records into
`decide_statistical_claim()`. Constant `False`/empty-dict/`None` placeholders
are no longer passed from the production runner.

## M-2 — Fail-closed statistical decision (`gate/experiment_gate.py`)
- Removed the lenient `_full_enforcement` mode; no caller-controlled flag can
  disable cell-universe, witness-universe, family-size, delta, release-lock,
  source-identity or governance checks.
- Removed caller-controlled governance override
  (`can_run_confirmatory_override` / `params["can_run_confirmatory"]`);
  governance is resolved from authoritative provisioned records.
- `alpha` is bound to the Gate's trusted protocol value; a mismatched caller
  alpha BLOCKS.
- Result artifacts are authenticated from actual persisted bytes (caller
  boolean is not authentication); expected inventory is bound at Gate
  construction and never compared against itself.
- Component provenance is mandatory and keyed by the complete identity
  (cell + method + implementation version + implementation source hash),
  not method-name only.
- Exact required component set enforced per witness (Series A/B x {90%,
  95%, 99%}): missing, extra or invalid components BLOCK.

## M-3 — Pre-execution Gate witness validation
The Gate validates the full DQ2 witness roster against the independently
DQ1-derived universe: method identity, eligibility, implementation version,
implementation source hash, E_cell, duplicates, omissions and extras. A count
match is not a membership match; a reduced but self-consistent universe
BLOCKS. Family size = sum(E_cell) = 147.

## M-4/M-5 — Trust architecture
Trust bootstrap is mandatory. The production path requires externally
provisioned trust material (owner trust anchor + signed bootstrap bundle)
and fails closed with `PRODUCTION_TRUST_NOT_PROVISIONED` / 
`BOOTSTRAP_CAPABILITY_NOT_INSTALLED` when it is not provisioned. No owner key,
signed bundle, or signature is fabricated. Real owner-provisioned trust
material remains unprovisioned in this phase (external prerequisite).

## M-6 — Release lock
Stale DQ2 pin corrected: `541bfc08...` -> `986786ae...` (actual
AC11_DQ2_SUCCESSOR_DRAFT.json bytes). Release lock, release manifest, CONFIG,
source manifest and gate/runner identities are mutually consistent and match
actual file bytes. VALID_LOCK.json is a legacy, non-authoritative template
outside the execution path. Release lock remains UNSIGNED.

## M-7 — Implementation identity
Implementation identity documented in `code/prospective_implementation.json`
(stats_ac.py + stats_ac_ci.py, corrected prospective, with frozen v1.4.0
reference). All 147 DQ2 witness records bind to the actual combined
implementation hash; frozen v1.4.0 remains byte-identical. Runtime environment
identity (Python/NumPy/SciPy) is recorded separately from source identity.

## M-8/M-9 — Tests
Empty duplicate `tests/test_execution_context.py` populated with meaningful
post-execution decision tests; pytest collection reliable (no duplicate
basename). Package-layout tests validate the exact supplied ZIP via explicit
`--archive-path` (no reviewer-created sidecar). All reported test counts
reproduced from exact commands.

## Governance
No governance change; no confirmatory execution; no owner approvals fabricated.
