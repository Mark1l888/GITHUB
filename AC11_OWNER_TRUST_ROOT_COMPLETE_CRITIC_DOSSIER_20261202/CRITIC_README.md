# AC-11 / Owner Trust Root — Independent Critic Dossier

**Snapshot:** `Mark1l888/GITHUB`, main commit `37f07545536e0d51b9f6f68d1a8002fd92e56c87`.
**Contents:** 67 indexed RC3 handoff files + 3 handoff control files + repository README; all 9 Owner Trust Root originals; two 124-page compact PDF reading-copy parts (90 + 34 pages); renderer QA reports.

## Scope separation
- `OWNER_TRUST_ROOT/01_ARCHITECTURE_SOURCE`: canonical nine Owner Trust Root design documents.
- `OWNER_TRUST_ROOT/02_PDF_READING_COPY`: text-rendered reading copies. Use the Markdown files as the source of truth if any discrepancy exists.
- `OWNER_TRUST_ROOT/03_QA_REPORTS`: reports describing the original 2,331-page PDF defect and the 124-page ReportLab prototype.
- `RC3_HANDOFF`: existing AC-11 RC3 research system handoff: preregistration, source code, statistical methods, governance, seed/manifests, tests, audit history, transfer state and missing-evidence register.

**Important:** RC3 Runner / Experiment Gate files are evidence about the existing statistical research pipeline. They are NOT evidence that the proposed Owner Trust Root broker, protected service identity, owner-signature boundary, or IPC security boundary has been implemented. Do not conflate an existing AC-11 Gate with the proposed Owner Trust Root Broker/Gate design.

## Governance state
The included RC3 README and `MISSING_FILES.md` say Research Status remains PAUSED; preregistration remains DRAFT; critic signoff is absent; `can_run_confirmatory` is not ALLOW; Confirmatory A/B were not executed; and the relevant external trusted timestamp is absent. This dossier is for passive independent review only. Do not run confirmatory research, consume seeds, access holdout, or change governance state.

## PDF provenance note
The renderer report records the nine source documents as taken from commit `5cf3c0cd9626707fcab374144ad6c2a0f4bbd3b7`; their nine Git Blob SHAs match current main. However, the PDF cover prints `f6e00e50392e0421ca17a374f5cf415655d9e9db`, which GitHub does not resolve as a commit in this repository. Treat that cover string as a provenance typo and rely on the per-file Blob SHAs and canonical Markdown source files. The renderer report also states that direct viewing of rendered PNGs was unavailable; visual QA is therefore not a fully human-verified signoff.

## Request to the independent critic
Independently assess architecture-document consistency and practical implementability. Verify claims against evidence, identify severity and exploit preconditions, cite exact files and lines/pages, and separate:
1. specified design;
2. existing implementation;
3. tests actually executed;
4. missing or NOT ESTABLISHED evidence.

Cover owner authenticity and key custody, signing/canonicalization, timestamp freshness and expiry, launch ordering, crash windows, replay protection, Broker/IPC boundaries, process identity and ACLs, rollback resistance, local Administrator/SYSTEM coverage, fail-closed behavior, provenance, and the difference between artifact integrity and computational correctness.

Do not infer that a proposal is implemented because its documents are detailed. Do not treat this review as permission to run Confirmatory A/B or lift PAUSED/STOP.
