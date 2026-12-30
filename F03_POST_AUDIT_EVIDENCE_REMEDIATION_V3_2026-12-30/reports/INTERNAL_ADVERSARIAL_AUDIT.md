# Independent Internal Adversarial Audit Report

**Package:** `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_2026-12-30`
**Finding:** A-01 independent adversarial review (internal, OpenCode)
**Date:** 2026-12-30

## Scope

Independent re-examination of the validator (`evidence_pipeline/validate_records.py`)
and the adversarial test suite (`adversarial_tests/test_validator_adversarial_v3.py`,
`adversarial_tests/test_validator_rejection.py`) against the captured execution
records (`execution_records/`, 27 records).

## Method

1. Read the complete validator source (1,221 lines).
2. Ran the validator against the 27 captured execution records from a clean
   environment.
3. Ran all 59 adversarial tests (37 + 22).
4. Independently recomputed every provenance hash (record, source, mutated
   source, patch, dependency manifest, stdout, stderr, JUnit XML) from actual
   file bytes.
5. Verified execution-records manifest vs disk (27/27 match).
6. Verified embedded stdout/stderr/JUnit SHA-256 == actual decoded content
   hash (0 mismatches).
7. Reviewed threat model: record self-hash is a self-consistency check, NOT an
   authenticity anchor; authenticity relies on externally anchored package
   digest (Git commit / ZIP SHA-256).

## Defect Found and Fixed

During this review, a defect was found in `test_validator_rejection.py`:
the `_single_result` helper unpacked `outcome["results"]` as 4-tuples, but the
validator returns a list of dicts. This caused all 22 rejection tests to fail
(contrary to the previously claimed "22/22 PASS"). The helper was corrected to
index by dict key. Additionally, test records now set all required hash fields
(`junit_xml_sha256`, `stdout_sha256`, etc.) so each test exercises the intended
rejection layer rather than failing prematurely on missing hashes.

After the fix: **59/59 adversarial tests pass.**

## Results

| Check | Result |
|---|---|
| Validator exit code | 0 |
| VALID_KILL | 9 (P-01, P-02, P-03, P-04, P-05, P-06, P-11, P-07×2) |
| VALID_BASELINE | 9 |
| VALID_NEUTRAL_CONTROL | 9 |
| NOT_A_KILL | 0 |
| INVALID_EVIDENCE | 0 |
| INFRASTRUCTURE_FAILURE | 0 |
| ERROR | 0 |
| Manifest vs disk consistency | 27/27 match |
| Embedded content hash verification | 0 mismatches |
| Adversarial tests (adversarial_v3) | 37/37 pass |
| Adversarial tests (rejection) | 22/22 pass (after fix) |
| Total adversarial | 59/59 pass |

## Threat Coverage

The validator rejects: forged stdout signatures, wrong/missing node IDs,
arbitrary commands, empty output, pytest rc=2 usage errors, dependency-graph
failures (classified as infrastructure, not behavioural), missing JUnit XML,
fabricated mutant/patch hashes, source hash equal to baseline, corrupted/missing
record hashes, corrupted records manifest, omitted/duplicate records, altered
dependency manifest, masked neutral-control failures, baseline failures, passing
mutants, wrong failure signatures. All for the correct, specific reason.

## Limitation

This is an INTERNAL adversarial review by OpenCode. It does **not** replace an
external D9 audit. D9 remains `NOT VERIFIED`.
