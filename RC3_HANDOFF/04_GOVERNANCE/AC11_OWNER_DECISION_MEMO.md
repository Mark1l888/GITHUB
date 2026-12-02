# AC-11 Owner Decision Memo — v1.4.1-RC1 (Critic Remediation)

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\docs\`  
**Date:** 2026-11-29  
**Status:** DECISIONS RECORDED — RC1 DRAFT ready for independent re-review  
**Relationship:** Updates AC11_OWNER_DECISIONS_LOG.md (D1–D9) with critic remediation decisions.

---

## Summary of decisions

The independent critic review of RC2 (v1.4.0-AC11) found NOT APPROVED with critical
technical defects. The following decisions have been implemented in v1.4.1-RC1:

---

## Decision D1' — Canonical code: RC1 (v1.4.1-rc1)

**Decision:** Designate `AC11_AUTONOMOUS_RELEASE_v1.4.1-rc1\code\` as the canonical code base for the next independent review.

**Rationale:** RC2 is frozen as a historical artifact. RC1 contains all critic remediation fixes (DEFECT-016 through DEFECT-022). RC2 is preserved read-only and is NOT used as a source of executable code.

**Consequences:** Code manifest hash `517dc9f678671e085392a266bae66c1a3cd34676a1b4aaa5a4ee6b039b5c3569` recorded in `AC11_SOURCE_MANIFEST_SHA256.json`.

---

## Decision D2' — Preregistration: v1.4.1-RC1-DRAFT

**Decision:** v1.4.1-RC1-DRAFT is the proposed preregistration for the next review cycle. It is NOT FROZEN. v1.4.0-AC11 remains FROZEN as a historical artifact.

**Rationale:** The critic review required technical changes that are incompatible with the frozen v1.4.0-AC11 (seed routing, comp_seed beta1, gate integration, HAC validity, provenance). A new DRAFT is required for independent re-review.

**Consequences:** When independently approved, this DRAFT will be FROZEN and SHA-256 recorded. Until then, confirmatory execution remains NOT ELIGIBLE.

---

## Decision D3' — AC-N12 / AC-P10: Reading B (unchanged)

**Decision:** Reading B confirmed. AC-N12/AC-P10 are documented blockers; no CI coverage computed.

**Rationale:** Unchanged from v1.4.0-AC11. No method achieves valid coverage on AC-N12 at n=300.

---

## Decision D4' — Method set: 12 methods (unchanged)

**Decision:** 12-method set confirmed (3 HAC + 9 bootstrap/wild/subsampling).

**Rationale:** Unchanged from v1.4.0-AC11.

---

## Decision D5' — Documented blockers (unchanged)

**Decision:** Subsampling family and AC-N12/AC-P10 documented as genuine blockers.

**Rationale:** Unchanged from v1.4.0-AC11.

---

## Decision D6' — Seed allocation (updated)

**Decision:**
- Series A seed = 555774268 (NEW, fresh, via `secrets` OS crypto)
- Series B seed = 2026112704 (RESERVED, UNUSED)
- 2026112703 = CONSUMED, prohibited

**Rationale:** The critic found that CONFIG still contained the consumed 2026112703. Fixed in RC1. comp_seed now includes beta1_true so positive-control variants get distinct streams. Verified collision-free: 0 collisions across 278 cells per series; Series A vs Series B value spaces fully disjoint.

---

## Decision D7' — SHA-256 (updated)

**Decision:** Code manifest hash `517dc9f6…` recorded in `AC11_SOURCE_MANIFEST_SHA256.json`. Preregistration SHA-256 will be recorded when v1.4.1-RC1-DRAFT is FROZEN.

**Rationale:** The critic found that provenance did not compare against pinned manifest. Fixed: fail-closed `_verify_provenance_against_pinned_manifest()`.

---

## Decision D8' — Confirmatory authorization (conditional, unchanged)

**Decision:** Conditional permission for Series A + Series B, only after ALL governance preconditions including independent critic APPROVED on v1.4.1-RC1.

**Rationale:** Unchanged from D8. The critic remediation does not change the conditional nature.

---

## Decision D9' — Independent critic: PENDING (re-review required)

**Decision:** Independent critic signoff = APPROVED required on v1.4.1-RC1-DRAFT + RC1 code. The previous NOT APPROVED verdict (RC2) must be overturned by a new independent review.

**Rationale:** The critic review found NOT APPROVED. RC1 addresses all raised defects, but requires re-review by an independent critic (not self-approved).

---

## Governance preconditions (all must hold before confirmatory)

| Precondition | Required | Status (v1.4.1-RC1) |
|--------------|----------|---------------------|
| Independent critic signoff = APPROVED (on v1.4.1-RC1) | Yes | PENDING |
| Research Status lifted from PAUSED | Yes | NOT DONE |
| `can_run_confirmatory = ALLOW` | Yes | NOT DONE |
| Preregistration v1.4.1-RC1 FROZEN + SHA-256 recorded | Yes | NOT DONE (DRAFT) |
| Canonical code RC1 designated | Yes | DONE |
| Seed allocation (555774268 A / 2026112704 B) | Yes | DONE |
| Source manifest vs pinned manifest verified | Yes | DONE (code) |

---

*End of owner decision memo. Confirmatory eligibility remains NOT ELIGIBLE.*
