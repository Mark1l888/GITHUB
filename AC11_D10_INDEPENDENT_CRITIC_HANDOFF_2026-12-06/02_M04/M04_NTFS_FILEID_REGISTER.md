# M-04 NTFS FILE-ID REGISTER (LOCALLY REPORTED METADATA)

**Package:** `AC11_D10_INDEPENDENT_CRITIC_HANDOFF_2026-12-06/`  
**Folder:** `02_M04/`  
**Prepared:** 2026-12-06  
**Tool:** `fsutil file queryfileid` (Windows), run against the local source files before staging.

## IMPORTANT LIMITATION

These NTFS file IDs are **locally reported metadata only**. They were observed on the local NTFS volume at the time of evidence collection. GitHub copies of these files cannot independently establish or re-verify the original NTFS file IDs. The critic must treat this register as locally reported metadata, not as independently verifiable on-chain/GitHub evidence.

## Four M-04 physical copies — source path, size, SHA-256, NTFS file ID

| # | Uploaded file (this package) | Local source path | Size | Whole-file SHA-256 | NTFS file ID (locally reported) |
|---|------------------------------|-------------------|------|--------------------|---------------------------------|
| 1 | `COPY_01_FORENSIC_R1.md` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 | `10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2` | `0x0000000000000000000a00000004cebf` |
| 2 | `COPY_02_FORENSIC_R2.md` | `D:\ft_userdata\AC11_D10_FORENSIC_2026-12-04\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 | `a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25` | `0x0000000000000000000800000004ced5` |
| 3 | `COPY_03_UNPACKED_R1.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,084 | `10786188d8e3b5199c3ae497584ce9cf73cde1fe1eace730f98e92d3c52f8ae2` | `0x0000000000000000000b00000004cf6d` |
| 4 | `COPY_04_UNPACKED_R2.md` | `D:\ft_userdata\AC11_D10_unpacked\AC11_FORMAL_AMENDMENT_EXTERNAL_AUDIT\05_M04_DECISION_RECORD\AC11_D10_M04_OWNER_DECISION_RECORD.md` | 14,058 | `a49170dacebf7848d577f0177d75dae97d4a8d854d65b3aac70c9590d6eceb25` | `0x0000000000000000000b00000004cefa` |

## Copy relationships

- Copies 1 & 3 are byte-identical: same size (14,084) and same SHA-256 (`10786188...`). Different NTFS file IDs (different files on disk).
- Copies 2 & 4 are byte-identical: same size (14,058) and same SHA-256 (`a49170da...`). Different NTFS file IDs.
- The two content variants differ in exactly five lines (31, 38, 59, 60, 61) — NOT only line 38.
  - Group 1 (copies 1 & 3) cites R1 hash `ddb5e58c...` and DGP lines 491/500/509.
  - Group 2 (copies 2 & 4) cites R2 hash `f9601335...` and DGP lines 469/478/487.

## Raw fsutil output (as returned by the local system)

- Copy 1: `File ID is 0x0000000000000000000a00000004cebf`
- Copy 2: `File ID is 0x0000000000000000000800000004ced5`
- Copy 3: `File ID is 0x0000000000000000000b00000004cf6d`
- Copy 4: `File ID is 0x0000000000000000000b00000004cefa`

---
*End of NTFS file-ID register. This register is locally reported metadata; it does not independently establish provenance on GitHub.*