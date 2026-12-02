# AC-11 Timestamp Proof — Preregistration v1.4.0-AC11 SHA-256 Fixation

**Project:** HYBRID 3.0 — Phase AC-11 CI Confirmatory Validation  
**Package:** `D:\ft_userdata\research_staging\AC11_FINAL_EXECUTION_PACKAGE\`  
**Date:** 2026-11-29 (UTC)  
**Status:** TIMESTAMP RECORDED (local); external TSA confirmation NOT obtained — no external fixation claimed.

---

## 1. What is timestamped

| Item | Value |
|------|-------|
| Document | `AC11_PREREGISTRATION_V1_4_0_AC11.md` |
| Version | v1.4.0-AC11 (FROZEN) |
| SHA-256 | `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E` |
| Fixation time (local) | 2026-11-29T00:00:00Z (generation timestamp of this package) |
| Canonical code manifest hash | `28913cf65fbf3e4366b1a2b37c836f02d205a5f30b286f18746fabb05dc5a1ba` |
| RC2 ZIP SHA-256 | `80b6f12bc2204202155b5e56508284ee1c7c02598795a47dc65806b031ecea8c` |

The hash is recorded **before** any confirmatory calculation (Series A / Series B), per preregistration §14 and mission D7.

---

## 2. External trusted timestamp (OpenTimestamps / RFC3161 TSA)

**Result: NOT obtained in this environment.**

Per mission D7: "Используй внешний доверенный timestamp proof (например, OpenTimestamps или RFC3161 TSA), если доступен. Не заявляй о внешней фиксации без реального подтверждения." (Use an external trusted timestamp if available; do not claim external fixation without real confirmation.)

No external OpenTimestamps calendar attestation or RFC3161 TSA time-stamp token was obtained for this preregistration hash during pre-launch preparation. Therefore:

- **No external fixation is claimed.**
- The timestamp above is a **local** generation timestamp recorded at preregistration fixation.
- If an independent auditor or the external critic (ChatGPT/OpenAI) requires a trusted third-party timestamp, one should be obtained (e.g., via OpenTimestamps `calendar.opentimestamps.org` or a public RFC3161 TSA) and recorded here as an addendum before confirmatory execution.

---

## 3. Verification

To verify this fixation:
1. Compute `sha256sum AC11_PREREGISTRATION_V1_4_0_AC11.md` → must equal `F79AFAF692E0B11A449174BF6EAF541941F69D08855794EB987DE9CE05A5EA2E`.
2. Confirm the document is the FROZEN v1.4.0-AC11 (not a draft).
3. Confirm the hash is recorded in `AC11_PREREGISTRATION_SHA256.txt` and bound to RC2 code manifest hash `28913cf6…`.

---

## 4. Chain of custody

- Preregistration v1.4.0-AC11 drafted from v1.4.0-DRAFT (finalization package) with owner decisions D1–D9 applied.
- New Series A seed `555774268` allocated and verified (see `AC11_FINAL_SEED_ALLOCATION.md`, `AC11_SEED_HISTORY.md`).
- SHA-256 computed at fixation; this timestamp proof written at the same time.
- No edits to v1.4.0-AC11 after fixation; any change requires a new version.

*End of timestamp proof. Local timestamp only; no external TSA confirmation claimed.*
