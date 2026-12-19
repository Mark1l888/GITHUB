# Source Provenance Audit — AC-11 Stage 1

**Verdict for frozen V2 baseline: FAIL (7 of 8 module hashes wrong).**
**Verdict for the new remediation candidate: PASS (all measured pins match).**

## 1. Method

SHA-256 was computed independently with PowerShell `Get-FileHash -Algorithm SHA256`
on the actual bytes in `corrected_candidate/`, then cross-checked with Python
`hashlib.sha256(open(path,'rb').read())`. Three byte domains were distinguished:

* **Git blob bytes** — the committed object for each module at `58e224e…`;
* **clean local checkout bytes** — the working-tree file in the authoritative
  clone `D:\ft_userdata\GITHUB`;
* **Python runtime bytes** — `module.__file__` resolved by `sys.modules` after
  import, which is what `verify_runtime_provenance_against_manifest()` hashes.

For these files the three domains are identical (verified by matching hashes and
by `git status` showing no tracked modification). No tracked file was edited.

## 2. Frozen V2 mismatch (reproduced)

| Module | V2 manifest pin (prefix) | Actual bytes (prefix) | Match |
|---|---|---|---|
| ac11_common.py | `4ceffe3e…` | `6e749494…` | NO |
| ac11_inventory.py | `325f044f…` | `40ff22db…` | NO |
| ac11_runner_common.py | `faf420d1…` | `ea8b75ad…` | NO |
| dev_tasks.py | `0088ce79…` | `0088ce79…` | YES |
| dgp_ac.py | `dd2aa58c…` | `07fb41e5…` | NO |
| run_ac11_confirmatory_serial_candidate.py | `fbd6dbeb…` | `4d0101ec…` | NO |
| stats_ac.py | `f0491342…` | `a067f72e…` | NO |
| stats_ac_ci.py | `a0976e56…` | `17ea83ba…` | NO |

Full 64-hex values are in `manifests/candidate_source_manifest.json` of this
package. The frozen preregistration hash is correct:
`f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e`.

## 3. Additional defect: orphan `_manifest_hash`

`ac11_runner_common.py:847-866` defines
`_manifest_hash = SHA-256(sorted values as str(value)+NUL, excluding the field)`.
Applying it to the V2 `candidate_source_manifest.json` reproduces its embedded
`a3890031…` exactly, confirming the algorithm. Applying the same algorithm to
the V2 `AC11_SOURCE_MANIFEST_SHA256.json` yields `9018fd8f…`, but the file embeds
`e3796bd8…`. Four alternative canonical variants were tested; none reproduce it.
The value is an orphan and cannot be independently regenerated.

## 4. Runtime verifier behaviour

`verify_runtime_provenance_against_manifest()` (`ac11_runner_common.py:1160-1260`):

* locates `AC11_SOURCE_MANIFEST_SHA256.json` **next to its own `__file__`**;
* requires exactly `ac11_common`, `ac11_inventory`, `ac11_runner_common`,
  `dgp_ac`, `stats_ac`, `stats_ac_ci` to be present in `sys.modules`;
* hashes `module.__file__` bytes with `hashlib.sha256`;
* raises `SystemExit` on a missing manifest, missing module/file, missing pin,
  or hash mismatch;
* optionally checks `experiment_engine/experiment_gate.py` and
  `research_platform/experiment_engine/hypothesis_registry.py` **only if those
  keys are present**;
* does **not** check `dev_tasks.py` or the runner entry file itself.

Consequence: with the V2 pins the first required module mismatch aborts the
candidate at startup. A Release Lock that correctly describes its own JSON files
does not help, because the runtime verifier reads a *different* file whose module
pins are wrong.

## 5. Correction applied in the new candidate (prospective only)

* `corrected_candidate/` holds byte-identical copies of all eight modules.
* `manifests/candidate_source_manifest.json`: all eight hashes recomputed from
  actual bytes; `_manifest_hash = c056a9192aa4dec5a583056fec475c7a11d93860f1c32902419c74649bf902cb`.
* `manifests/AC11_SOURCE_MANIFEST_SHA256.json`: **exactly six** runtime pins
  (no extra/unused pins that could mask a missing module);
  `_manifest_hash = c2a053c4265934111e98aae89f02834525372b0467c203788e4ede5d3e0f8574`.
* A byte-identical copy of the corrected runtime pin manifest is placed in
  `corrected_candidate/`, so the frozen verifier resolves against corrected pins.
* `manifests/AC11_RELEASE_LOCK.json` is a **prospective DRAFT** binding:
  corrected `_manifest_hash` and file hash, preregistration SHA-256, task
  manifest file hash `fc9d7e90…` and authoritative semantic hash `941143d6…`.
  It explicitly states it is not owner-approved and not confirmatory-authorizing.
* `SHA256SUMS.txt` covers every delivered file (excluding itself).

## 6. Automated guarantees

`remediation/guardrails.py::verify_source_manifest_consistency()` and tests
A01–A07 enforce:

* every loadable module is present in the full source manifest;
* every listed hash equals actual file bytes;
* the runtime pin set equals exactly the frozen verifier's six modules (no
  missing pins, no extra pins);
* the pin manifest's `_manifest_hash` is reproducible;
* Release Lock bindings agree with the underlying files;
* a mutated pin is rejected (test A04);
* the frozen V2 baseline remains byte-unchanged (test A07).

## 7. Line endings / Windows `core.autocrlf=true`

The package `.gitattributes` scopes LF enforcement to this directory only:
`*.py`, `*.md`, `*.json`, `*.txt`, `*.csv` → `text eol=lf`. The repository root
`.gitattributes` default `* text=auto` was not changed and no global
`* text=auto eol=lf` was introduced. No UTF-16LE outputs are produced; all test
outputs are UTF-8 text and therefore safely covered by `text eol=lf`.

`git check-attr` must be run for: Python source, JSON manifests, README,
SHA256SUMS, a test output, and an unrelated root-level file. Expected: `text:
set`, `eol: lf` for package files; `text: auto`, `eol: unset` for the unrelated
root file. This check is executed before push and recorded in the final report.

## 7b. Byte verification on a clean remote checkout (post-push correction)

A clean-checkout verification of the first published commit found one checksum
mismatch: `docs/INDEPENDENT_DATA_AUDIT_EVIDENCE.md` had been hashed from CRLF
working-tree bytes while the committed blob is LF-normalized by the package
`.gitattributes` (`*.md text eol=lf`). All 41 other entries matched. This is a
real local-vs-remote byte discrepancy, not a cosmetic warning.

Correction (second commit, no force-push): the file was converted to LF and
`SHA256SUMS.txt` was regenerated from LF bytes. Post-correction verification
must confirm 42/42 entries match on a clean checkout of the remote branch, with
preregistration SHA-256 and all source/runtime pins unchanged.

This is why `SHA256SUMS.txt` must be checked against the **committed blob bytes**
on `core.autocrlf=true` Windows systems, not only against the working tree.

## 8. Residual risk

* `verify_runtime_provenance_against_manifest()` itself is unchanged and still
  omits the runner entry file and `dev_tasks.py`; the new external checker covers
  all eight, but changing the frozen function would alter a source hash and is
  therefore reserved for a prospective version.
* The V2 baseline remains historically broken by design; publication of its
  correct hashes here is **evidence**, not a retroactive fix.
* Integration of the corrected pin manifest into any future runner requires
  owner authorization; none is granted here.
