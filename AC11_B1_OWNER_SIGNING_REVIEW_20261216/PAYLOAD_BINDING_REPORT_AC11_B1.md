# AC-11 B1 — Canonical Payload Binding Report

**Payload inspected:** `D:\ft_userdata\ac11_r3_stage\04_GOVERNANCE\delegation_sign_canonical.bin`
**Verified SHA-256:** `91b0a0043cf010b7da868608220d06aac4dc9ff8e224f08e688a12d52473d502`
**Verified length:** 2162 bytes

---

## 1. Canonical payload fields (serialized `json.dumps(sort_keys=True, ensure_ascii=False).encode('utf-8')`)

The payload is the `delegation_certificate.json` document with the `signature` field removed (it contains NO `signature` and NO `signed_at`).

| Field | Value |
|-------|-------|
| `canonical_serialization` | `json.dumps(sort_keys=True, ensure_ascii=False).encode('utf-8')` |
| `certificate_schema` | `AC11_DELEGATION_CERTIFICATE_v1` |
| `certificate_version` | `v1.0` |
| `delegated_by` | `owner` |
| `delegation_id` | `ac11-delegation-33dd47772b8e9984` |
| `scope` | `AC-11` |
| `signing_scope` | `AC-11 VALID_LOCK signing only — temporary, owner-authorized delegated signing` |
| `issuance_timestamp_utc` | `2026-12-16T13:51:13Z` |
| `expiration_timestamp_utc` | `2026-12-16T17:51:13Z` |
| `revocation_procedure` | `Owner-signed revocation statement appended to governance revocation record; delegated private key deleted from temp location; public key retained for historical verification.` |
| `permitted_algorithm` | `RSA-PSS` |
| `delegated_key.key_id` | `ac11-delegated-4d128a17fbb9c535` |
| `delegated_key.fingerprint_sha256` | `4d128a17fbb9c535e746fed7b49302213d522ae504a8eef663a0b739dbfcb9fe` |
| `delegated_key.algorithm` | `RSA-PSS` |
| `delegated_key.hash_algorithm` | `SHA-256` |
| `delegated_key.public_key_pem` | (delegated RSA 2048-bit public key) |
| `delegated_key.source_file` | `trusted_public_key.json` |
| `owner_root.key_id` | `owner-root-2026-12-11` |
| `owner_root.fingerprint_sha256` | `259fd747fe07d96caabfc51b31baed03fbd689a0ad34aa377b9caa1935825326` |
| `owner_root.algorithm` | `RSA` |
| `owner_root.hash_algorithm` | `SHA-256` |
| `owner_root.public_key_pem` | (owner-root RSA 2048-bit public key) |
| `owner_root.source_file` | `owner_root_public_key.json` |

Fingerprint scheme verified independently: SHA-256 of the DER SubjectPublicKeyInfo encoding matches the stored fingerprints for both owner-root and delegated keys (both RSA 2048-bit).

---

## 2. What the owner-root signature cryptographically binds

The owner-root signature (RSA-PSS/SHA-256 over the canonical bytes) authenticates the exact payload above. Binding status per item:

| Item | Bound in payload? | Evidence |
|------|-------------------|----------|
| Exact delegated public key + fingerprint | YES | `delegated_key` block incl. full `public_key_pem` and `fingerprint_sha256` |
| Owner-root identity | YES | `owner_root` block incl. `key_id`, full `public_key_pem`, `fingerprint_sha256` |
| AC-11 scope | YES | `scope = "AC-11"` and `signing_scope = "AC-11 VALID_LOCK signing only — temporary, owner-authorized delegated signing"` |
| Issuance timestamp | YES | `issuance_timestamp_utc = 2026-12-16T13:51:13Z` |
| Expiration timestamp | YES | `expiration_timestamp_utc = 2026-12-16T17:51:13Z` |
| Specific VALID_LOCK or its digest | NO | No VALID_LOCK reference/digest in the payload. The specific VALID_LOCK is bound by the delegated key's own signature on `VALID_LOCK.json`, which references `owner_root_fingerprint_sha256` and `delegation_certificate`. |
| Historical nature of authorization | PARTIAL | `signing_scope` states "temporary". No explicit "historical/retrospective confirmation only" clause in the payload. |
| Revoked delegated key receives no new signing authority | NO (as a payload clause) | `revocation_procedure` describes the revocation process; the enforcement (`new_signing_allowed = false`) is in the governance revocation record (`exploratory_only_state_r2.json` / `TRUST_ANCHOR_EVIDENCE.json`), not a payload clause. |

---

## 3. Decision on the signed content

**RETAIN the canonical payload bytes and digest unchanged.** Rationale:

- The owner authorized signing of the **existing** AC-11 certificate, "not an undisclosed change in what the certificate means."
- The `signing_scope` field already cryptographically binds the restriction to "AC-11 VALID_LOCK signing only — temporary."
- Revocation of the delegated key and the "no new signing authority" restriction are recorded in the governance revocation record (`new_signing_allowed = false`) and enforced by the verification gate, not by the payload.
- The specific VALID_LOCK is cryptographically bound by the delegated key's signature on `VALID_LOCK.json`, which references this delegation certificate and `owner_root_fingerprint_sha256`.
- Changing the payload would produce a different certificate with a different meaning — not authorized.

The gaps above (no VALID_LOCK digest in the payload; no explicit "historical only/no new authority" payload clause) are reported transparently so the owner is fully informed. They are covered operationally by the revocation record, the VALID_LOCK sidecar, and the trust-anchor evidence. No silent or undisclosed change to the signed content is made.
