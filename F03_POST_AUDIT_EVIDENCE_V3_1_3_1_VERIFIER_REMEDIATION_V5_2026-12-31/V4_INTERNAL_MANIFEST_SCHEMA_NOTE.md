# V4 Internal-Manifest Schema Note (R-17 schema investigation)

HYBRID AC-11 V7 / F-F03-01 V3.1.3.1 — Verifier Remediation V5
Package: `F03_POST_AUDIT_EVIDENCE_V3_1_3_1_VERIFIER_REMEDIATION_V5_2026-12-31`

This note documents the ACTUAL schemas of the two internal manifests found in the
immutable V3.1.3.1 evidence package, as inspected from the original immutable ZIP
(`F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31`). This is the schema
investigation required by defect R-17.

## Source inspected

- Original immutable V3.1.3.1 package directory:
  `F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31/`
- Extracted `SHA256_MANIFEST.json` (89,648 bytes) and `ZIP_MANIFEST.json`
  (96,034 bytes), physically present inside the ZIP
  `F03_V3_1_3_1_FINAL_RECONCILED.zip` (437 entries: 435 payload + 2 manifests).
- ZIP SHA-256: `8e8d50a28631550a5140efb2e5dfe7f07fb8541270fd1d7c2dfb8c7cc871ae6b`
  (size 1,718,025 bytes); Git blob SHA-1 `0ed9f96b3ebf1259fc7fe31ae9223c8f688cc43c`.
- The ZIP and its manifests were NOT modified, rebuilt, or repackaged.

## SHA256_MANIFEST.json schema (legacy)

Top level:

```json
{
  "package": "F03_POST_AUDIT_EVIDENCE_REMEDIATION_V3_1_3_1_2026-12-31",
  "version": "3.1.3.1",
  "newline_policy": "LF only, no UTF-8 BOM, no CRLF, applied to all text files before hashing",
  "hash_algorithm": "SHA-256",
  "total_files": 435,
  "crc32_algorithm": "zlib.crc32 (unsigned, 8-char lowercase hex)",
  "excluded_manifests": ["SHA256_MANIFEST.json", "ZIP_MANIFEST.json"],
  "note": "<description>",
  "files": { "<path>": { "sha256": "<hex>", "size": <int>, "crc32": "<8-hex>" } }
}
```

Per-payload-entry fields actually present:

| field | present? | notes |
|---|---|---|
| `sha256` | YES | SHA-256 of normalized payload content |
| `size` | YES | payload size in bytes |
| `crc32` | YES | zlib.crc32, 8-char lowercase hex |
| `size_bytes` | **NO** | absent by design (NOT part of this legacy schema) |

Confirmed: a search for `size_bytes` across the extracted
`SHA256_MANIFEST.json` returned zero matches. The size metadata that exists is
under the field name `size`, not `size_bytes`.

The manifest explicitly excludes itself and `ZIP_MANIFEST.json` from the payload
inventory (they are physically present in the ZIP but not self-hashed).

## ZIP_MANIFEST.json schema

Top level:

```json
{
  "package": "...",
  "version": "3.1.3.1",
  "zip_name": "F03_V3_1_3_1_FINAL_RECONCILED.zip",
  "hash_algorithm": "SHA-256",
  "crc32_algorithm": "zlib.crc32 (unsigned, 8-char lowercase hex)",
  "compression": "deflate (level 9)",
  "entry_count": 437,
  "payload_entry_count": 435,
  "manifest_count": 2,
  "excluded_manifest_count": 2,
  "excluded_manifests": ["SHA256_MANIFEST.json", "ZIP_MANIFEST.json"],
  "note": "<description>",
  "entries": [
    { "Path": "<path>", "Sha256": "<hex>", "Size": <int>, "Crc32": "<8-hex>" },
    ...
  ]
}
```

Per-entry fields: `Path`, `Sha256`, `Size`, `Crc32`.

## V4 defect (R-17)

V4 compared `sm_entry.get("size_bytes") != size` (and the equivalent in the
manifest cross-check). Because `size_bytes` is absent from the legacy
SHA256_MANIFEST.json schema, `sm_entry.get("size_bytes")` is `None`, which
compared unequal to every actual size — producing 435 false "Size mismatch
<path> vs SHA256_MANIFEST.json" failures in the live V4 E2E log.

## V5 correction

- `size_bytes` is treated as optional: compared against actual size ONLY when
  present in the manifest entry; when absent (as in the legacy schema) it is
  treated as `NOT PROVIDED / N/A`, never as a mismatch.
- SHA-256 against SHA256_MANIFEST.json remains mandatory (path must be present,
  `sha256` must match).
- ZIP_MANIFEST.json `Size` and `Crc32` checks remain mandatory (plus ZIP central
  directory CRC).
- ZIP-level size/SHA continue to be checked against the expected inventory and
  the detached sidecar.

## Immutable-artifact limitation

The original immutable ZIP and its manifests are preserved unchanged. No ZIP,
manifest, or sidecar was rebuilt or repackaged as part of V5.
