# REVIEW A — R6 SECURITY AND CUSTODY
## Independent external security review — GitHub-only edition

**Package:** R6-ReviewA-GitHub-v1  
**Date:** 2026-12-18 UTC  
**Repository:** https://github.com/Mark1l888/GITHUB  
**Pinned baseline:** 8cba6a3ee7dda5dc66b7bbcfb7eaed39a1b266f8  
**Pinned commit:** https://github.com/Mark1l888/GITHUB/commit/8cba6a3ee7dda5dc66b7bbcfb7eaed39a1b266f8

## 0. MANDATORY ACCESS LIMITATION AND REVIEW METHOD

You are working in a completely new chat. You have **no access** to the owner's computer, local disks, Windows session, PowerShell, UAC, NTFS ACLs, Task Scheduler, local accounts, services, event logs, private files, private keys, or any D:\... / C:\... paths. Your only project evidence source is the public GitHub repository above.

Review the pinned commit first. Record the full commit SHA and inspect its recursive tree. Search for the R6 T4 artifacts named below. Use commit-pinned file URLs for every substantive finding. A local path or a description in this prompt is not evidence that a file exists or has the described contents.

**Known preparation-time limitation:** The pinned tree exposed the R5 package and an R6 governance-serialization package/report. The separate R6 T4 signer/broker/custody scripts and R6 finalization deliverables were not found in that tree. Recheck. If still absent, label each implementation-specific item **UNVERIFIABLE FROM GITHUB** and do not infer code or live-host state from the summary in this prompt. The R6 governance-serialization package is not the R6 T4 signer/custody implementation; do not conflate them.

Search for at least:
- owner_custody_architecture.md
- owner_sign_r6_broker.py, owner_sign_r6_helper.py, owner_sign_r6.ps1
- trust_config.json
- deploy_phase2a.ps1, rollback_phase2a.ps1, RUN_DEPLOY_AS_ADMIN.cmd
- R6 payloads, release manifests, VALID_LOCK.json
- R6_FINALIZATION_DELIVERABLES and defect/action reports.

You may inspect earlier R5 artifacts and the R6 governance-serialization package as historical context, but state their version and limits. If main has advanced, record its HEAD separately; do not silently replace the pinned baseline. Do not claim Windows runtime tests. Do not request or expose secrets. Do not sign, deploy, generate keys, access holdouts, or authorize confirmatory execution.

## 1. PROJECT AND GOVERNANCE CONTEXT

Project: HYBRID 3.0, Phase AC-11. The project reports:
- Research Status: PAUSED
- STOP files: STOP
- can_run_confirmatory = NOT ALLOW
- confirmatory_status = BLOCKED
- d9_approval_status = PENDING
- critic_status = PENDING
- Protected Holdout: CLOSED / NOT_GRANTED
- Experiment Gate: BLOCK

Treat these as assertions until corroborated by accessible GitHub evidence. The project also reports no confirmatory computation, market-data acquisition, production change, or real/demo/paper order during the described R6 T4 work, and that the engineering agent never accessed the owner private key. Verify only what repository evidence supports.

## 2. OWNER-ROOT PROVENANCE AND ADOPTION

Proposed existing root:
- Key ID: owner-root-2026-12-11
- DER-SPKI SHA-256: 259fd747fe07d96caabfc51b31baed03fbd689a0ad34aa377b9caa1935825326
- Reported public/private key paths: C:\Keys\HYBRID\owner_public_key.pem and C:\Keys\HYBRID\owner_signing_key.pem (not accessible to you).

Historical authorization is classified by the project as **B — likely, but original instruction unavailable or ambiguous**. The key is reported to have been generated/used on 2026-12-11 under DESKTOP-CSDV6UO\HYBRID_Research; no independent historical owner-controlled out-of-band fingerprint record was located. Repeated copies of a fingerprint in project packages prove neither identity nor independent provenance.

Assess:
1. Can the fingerprint be independently anchored outside a rewritable package? Is adopting it circular trust / trust-on-first-use?
2. Is historical classification B sufficient for future owner-root signatures? What evidence or fresh owner action is required?
3. What does research-account origin imply for initial custody, exposure, and separation of duties?
4. Compare adopting this key versus generating a new root, including migration and historical-verification consequences.
5. Explain why present-day adoption cannot retroactively prove historical authorization.

