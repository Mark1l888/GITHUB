# AC-11 D10 — 153 versus 148 Reconciliation

**Project:** HYBRID 3.0 — AC-11 CI-coverage forensic audit  
**Reconciliation date:** Fri Dec 04 2026  
**Status:** UNRESOLVED — PRE-EXECUTION BLOCKER  
**Output directory:** `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\`  
**Governance state:** Research Status `PAUSED`; STOP `PRESENT`; `can_run_confirmatory` `NOT ALLOW`; AC-11 PASS `NOT ESTABLISHED`.

---

## 1. Executive summary

The discrepancy between **153 compute cells per series** (Owner Decision D6) and **148 unique DGP × method pairs** (reported by an independent Bash audit) has been investigated from primary evidence.

**Finding 1:** The figure **148 IS independently reproducible** from the canonical RC2 source map (`DGP_SIZE_VALID_CI` in `run_ac11_confirmatory.py` lines 237–550) as the count of unique `(dgp_id, method_name)` pairs ignoring beta/effect:
- 83 pairs from 11 negative DGPs (AC-N1 through AC-N11, beta1=0.0 only)
- 65 pairs from 8 positive DGPs (AC-P1 through AC-P8, same method set across all 3 beta levels)
- **Total: 148**

**Finding 2:** The figure **153 is documented in D6** but its exact derivation **cannot be reconstructed** from any local artifact. D6 states "153 compute cells each" but provides no itemized list, no breakdown, and no derivation table.

**Finding 3:** The two counts are **NOT directly comparable**. They represent different units of analysis and may originate from different source versions:
- 148 = unique DGP × method pairs from v1.4.0 RC2 source map (reproducible)
- 153 = compute cells per series per D6 (derivation undocumented; possibly a v1.3.0 carry-forward)

**Finding 4:** STAGE18 BLK-02 line 346 records "v1.3.0 pins, `2026112703` in serial:126/parallel:153". This is **consistent with** (but does not establish) 153 being a v1.3.0 parallel-execution cell count; it is not a v1.4.0 source-map count. No direct primary evidence establishes that 153 is a v1.3.0 count. D6 may have carried this figure forward without updating it, but the origin remains unverified.

**Conclusion:** The discrepancy remains **UNRESOLVED — PRE-EXECUTION BLOCKER**. It blocks Layer 2 (implementation readiness) because seed-provenance and comp_seed mapping cannot be verified. It does **not** block Layer 1 (task-set approval), which can proceed with the verified 278/275/211/188/64/23/3 task sets.

---

## 2. Source identity verification

All canonical RC2 source files verified byte-identical to pinned commit `fb1ff3a41f49b7eb9f1ecca08c8639d648471d25`:

| File | SHA-256 | Size | EOL |
|------|---------|------|-----|
| `run_ac11_confirmatory.py` | `ddb5e58c782587e4841192a68182e6b87e19c4f616be8e967c8ac7d5543f513f` | 65,320 | LF |
| `run_ac11_confirmatory_parallel.py` | `6B1897858D944DC7D9F534BC7E7F5A41014B428CD28A304F3A473FEC3EDE809D` | 112,375 | LF |
| `ac11_runner_common.py` | `444338FD6741F55C0AC32A1E70DF0683FED795E2A51F1DE775ACAF094B2B1E03` | 50,041 | LF |
| `dev_tasks.py` | `0088CE796F4B4F25E054A6F2A92EE63CFA922B7AAA3405ABDE47EE3DD2E56A47` | 4,386 | LF |
| `dgp_ac.py` | `DD2AA58C279E5A5FB6C7F8C85F8513361A8F642C3D3B473340B47698D0644E82` | 16,036 | LF |

Source file used for reconstruction: `run_ac11_confirmatory.py`, `DGP_SIZE_VALID_CI` at lines 237–550.

---

## 3. Reconstruction of 148 from canonical RC2 source

### Method

Parsed `DGP_SIZE_VALID_CI` dictionary from `run_ac11_confirmatory.py` lines 237–550. Source was not executed — static text parsing only.

### Counts

| Metric | Value |
|--------|-------|
| Raw task identities (DGP × beta × method) | 278 |
| Unique (dgp_id, kind, beta1) keys | 35 |
| Unique DGP identifiers | 19 (11 negative + 8 positive) |
| Unique beta/effect values | 4 (0.0, 0.10, 0.20, 0.40) |
| **Unique DGP × method pairs (ignoring beta)** | **148** |
| Unique DGP × beta × method tuples | 278 |
| Unique method names | 12 |

### Breakdown of 148 unique DGP × method pairs

**Negative DGPs (83 pairs, beta1=0.0 only):**

| DGP | Methods | Count |
|-----|---------|-------|
| AC-N1 | block_bootstrap, stationary_bootstrap, wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 11 |
| AC-N2 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| AC-N3 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| AC-N4 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-N5 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-N6 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, hac_prewhiten | 5 |
| AC-N7 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| AC-N8 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, hac_fixed_lag, hac_andrews | 8 |
| AC-N9 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-N10 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| AC-N11 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews, hac_prewhiten | 8 |
| **Subtotal** | | **83** |

**Positive DGPs (65 pairs, same method set across all 3 beta levels):**

| DGP | Methods | Count |
|-----|---------|-------|
| AC-P1 | block_bootstrap, stationary_bootstrap, wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 11 |
| AC-P2 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| AC-P3 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| AC-P4 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-P5 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-P6 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-P7 | wild_rademacher, wild_mammen, dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_fixed_lag, hac_andrews | 9 |
| AC-P8 | dep_wild_rademacher, dep_wild_mammen, block_wild_rademacher, block_wild_mammen, subsampling, hac_prewhiten | 6 |
| **Subtotal** | | **65** |

**Grand total: 83 + 65 = 148** ✓

### Excluded DGPs

| DGP | Reason |
|-----|--------|
| AC-N12 | All methods SIZE_INVALID or METHOD_INAPPLICABLE (Reading B, D3). Omitted from map. |
| AC-P9 | Regime-switching, descriptive only. Coverage acceptance NOT gated. Omitted from map. |
| AC-P10 | Maps to AC-N12. All methods SIZE_INVALID or METHOD_INAPPLICable. Omitted from map. |

### Supporting files

- `AC11_D10_148_PAIRS.csv` — Complete enumeration of all 148 unique (dgp_id, method_name) pairs
- `AC11_D10_148_PAIRS.json` — Same data in JSON format
- `AC11_D10_35_KEYS.json` — All 35 unique (dgp_id, kind, beta1) source-map keys

---

## 4. Reconstruction of D6's 153 count

### Primary source

**Owner Decisions Log, D6 line 117** (authoritative LF copy, SHA-256 `BA3B96BAB0520D3E0B05D5F5CCFFE9E4487F5CCF2583E8DF795994C41B4E9595`):

> "New Series A seed: **555774268**, generated via OS cryptographic randomness (`secrets.randbelow(2^31 - 2) + 1`), verified collision-free against all known base seeds, with derive_dgp_seed / comp_seed independence verified between Series A and Series B (**153 compute cells each**; cross-series value spaces fully disjoint)."

### Corroborating references

| Source | Location | Quote |
|--------|----------|-------|
| STAGE18 | BLK-02 line 346 | "v1.3.0 pins, `2026112703` in serial:126/parallel:153" |
| STAGE20 | P13 line 89 | "Seed inventory … cross-series independence (**153 cells**)" |
| PART7D | line 54 | "RUNP:153 and RUNS:126" |
| PART7D | line 393 | "origin of the '153 cells' figure" |

### Seed derivation logic (static inspection)

From canonical `run_ac11_confirmatory.py` (`ddb5e58c…`), lines 239–253:

```python
def comp_seed(series_seed, dgp_id, method_name, beta1_true=0.0):
    dtag = DGP_TAGS[dgp_id]
    mtag = METHOD_TAGS.get(method_name, 0)
    btag = int(round(float(beta1_true) * 1000))
    return (int(series_seed) * 1000003 + dtag * 1000 + mtag + btag) % (2**31 - 1)
