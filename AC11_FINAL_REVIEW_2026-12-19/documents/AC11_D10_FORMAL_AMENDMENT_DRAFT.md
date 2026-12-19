# Formal Amendment/Addendum Draft to Frozen v1.4.0-AC11

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Draft date:** Sat Dec 05 2026  
**Status:** `DRAFT — NOT APPROVED — NOT EFFECTIVE`  
**Base document:** Frozen v1.4.0-AC11 preregistration (LF-normalized SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`)  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; D9 critic signoff `PENDING`; Layer 3 `NOT AUTHORIZED`; AC-11 PASS `NOT ESTABLISHED`.

---

## 1. Purpose and scope

This document is a **narrow draft amendment/addendum** to frozen v1.4.0-AC11. It addresses only the beta-level common random numbers (CRN) design property identified in the canonical RC2 source code. It does **not** silently rewrite the original frozen document. Every change or addition is explicitly flagged as new material appended to, or clarifying, the frozen text.

**This draft does NOT:**
- Modify `comp_seed`, `derive_dgp_seed`, or any RC2 runner source code.
- Modify frozen preregistration v1.4.0-AC11 itself (the base document remains byte-identical).
- Approve any task manifest or task-set denominator.
- Authorize any confirmatory execution.
- Adopt the amendment merely by preparing it.

**Approval status:** `DRAFT — NOT APPROVED — NOT EFFECTIVE`. Suitable for owner review and later formal approval. Self-approval is not claimed.

---

## 2. Relationship to frozen v1.4.0-AC11

The base preregistration v1.4.0-AC11 remains the operative normative protocol. This draft is an amendment candidate. It becomes effective only if and when the owner formally adopts it through the governed amendment process. Until then, frozen v1.4.0-AC11 governs unchanged.

Element 20 of frozen v1.4.0-AC11 (line 74) defines:

> `comp_seed = (series_seed × 1000003 + dgp_tag × 1000 + method_tag) mod (2^31 − 1)`, independent per (series, DGP, method)

Element 20 has **no beta1 input**. Line 262 defines task identity as the canonical 4-tuple `(dgp_id, kind, beta1_true, method_name)`, which **includes** beta1. The protocol never states whether effect levels share or must not share a seed. Seed reuse across beta is **unspecified** by frozen v1.4.0-AC11 — neither permitted nor prohibited.

---

## 3. Amendment content

### 3.1 Intentional acceptance of data-level seed sharing (new)

**New clause (Amendment A-1):** The owner accepts as **intentional** the seed architecture of canonical RC2 (source SHA-256 `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f`, `D:\ft_userdata\AC11_REVIEW_HANDOFF\02_SOURCE_CODE\run_ac11_confirmatory.py` lines 239–253): `comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0)` **accepts `beta1_true`** via the `btag = int(round(beta1_true × 1000))` offset, so bootstrap seeds are **distinct** across the three effect levels (beta1 = 0.10 → btag 100; 0.20 → btag 200; 0.40 → btag 400). `derive_dgp_seed(base_seed, dgp_tag)` has **no beta input**, so the DGP data seed is **shared** across effect levels — the three effect levels draw noise from the same stream with different `beta1_true` signal. This data-level sharing design is accepted as a documented feature of the RC2 confirmatory design, not as an undocumented defect or silent protocol change. Bootstrap-level common random numbers are **not** present.

**Rationale:** Frozen v1.4.0-AC11 is silent on beta-level seed sharing. Silence is not permission and not prohibition; it is an interpretive gap that must be governed before confirmatory use. This clause codifies the owner's intentional acceptance of CRN.

### 3.2 Explicit dependence of the three positive beta-level task groups (new)

**New clause (Amendment A-2):** The three positive effect levels (beta1 = 0.10, 0.20, 0.40) within each positive `(dgp_id, method_name)` pair are **dependent**, not independent evidence. Dependence arises through:
- the **same DGP data seed** (via `derive_dgp_seed`, no beta input) → shared noise stream; and
- **distinct bootstrap seeds** (via `comp_seed` with `btag` from `beta1_true`) → bootstrap streams are independent per beta level.

The positive DGP wrappers forward the shared `dgp_seed` unchanged to the corresponding negative-DGP generator while passing the distinct `beta1_true` as a signal parameter, so the data are **not identical** and outputs are **not perfectly correlated** — they are dependent through shared data noise.

The three effect levels **must not** be counted as independent statistical units. They **must not** be presented as independent confirmatory evidence. Any multiplicity or inferential claim treating 195 positive task identities (65 pairs × 3 beta levels) as independent is invalid under this amendment.

### 3.3 Interpretation of COMPLETED criteria per cell (clarifying)

**Clarifying clause (Amendment A-3):** COMPLETED criteria in §16 of frozen v1.4.0-AC11 are evaluated **per cell**, where a cell is a `(dgp_id, beta1_true, method_name)` task identity. The per-cell coverage estimand `p̂ = covered / n_rep` with MC standard error `sqrt(p(1−p)/n_rep)` is unaffected by CRN — CRN does not reduce `Var(p̂)` for absolute coverage levels. Per-cell PASS/FAIL (§16 items 1–2) remains valid under CRN.

Section 16 item 3 requires **both** Confirmatory A (seed 555774268) and Confirmatory B (seed 2026112704) computed as **two independent series**. Series-level independence is supported: Series A and Series B use distinct base seeds, cross-series seed disjointness is verified (`|A ∩ B| = 0`), and the seed values are structurally disjoint (cyclic distance margin 551,379,946 vs maximum offset span 19,021).

Beta-level independence **within** a series is **not** required by §16 and **not** established under this amendment. The dependence of the three positive beta levels (A-2) does not violate the series-level independence requirement.

### 3.4 Exact status of Series A and Series B (clarifying)

**Clarifying clause (Amendment A-4):**

| Claim | Status | Basis |
|-------|--------|-------|
| Series A and Series B are independent series at the series level | **SUPPORTED** | Distinct base seeds (555774268 vs 2026112704); cross-series disjointness `|A ∩ B| = 0` verified structurally; `comp_seed` parameterized by series_seed |
| Series A seed is new, fresh, unused | **SUPPORTED** | D6; prereg §2 element 14; prereg §11 seed inventory |
| Series B seed is reserved, unused | **SUPPORTED** | D6; prereg §2 element 14; prereg §11 seed inventory |
| `2026112703` is consumed; re-use prohibited | **SUPPORTED** | D6; prereg §2 element 14; prereg §11 seed inventory |
| The three positive beta levels within a series are independent | **NOT SUPPORTED** | `comp_seed` includes `beta1_true` (btag) → bootstrap seeds distinct; `derive_dgp_seed` has no beta input → DGP data seed shared; dependence via shared DGP data noise |
| 195 positive task identities are independent units | **NOT SUPPORTED** | 195 task identities have up to 195 distinct bootstrap seeds (via `btag`); 65 shared DGP data seeds; dependence via shared data noise, not via a shared bootstrap stream |
| Series A and B independent "merely because they use different base seeds" | **SUPPORTED AT SERIES LEVEL ONLY** | Series-level independence verified; does not extend to beta-level within-series independence |
| Number of independent cross-beta units per series | **INSUFFICIENT EVIDENCE** | Not specified in frozen v1.4.0-AC11; not established by source code; requires verification of actual randomization paths and protocol requirements before any multiplicity use |

**INSUFFICIENT EVIDENCE specification:** The number of statistically independent cross-beta units per series cannot be established from the current evidence. What must be verified: (a) whether any protocol clause or governing document specifies the number of independent units for cross-beta inference; (b) whether the randomization structure (shared data noise + distinct bootstrap streams) can be decomposed into independent sub-streams; (c) whether any multiplicity-control rule is preregistered for cross-beta contrasts. Until verified, no multiplicity denominator may be adopted.

### 3.5 Multiplicity (new)

**New clause (Amendment A-5):** Frozen v1.4.0-AC11 §10 states that the applicability of the multiplicity policy to the AC-11 CI-coverage acceptance family "is not established and is not silently imported." This amendment **does not** establish a multiplicity denominator. Neither 65 nor 195 (nor 148, 278, or any other number) is adopted as a multiplicity denominator for AC-11 CI-coverage acceptance. No multiplicity-control strategy is preregistered or retroactively imported by this amendment. Any multiplicity control for cross-beta contrasts or per-cell coverage requires a separate governed amendment.

### 3.6 Claims supported and not supported by the amended design

| Claim | Supported? | Basis |
|-------|------------|-------|
| Per-cell CI coverage PASS/FAIL valid under CRN | **YES** | Coverage estimand unaffected by CRN; §16 items 1–2 per-cell evaluation |
| Series A and Series B are two independent series | **YES** | Distinct seeds; `|A ∩ B| = 0` verified |
| Three positive beta levels are independent confirmatory evidence | **NO** | Shared DGP data noise (distinct bootstrap streams via `btag`) → dependence (A-2) |
| 195 positive tasks are independent for multiplicity | **NO** | Up to 195 distinct bootstrap seeds; 65 shared DGP data seeds; dependence via shared data noise, not independent units |
| 65 or 195 as multiplicity denominator | **NO** | §10 not established; not silently imported; no retroactive adoption |
| 148 or 278 as multiplicity denominator | **NO** | Same rationale; no preregistered multiplicity rule |
| COMPLETED criteria evaluated per-cell | **YES** | §16 per-cell evaluation; CRN does not affect per-cell coverage |
| Subsampling family requirement met at n=300 | **NO** | §5.2: documented blocker, cannot be met |
| Option B seed derivation changes authorized | **NO** | Not selected; no code changes authorized |

---

## 4. What this amendment does NOT change

- `comp_seed` source code: **unchanged**
- `derive_dgp_seed` source code: **unchanged**
- RC2 runners (`run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`): **unchanged**
- Frozen preregistration v1.4.0-AC11 file: **unchanged** (remains the operative document)
- Task manifest or task-set denominator: **not addressed** (separate owner decision)
- Governance state (STOP, PAUSED, `can_run_confirmatory`, critic signoff): **unchanged**

---

## 5. Approval and effective status

- This document is `DRAFT — NOT APPROVED — NOT EFFECTIVE`.
- It is suitable for owner review and later formal approval.
- It does not self-approve.
- It does not amend frozen v1.4.0-AC11 until formally adopted through the governed amendment process.
- The companion proposed D10 owner decision entry (`AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md`) selects Option A but does not adopt this amendment.

---

## 6. Narrowly scoped provision: AC-P6 × subsampling applicability interpretation

### 6.1 Frozen §3.7's literal scope

Frozen preregistration v1.4.0-AC11 §3.7 (line 125) states the subsampling method row as:

> `subsampling_studentized | Studentized subsampling (b=6) | 90/95/99 | Simple structures only; NOT AC-N6, AC-N8, AC-N12 at n=300`

§3.7 explicitly names **AC-N6, AC-N8, and AC-N12** as DGPs for which subsampling is not valid at n=300. It does **not** mention AC-P6. The literal scope of §3.7 covers AC-N6/N8/N12 only; no provision in frozen v1.4.0-AC11 names AC-P6.

### 6.2 AC-P6's implementation-level delegation to AC-N8

Canonical RC2 `dgp_ac.py` defines:

```python
def dgp_AC_P6_heavy_tails(n, R, beta1=0.20, beta0=0.0, df=5.0, seed=None):
    """AC-P6: Heavy-tailed errors alternative."""
    return dgp_AC_N8_heavy_tails(n, R, beta1=beta1, beta0=beta0, df=df, seed=seed)