## 3. KEY CUSTODY MODEL

The proposed design (not proof of deployment):
- dedicated local identity AC11-Signer;
- read access to a file-backed PEM private key;
- brokered signing, with callers not receiving the key;
- audit records containing caller, key ID, digest, scope, timestamp, and outcome.

The project-reported pre-deployment state was:
- key file owner HYBRID_Research;
- BA/SYSTEM FullControl and Builtin Users RX; Authenticated Users ACEs reportedly removed;
- Phase-2a would transfer ownership to BUILTIN\Administrators, restrict the key to BA/SYSTEM, remove Research access, and install protected signer code under C:\Program Files\AC11\.

Assess:
1. Is unencrypted file-backed PEM plus NTFS ACLs adequate for an owner-root key? Should TPM/HSM/smartcard-backed non-exportable storage be required?
2. Local service identity versus gMSA/domain identity: compromise, logon rights, credential theft, and lifecycle risks.
3. Is administrator/SYSTEM compromise legitimately out of scope? Can administrators take ownership, grant themselves read access, or export the key?
4. Does the signer identity provide meaningful separation if an administrator can create, modify, debug, or launch processes as it?
5. Does broker design constrain authority, or merely create a signing oracle behind an identity check?

## 4. BROKER PERMISSIONS AND ATTACK SURFACE

The supplied design description claims:
- operations owner_root_sign and delegated_valid_lock;
- contexts owner_approval and delegated_scope;
- 300-second request TTL;
- in-process nonce replay cache;
- absolute payload paths and reparse-point checks;
- payload digest verification;
- caller allowlist currently AC11-Signer;
- Key ID/fingerprint validation against trust config;
- signature self-verification and audit logging;
- documentation mentions an ACL-protected named pipe, while the PowerShell wrapper reportedly starts the broker as a subprocess.

Independently assess the actual source if present:
1. Can any administrator or process impersonating/launching as AC11-Signer trigger arbitrary signatures?
2. Does in-process nonce state permit replay after broker restart? Is persistence required?
3. Is there a material design/implementation discrepancy between named-pipe IPC and subprocess invocation?
4. Can a compromised broker sign arbitrary payloads? What exact policy/approval binding constrains it?
5. Can the helper pin be changed by modifying the wrapper? Are wrapper and parent directories protected?
6. Who can delete/truncate the audit log? Is it tamper-evident, externally anchored, or only append-only by convention?
7. Are path canonicalization, reparse-point defenses, TOCTOU handling, caller identity checks, and error paths genuinely fail-closed?

## 5. PHASE-2a DEPLOYMENT AND ROLLBACK

The reported deployment script:
- requires elevation;
- creates a protected C:\Program Files\AC11\ directory tree;
- applies narrow DACLs to signer code;
- transfers key-directory ownership to Administrators and restricts private-key access to BA/SYSTEM;
- creates/probes/deletes a disposable local probe account;
- stores a pre-change recovery snapshot;
- performs read-back checks and supports rollback/idempotence.

Two UAC attempts reportedly failed with InvalidOperationException / no interactive desktop. No live deployment is claimed here.

Assess:
1. Is verified Phase-2a deployment required before any R6 signing? What exact live checks are required?
2. Is the probe-account/task-registration/password flow safe? What residual artifacts and cleanup proofs are necessary?
3. If Research has Modify on staging/ and state/, is the promotion boundary into protected signing safe?
4. Is rollback snapshot integrity independently protected against tampering?
5. What must be checked on the actual host for parent-directory inheritance, service identity, effective permissions, and key access?
6. Clearly separate static source review from live deployment verification.

## 6. DELEGATION AND REVOCATION

Project-reported state:
- old delegated key ac11-delegated-baf58ced5f0fd447: private key deleted from staging; certificate unsigned; never issued; classified NEVER-ISSUED / RETIRED, not revoked;
- R5 delegated key ac11-delegated-b6db0d150470e64d: recorded revoked;
- new R6 delegated keypair: not generated;
- VALID_LOCK.json: reportedly references revoked R5 key and requires regeneration.

