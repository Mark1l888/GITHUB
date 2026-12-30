# DQ2_STALE_PENDING_OWNER_REGENERATION — Machine-Readable DQ2 Stale Status

**Status**: STALE_PENDING_OWNER_REGENERATION  
**Applies to**: `AC11_DQ2_SUCCESSOR_DRAFT.json`  
**Candidate phase**: 2.3.2.4.2  
**Governance**: DQ2 successor = DRAFT (NOT APPROVED)  
**Owner authority required**: YES — successor regeneration and re-pinning

## 1. Verified facts

| Field | Value | Source |
|-------|-------|--------|
| DQ2 file-byte SHA-256 | `4511f3b5ec1ebb6b4d4c5f7ea805f09b4e44c66f027d06dbcb9d965aaa2f24f7` | Verified against externally pinned constant `DQ2_FAMILY_ARTIFACT_SHA256` |
| DQ2 file identity | VERIFIED | Byte hash matches the authoritative pin |
| DQ2 method identities | STALE | Internal method identities do not match current source bytes |
| HAC method identity in DQ2 | `9580afd4758724f77bf6e284fab9988ee78bfe6bbda1c8bcca11fab472570ab3` | Stale (old) |
| HAC method identity in source | `2b887053fb6342eb5208143bea6091161672f2aef28f0b6a60358888ba42469f` | Current (recomputed from source bytes) |
| Other 9 methods identity in DQ2 | `f17a77eec6686ade219807b406b010ab74c4b1af029b809eed726a5bd71757fe` | Stale (old) |
| Other 9 methods identity in source | `346c91fd1a87b4ffc5ab9376cd02bba16a34ac6dda216a04912e5ffd7ee554e9` | Current (recomputed from source bytes) |
| DQ2 Gate hash in DQ2 | `de3a5ecb6892fa45cdd6c625ec112a73a71ad11f0310db28c0723f122f8acf61` | Stale (old) |
| DQ2 Gate hash in source | `ef89b29b38ddbb4891152ad19d774dae1f11e7072e09e412b93c740b142682e4` | Current (recomputed from source bytes) |
| DQ1 membership digest | `5c99710728bc88540139b76f03743603631d94b4b7ff9617716e6006397835f3` | UNRESOLVED — original algorithm not independently reproduced (F-03) |
| DQ2 successor status | DRAFT | NOT APPROVED — owner-controlled regeneration pending |
| DQ2 bytes modified | NO | Raw DQ2 bytes and pins unchanged pending owner authority |

## 2. Machine-readable status code

**`STALE_PENDING_OWNER_REGENERATION`**

This status MUST be interpreted as follows:

- **Not an authorization**: This status does not authorize release, claim execution, or any confirmatory computation. It is a notification of a stale state pending owner action.
- **Release verification BLOCKS**: Any release-lock verification that binds to DQ2 method identities MUST return BLOCK when this status is active.
- **Claim authorization BLOCKS**: Any claim authorization path (Gate `can_run_confirmatory`) MUST return BLOCK when this status is active.
- **Not current**: The DQ2 successor MUST NOT be labeled as current, fully verified, or release-ready while this status is active.
- **Owner-controlled**: Regeneration of the DQ2 successor and re-pinning of its method identities requires owner authority. This document does not confer that authority.

## 3. Cross-artifact inconsistency

The candidate release lock holds new method identities (current source bytes) while the pinned DQ2 file contains old method identities. This is a real cross-artifact inconsistency that MUST be resolved by the owner through DQ2 successor regeneration and re-pinning.

## 4. Required owner actions

1. Regenerate `AC11_DQ2_SUCCESSOR_DRAFT.json` with current method implementation identities (recomputed from actual source bytes).
2. Re-pin the DQ2 family artifact SHA-256 and membership digest in the release lock and `code/ac11_release_lock.py`.
3. Update `DQ2_FAMILY_ARTIFACT_SHA256` and `DQ2_FAMILY_MEMBERSHIP_SHA256` pins to match the regenerated DQ2.
4. Only after owner approval, transition DQ2 successor from DRAFT to APPROVED.

## 5. What this document does NOT do

- Does NOT modify `AC11_DQ2_SUCCESSOR_DRAFT.json` bytes.
- Does NOT change the DQ2 SHA-256 pin.
- Does NOT modify `OD-8` through `OD-15` owner decisions.
- Does NOT constitute owner approval or authorization.
- Does NOT authorize confirmatory Series A or B execution.

## 6. Deterministic test expectations

A test can PASS by verifying that the system:
- Detects stale DQ2 identities (recorded hash != recomputed source hash).
- Emits the explicit `STALE_PENDING_OWNER_REGENERATION` state.
- BLOCKs release verification when DQ2 stale status is active.
- BLOCKs claim authorization when DQ2 stale status is active.
- Never labels the DQ2 as current or fully verified.
- Leaves raw DQ2 bytes and pins unchanged.

A passing test confirms expected BLOCK behavior. It does NOT imply DQ2 is ready for release.

## 7. Relationship to other blockers

- **F-02 (Component p-value specification)**: OPEN / BLOCKED — separate owner-dependent blocker.
- **F-03 (Membership digest)**: PARTIAL / OPEN — original algorithm not independently reproduced.
- **D9**: PENDING — independent review not yet completed.
- **Research Status**: PAUSED; STOP: ACTIVE; `can_run_confirmatory`: NOT ALLOW.