```

AC-P6 delegates directly to `dgp_AC_N8_heavy_tails` (heavy-tail, df=5), inheriting AC-N8's heavy-tail DGP structure. The canonical RC2 source map (`DGP_SIZE_VALID_CI` in `run_ac11_confirmatory.py`, lines 491, 500, 509) contains three AC-P6 × `subsampling_studentized` entries at beta1=0.10, 0.20, and 0.40.

### 6.3 Owner's explicit interpretation

The project owner has selected **Option 1** (per `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md`, Interpretation 1) and classifies all three AC-P6 × `subsampling_studentized` entries as:

> `METHOD_INAPPLICABLE`

The owner applies the same subsampling inapplicability that §3.7 establishes for AC-N8 to AC-P6 by structural inheritance (AC-P6 delegates to AC-N8's heavy-tail generator). This extension is an **owner-approved applicability interpretation**, not a verbatim frozen-preregistration clause. Frozen §3.7 explicitly names AC-N6/N8/N12 but not AC-P6; the extension to AC-P6 is reasoned inference from AC-P6's delegation to AC-N8.

This provision **does not rewrite frozen §3.7**. The base document remains byte-identical (LF SHA-256 `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`).

### 6.4 The three affected task identities

| # | Task identity | beta1 | Source line |
|---|---------------|-------|-------------|
| 1 | `AC-P6|positive|beta1=0.1|subsampling_studentized` | 0.10 | `run_ac11_confirmatory.py` line 491 |
| 2 | `AC-P6|positive|beta1=0.2|subsampling_studentized` | 0.20 | `run_ac11_confirmatory.py` line 500 |
| 3 | `AC-P6|positive|beta1=0.4|subsampling_studentized` | 0.40 | `run_ac11_confirmatory.py` line 509 |

No additional exclusions are inferred. Only these three entries are affected.

### 6.5 Exclusion from confirmatory computation and PASS evaluation

The three entries are excluded from confirmatory computation and PASS evaluation under the owner's M-04 interpretation. Working applicable task-set count under M-04: 275 (278 raw − 3 AC-P6 × subsampling), labeled as the applicable task-set count under the owner-approved M-04 interpretation, **pending final manifest approval**. This is **not** an already-approved manifest denominator.

### 6.6 Continued presence in raw inventory and transparent reporting

The three AC-P6 × subsampling identities **remain present in the raw source inventory (278)**. None is deleted, hidden, or erased. Their inapplicability and exclusion must remain transparently documented in reports and audit records. Do not silently delete, hide, or erase these task identities.

### 6.7 Approval status of this provision

This provision is part of the formal amendment draft and remains:

> `DRAFT — NOT APPROVED — NOT EFFECTIVE`

The owner's selection of Option 1 for M-04 does **not** adopt this amendment or this provision. Approval remains pending owner review and formal adoption.

---

## 7. Cross-references

- Proposed D10 owner decision entry: `AC11_D10_PROPOSED_OWNER_DECISION_ENTRY.md`
- AC-P6 × subsampling decision note: `AC11_D10_ACP6_SUBSAMPLING_DECISION_NOTE.md`
- Owner decision implementation package: `AC11_D10_OWNER_DECISION_IMPLEMENTATION_PACKAGE.md`
- Frozen preregistration v1.4.0-AC11: `D:\ft_userdata\tmp_ac11_verify_final_20261202_004626\02_RC2_CANONICAL_BASELINE\preregistration_identity\AC11_PREREGISTRATION_V1_4_0_AC11.md`
- Owner Decisions Log D1–D9: D1–D9 preserved verbatim; no D10 entry exists in the log

---

**End of formal amendment draft.** `DRAFT — NOT APPROVED — NOT EFFECTIVE`. No execution prompt, no Layer 3 authorization, and no governance mutation is created or implied.
