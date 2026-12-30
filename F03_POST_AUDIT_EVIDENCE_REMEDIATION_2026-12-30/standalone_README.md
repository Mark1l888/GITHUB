# F-F03-01 Post-Audit Evidence Remediation

## Workspace
`D:\ft_userdata\F03_POST_AUDIT_EVIDENCE_REMEDIATION_2026-12-29\`

## Purpose

This package remediates the evidence-generation, patch-usability, evidence-authority,
and P-07 documentation/control deficiencies identified by the independent adversarial
audit of the F-F03-01 mutation remediation (AC-11 V7 / V3.2), while preserving all
original artifacts and the independently confirmed mutation results.

## Independent Audit Verdict

**VERIFIED WITH LIMITATIONS** - All eight original mutation IDs independently
reproduced: P-01, P-02, P-03, P-04, P-05, P-06, P-07, P-11.

## Deliverables

### Reports (`reports/`)

| File | Description |
|------|-------------|
| `F-F03-01_POST_AUDIT_EVIDENCE_REMEDIATION_REPORT.md` | Main report with status matrix |
| `F-M01_CANONICAL_PATCH_VERIFICATION.md` | Canonical patch verification (F-M01) |
| `F-M03_EVIDENCE_PIPELINE_VERIFICATION.md` | Evidence pipeline verification (F-M03) |
| `F-M04_P07_VARIANT_EVIDENCE.md` | P-07 variant evidence (F-M04) |
| `F03_OFFICIAL_EVIDENCE_AUTHORITY_RECONCILIATION.md` | Evidence authority reconciliation (F-M02) |

### Owner Decision Material (`owner_decision_material/`)

| File | Description |
|------|-------------|
| `F03_OWNER_DECISION_REQUIRED.md` | Two owner-decision options (Option A / Option B) |

### Canonical Patches (`canonical_patches/`)

| File | SHA-256 | Applies Cleanly | Mutated Hash Matches |
|------|---------|-----------------|---------------------|
| P-01.patch | ... | Yes | Yes |
| P-02.patch | ... | Yes | Yes |
| P-03.patch | ... | Yes | Yes |
| P-04.patch | ... | Yes | Yes |
| P-05.patch | ... | Yes | Yes |
| P-06.patch | ... | Yes | Yes |
| P-07.patch | ... | Yes | Yes |
| P-11.patch | ... | Yes | Yes |

All eight patches apply using standard `git apply` and produce mutated source
SHA-256 values matching the independently confirmed values.

### Execution Records (`execution_records/`)

27 machine-readable JSON records:
- 9 baseline (8 P-IDs + P-07 python + P-07 ps)
- 9 mutant (8 P-IDs + P-07 python + P-07 ps)
- 9 neutral control (8 P-IDs + P-07 python + P-07 ps)

Each record captures: run ID, P-ID, variant, test node ID, command, working
directory, executable path, runtime version, dependency versions, UTC timestamp,
source SHA-256, mutant SHA-256, patch SHA-256, dependency manifest SHA-256,
stdout, stderr, actual process return code, collection status, test outcome.

### Generated Evidence (`generated_evidence/`)

| File | SHA-256 |
|------|---------|
| `F03_MUTATION_EVIDENCE_REGENERATED.csv` | `f2db000d34557c43fdf6d6c31e2fedee836bea4882767b5b1ac368132e686f71` |

Deterministic CSV generated from execution records. Byte-identical on repeated
runs. All 9 rows classified as VALID_KILL.

### Evidence Pipeline (`evidence_pipeline/`)

| File | Description |
|------|-------------|
| `capture_execution.py` | Captures execution records via pytest |
| `generate_csv.py` | Generates CSV from execution records (no hard-coded outcomes) |
| `validate_records.py` | Semantic validator with 13 adversarial tests (all PASS) |

### Logs

| Directory | Description |
|-----------|-------------|
| `baseline_logs/` | Raw pytest stdout/stderr for baseline runs |
| `mutant_logs/` | Raw pytest stdout/stderr for mutant runs |
| `neutral_control_logs/` | Raw pytest stdout/stderr for neutral control runs |
| `behavioural_control_logs/` | Unrelated behavioural control evidence |

### Manifests (`manifests/`)

| File | Description |
|------|-------------|
| `SHA256_MANIFEST.json` | Complete file manifest with SHA-256 and byte counts |
| `SHA256_MANIFEST.txt` | Human-readable text manifest |

### Immutable Source References (`immutable_source_references/`)

Unmodified copies of:
- V3.2 Candidate ZIP (SHA-256 verified)
- V3.2 Evidence ZIP (SHA-256 verified)
- Independent audit bundle (SHA-256 verified)
- Extracted V3.2 Candidate and Evidence

## Key Status Matrix

| Criterion | Status | Limitation |
|-----------|--------|------------|
| Original eight P-ID behavioural kills | INDEPENDENTLY VERIFIED WITH LIMITATIONS | P-07 PS variant is file-hash test, not PowerShell runtime |
| Canonical patch reproducibility | PASS | All 8 patches apply via git apply, hashes match |
| Machine-derived process return codes | PASS | Captured from subprocess API for all executions |
| Deterministic CSV generation | PASS | Byte-identical on repeated runs |
| P-07 Python evidence | PASS | Separate baseline/mutant/neutral control |
| P-07 PS file-hash evidence | PASS | Separate baseline/mutant/neutral control |
| Actual PowerShell runtime | NOT EXECUTED | powershell.exe available but not used by P-07 test |
| Negative-control specificity | PASS | All neutral controls pass (rc=0) |
| Historical/corrected CSV reconciliation | DOCUMENTED | Owner decision required |
| Official evidence authority | OWNER DECISION REQUIRED | Two options prepared, neither selected |
| P-06 scope | DOCUMENTED | Helper-level verification, not full launcher chain |
| DQ2 membership | PASS | 19/19 cells, 83+64=147, digest matches |
| DQ2 release status | DRAFT | Owner-pending, not release-ready |
| AC-9 count reconciliation | PASS | 2 AC-9 + 29 H03/N03 = 31 total |
| V3.2 full-suite result | PARTIAL | 636 passed, 25 failed (pre-existing infra issues) |
| Original artifact preservation | PASS | All immutable artifacts verified unchanged |
| Governance state | UNCHANGED | STOP=ACTIVE, Research=PAUSED, owner_approval=false |

## Owner Boundary

The following state remains unchanged:
- STOP = ACTIVE
- Research Status = PAUSED
- can_run_confirmatory = NOT ALLOW
- G-02 = BLOCKED BY OWNER
- H-09 = BLOCKED BY OWNER
- owner_approval = false

No confirmatory research, protected holdout access, or production changes
were performed.

## Not Published

This package is NOT published to GitHub. No commits, branches, tags, or
pull requests were created.
