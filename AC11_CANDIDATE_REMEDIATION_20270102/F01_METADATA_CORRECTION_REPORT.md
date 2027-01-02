# HYBRID AC-11 — F-01 Metadata Correction Report (P-01 / P-02 / P-03)

**Document class:** metadata correction (additive, non-rewriting)
**Date:** 2027-01-02
**Repository:** https://github.com/Mark1l888/GITHUB
**Related F-01 candidate:** `AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_*` (accepted, frozen, preserved read-only)
**Related closure report:** `AC11_F01_RUNTIME_EVIDENCE_CLOSURE_REPORT.md` (historical record, preserved read-only)

## Purpose

This is the **final metadata correction report** referenced by the F-01 closure
documentation. It corrects the known documentation defects P-01, P-02 and P-03
in a controlled, additive way:

- it does NOT modify, rewrite, or republish any historical F-01 file;
- it does NOT pretend old evidence was generated under a newer commit;
- it retains historical provenance and explicitly distinguishes the original
  V2 candidate, the integrity correction, the audit remediation, the runtime
  evidence closure, this metadata correction, the independent technical
  approval, and subsequent integration/reconciliation work.

It resolves P-01 by being the referenced "final metadata correction report"
that was previously missing.

## Provenance distinction (retained)

| Stage | Identity | Status |
|-------|----------|--------|
| Original V2 candidate | `AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_*` | Accepted, frozen, preserved |
| Integrity correction | F-01 remediation cycle (V2) | Complete |
| Audit remediation | Targeted AUD-08/AUD-11 audit (commit `20fa8437`) | Complete (read-only audit) |
| Runtime evidence closure | `AC11_F01_RUNTIME_EVIDENCE_CLOSURE_REPORT.md` | Historical record, preserved |
| **Metadata correction** | **this document** | **New — resolves P-01/P-02/P-03 factually** |
| Independent technical approval | Verdict B (APPROVE WITH LIMITED NON-BLOCKING DOCUMENTATION NOTES) | Recorded, not re-opened |
| Subsequent integration/reconciliation | AC-11 comprehensive remediation (this program) | In progress; candidate-only, not canonical |

F-01 technical closure is **not** canonical adoption and **not** confirmatory
authorization.

---

## P-01 — missing referenced final metadata correction report

**Defect:** F-01 closure documentation references a "final metadata correction
report" that did not exist, so the reference was dangling.

**Correction:** This document IS that final metadata correction report. It is
published as part of the AC-11 comprehensive remediation candidate package and
cross-referenced from the master report
`AC11_COMPREHENSIVE_REMEDIATION_AND_RECONCILIATION_REPORT.md`. No historical
F-01 file was edited to insert this reference.

---

## P-02 — encoding claim and payload-count / digest inconsistencies

**Defect (as reported):** The closure report states "All 15 package documents
verified as valid UTF-8," while two evidence logs are UTF-16 LE with BOM; the
payload-count and historical-digest descriptions were also described as
inconsistent.

**Correction (fact-based, verified against actual bytes):**

The F-01 V2 candidate package (`AC11_F01_HAC_FINITE_CI_REMEDIATION_CANDIDATE_V2_2027-01-01/`
as tracked in the repository) contains 15 payload files. Encoding inspection of
actual working-tree bytes shows:

| File | Encoding (actual bytes) |
|------|-------------------------|
| `evidence/runtime_run_package_cwd.txt` | **UTF-16 LE with BOM** |
| `evidence/runtime_run_external_cwd.txt` | **UTF-16 LE with BOM** |
| All other 13 payload files | no BOM (UTF-8 / ASCII compatible) |

Therefore the blanket claim "all 15 documents are valid UTF-8" is **inaccurate**:
two evidence logs are UTF-16 LE with BOM and must be described as such. The
payload count itself (15 files) is consistent with the tracked package; the
inconsistency was exclusively the encoding claim (and any historical digest
descriptions that assumed UTF-8 byte semantics for the UTF-16 logs).

**Consequence for hashing:** SHA-256 / git blob identity computed on the UTF-16
evidence-log bytes is byte-representation-specific. A manifest that lists these
files must record encoding and must not describe them as UTF-8. Any comparison
that normalizes line endings or re-encodes to UTF-8 before hashing is NOT byte
identity and must not be labeled as such.

**No historical file was edited:** the closure report remains the historical
record. This correction document states the accurate encoding facts.

---

## P-03 — duplicated README sentence and incomplete latest-branch provenance

**Defect (as reported):** a duplicated sentence in the README and incomplete
latest-branch provenance.

**Correction (fact-based):**

In `.../README.md` (V2 package), the sentence

> "The implementation-origin V2 branch is preserved explicitly as provenance
> and is not relabelled or removed."

appears **twice** (verified by line-level duplicate scan: 2 occurrences). This is
the duplicated sentence; one occurrence should be removed.

Latest-branch provenance: the README's publication section references a prior
candidate branch (`ac11-f01-hac-finite-ci-candidate-20270101`) while later
branches (`ac11-f01-hac-finite-ci-runtime-evidence-closure-20270102`, and the
targeted-audit branch `ac11-post-f01-aud08-rc2-rc3-targeted-audit-20270102`)
are not reflected. Provenance should list the complete branch sequence so the
"latest branch" is unambiguous.

**No historical file was edited:** the duplication and provenance gap are
documented here factually; the README remains the historical record.

---

## How consumers should use this

- Treat this document as the authoritative correction record for P-01/P-02/P-03.
- When citing the F-01 package, reference this correction alongside the
  historical closure report so encoding and provenance are interpreted correctly.
- Do not treat this document as an F-01 algorithmic change: the F-01
  implementation (candidate/stats_ac.py, candidate/stats_ac_ci.py,
  tests/test_f01_hac_finite_ci.py) is unchanged and remains accepted.

## Governance

This documentation correction does not alter any governance flag
(STOP, Research Status, can_run_confirmatory, owner approval, D9 status,
VALID_LOCK, F-M02 V4) and does not authorize confirmatory execution.
