# HYBRID AC-11 — Remaining Blockers (AC11_REMAINING_BLOCKERS.md)

**Program:** AC-11 Comprehensive Remediation and Reconciliation
**Date:** 2027-01-02

## Overall verdict (per Section 22 of the assignment)

**A. TECHNICAL REMEDIATION COMPLETE — OWNER DECISIONS PENDING**

All independently remediable material defects in scope (AUD-08, AUD-09, AUD-10)
are fixed and tested in the non-canonical candidate tree. Remaining blockers
are exclusively owner-authority or policy decisions; none are technical defects
that OpenCode can resolve without inventing policy.

---

## Blocker B-1 — AUD-11 canonical source-tree authority ambiguous

**Why unresolved:** D1 designated RC2 `code/` (manifest 28913cf6, 8 modules), but
D1' later designates RC1 (v1.4.1-rc1) and RC3 drafts claim canonical status. The
scope of D1 (folder vs. specific file identities) and whether D1' supersedes D1
are not established by the available evidence.

**What is missing:** Owner confirmation of (a) whether D1 remains in force or is
superseded, and (b) the exact scope of the designation.

**Technical or owner-dependent:** Owner-dependent.

**Exact next action:** Owner decides RC2 / RC3 / reconciled tree / defer
(AC11_OWNER_DECISION_REQUIRED.md Decision 1).

**Blocks integration into canonical tree:** YES — `02_SOURCE_CODE/` and the RC2
canonical tree are intentionally UNMODIFIED.

**Blocks future confirmatory authorization:** YES (canonical target must be
established before integration).

---

## Blocker B-2 — F-02 invalid-fraction threshold not specified

**Why unresolved:** `quality_validate_results` accepts `stop_invalid_fraction_max`
but never uses it (dead parameter). No threshold is computed or applied. The
preregistration's >50% NaN stop condition is distinct from an invalid-CI
fraction threshold.

**What is missing:** Owner specification or explicit waiver of an invalid-CI
fraction threshold and its denominator definition.

**Technical or owner-dependent:** Owner-dependent (OpenCode must not invent a
threshold).

**Exact next action:** Owner specifies or waives the threshold (Decision 4).

**Blocks integration:** No.

**Blocks future confirmatory authorization:** YES (quality-gating threshold is
part of confirmatory criteria).

---

## Blocker B-3 — F-03 multiplicity procedure and family size unresolved

**Why unresolved:** `multiplicity_method = "none"` in both runners; family size
not frozen; `family_size=633` not supported by an approved authority.

**What is missing:** Owner confirmation of the multiplicity procedure and family
size (or explicit confirmation of "none").

**Technical or owner-dependent:** Owner-dependent.

**Exact next action:** Owner confirms multiplicity policy (Decision 2).

**Blocks integration:** No.

**Blocks future confirmatory authorization:** YES.

---

## Blocker B-4 — F-04 global power / delta policy unresolved

**Why unresolved:** `expected_power = 0.80` is a design target, not validated
achieved power; no power calculation is executed by the current system.

**What is missing:** Owner confirmation that expected_power is treated as target
only, and the global power/delta policy.

**Technical or owner-dependent:** Owner-dependent.

**Exact next action:** Owner confirms power/delta policy (Decision 3).

**Blocks integration:** No.

**Blocks future confirmatory authorization:** Yes, if power claims are part of
confirmatory criteria.

---

## Blocker B-5 — D9 formal owner-log status PENDING

**Why unresolved:** D9 formal owner-log status = PENDING; D10–D12 were proposals,
not approvals; Addendum REV2 vs owner log conflicts; F-M02 V4 = PENDING.

**What is missing:** Owner reconciliation of D1–D9 with D1'–D9' and REV2; D9
acceptance; F-M02 V4 acceptance.

**Technical or owner-dependent:** Owner-dependent.

**Exact next action:** Owner reconciles decision history and accepts D9 / F-M02 V4
(Decisions 6–7).

**Blocks integration:** No.

**Blocks future confirmatory authorization:** YES.

---

## Blocker B-6 — Governance flags unchanged (by design)

**Why unresolved:** STOP = ACTIVE; Research Status = PAUSED;
can_run_confirmatory = NOT ALLOW; owner approval = false; VALID_LOCK = NOT
PROVISIONED; F-M02 V4 = PENDING.

**What is missing:** None — these must remain unchanged unless the owner
authorizes a separate governance task. OpenCode does not change them.

**Blocks future confirmatory authorization:** YES (all are confirmatory
prerequisites).

---

## Not blockers (intentionally)

- Canonical trees unmodified: this is a deliberate safety choice under AUD-11
  ambiguity, not a defect. Remediation lives in the explicitly non-canonical
  candidate branch `AC11_CANDIDATE_REMEDIATION_20270102/`.
- F-01: preserved (accepted verdict B); not re-opened.
- AUD-08/AUD-09/AUD-10: fixed in candidate; their test cases all pass. Full
  suite: 53 collected, 52 passed, 1 failed, exit code 1 (the single failure is
  the environment-dependent F-05 gate import-identity test; NOT claimed as a
  pass — see test_execution_53_out.utf8.txt).
- Python interpreter: available via the Windows `py` launcher (Python 3.12.10,
  pytest 9.2.0, numpy 2.5.5, scipy 1.18.1); the broken project `.venv` and
  AppData `python3.exe` were not used or repaired.