```

Critical observation: `comp_seed` takes `(series_seed, dgp_id, method_name, beta1_true)` — **beta1 IS a parameter**, included via `btag = int(round(beta1_true × 1000))`. This means:
- AC-P1 at beta1=0.10, 0.20, and 0.40 with method `hac_fixed_lag` produce **distinct** comp_seed values (btag = 100, 200, 400)
- The number of unique comp_seed (computation seed) values per series equals the number of task identities = **278**, not 148 or 153
- 148 is the count of unique `(dgp_id, method_name)` pairs (seed identities), not computation seed values

### What 153 might represent (unverified hypotheses)

| Hypothesis | Evidence | Status |
|------------|----------|--------|
| v1.3.0 parallel-execution cell count | STAGE18: "serial:126/parallel:153" | Plausible but unconfirmed |
| v1.3.0 source map including AC-N12 with 5 methods | 148 + 5 = 153 | Speculative — no v1.3.0 map available locally |
| Different counting unit (execution cells vs. unique pairs) | D6 uses "compute cells" not "DGP×method pairs" | Unconfirmed |
| 153 carried forward from v1.3.0 without update | D6 in v1.4.0 governance references v1.3.0 count | Plausible but unconfirmed |

### Missing artifact

**No 153-item enumeration list exists in any local artifact.** D6 states the count but provides no breakdown, no list of cell identities, and no derivation table. The file `AC11_FINAL_SEED_ALLOCATION.md` and `AC11_SEED_HISTORY.md` are referenced in the preregistration (§11.2) but were not located among targeted locations.

---

## 5. Exact set reconciliation

| Set | Count | Reconstructable? | Source |
|-----|-------|-----------------|--------|
| `D6_153_SET` | 153 | **NO** | D6 line 117 only; no enumeration exists |
| `RC2_148_SET` | 148 | **YES** | `DGP_SIZE_VALID_CI` in `run_ac11_confirmatory.py` lines 237–550 |

### Set difference

**Cannot be computed.** `D6_153_SET` cannot be reconstructed because no itemized list of 153 cells exists in local evidence. Without the exact membership of both sets, no intersection or difference can be determined.

### Transformation between units

If 153 represents unique (dgp_id, method_name) pairs from a different source version (e.g., v1.3.0 that included AC-N12 with 5 methods), then:
- RC2_148_SET (v1.4.0) ⊂ D6_153_SET (v1.3.0, hypothetical)
- Difference: 5 pairs involving AC-N12 (hypothetical)

This transformation is **not supported by evidence** — it is a hypothesis only.

### comp_seed implication

`comp_seed(series_seed, dgp_id, method_name)` produces one seed per (dgp_id, method_name) pair. From the v1.4.0 map, this yields **148 unique comp_seed values per series**, not 153. If D6's 153 is intended to represent comp_seed cells, there is a 5-unit discrepancy that invalidates the seed-independence statement as written.

---

## 6. Seed provenance implications

| Question | Answer |
|----------|--------|
| Is seed derivation tied to DGP × method? | Yes — `comp_seed(series_seed, dgp_id, method_name, beta1_true)` |
| Is beta1 included in seed derivation? | **Yes** — beta1 is included via `btag = int(round(beta1_true × 1000))` |
| Does adding/removing task identities change seed mapping? | Yes — each `(dgp_id, beta1, method_name)` task identity gets a unique comp_seed value |
| Does 153/148 discrepancy invalidate seed-independence statement? | **Yes** — canonical `comp_seed` yields 278 distinct computation seeds per series (via `btag`), while 148 is the count of unique `(dgp_id, method_name)` pairs. The statement "153 compute cells each; cross-series value spaces fully disjoint" cannot be verified as written for 153. |
| Does candidate manifest need new seed mapping? | The manifest identity scheme must distinguish task identities (278), pair identities (148), and computation seeds (278 per series under canonical `comp_seed`). Whether new seeds are needed depends on the owner's manifest decision (M-05); 153 remains unresolved legacy material. |

### Mathematical determinism vs. empirical validation

The comp_seed function is mathematically deterministic (same inputs → same output). However, empirical validation of statistical independence (cross-series value spaces fully disjoint) cannot be confirmed without knowing the exact set of 153 cells.

---

## 7. Impact on D10 layers

| Layer | Affected? | Explanation |
|-------|-----------|-------------|
| **Layer 1 — Protocol and task approval** | NO | Task sets (278/275/211/188/64/23/3) are independently verified from source. 153 vs 148 does not affect these counts. |
| **Layer 2 — Implementation readiness** | YES | Seed-provenance and comp_seed mapping must be described against canonical RC2 (278 task identities, 278 distinct computation seeds via `btag`, 148 unique `(dgp_id, method_name)` pairs). The 153 count cannot be reconstructed; its origin remains unresolved. |
| **Layer 3 — Governance authorization** | NO | Independently blocked by STOP/PAUSED/NOT ALLOW. |

---

## 8. Conclusion

**Status: UNRESOLVED — PRE-EXECUTION BLOCKER**

The 148 count is independently reproducible from the canonical v1.4.0 RC2 source map. The 153 count is documented in D6 but cannot be reconstructed from any local artifact. The two counts represent different units of analysis and may come from different source versions (STAGE18 evidence is consistent with, but does not establish, 153 as a v1.3.0 parallel-execution count).

**Missing artifact:** A 153-item cell enumeration list (or any source map that produced 153). No such artifact exists locally; the v1.3.0 source map is hypothetical only. Without the exact 153 membership, the discrepancy cannot be resolved.

**Recommendation:** The owner should either (a) accept 153 as historical documentation only (unsupported, origin unverified, no artifact) while using the reproducible canonical 148 mapping for RC2 seed provenance, or (b) require production of the 153-cell enumeration before accepting any seed-provenance statement that relies on 153. This blocks Layer 2 implementation readiness but not Layer 1 task-set approval.

---

## 9. Supporting files

| File | Description |
|------|-------------|
| `AC11_D10_148_PAIRS.csv` | Complete enumeration of 148 unique (dgp_id, method_name) pairs |
| `AC11_D10_148_PAIRS.json` | Same data in JSON format |
| `AC11_D10_35_KEYS.json` | All 35 unique (dgp_id, kind, beta1) source-map keys |
| `AC11_D10_153_VS_148_SETS.json` | Set definitions and comparison metadata |
| `AC11_D10_153_VS_148_HASHES.json` | SHA-256 hashes with serialization specification |
| `AC11_D10_TASK_SET_HASHes.json` | Existing task-set hashes (278/275/211/188/64/23/3) |

---

**End of reconciliation.** No execution, no Gate invocation, no source modification, no commit or push occurred.