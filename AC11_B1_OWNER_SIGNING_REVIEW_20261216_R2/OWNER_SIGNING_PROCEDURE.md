# AC-11 B1 — Owner-root Signature Procedure (MINIMAL, OWNER-SIDE)

**Project:** HYBRID 3.0 — AC-11 D9 Remediation (R3 Finalization)  
**Stage:** B1 Final Owner Signature  
**Date:** 2026-12-16  
**Status:** AWAITING OWNER EXECUTION — B1 NOT YET PASS  
**Review:** `AC11_B1_OWNER_SIGNING_REVIEW_20261216_R2/` (R2 hardening; R1 review
directory `AC11_B1_OWNER_SIGNING_REVIEW_20261216` is preserved unchanged)

---

## 1. Situation (why owner action is required)

The existing R3 trust chain is complete and independently verifiable **except**
for the owner-root signature on `delegation_certificate.json`.

- `delegation_certificate.json` signature field = `PENDING_OWNER_SIGNATURE`
- `signature_b64 = null`, `signed_at = null`
- Canonical payload `delegation_sign_canonical.bin` (2162 bytes) SHA-256 =
  `91b0a0043cf010b7da868608220d06aac4dc9ff8e224f08e688a12d52473d502` — **VERIFIED**
- Delegated key `ac11-delegated-4d128a17fbb9c535` (fingerprint
  `4d128a17...cb9fe`) signed FINAL VALID_LOCK at
  `2026-12-16T13:56:39Z` (independently verified, 18/18 B1 tests pass)
- Delegated key revoked at `2026-12-16T13:58:25Z` (after lock signing)

**Blocker:** The owner signing key `C:\Keys\HYBRID\owner_signing_key.pem` is
ACL-protected and owned by `DESKTOP-CSDV6UO\HYBRID_Research`. The current
process runs as `DESKTOP-CSDV6UO\adminchik` (standard user, not administrator,
no impersonation/backup/restore privileges). Direct read, Get-Acl, and icacls
all return Access Denied. `sudo.exe` is disabled; `runas.exe` requires
credentials not available to this process.

**No legitimate elevation mechanism is available to this process.** The owner
must execute the signing under `DESKTOP-CSDV6UO\HYBRID_Research`.

---

## 2. What the owner must do (exact minimal procedure)

### Step A — Log in as HYBRID_Research
Interactively log on to this machine as `DESKTOP-CSDV6UO\HYBRID_Research`
(the account that owns/has ACL access to `C:\Keys\HYBRID\owner_signing_key.pem`).

Do NOT attempt to run as `adminchik`. Do NOT copy the private key to another
account, directory, repository, or temporary location. Do NOT alter the key
ACL. Do NOT attempt privilege escalation, impersonation, or access-control
bypass.

### Step B — Run the owner signing script
Open a command shell as `HYBRID_Research` and run:

```
py D:\ft_userdata\ac11_b1_finalization_R2\owner_sign_delegation_certificate.py
```

Before accessing the owner private key, the script performs a **Windows
security-token account-identity check**: it opens the process token, reads the
TokenUser SID, and resolves it via `LookupAccountSidW` to the canonical
`DOMAIN\USER` name. It proceeds ONLY if the actual account is
`DESKTOP-CSDV6UO\HYBRID_Research`. It does NOT rely on environment variables
(which are user-controlled), does not impersonate, does not elevate, and does
not modify any ACL.

The identity check uses explicit Windows API ctypes prototypes
(`argtypes`/`restype`) declared via `WinDLL(..., use_last_error=True)`, with
errors read through `ctypes.get_last_error()`. HANDLE values are treated as
pointer-sized Windows types. The primary process-token path is the ONLY
identity source: if the process token cannot be opened or queried at any point,
the script **FAILS CLOSED** and aborts before touching the private key. It does
NOT fall back to a weaker identity source (e.g. `GetUserNameExW`) and does NOT
silently accept such a result.

The signing order is:

1. Verify canonical payload SHA-256 (`91b0a004...d502`) and length (2162
   bytes); abort on mismatch.
2. Parse and validate the payload bindings (delegated key id/fingerprint,
   owner-root id/fingerprint, AC-11 scope, issuance/expiry timestamps).
3. Load the owner public key from `owner_root_public_key.json`.
4. Calculate its DER-SubjectPublicKeyInfo SHA-256 fingerprint and verify it
   equals the trusted owner-root fingerprint
   `259fd747fe07d96caabfc51b31baed03fbd689a0ad34aa377b9caa1935825326`.
5. Load the owner private key directly from its protected location
   (`C:\Keys\HYBRID\owner_signing_key.pem`).
6. Derive the public key from the private key and calculate its fingerprint.
7. Verify exact equality of the derived fingerprint with the trusted
   owner-root fingerprint. **If the private and public keys do not match, the
   script aborts before signing.**
8. Verify RSA key type and applicable key parameters (RSA, >= 2048 bits).
9. Only after every check passes, sign the canonical bytes with
   RSA-PSS / SHA-256 / MGF1-SHA256 / salt_length=MAX_LENGTH.
10. Verify the resulting signature with the owner public key.
11. Record the **actual UTC signing time** (`signed_at_utc`) immediately after
    successful signing **and after local signature verification passes** —
    never backdated.
12. Print ONLY public signature bytes + signing metadata to stdout.

