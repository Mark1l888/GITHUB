# F-02 DEPENDENCY AUTHENTICATION DESIGN — AC-11 V7 V3.2
# F-02-DEP-01 Remediation Design Document

## 1. Problem

The auditor (F-02-DEP-01) identified that `bootstrap_launcher.py` does not
authenticate the `cryptography` dependency bytes before executing them:

1. `cryptography` is imported at module level (lines 123-127 of V3.1) BEFORE
   `_verify_cryptography_dependency()` is called.
2. `_verify_trust_chain()` runs before the dependency verification call.
3. The dependency check is non-recursive (only top-level `__init__.py`, `.py`,
   `.pyd`, `.so`, `.dll` in the package root).
4. Missing `cryptography_sha256` pins cause a silent return (no blocking).
5. No tests exercise the verification function with missing/unexpected files.
6. The trust-bundle builder does not provide the required pins.

The current mechanism therefore does not authenticate the dependency bytes
before executing them — a circular trust problem (the dependency used to
authenticate itself).

## 2. Design

### 2.1 Core principle

Use stdlib `hashlib` (NOT `cryptography`) to verify the `cryptography` package
bytes BEFORE importing `cryptography`. This breaks the circular trust:
hashlib authenticates the dependency first; `cryptography` is imported lazily
afterward (inside `_verify_trust_chain()`) for RSA signature verification.

### 2.2 Pre-import verification (`_verify_cryptography_package_pre_import`)

Called at the start of `main()`, BEFORE `_verify_trust_chain()`:

1. Reads `bootstrap_trust.json` (raw, unverified read) to extract
   `cryptography_sha256` pins.
2. **Fail-closed** if no pins are present — production cannot establish
   dependency authenticity without owner-controlled trust material (F-04
   owner-blocked).
3. Recursively walks the entire `cryptography` package tree (`os.walk`),
   covering `__init__.py`, all `.py` modules, and native extensions
   (`.pyd`, `.so`, `.dll`) in all subdirectories.
4. Verifies each component's SHA-256 against its pin.
5. Fail-closed on missing trust file, missing pins, missing files, hash
   mismatches, or empty package.

### 2.3 Post-trust-chain verification (`_verify_cryptography_dependency`)

Called AFTER `_verify_trust_chain()`, so its pins come from the authenticated
bootstrap trust (Layer 2). Provides a second, authenticated check:

1. Fail-closed if pins exist but don't match actual bytes.
2. **Fail-closed (raises RuntimeError)** if no pins are present — production
   cannot proceed without owner-controlled trust material.
3. Recursive package-tree coverage including native extensions.

### 2.4 Lazy `cryptography` import

The module-level `from cryptography import ...` statements (V3.1 lines 123-127)
were REMOVED. `cryptography` is now imported lazily inside
`_verify_trust_chain()` (after pre-import verification has run) using
`# noqa: F401` markers since the names are used by `_load_rsa_public_key`,
`_spki_fingerprint`, and `_rsa_pkcs1_verify`.

The helpers `_load_rsa_public_key`, `_spki_fingerprint`, and `_rsa_pkcs1_verify`
perform their own lazy imports of `cryptography` submodules so they work
regardless of call order.

### 2.5 Deterministic path normalization

`_collect_crypto_components()` uses `os.path.relpath().replace("\\", "/")` for
POSIX-style relative paths, matching the pin keys in `cryptography_sha256`.

### 2.6 Package file and directory handling

- Directories are traversed recursively; only regular files are checked.
- `__init__.py` (package entry point, executes on import) is always included.
- Native extensions (`.pyd`, `.so`, `.dll`) are included.
- `__pycache__` `.pyc`/`.pyo` files are NOT included (they're not source and
  are blocked separately by `-B` / `_reject_bytecode_cache`).

### 2.7 Fail-closed handling

| Condition | Handling |
|-----------|----------|
| `bootstrap_trust.json` missing | RuntimeError, fail-closed |
| `cryptography_sha256` not a dict or empty | RuntimeError, fail-closed (F-04 blocked) |
| `cryptography` directory missing | RuntimeError, fail-closed |
| No executable components found | RuntimeError, fail-closed |
| Pin missing for a component | RuntimeError, fail-closed |
| Hash mismatch for a component | RuntimeError, fail-closed |
| `cryptography` import failure | Propagates as fail-closed |

### 2.8 Tests

| Test | Purpose |
|------|---------|
| Matching hashes | Pre-import verification passes with correct pins |
| Mismatching hashes | Pre-import verification fails closed |
| Missing files | Pre-import verification fails closed |
| Extra files (not pinned) | Pre-import verification fails closed (pin missing) |
| Missing pins | Pre-import verification fails closed |

Test-only synthetic `cryptography_sha256` pins are injected in the `h01_trust_tree`
fixture from the actually-installed `cryptography` 51.0.1 package. These are
TEST-ONLY — never production trust material.

## 3. What is NOT solved (BLOCKED_BY_OWNER)

Full production dependency authentication requires owner-provisioned
`cryptography_sha256` pins in the bootstrap trust (Layer 2), re-signed by the
owner's Layer-1 root key. No such pins exist; none were fabricated. Until the
owner provisions them:

- The technical verification mechanism is built and tested (with synthetic
  test-only pins).
- Production cannot establish dependency authenticity before code execution.
- This is documented as F-02-DEP-01 = FIXED (mechanism) / BLOCKED_BY_OWNER
  (production).

## 4. No bypasses

- No user-controlled environment-variable bypass.
- No debug bypass that can accidentally authorize production.
- No self-authentication (the dependency is not used to authenticate itself).
- Test-only pins are clearly labeled and never treated as production.
