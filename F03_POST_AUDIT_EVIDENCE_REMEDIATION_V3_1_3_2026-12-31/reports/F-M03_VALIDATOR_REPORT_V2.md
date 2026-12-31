# F-M03 Evidence Pipeline Validator Report (V2)

## Overview

This document reports on the F-M03 remediation: the evidence pipeline validator
no longer accepts fabricated records. The previous validator (`validate_records.py`)
accepted fabricated records as `VALID_KILL` (arbitrary stdout containing
`ValueError: boom`, fake mutant/patch SHAs, empty stdout with rc=1, arbitrary
command and test node ID, mutant hash equal to source hash, pytest rc=2 usage
error). The V2 validator independently recomputes and compares every hash,
parses structured JUnit XML, and rejects all invalid cases.

## Pipeline components

| Component | Path | Purpose |
|-----------|------|---------|
| Execution record capture | `evidence_pipeline/capture_execution.py` | Runs pytest per baseline/mutant/neutral control, captures complete process results, computes actual hashes, captures full provenance, preserves JUnit XML |
| CSV generator | `evidence_pipeline/generate_csv.py` | Consumes execution records, derives classifications via deterministic VALID_KILL rules (§4.1) |
| Independent validator | `evidence_pipeline/validate_records.py` | Independently verifies every record against the actual filesystem; rejects fabricated records |
| Execution records | `execution_records/*.json` | 27 machine-readable JSON records with independently verified record hashes |
| Records manifest | `execution_records/_records_manifest.json` | Enumerates all records with paths, sizes, and hashes |
| Generated CSV | `generated_evidence/F03_MUTATION_EVIDENCE_REGENERATED.csv` | Deterministic CSV derived from execution records |
| Adversarial test suite | `adversarial_tests/test_validator_rejection.py` | 22 tests proving the validator rejects fabricated cases |

## Key design requirements satisfied (§4.1–§4.4)

- **No hard-coded mutant hashes.** Every hash (baseline source, mutated source,
  patch, dependency manifest, execution record) is computed from the actual file
  present in the execution workspace.
- **Record hash canonicalization.** `record_sha256` = SHA-256 of the canonical
  record JSON with the `record_sha256` field removed
  (`sort_keys=True, separators=(",", ":"), ensure_ascii=False`). Computed and
  persisted at write time; independently recomputed and compared when reading.
- **Execution provenance.** Captured from the executing process: Python
  implementation/version, pytest version, dependency versions, OS/build,
  executable path, working directory, command arguments, UTC start/end
  timestamps, process return code, collected node ID, actual test outcome.
- **JUnit XML.** pytest run with `--junitxml`; structured failure evidence
  parsed and retained (pytest writes failures to stdout, not stderr).
- **Neutral-control semantics.** All neutral-control attempts must pass; a
  failed attempt is NOT masked by a later passing attempt. All 56 records
  (27 canonical + 29 extra) are reconciled; none silently discarded.
- **No hard-coded paths.** Paths are workspace-relative
  (`F03_WORKSPACE_ROOT`) or derived; package is verifiable after extraction to
  an unrelated directory.
- **No hard-coded environment versions.** Python/pytest/cryptography/OS captured
  from the executing process.

## VALID_KILL requirements (§4.1), all verified

A mutant record is `VALID_KILL` only when ALL hold:
1. Exact expected test node collected and executed.
2. Process return code is exactly `1` (rc=2 usage errors rejected).
3. Not a pytest invocation / collection / import / dependency-graph /
   environment failure.
4. Failure attributable to the intended behavioural assertion.
5. Failure message / JUnit failure evidence matches the expected target-specific
   failure signature.
6. Test output and JUnit evidence present and non-empty.
7. Baseline execution passed.
8. Neutral control passed (all attempts).
9. Actual mutated source bytes and patch bytes independently hashed and match
   the record.
10. Dependency manifest corresponds to the exact disposable mutated source tree.

Generic `returncode != 0` is NOT accepted as a kill. Empty output rejected.
Missing/unknown node ID rejected. Mutant whose source hash equals baseline
source hash rejected.

## Adversarial test results (22/22 PASS)

The adversarial suite `adversarial_tests/test_validator_rejection.py` proves the
validator rejects each fabricated case for the correct reason:

| # | Adversarial case | Result |
|---|------------------|--------|
| 1 | Fake stdout signature (`ValueError: boom`, no `BootstrapTrustError`) | REJECTED |
| 2 | Wrong node ID | REJECTED |
| 3 | Missing node ID | REJECTED |
| 4 | Arbitrary command | REJECTED |
| 5 | Empty stdout and stderr | REJECTED |
| 6 | pytest return code 2 (usage error) | REJECTED |
| 7 | Dependency-graph failure | REJECTED (infrastructure, not behavioural) |
| 8 | Missing JUnit XML | REJECTED |
| 9 | Fabricated mutant hash | REJECTED |
| 10 | Fabricated patch hash | REJECTED |
| 11 | Source hash equal to mutant hash | REJECTED |
| 12 | Corrupted record hash | REJECTED |
| 13 | Missing record hash | REJECTED |
| 14 | Corrupted records manifest | REJECTED |
| 15 | Omitted execution record | REJECTED |
| 16 | Duplicate execution record | REJECTED |
| 17 | Altered dependency manifest | REJECTED |
| 18 | Neutral-control failure hidden by passing attempt | REJECTED (anti-masking) |
| 19 | Baseline failure | REJECTED |
| 20 | Mutant test that passes | REJECTED |
| 21 | Wrong expected failure signature | REJECTED |
| 22 | Sanity: valid record accepted | ACCEPTED as VALID_KILL |

All rejection reasons are specific and correct (no generic `returncode != 0`
acceptance). Test output and the exact test inventory are preserved in
`adversarial_tests/test_validator_rejection.py`.

## Validation of the captured records

Running the validator against the 27 captured records:

| Result | Count |
|--------|-------|
| VALID_KILL | 7 (P-01, P-02, P-03, P-04, P-05, P-06, P-11) |
| NOT_A_KILL | 20 (baselines, neutral controls, P-07 ×2 variants) |
| ERROR | 0 |
| All record hashes independently verified | YES |
| Omitted / unlisted / duplicate records | NONE |

P-07 variants are `NOT_A_KILL` (rc=0) because the pre-existing import-shadowing
guard masks the launcher-check disablement (see F-M04 report). This is an
honest, evidence-based result — not a fabricated kill.
