# AC-11 frozen artifacts - read-only data / provenance audit (DATA_AUDIT.md)

Scope: READ-ONLY audit of frozen AC-11 Stage-8 V2 artifacts and frozen Validation A/B primary statistical evidence. No runner, confirmatory main, coverage experiment, or RNG-based computation was executed. No confirmatory seeds were probed. No frozen artifact was modified. The only deliverable written is this report.

Status labels used: VERIFIED (read directly from a primary artifact), REPORTED (stated in a manifest/narrative but not independently recomputed), INFERRED (logical consequence of read code), UNKNOWN, BLOCKED.

Primary sources:
- `D:\ft_userdata\GITHUB\AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19\corrected_candidate\ac11_inventory.py` (DGP_SIZE_VALID_CI, METHOD_TAGS)
- `...\corrected_candidate\ac11_common.py` (task_disposition, canonical_task_manifest_semantic_hash, validate_manifest_records, population_summary)
- `...\corrected_candidate\dgp_ac.py` (dgp_AC_N11_dependent_hypotheses)
- `...\manifests\candidate_task_manifest.json` (proposed dispositions/counts)
- `D:\ft_userdata\GITHUB\AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\` and `...\validation_B\` (dgp_*.json primary evidence)

## 1. ELIGIBILITY CROSSWALK

DGP_SIZE_VALID_CI parsed by AST without execution: 38 (dgp_id, kind, beta1_true) keys, 278 total (key, method) entries - matches the raw inventory size of 278 (VERIFIED).

Method-name bridge (the eligibility dict uses `*_studentized` names while validation JSONs use shorter names). VERIFIED: every bridge target exists in all validation DGP JSONs.

| DGP_SIZE_VALID_CI method | Validation JSON `methods` key |
|---|---|
| `block_bootstrap_studentized` | `block_bootstrap` |
| `stationary_bootstrap_studentized` | `stationary_bootstrap` |
| `wild_bootstrap_studentized_rademacher` | `wild_bootstrap_rademacher` |
| `wild_bootstrap_studentized_mammen` | `wild_bootstrap_mammen` |
| `dependent_wild_bootstrap_studentized_rademacher` | `dependent_wild_bootstrap_rademacher` |
| `dependent_wild_bootstrap_studentized_mammen` | `dependent_wild_bootstrap_mammen` |
| `block_wild_bootstrap_studentized_rademacher` | `block_wild_bootstrap_rademacher` |
| `block_wild_bootstrap_studentized_mammen` | `block_wild_bootstrap_mammen` |
| `subsampling_studentized` | `subsampling_regression` |
| `hac_fixed_lag` | `hac_fixed_lag` |
| `hac_andrews` | `hac_andrews` |
| `hac_prewhiten` | `hac_prewhiten` |

Field semantics (VERIFIED by reading the JSON records): `rate` = rejects/denominator. `primary_mc_ci` = [0.045728279035330145, 0.05427172096466986], the Monte Carlo band for nominal size 0.05 (alpha=0.05). For NEGATIVE controls (beta1_true=0) `rate` is a rejection rate under the imposed null and `pass_primary` is consistent with `rate` lying inside `primary_mc_ci`; `size_valid`/`size_distorted` derive from that same size test. For POSITIVE controls `rate` equals the `power` field (rejection under the alternative) and `pass_primary` is a combined criterion: it requires `size_valid=true` AND power >= `min_power` = 0.8 (e.g. AC-P4 beta=0.1 `hac_fixed_lag`: rate=power=0.3944, size_valid=true, pass_primary=false; AC-P1 beta=0.2 `hac_fixed_lag`: rate=power=0.933, size_valid=false, pass_primary=false; AC-P1 beta=0.2 `block_bootstrap`: rate=power=0.931, size_valid=true, pass_primary=true). The separate `ci_coverage` block records CI coverage. Frozen size band lower/upper below = `methods[vm].primary_mc_ci` (A value; B identical where present). Consequently the AC-N1 finding (a negative control) is an unambiguous size-band failure, while positive-control `pass_primary=false` rows mix low-power and size-invalid causes.

Full crosswalk (278 rows). `included_in_DGP_SIZE_VALID_CI` is TRUE by construction because rows are generated from that dict. `mismatch_flag`=TRUE when either series has `pass_primary=false` while the method is still frozen-eligible; `A_vs_B_disagree`=TRUE when `pass_primary` differs between A and B.

| dgp | kind | beta | method | nominal level | band lower | band upper | A rate | A pass_primary | B rate | B pass_primary | size_valid (A) | size_distorted (A) | included_in_DGP_SIZE_VALID_CI | mismatch_flag | A_vs_B_disagree |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AC-N1 | negative | 0.0 | block_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0505 | True | 0.0479 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | stationary_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0504 | True | 0.0476 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0505 | True | 0.0468 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0496 | True | 0.0467 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0505 | True | 0.047 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0496 | True | 0.0467 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.051 | True | 0.0478 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0511 | True | 0.0469 | True | True | False | TRUE | False | False |
| AC-N1 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0207 | False | 0.0191 | False | False | True | TRUE | True | False |
| AC-N1 | negative | 0.0 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0567 | False | 0.0546 | False | False | True | TRUE | True | False |
| AC-N1 | negative | 0.0 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0544 | False | 0.0504 | True | False | True | TRUE | True | True |
| AC-N10 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0404 | False | 0.0421 | False | False | True | TRUE | True | False |
| AC-N10 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0408 | False | 0.0441 | False | False | True | TRUE | True | False |
| AC-N10 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0514 | True | 0.0508 | True | True | False | TRUE | False | False |
| AC-N10 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0511 | True | 0.05 | True | True | False | TRUE | False | False |
| AC-N10 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0219 | False | 0.0233 | False | False | True | TRUE | True | False |
| AC-N10 | negative | 0.0 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0 | False | 0.0 | False | False | True | TRUE | True | False |
| AC-N11 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0492 | True | 0.054 | True | True | False | TRUE | False | False |
| AC-N11 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0483 | True | 0.0535 | True | True | False | TRUE | False | False |
| AC-N11 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0503 | True | 0.0533 | True | True | False | TRUE | False | False |
| AC-N11 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0509 | True | 0.052 | True | True | False | TRUE | False | False |
| AC-N11 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0209 | False | 0.0237 | False | False | True | TRUE | True | False |
| AC-N11 | negative | 0.0 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.052 | True | 0.0571 | False | True | False | TRUE | True | True |
| AC-N11 | negative | 0.0 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0512 | True | 0.0548 | False | True | False | TRUE | True | True |
| AC-N11 | negative | 0.0 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0525 | True | 0.058 | False | True | False | TRUE | True | True |
| AC-N2 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0487 | True | 0.0534 | True | True | False | TRUE | False | False |
| AC-N2 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.048 | True | 0.0528 | True | True | False | TRUE | False | False |
| AC-N2 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0525 | True | 0.0552 | False | True | False | TRUE | True | True |
| AC-N2 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0519 | True | 0.0543 | False | True | False | TRUE | True | True |
| AC-N2 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0237 | False | 0.0227 | False | False | True | TRUE | True | False |
| AC-N2 | negative | 0.0 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0001 | False | 0.0006 | False | False | True | TRUE | True | False |
| AC-N3 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0527 | True | 0.0497 | True | True | False | TRUE | False | False |
| AC-N3 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0527 | True | 0.0493 | True | True | False | TRUE | False | False |
| AC-N3 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0522 | True | 0.0499 | True | True | False | TRUE | False | False |
| AC-N3 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0522 | True | 0.0491 | True | True | False | TRUE | False | False |
| AC-N3 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.024 | False | 0.0261 | False | False | True | TRUE | True | False |
| AC-N3 | negative | 0.0 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0666 | False | 0.0613 | False | False | True | TRUE | True | False |
| AC-N4 | negative | 0.0 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0482 | True | 0.0457 | False | True | False | TRUE | True | True |
| AC-N4 | negative | 0.0 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0479 | True | 0.0472 | True | True | False | TRUE | False | False |
| AC-N4 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0483 | True | 0.0458 | True | True | False | TRUE | False | False |
| AC-N4 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0478 | True | 0.0468 | True | True | False | TRUE | False | False |
| AC-N4 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0504 | True | 0.0487 | True | True | False | TRUE | False | False |
| AC-N4 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0495 | True | 0.0483 | True | True | False | TRUE | False | False |
| AC-N4 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.018 | False | 0.0195 | False | False | True | TRUE | True | False |
| AC-N4 | negative | 0.0 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0533 | True | 0.0515 | True | True | False | TRUE | False | False |
| AC-N4 | negative | 0.0 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0509 | True | 0.0497 | True | True | False | TRUE | False | False |
| AC-N5 | negative | 0.0 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0518 | True | 0.0508 | True | True | False | TRUE | False | False |
| AC-N5 | negative | 0.0 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0507 | True | 0.0508 | True | True | False | TRUE | False | False |
| AC-N5 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0518 | True | 0.0508 | True | True | False | TRUE | False | False |
| AC-N5 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0508 | True | 0.051 | True | True | False | TRUE | False | False |
| AC-N5 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.164 | False | 0.1725 | False | False | True | TRUE | True | False |
| AC-N5 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.1639 | False | 0.1729 | False | False | True | TRUE | True | False |
| AC-N5 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0246 | False | 0.0249 | False | False | True | TRUE | True | False |
| AC-N5 | negative | 0.0 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0604 | False | 0.0604 | False | False | True | TRUE | True | False |
| AC-N5 | negative | 0.0 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0569 | False | 0.0574 | False | False | True | TRUE | True | False |
| AC-N6 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0506 | True | 0.0495 | True | True | False | TRUE | False | False |
| AC-N6 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0501 | True | 0.0491 | True | True | False | TRUE | False | False |
| AC-N6 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.175 | False | 0.1812 | False | False | True | TRUE | True | False |
| AC-N6 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.1752 | False | 0.1818 | False | False | True | TRUE | True | False |
| AC-N6 | negative | 0.0 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0026 | False | 0.0029 | False | False | True | TRUE | True | False |
| AC-N7 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0515 | True | 0.0545 | False | True | False | TRUE | True | True |
| AC-N7 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0514 | True | 0.0542 | True | True | False | TRUE | False | False |
| AC-N7 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0523 | True | 0.0555 | False | True | False | TRUE | True | True |
| AC-N7 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.052 | True | 0.0556 | False | True | False | TRUE | True | True |
| AC-N7 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0263 | False | 0.0302 | False | False | True | TRUE | True | False |
| AC-N7 | negative | 0.0 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.066 | False | 0.0691 | False | False | True | TRUE | True | False |
| AC-N8 | negative | 0.0 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0495 | True | 0.0512 | True | True | False | TRUE | False | False |
| AC-N8 | negative | 0.0 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0495 | True | 0.0499 | True | True | False | TRUE | False | False |
| AC-N8 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0497 | True | 0.0512 | True | True | False | TRUE | False | False |
| AC-N8 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0494 | True | 0.0502 | True | True | False | TRUE | False | False |
| AC-N8 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0506 | True | 0.0494 | True | True | False | TRUE | False | False |
| AC-N8 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.05 | True | 0.049 | True | True | False | TRUE | False | False |
| AC-N8 | negative | 0.0 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0548 | False | 0.0556 | False | False | True | TRUE | True | False |
| AC-N8 | negative | 0.0 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0507 | True | 0.0527 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0505 | True | 0.0495 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0506 | True | 0.0491 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0492 | True | 0.0482 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0488 | True | 0.0481 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.051 | True | 0.0488 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.05 | True | 0.0477 | True | True | False | TRUE | False | False |
| AC-N9 | negative | 0.0 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0223 | False | 0.0226 | False | False | True | TRUE | True | False |
| AC-N9 | negative | 0.0 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0566 | False | 0.0563 | False | False | True | TRUE | True | False |
| AC-N9 | negative | 0.0 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0551 | False | 0.0563 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.1 | block_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4022 | False | 0.4055 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | stationary_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4015 | False | 0.4047 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4004 | False | 0.4043 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3976 | False | 0.4046 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4001 | False | 0.4042 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3979 | False | 0.4049 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4025 | False | 0.4077 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4039 | False | 0.405 | False | True | False | TRUE | True | False |
| AC-P1 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2415 | False | 0.2396 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.1 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4141 | False | 0.419 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.1 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4087 | False | 0.4138 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.2 | block_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.931 | True | 0.9267 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | stationary_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9301 | True | 0.9265 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9297 | True | 0.9238 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9283 | True | 0.9235 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9292 | True | 0.9242 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9282 | True | 0.9235 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9316 | True | 0.926 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.931 | True | 0.9271 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8139 | False | 0.8028 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.2 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.933 | False | 0.9272 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.2 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9327 | False | 0.9274 | True | False | True | TRUE | True | True |
| AC-P1 | positive | 0.4 | block_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | stationary_bootstrap_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P1 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9998 | False | 0.9999 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.4 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P1 | positive | 0.4 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | True | False | True | TRUE | True | True |
| AC-P2 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4069 | False | 0.399 | False | True | False | TRUE | True | False |
| AC-P2 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4055 | False | 0.3988 | False | True | False | TRUE | True | False |
| AC-P2 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4194 | False | 0.4107 | False | True | False | TRUE | True | False |
| AC-P2 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4197 | False | 0.4094 | False | True | False | TRUE | True | False |
| AC-P2 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2401 | False | 0.2343 | False | False | True | TRUE | True | False |
| AC-P2 | positive | 0.1 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.0681 | False | 0.0631 | False | False | True | TRUE | True | False |
| AC-P2 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.925 | True | 0.9235 | True | True | False | TRUE | False | False |
| AC-P2 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9246 | True | 0.9224 | True | True | False | TRUE | False | False |
| AC-P2 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9309 | True | 0.9298 | False | True | False | TRUE | True | True |
| AC-P2 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9311 | True | 0.9285 | False | True | False | TRUE | True | True |
| AC-P2 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7798 | False | 0.7799 | False | False | True | TRUE | True | False |
| AC-P2 | positive | 0.2 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7147 | False | 0.7219 | False | False | True | TRUE | True | False |
| AC-P2 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P2 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P2 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | False | True | False | TRUE | True | True |
| AC-P2 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | False | True | False | TRUE | True | True |
| AC-P2 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9994 | False | 0.9992 | False | False | True | TRUE | True | False |
| AC-P2 | positive | 0.4 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P3 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3774 | False | 0.3799 | False | True | False | TRUE | True | False |
| AC-P3 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3729 | False | 0.3787 | False | True | False | TRUE | True | False |
| AC-P3 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3824 | False | 0.3865 | False | True | False | TRUE | True | False |
| AC-P3 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3821 | False | 0.3864 | False | True | False | TRUE | True | False |
| AC-P3 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2486 | False | 0.2616 | False | False | True | TRUE | True | False |
| AC-P3 | positive | 0.1 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4081 | False | 0.4101 | False | False | True | TRUE | True | False |
| AC-P3 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8944 | True | 0.8901 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8941 | True | 0.8898 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8972 | True | 0.8947 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8973 | True | 0.8948 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8004 | False | 0.7983 | False | False | True | TRUE | True | False |
| AC-P3 | positive | 0.2 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9059 | False | 0.9 | False | False | True | TRUE | True | False |
| AC-P3 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P3 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9991 | False | 0.9996 | False | False | True | TRUE | True | False |
| AC-P3 | positive | 0.4 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9998 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P4 | positive | 0.1 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3783 | False | 0.377 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3775 | False | 0.3762 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3787 | False | 0.3765 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3777 | False | 0.3767 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3823 | False | 0.3781 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.381 | False | 0.3791 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2106 | False | 0.2118 | False | False | True | TRUE | True | False |
| AC-P4 | positive | 0.1 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3944 | False | 0.3936 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.1 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3867 | False | 0.3859 | False | True | False | TRUE | True | False |
| AC-P4 | positive | 0.2 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9019 | True | 0.9042 | False | True | False | TRUE | True | True |
| AC-P4 | positive | 0.2 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9019 | True | 0.9034 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9017 | True | 0.9042 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9019 | True | 0.9031 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9067 | True | 0.9071 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9059 | True | 0.907 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7146 | False | 0.7186 | False | False | True | TRUE | True | False |
| AC-P4 | positive | 0.2 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.907 | True | 0.908 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.2 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9067 | True | 0.9078 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | False | True | False | TRUE | True | True |
| AC-P4 | positive | 0.4 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9957 | False | 0.9962 | False | False | True | TRUE | True | False |
| AC-P4 | positive | 0.4 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P4 | positive | 0.4 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P5 | positive | 0.1 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2535 | False | 0.2516 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.1 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.251 | False | 0.2503 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2536 | False | 0.2523 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2511 | False | 0.2505 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4574 | False | 0.4645 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4568 | False | 0.4629 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.148 | False | 0.1445 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.1 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2645 | False | 0.2719 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.1 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2634 | False | 0.2641 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.2 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7391 | False | 0.7358 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.2 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7366 | False | 0.7346 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7393 | False | 0.7358 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7367 | False | 0.7344 | False | True | False | TRUE | True | False |
| AC-P5 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8789 | False | 0.8869 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8786 | False | 0.886 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.5485 | False | 0.5561 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.2 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7424 | False | 0.7444 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.2 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7418 | False | 0.7395 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.4 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9992 | True | 0.999 | True | True | False | TRUE | False | False |
| AC-P5 | positive | 0.4 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9989 | True | 0.9989 | True | True | False | TRUE | False | False |
| AC-P5 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9992 | True | 0.999 | True | True | False | TRUE | False | False |
| AC-P5 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9989 | True | 0.9989 | True | True | False | TRUE | False | False |
| AC-P5 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9894 | False | 0.9899 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.4 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9987 | False | 0.9988 | False | False | True | TRUE | True | False |
| AC-P5 | positive | 0.4 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9986 | False | 0.9988 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.1 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4179 | False | 0.4259 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.1 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4151 | False | 0.4223 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4176 | False | 0.4258 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.415 | False | 0.4221 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4139 | False | 0.4215 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.413 | False | 0.4194 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.2469 | False | 0.2453 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.1 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4308 | False | 0.4356 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.1 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.4252 | False | 0.433 | False | True | False | TRUE | True | False |
| AC-P6 | positive | 0.2 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9232 | True | 0.9289 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.2 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9213 | True | 0.927 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9229 | True | 0.9292 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9218 | True | 0.9271 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9283 | True | 0.9329 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9272 | True | 0.9321 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.7897 | False | 0.7978 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.2 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9259 | False | 0.9302 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.2 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9252 | True | 0.93 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 0.9999 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 0.9999 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P6 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9985 | False | 0.9991 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.4 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | False | 0.9998 | False | False | True | TRUE | True | False |
| AC-P6 | positive | 0.4 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | True | 0.9999 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.1 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3355 | False | 0.3393 | False | True | False | TRUE | True | False |
| AC-P7 | positive | 0.1 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3351 | False | 0.3372 | False | True | False | TRUE | True | False |
| AC-P7 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.334 | False | 0.3371 | False | True | False | TRUE | True | False |
| AC-P7 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3337 | False | 0.3384 | False | True | False | TRUE | True | False |
| AC-P7 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3433 | False | 0.3437 | False | True | False | TRUE | True | False |
| AC-P7 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3412 | False | 0.3435 | False | True | False | TRUE | True | False |
| AC-P7 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.1899 | False | 0.1863 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.1 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3532 | False | 0.358 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.1 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3509 | False | 0.3558 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.2 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8574 | True | 0.8637 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.2 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8569 | True | 0.8624 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8561 | True | 0.8633 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8559 | True | 0.862 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8666 | True | 0.8712 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8646 | True | 0.8713 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.6734 | False | 0.6798 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.2 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8642 | False | 0.8699 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.2 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.8642 | False | 0.8679 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.4 | wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 0.9999 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.4 | wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 0.9998 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 0.9998 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 0.9998 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 0.9999 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 0.9999 | True | True | False | TRUE | False | False |
| AC-P7 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9978 | False | 0.9978 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.4 | hac_fixed_lag | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 0.9999 | False | False | True | TRUE | True | False |
| AC-P7 | positive | 0.4 | hac_andrews | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 0.9999 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9626 | False | 0.9606 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9632 | False | 0.9617 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9713 | True | 0.9716 | True | True | False | TRUE | False | False |
| AC-P8 | positive | 0.1 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9717 | True | 0.9713 | True | True | False | TRUE | False | False |
| AC-P8 | positive | 0.1 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.78 | False | 0.7751 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.1 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.3084 | False | 0.3066 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P8 | positive | 0.2 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P8 | positive | 0.2 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9971 | False | 0.9957 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.2 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.4 | dependent_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.4 | block_wild_bootstrap_studentized_rademacher | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P8 | positive | 0.4 | block_wild_bootstrap_studentized_mammen | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | True | 1.0 | True | True | False | TRUE | False | False |
| AC-P8 | positive | 0.4 | subsampling_studentized | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 0.9999 | False | 1.0 | False | False | True | TRUE | True | False |
| AC-P8 | positive | 0.4 | hac_prewhiten | 0.05 | 0.045728279035330145 | 0.05427172096466986 | 1.0 | False | 1.0 | False | False | True | TRUE | True | False |

### 1a. AC-N1 `hac_fixed_lag` - independently confirmed

- Source A: `D:\ft_userdata\GITHUB\AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_A\dgp_AC-N1.json` -> `methods.hac_fixed_lag`: rate=0.0567, primary_mc_ci=[0.045728279035330145, 0.05427172096466986], pass_primary=False, size_valid=False, size_distorted=True.
- Source B: `D:\ft_userdata\GITHUB\AC11_PASS_RECOVERY_AUDIT_PACKAGE\C_statistical_evidence\validation_B\dgp_AC-N1.json` -> `methods.hac_fixed_lag`: rate=0.0546, primary_mc_ci=[0.045728279035330145, 0.05427172096466986], pass_primary=False, size_valid=False, size_distorted=True.
- Frozen upper bound = A `primary_mc_ci[1]` = 0.05427172096466986 (task states 0.05427172).
- Verdict: A rate 0.0567 and B rate 0.0546 both exceed the upper bound; A pass_primary=False, B pass_primary=False; method IS present in DGP_SIZE_VALID_CI[('AC-N1','negative',0.0)]. status=VERIFIED.

### 1b. All mismatch rows (either series fails but method frozen-eligible)

Total mismatch rows (including AC-N1 hac_fixed_lag): 153.

Breakdown by kind/beta: negative beta=0.0: 36, positive beta=0.1: 63, positive beta=0.2: 29, positive beta=0.4: 25.

Interpretation: the negative-control mismatches are genuine size-band failures; the positive-control rows are `pass_primary=false` for the combined size/power criterion documented above (many have power-ish rates far outside the size band because `rate`=power for positive DGPs). No re-run was performed; these are recorded field values.

| dgp | beta | method | A rate | A pass | B rate | B pass | band upper |
|---|---|---|---|---|---|---|---|
| AC-N1 | 0.0 | subsampling_studentized | 0.0207 | False | 0.0191 | False | 0.05427172096466986 |
| AC-N1 | 0.0 | hac_fixed_lag | 0.0567 | False | 0.0546 | False | 0.05427172096466986 |
| AC-N1 | 0.0 | hac_andrews | 0.0544 | False | 0.0504 | True | 0.05427172096466986 |
| AC-N10 | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.0404 | False | 0.0421 | False | 0.05427172096466986 |
| AC-N10 | 0.0 | dependent_wild_bootstrap_studentized_mammen | 0.0408 | False | 0.0441 | False | 0.05427172096466986 |
| AC-N10 | 0.0 | subsampling_studentized | 0.0219 | False | 0.0233 | False | 0.05427172096466986 |
| AC-N10 | 0.0 | hac_prewhiten | 0.0 | False | 0.0 | False | 0.05427172096466986 |
| AC-N11 | 0.0 | subsampling_studentized | 0.0209 | False | 0.0237 | False | 0.05427172096466986 |
| AC-N11 | 0.0 | hac_fixed_lag | 0.052 | True | 0.0571 | False | 0.05427172096466986 |
| AC-N11 | 0.0 | hac_andrews | 0.0512 | True | 0.0548 | False | 0.05427172096466986 |
| AC-N11 | 0.0 | hac_prewhiten | 0.0525 | True | 0.058 | False | 0.05427172096466986 |
| AC-N2 | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.0525 | True | 0.0552 | False | 0.05427172096466986 |
| AC-N2 | 0.0 | block_wild_bootstrap_studentized_mammen | 0.0519 | True | 0.0543 | False | 0.05427172096466986 |
| AC-N2 | 0.0 | subsampling_studentized | 0.0237 | False | 0.0227 | False | 0.05427172096466986 |
| AC-N2 | 0.0 | hac_prewhiten | 0.0001 | False | 0.0006 | False | 0.05427172096466986 |
| AC-N3 | 0.0 | subsampling_studentized | 0.024 | False | 0.0261 | False | 0.05427172096466986 |
| AC-N3 | 0.0 | hac_prewhiten | 0.0666 | False | 0.0613 | False | 0.05427172096466986 |
| AC-N4 | 0.0 | wild_bootstrap_studentized_rademacher | 0.0482 | True | 0.0457 | False | 0.05427172096466986 |
| AC-N4 | 0.0 | subsampling_studentized | 0.018 | False | 0.0195 | False | 0.05427172096466986 |
| AC-N5 | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.164 | False | 0.1725 | False | 0.05427172096466986 |
| AC-N5 | 0.0 | block_wild_bootstrap_studentized_mammen | 0.1639 | False | 0.1729 | False | 0.05427172096466986 |
| AC-N5 | 0.0 | subsampling_studentized | 0.0246 | False | 0.0249 | False | 0.05427172096466986 |
| AC-N5 | 0.0 | hac_fixed_lag | 0.0604 | False | 0.0604 | False | 0.05427172096466986 |
| AC-N5 | 0.0 | hac_andrews | 0.0569 | False | 0.0574 | False | 0.05427172096466986 |
| AC-N6 | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.175 | False | 0.1812 | False | 0.05427172096466986 |
| AC-N6 | 0.0 | block_wild_bootstrap_studentized_mammen | 0.1752 | False | 0.1818 | False | 0.05427172096466986 |
| AC-N6 | 0.0 | hac_prewhiten | 0.0026 | False | 0.0029 | False | 0.05427172096466986 |
| AC-N7 | 0.0 | dependent_wild_bootstrap_studentized_rademacher | 0.0515 | True | 0.0545 | False | 0.05427172096466986 |
| AC-N7 | 0.0 | block_wild_bootstrap_studentized_rademacher | 0.0523 | True | 0.0555 | False | 0.05427172096466986 |
| AC-N7 | 0.0 | block_wild_bootstrap_studentized_mammen | 0.052 | True | 0.0556 | False | 0.05427172096466986 |
| AC-N7 | 0.0 | subsampling_studentized | 0.0263 | False | 0.0302 | False | 0.05427172096466986 |
| AC-N7 | 0.0 | hac_prewhiten | 0.066 | False | 0.0691 | False | 0.05427172096466986 |
| AC-N8 | 0.0 | hac_fixed_lag | 0.0548 | False | 0.0556 | False | 0.05427172096466986 |
| AC-N9 | 0.0 | subsampling_studentized | 0.0223 | False | 0.0226 | False | 0.05427172096466986 |
| AC-N9 | 0.0 | hac_fixed_lag | 0.0566 | False | 0.0563 | False | 0.05427172096466986 |
| AC-N9 | 0.0 | hac_andrews | 0.0551 | False | 0.0563 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | block_bootstrap_studentized | 0.4022 | False | 0.4055 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | stationary_bootstrap_studentized | 0.4015 | False | 0.4047 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | wild_bootstrap_studentized_rademacher | 0.4004 | False | 0.4043 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | wild_bootstrap_studentized_mammen | 0.3976 | False | 0.4046 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.4001 | False | 0.4042 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.3979 | False | 0.4049 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.4025 | False | 0.4077 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.4039 | False | 0.405 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | subsampling_studentized | 0.2415 | False | 0.2396 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | hac_fixed_lag | 0.4141 | False | 0.419 | False | 0.05427172096466986 |
| AC-P1 | 0.1 | hac_andrews | 0.4087 | False | 0.4138 | False | 0.05427172096466986 |
| AC-P1 | 0.2 | subsampling_studentized | 0.8139 | False | 0.8028 | False | 0.05427172096466986 |
| AC-P1 | 0.2 | hac_fixed_lag | 0.933 | False | 0.9272 | False | 0.05427172096466986 |
| AC-P1 | 0.2 | hac_andrews | 0.9327 | False | 0.9274 | True | 0.05427172096466986 |
| AC-P1 | 0.4 | subsampling_studentized | 0.9998 | False | 0.9999 | False | 0.05427172096466986 |
| AC-P1 | 0.4 | hac_fixed_lag | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P1 | 0.4 | hac_andrews | 1.0 | False | 1.0 | True | 0.05427172096466986 |
| AC-P2 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.4069 | False | 0.399 | False | 0.05427172096466986 |
| AC-P2 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.4055 | False | 0.3988 | False | 0.05427172096466986 |
| AC-P2 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.4194 | False | 0.4107 | False | 0.05427172096466986 |
| AC-P2 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.4197 | False | 0.4094 | False | 0.05427172096466986 |
| AC-P2 | 0.1 | subsampling_studentized | 0.2401 | False | 0.2343 | False | 0.05427172096466986 |
| AC-P2 | 0.1 | hac_prewhiten | 0.0681 | False | 0.0631 | False | 0.05427172096466986 |
| AC-P2 | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.9309 | True | 0.9298 | False | 0.05427172096466986 |
| AC-P2 | 0.2 | block_wild_bootstrap_studentized_mammen | 0.9311 | True | 0.9285 | False | 0.05427172096466986 |
| AC-P2 | 0.2 | subsampling_studentized | 0.7798 | False | 0.7799 | False | 0.05427172096466986 |
| AC-P2 | 0.2 | hac_prewhiten | 0.7147 | False | 0.7219 | False | 0.05427172096466986 |
| AC-P2 | 0.4 | block_wild_bootstrap_studentized_rademacher | 1.0 | True | 1.0 | False | 0.05427172096466986 |
| AC-P2 | 0.4 | block_wild_bootstrap_studentized_mammen | 1.0 | True | 1.0 | False | 0.05427172096466986 |
| AC-P2 | 0.4 | subsampling_studentized | 0.9994 | False | 0.9992 | False | 0.05427172096466986 |
| AC-P2 | 0.4 | hac_prewhiten | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P3 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.3774 | False | 0.3799 | False | 0.05427172096466986 |
| AC-P3 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.3729 | False | 0.3787 | False | 0.05427172096466986 |
| AC-P3 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.3824 | False | 0.3865 | False | 0.05427172096466986 |
| AC-P3 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.3821 | False | 0.3864 | False | 0.05427172096466986 |
| AC-P3 | 0.1 | subsampling_studentized | 0.2486 | False | 0.2616 | False | 0.05427172096466986 |
| AC-P3 | 0.1 | hac_prewhiten | 0.4081 | False | 0.4101 | False | 0.05427172096466986 |
| AC-P3 | 0.2 | subsampling_studentized | 0.8004 | False | 0.7983 | False | 0.05427172096466986 |
| AC-P3 | 0.2 | hac_prewhiten | 0.9059 | False | 0.9 | False | 0.05427172096466986 |
| AC-P3 | 0.4 | subsampling_studentized | 0.9991 | False | 0.9996 | False | 0.05427172096466986 |
| AC-P3 | 0.4 | hac_prewhiten | 0.9998 | False | 1.0 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | wild_bootstrap_studentized_rademacher | 0.3783 | False | 0.377 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | wild_bootstrap_studentized_mammen | 0.3775 | False | 0.3762 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.3787 | False | 0.3765 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.3777 | False | 0.3767 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.3823 | False | 0.3781 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.381 | False | 0.3791 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | subsampling_studentized | 0.2106 | False | 0.2118 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | hac_fixed_lag | 0.3944 | False | 0.3936 | False | 0.05427172096466986 |
| AC-P4 | 0.1 | hac_andrews | 0.3867 | False | 0.3859 | False | 0.05427172096466986 |
| AC-P4 | 0.2 | wild_bootstrap_studentized_rademacher | 0.9019 | True | 0.9042 | False | 0.05427172096466986 |
| AC-P4 | 0.2 | subsampling_studentized | 0.7146 | False | 0.7186 | False | 0.05427172096466986 |
| AC-P4 | 0.4 | wild_bootstrap_studentized_rademacher | 1.0 | True | 1.0 | False | 0.05427172096466986 |
| AC-P4 | 0.4 | subsampling_studentized | 0.9957 | False | 0.9962 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | wild_bootstrap_studentized_rademacher | 0.2535 | False | 0.2516 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | wild_bootstrap_studentized_mammen | 0.251 | False | 0.2503 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.2536 | False | 0.2523 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.2511 | False | 0.2505 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.4574 | False | 0.4645 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.4568 | False | 0.4629 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | subsampling_studentized | 0.148 | False | 0.1445 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | hac_fixed_lag | 0.2645 | False | 0.2719 | False | 0.05427172096466986 |
| AC-P5 | 0.1 | hac_andrews | 0.2634 | False | 0.2641 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | wild_bootstrap_studentized_rademacher | 0.7391 | False | 0.7358 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | wild_bootstrap_studentized_mammen | 0.7366 | False | 0.7346 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 0.7393 | False | 0.7358 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | dependent_wild_bootstrap_studentized_mammen | 0.7367 | False | 0.7344 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | block_wild_bootstrap_studentized_rademacher | 0.8789 | False | 0.8869 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | block_wild_bootstrap_studentized_mammen | 0.8786 | False | 0.886 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | subsampling_studentized | 0.5485 | False | 0.5561 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | hac_fixed_lag | 0.7424 | False | 0.7444 | False | 0.05427172096466986 |
| AC-P5 | 0.2 | hac_andrews | 0.7418 | False | 0.7395 | False | 0.05427172096466986 |
| AC-P5 | 0.4 | block_wild_bootstrap_studentized_rademacher | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P5 | 0.4 | block_wild_bootstrap_studentized_mammen | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P5 | 0.4 | subsampling_studentized | 0.9894 | False | 0.9899 | False | 0.05427172096466986 |
| AC-P5 | 0.4 | hac_fixed_lag | 0.9987 | False | 0.9988 | False | 0.05427172096466986 |
| AC-P5 | 0.4 | hac_andrews | 0.9986 | False | 0.9988 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | wild_bootstrap_studentized_rademacher | 0.4179 | False | 0.4259 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | wild_bootstrap_studentized_mammen | 0.4151 | False | 0.4223 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.4176 | False | 0.4258 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.415 | False | 0.4221 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.4139 | False | 0.4215 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.413 | False | 0.4194 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | subsampling_studentized | 0.2469 | False | 0.2453 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | hac_fixed_lag | 0.4308 | False | 0.4356 | False | 0.05427172096466986 |
| AC-P6 | 0.1 | hac_andrews | 0.4252 | False | 0.433 | False | 0.05427172096466986 |
| AC-P6 | 0.2 | subsampling_studentized | 0.7897 | False | 0.7978 | False | 0.05427172096466986 |
| AC-P6 | 0.2 | hac_fixed_lag | 0.9259 | False | 0.9302 | False | 0.05427172096466986 |
| AC-P6 | 0.4 | subsampling_studentized | 0.9985 | False | 0.9991 | False | 0.05427172096466986 |
| AC-P6 | 0.4 | hac_fixed_lag | 0.9999 | False | 0.9998 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | wild_bootstrap_studentized_rademacher | 0.3355 | False | 0.3393 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | wild_bootstrap_studentized_mammen | 0.3351 | False | 0.3372 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.334 | False | 0.3371 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.3337 | False | 0.3384 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | block_wild_bootstrap_studentized_rademacher | 0.3433 | False | 0.3437 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | block_wild_bootstrap_studentized_mammen | 0.3412 | False | 0.3435 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | subsampling_studentized | 0.1899 | False | 0.1863 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | hac_fixed_lag | 0.3532 | False | 0.358 | False | 0.05427172096466986 |
| AC-P7 | 0.1 | hac_andrews | 0.3509 | False | 0.3558 | False | 0.05427172096466986 |
| AC-P7 | 0.2 | subsampling_studentized | 0.6734 | False | 0.6798 | False | 0.05427172096466986 |
| AC-P7 | 0.2 | hac_fixed_lag | 0.8642 | False | 0.8699 | False | 0.05427172096466986 |
| AC-P7 | 0.2 | hac_andrews | 0.8642 | False | 0.8679 | False | 0.05427172096466986 |
| AC-P7 | 0.4 | subsampling_studentized | 0.9978 | False | 0.9978 | False | 0.05427172096466986 |
| AC-P7 | 0.4 | hac_fixed_lag | 1.0 | False | 0.9999 | False | 0.05427172096466986 |
| AC-P7 | 0.4 | hac_andrews | 1.0 | False | 0.9999 | False | 0.05427172096466986 |
| AC-P8 | 0.1 | dependent_wild_bootstrap_studentized_rademacher | 0.9626 | False | 0.9606 | False | 0.05427172096466986 |
| AC-P8 | 0.1 | dependent_wild_bootstrap_studentized_mammen | 0.9632 | False | 0.9617 | False | 0.05427172096466986 |
| AC-P8 | 0.1 | subsampling_studentized | 0.78 | False | 0.7751 | False | 0.05427172096466986 |
| AC-P8 | 0.1 | hac_prewhiten | 0.3084 | False | 0.3066 | False | 0.05427172096466986 |
| AC-P8 | 0.2 | dependent_wild_bootstrap_studentized_rademacher | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P8 | 0.2 | dependent_wild_bootstrap_studentized_mammen | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P8 | 0.2 | subsampling_studentized | 0.9971 | False | 0.9957 | False | 0.05427172096466986 |
| AC-P8 | 0.2 | hac_prewhiten | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P8 | 0.4 | dependent_wild_bootstrap_studentized_rademacher | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P8 | 0.4 | dependent_wild_bootstrap_studentized_mammen | 1.0 | False | 1.0 | False | 0.05427172096466986 |
| AC-P8 | 0.4 | subsampling_studentized | 0.9999 | False | 1.0 | False | 0.05427172096466986 |
| AC-P8 | 0.4 | hac_prewhiten | 1.0 | False | 1.0 | False | 0.05427172096466986 |

### 1c. A vs B disagreements on pass_primary

Count: 18.

| dgp | beta | method | A pass | B pass |
|---|---|---|---|---|
| AC-N1 | 0.0 | hac_andrews | False | True |
| AC-N11 | 0.0 | hac_fixed_lag | True | False |
| AC-N11 | 0.0 | hac_andrews | True | False |
| AC-N11 | 0.0 | hac_prewhiten | True | False |
| AC-N2 | 0.0 | block_wild_bootstrap_studentized_rademacher | True | False |
| AC-N2 | 0.0 | block_wild_bootstrap_studentized_mammen | True | False |
| AC-N4 | 0.0 | wild_bootstrap_studentized_rademacher | True | False |
| AC-N7 | 0.0 | dependent_wild_bootstrap_studentized_rademacher | True | False |
| AC-N7 | 0.0 | block_wild_bootstrap_studentized_rademacher | True | False |
| AC-N7 | 0.0 | block_wild_bootstrap_studentized_mammen | True | False |
| AC-P1 | 0.2 | hac_andrews | False | True |
| AC-P1 | 0.4 | hac_andrews | False | True |
| AC-P2 | 0.2 | block_wild_bootstrap_studentized_rademacher | True | False |
| AC-P2 | 0.2 | block_wild_bootstrap_studentized_mammen | True | False |
| AC-P2 | 0.4 | block_wild_bootstrap_studentized_rademacher | True | False |
| AC-P2 | 0.4 | block_wild_bootstrap_studentized_mammen | True | False |
| AC-P4 | 0.2 | wild_bootstrap_studentized_rademacher | True | False |
| AC-P4 | 0.4 | wild_bootstrap_studentized_rademacher | True | False |

size_valid / size_distorted A-vs-B disagreements: 22.

### 1d. Procedure-transfer caveat (eligibility cannot be transferred without justification)

Validation A/B `rate`/`pass_primary`/`size_valid` measure a bootstrap-null-imposed rejection (size) test; the frozen task set is an eligibility set for unrestricted studentized bootstrap-t CI coverage. Passing the imposed-null size test does not by itself establish correct coverage of the unrestricted studentized CI, so transfer requires an explicit justification absent from these primary artifacts (INFERRED from field semantics plus the separate `ci_coverage` block).

This applies to all 278 frozen-eligible entries whose eligibility rests on these size-test fields. It is sharpest where the eligibility name is `*_studentized` but the validation key is not:

- `block_bootstrap_studentized`->`block_bootstrap`; `stationary_bootstrap_studentized`->`stationary_bootstrap`; `wild_bootstrap_studentized_{rademacher,mammen}`->`wild_bootstrap_*`; `dependent_wild_bootstrap_studentized_*`->`dependent_wild_bootstrap_*`; `block_wild_bootstrap_studentized_*`->`block_wild_bootstrap_*`; `subsampling_studentized`->`subsampling_regression`.
- HAC entries (`hac_fixed_lag`, `hac_andrews`, `hac_prewhiten`) share names across artifacts but are still validated only by the rejection test, not the CI procedure. This is a provenance gap, not a proven numerical error (INFERRED).

### 1e. Missing primary evidence

Count: 0.

None: every frozen-eligible (dgp, kind, beta, method) entry has a corresponding Validation A JSON and Validation B JSON with the required method key (VERIFIED).

## 2. DISPOSITION CROSSWALK

Manifest `candidate_task_manifest.json`: `task_count`=278; `disposition_counts`={"APPLICABLE": 188, "BLOCKER_REPORTING": 23, "METHOD_INAPPLICABLE": 3, "REPORT_ONLY": 64} (sum=278). These are PROPOSED values (REPORTED; sum VERIFIED).

Authoritative code (`ac11_common.py`):

- `task_disposition()` (lines 333-352) returns only: METHOD_INAPPLICABLE if identity is in `D10_DISPOSITION` (AC-P6 + subsampling_studentized for beta 0.10/0.20/0.40, lines 320-330); REPORT_ONLY for positive kind with beta1_true == 0.10 (lines 338-345); otherwise PENDING_OWNER_DECISION (lines 346-352). VERIFIED.
- `validate_manifest_records()` (lines 413-450) rejects any disposition outside `DISPOSITION_VALUES` = {METHOD_INAPPLICABLE, REPORT_ONLY, APPLICABLE, PENDING_OWNER_DECISION} and any value differing from `task_disposition()`.
- `population_summary()` (lines 355-402) confirms raw=278, D10-inapplicable=3, report-only=64, owner-pending=211, and execution_eligible/pass_eligible/actual_execution_count = 0 under current blocking. VERIFIED.
- `canonical_task_manifest_semantic_hash()` (lines 474-531) normalizes each record to (dgp_id, kind, beta1_true, method_name) and takes `disp = task_disposition(*ident)['disposition']`; the manifest's own disposition field is explicitly ignored (comment lines 524-525). Hence the semantic hash ignores proposed disposition. VERIFIED.

BLOCKER_REPORTING: the string does not appear anywhere in `ac11_common.py`; it is not in `DISPOSITION_VALUES` and is never returned by `task_disposition()`. A manifest carrying it fails `validate_manifest_records()` with 'unknown disposition' and cannot enter `canonical_task_manifest_hash`. It therefore cannot authorize computation or PASS (VERIFIED by code inspection; consequence INFERRED). It exists only as a proposed label in the candidate manifest.

Positive beta 0.2/0.4: authoritative code treats only beta==0.10 positive as REPORT_ONLY; 0.2 and 0.4 positive fall through to PENDING_OWNER_DECISION. The proposed manifest marks them APPLICABLE (reason cites 'beta1 in {0.0, 0.2, 0.4}'), so these are authoritative-vs-proposed mismatches.

Cross-tab proposed -> authoritative over all 278 manifest tasks:

| proposed disposition | authoritative disposition | count | example (dgp, kind, beta, method) |
|---|---|---|---|
| APPLICABLE | PENDING_OWNER_DECISION | 188 | ('AC-N1', 'negative', '0.00', 'block_bootstrap_studentized') |
| BLOCKER_REPORTING | PENDING_OWNER_DECISION | 23 | ('AC-N1', 'negative', '0.00', 'subsampling_studentized') |
| METHOD_INAPPLICABLE | METHOD_INAPPLICABLE | 3 | ('AC-P6', 'positive', '0.10', 'subsampling_studentized') |
| REPORT_ONLY | REPORT_ONLY | 64 | ('AC-P1', 'positive', '0.10', 'block_bootstrap_studentized') |

Summary: all proposed APPLICABLE (188) and BLOCKER_REPORTING (23) tasks are authoritative PENDING_OWNER_DECISION; proposed METHOD_INAPPLICABLE (3) and REPORT_ONLY (64) agree with authoritative. No task in this manifest is authoritative-APPLICABLE, so none is computation- or PASS-authorized (INFERRED from code + cross-tab).

## 3. N11 SAMPLE SIZE

`dgp_AC_N11_dependent_hypotheses(n, R, beta1, beta0, seed)` in `dgp_ac.py` lines 224-241:

- `x = rng.standard_normal((R, n))` -> n x values per replication (line 232).
- `eps_A`, `eps_B` = two independent error sets, each (R, n) (lines 233-234).
- `y_A`, `y_B` = two y sets (lines 235-236).
- `y = np.concatenate([y_A, y_B], axis=1)` -> shape (R, 2n) (line 237); `X` shape (R, 2n, 2) with x repeated for both blocks (lines 238-240).

With n=300 this yields 600 observations per replication, not 300. Implication: AC-N11 cannot serve as a genuine n=300 CI-coverage acceptance witness. The two blocks are dependent (shared x), so pooling to 2n also conflicts with the single-equation assumption implicit in an n=300 coverage claim; any coverage figure labelled n=300 for N11 would be mislabelled (VERIFIED by source; implication INFERRED).

## 4. EVIDENCE PATHS / FIELD NAMES

- Eligibility: `ac11_inventory.py:40-320` `DGP_SIZE_VALID_CI[(dgp,kind,beta)] = [methods]`.
- Inventory size: `ac11_common.py:294-300` `build_raw_inventory()` docstring 'Raw inventory (278 identities)'.
- Disposition: `ac11_common.py:307-352` constants + `task_disposition()`; `ac11_common.py:474-531` `canonical_task_manifest_semantic_hash()`.
- Proposed counts: `candidate_task_manifest.json` fields `task_count`, `disposition_counts`, per-task `disposition`, `disposition_reason`, `disposition_source`.
- Primary evidence: `validation_A|validation_B/dgp_<ID>[_beta1_<b>].json` fields `methods.<vm>.rate`, `pass_primary`, `primary_mc_ci`, `size_valid`, `size_distorted`, `nominal`, `rejects`, `denominator`.
- N11: `dgp_ac.py:224-241`.

## 5. CONCLUSION

AC-N1 hac_fixed_lag finding confirmed (A rate 0.0567, B rate 0.0546, upper bound 0.05427172096466986, both pass_primary=false, method still frozen-eligible). 153 total mismatch rows. 18 A/B pass disagreements. 0 missing primary-evidence entries. Proposed dispositions are not authoritative for 211 tasks; only D10 METHOD_INAPPLICABLE (3) and positive beta=0.10 REPORT_ONLY (64) are recognized in code. AC-N11 pools 600 observations from n=300. All findings are read-only and reproducible from the listed primary artifacts.