Capture the script's stdout JSON output — it contains `signature_b64` and
`signed_at_utc`. The verification field is labeled `local_self_verification`
(the script's own check); the **final independent verification** is performed
separately by the build coordinator and is not a substitute for it.

**No private key material is printed or written.** The private key is read
directly from its protected location and is never copied, exported, or placed
into project files. Do NOT share the private key with anyone, including the
build coordinator.

### Step C — Build coordinator installs the signature
The build coordinator installs the owner output into
`delegation_certificate.json` signature block:

| Field | Value |
|-------|-------|
| `signature.algorithm` | `RSA-PSS` |
| `signature.hash_algorithm` | `SHA-256` |
| `signature.key_id` | `owner-root-2026-12-11` |
| `signature.signature_b64` | `<from owner output>` |
| `signature.signed_at` | `<actual signed_at_utc from owner output>` |
| `signature.status` | `SIGNED_BY_OWNER_ROOT` |
| `signature.canonical_digest_sha256` | `91b0a004...` (unchanged) |
| `signature.canonical_bytes_sha256` | `91b0a004...` (unchanged) |
| `signature.canonical_bytes_len` | `2162` (unchanged) |

Do NOT change: issuance timestamp (`2026-12-16T13:51:13Z`), expiry
(`2026-12-16T17:51:13Z`), delegated key id/fingerprint, scope, revocation
information, or the VALID_LOCK / delegated lock signature.

### Step D — Independent re-verification
Re-run the independent chain verification
(`independent_chain_verify.py` equivalent / `test_b1_final_verification.py`)
and confirm the owner-root certificate signature now verifies against
`owner_root_public_key.json`. This independent verification is performed by the
build coordinator, separately from the script's `local_self_verification`.

### Step E — Final signed package
Once verified, build coordinator creates:
`AC11_D9_CRITIC_PACKAGE_FINAL_R3_SIGNED_20261216.zip`
(do NOT overwrite the unsigned R3 package), including the signed delegation
certificate, VALID_LOCK, delegated lock signature, owner public trust material,
delegated public key, signed revocation evidence, B1–B7 reports, manifests,
test report, governance evidence, and the independent D9 audit prompt.

Recompute and independently verify the complete package manifest, CRC32, and
SHA-256.

---

## 3. Timestamps (must remain distinct)

| Event | Time | Set by |
|-------|------|--------|
| Delegated key issuance | `2026-12-16T13:51:13Z` | already fixed |
| Delegated lock signing | `2026-12-16T13:56:39Z` | already fixed |
| Owner-root certificate signing | `<actual UTC>` | owner script (Step B) |
| Delegated key revocation | `2026-12-16T13:58:25Z` | already fixed |

Order: issuance (13:51:13) < lock signing (13:56:39) < owner cert signing
(actual, after now) ; revocation (13:58:25) after lock signing. The owner-root
signature is a retrospective confirmation of the delegation; the actual
signature-generation time is recorded explicitly and not backdated.

### `signed_at_utc` — local signing-event metadata (read carefully)

`signed_at_utc` is produced by the owner script as local signing-event
metadata. It is **outside the signed canonical payload**: the canonical payload
contains NO signature field and NO `signed_at` field
(see `PAYLOAD_BINDING_REPORT_AC11_B1.md`). Therefore:

- `signed_at_utc` is **NOT** independently authenticated by the RSA-PSS /
  SHA-256 signature, which covers only the canonical payload bytes.
- `signed_at_utc` **MUST NOT** be presented or relied upon as trusted
  timestamp evidence.
- The only trusted timestamps are the fixed issuance/expiry timestamps bound
  inside the canonical payload itself.

---

## 4. What must NOT happen

- Do NOT regenerate either signing key (owner or delegated).
- Do NOT change FINAL VALID_LOCK or its delegated signature.
- Do NOT copy `owner_signing_key.pem` anywhere.
- Do NOT backdate the owner-root signature.
- Do NOT represent the revoked delegated key as authorized for new signing.
- Do NOT include private keys/credentials in the final package.
- Do NOT launch confirmatory validation; do NOT create a D9 approval.
- Do NOT claim B1 PASS until the owner signature is installed AND
  independently verified.
- Do NOT share the owner private key with the build coordinator or anyone else.
- Do NOT use environment variables as identity evidence.
- Do NOT impersonate, elevate, change ACLs, or access the owner private key
  from any account other than `DESKTOP-CSDV6UO\HYBRID_Research`.

---

## 5. Governance state (must remain unchanged)

- `target_state = READY_FOR_EXTERNAL_D9_REVIEW`
- `d9_approval_status = PENDING`
- `critic_status = PENDING`
- `confirmatory_status = BLOCKED`
- `can_run_confirmatory = NOT ALLOW`
- Research Status = PAUSED
- STOP active; Protected Holdout CLOSED

---

## 6. Completion criteria (B1 PASS only when all hold)

- Owner-root signature is genuine
- Delegation certificate is signed (`signature != PENDING_OWNER_SIGNATURE`)
- Certificate binds the exact delegated public key
- Delegated lock signature verifies
- Full trust chain independently reproducible
- Revocation behavior correct
- Historical signature verification still works

Until the owner executes Step B and the result is independently verified, B1
remains **BLOCKED / NOT PASS**.