Assess:
1. Is NEVER-ISSUED / RETIRED semantically correct? Should an unissued certificate be listed as revoked, and what meaning would that create?
2. Is VALID_LOCK signing mandatory under the actual verifier contract? Inspect source if available; otherwise mark unverified.
3. Is delegation scope narrow and time-bounded? The supplied proposed expiry is 2027-03-17T21:34:35Z; verify only if certificate bytes are available.
4. Is append-only revocation history sufficient without authenticity and rollback resistance?

## 7. SIGNER INTEGRITY

The project claims helper SHA-256 pinning before each run and immediately before execution, reparse-point checks across paths, absolute interpreter resolution, and protected deployment ACLs.

Assess from source if present:
1. Residual TOCTOU between final hash check and process creation.
2. Whether the wrapper/pin itself can be modified.
3. PATH, launcher, environment, interpreter, and parent-directory substitution risks.
4. Whether direct signing mode remains reachable and bypasses broker policy; identify the intended production mode.
5. If source is absent, do not claim these defenses exist.

## 8. R6 RELEASE INTEGRITY

Project-supplied (not independently verified) abbreviated hashes:
- delegation_certificate.json: e5b8d379...
- revocation_registry.json: 9f22c163...
- governance_state_signed.json: 30eb0cad...
- AC11_RELEASE_LOCK.json: 4b442bac...
- AC11_SOURCE_MANIFEST_SHA256.json: bac0e324...
- AC11_RELEASE_CONTENTS_SHA256.json: 5ae15523...

Reported inconsistencies:
- governance state allegedly references source-manifest hash 70f6aa7d..., not the reported current bac0e324...;
- VALID_LOCK allegedly references a revoked R5 key and R5 manifest hashes;
- three R6 payloads reportedly remain unsigned; no R6 archive reportedly exists yet.

Assess:
1. Which items are genuine blockers versus merely pre-release staging conditions?
2. Is the manifest mismatch evidence of stale/inconsistent payloads? Specify regeneration and cross-binding checks.
3. What must be frozen before signing? Evaluate signing order and archive reproducibility.
4. Can private-key exclusion be independently verified from complete archive/manifests?
5. Verify exact bytes, complete hashes, membership, manifest closure, signature binding, and reproducibility only if artifacts are actually available.

## 9. RESIDUAL TRUST IN WINDOWS ADMINISTRATORS / SYSTEM

Assess whether administrator-group ownership, BA FullControl, SYSTEM FullControl, and the ability to take ownership undermine owner-exclusive custody. Determine whether separation of duties is meaningful when administrators can alter the signer identity or its process. Explain how each owner approval should be bound to exact digest, purpose, scope, nonce, and expiry, and whether the record is tamper-evident.

## 10. REQUIRED REPORT

Produce a detailed report with:
- reviewer identity / organization and review date;
- package version R6-ReviewA-GitHub-v1;
- pinned commit inspected and any supplemental commits;
- exact commit-pinned GitHub artifacts inspected;
- R6 T4 artifacts absent/unavailable;
- unsafe assumptions and unjustified owner decisions;
- required evidence/remediations before approval;
- verdict: APPROVED / NOT APPROVED / BLOCKED.

For each finding give severity, evidence, attack path, consequence, and mitigation. Label evidence as: independently verified from pinned GitHub; inferred from accessible source but not runtime-tested; project assertion only; or not verifiable from GitHub.

Give separate verdicts for design, source-code review, live-host deployment, key custody, and release integrity. Do **not** give overall APPROVED if essential R6 T4 source or host evidence is missing. Disclose conflicts and prior involvement. Do not decide for the owner.

## 11. GOVERNANCE INVARIANTS

This review does not authorize or change anything:
- Research Status PAUSED; STOP files STOP;
- can_run_confirmatory = NOT ALLOW; confirmatory_status = BLOCKED;
- d9_approval_status = PENDING; critic_status = PENDING;
- Protected Holdout CLOSED / NOT_GRANTED; Experiment Gate BLOCK.

No deployment, signing, key generation, holdout access, confirmatory execution, or release publication is authorized.

**END OF REVIEW A**
