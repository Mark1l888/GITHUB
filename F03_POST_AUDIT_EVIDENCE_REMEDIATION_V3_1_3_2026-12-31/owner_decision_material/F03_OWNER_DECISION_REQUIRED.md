# F-F03-01 Owner Decision Document (A-10)

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_2026-12-30`
**Date:** 2026-12-30
**Finding:** A-10 — Owner decision document required (V2 was absent this document)
**Status:** OWNER DECISION REQUIRED — NO OPTION SELECTED

## Purpose

This document presents the owner decision options for F-M02 (evidence authority
conflict) and requests that the owner select an option. **This task does NOT
select either option.** F-M02 remains `OWNER DECISION REQUIRED` until the owner
explicitly decides.

## Background

The V3.2 Evidence ZIP contains the historical M-ID CSV (5 UNDETECTED + 3 SKIP)
while its README describes F-F03-01 as "fixed and verified" — an internal
evidence-authority conflict. The corrected P-ID CSV (8 VALID_KILL cases) exists
as supplemental material but is NOT represented as officially authoritative
until the owner decides.

## Option A — Supplemental Authoritative Record

Designate the regenerated P-ID CSV (8 VALID_KILL cases) as a supplemental
authoritative record alongside the historical M-ID CSV.

**Consequences:**
- The historical M-ID CSV remains in the V3.2 Evidence ZIP as historical
  evidence.
- The corrected P-ID CSV is published as a supplemental record with its own
  SHA-256 and provenance.
- Neither CSV is declared the sole authoritative source; both coexist with
  clearly documented provenance.
- F-M02 remains open until the owner designates one CSV as authoritative or
  accepts the dual-record approach.

**Implications for evidence authority:**
- Historical evidence (M-ID CSV) is preserved unchanged.
- Supplemental evidence (P-ID CSV) is additive and does not overwrite
  historical evidence.
- The owner must review both and decide which (if either) is authoritative.

## Option B — New Versioned Evidence Package

Create a new versioned Evidence package that replaces the V3.2 Evidence ZIP
with corrected contents (P-ID CSV instead of M-ID CSV).

**Consequences:**
- The V3.2 Evidence ZIP remains immutable (it is never modified).
- A new versioned Evidence ZIP is created with corrected contents.
- The new package references the V3.2 Evidence ZIP as its predecessor.
- F-M02 remains open until the owner accepts the new package as authoritative.

**Implications for evidence authority:**
- Historical evidence (V3.2 Evidence ZIP with M-ID CSV) is preserved
  unchanged (immutable).
- New evidence (versioned Evidence ZIP with P-ID CSV) is published
  additively.
- The owner must decide whether the new package supersedes the old one.

## Immutable Historical Evidence

The following historical evidence is preserved unchanged and is NOT modified by
this document or by either option:

| Artifact | Identity | Status |
|----------|----------|--------|
| V3.2 Evidence ZIP | SHA-256: `e945e282f80984f9915d1018990aa33a1f80b617017fd20e8d875aee09bf21ff` | Immutable |
| V3.2 Evidence ZIP size | 162,011 bytes | Immutable |
| Historical M-ID CSV | Inside V3.2 Evidence ZIP | Unchanged |
| V3.2 Evidence ZIP README | Inside V3.2 Evidence ZIP | Unchanged |

## Corrected Supplemental P-ID Evidence

The corrected P-ID evidence (8 VALID_KILL cases) is available as supplemental
material:

| Artifact | Identity |
|----------|----------|
| P-ID CSV | `generated_evidence/F03_MUTATION_EVIDENCE_REGENERATED.csv` |
| CSV SHA-256 | Computed at generation time |
| Execution records | `execution_records/` (27 records, base64-binary-safe format) |
| Validator | `evidence_pipeline/validate_records.py` (adversarial-resistant) |

## Decision Requested

The owner must select one of the following:

1. **Option A**: Accept the dual-record approach (M-ID CSV + P-ID CSV coexist).
2. **Option B**: Accept the new versioned Evidence package as authoritative.
3. **Neither**: Leave F-M02 as `OWNER DECISION REQUIRED` indefinitely.

**Do not select either option in this task.** This document only presents
the options for the owner's consideration.

## F-M02 Status

| Field | Value |
|-------|-------|
| F-M02 | OWNER DECISION REQUIRED |
| Selected option | None (not selected by this task) |
| Historical M-ID CSV | Preserved (immutable) |
| Corrected P-ID CSV | Supplemental (not authoritative) |

## Governance Invariants

All governance invariants remain UNCHANGED:

| Invariant | Value |
|-----------|-------|
| STOP | ACTIVE |
| Research Status | PAUSED |
| can_run_confirmatory | NOT ALLOW |
| G-02 | BLOCKED BY OWNER |
| H-09 | BLOCKED BY OWNER |
| owner_approval | false |

No confirmatory research, no protected holdout access, no production trust
provisioning, no deployment, no live trading was performed as part of this
document.
