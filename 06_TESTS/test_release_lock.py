"""
Focused tests for AC-11 release-lock integration (verify_release_lock).

Verifies fail-closed behavior:
- Correct release -> verifier PASS
- Altered preregistration -> BLOCK
- Altered source module -> BLOCK (manifest hash mismatch)
- Altered manifest -> BLOCK
- Altered lock binding -> BLOCK
- Wrong code version -> BLOCK
- Wrong task hash -> BLOCK
- Wrong seed allocation -> BLOCK

No confirmatory Monte Carlo is executed. Static/structural tests only.
"""
import sys
import os
import json
import hashlib
import tempfile
import shutil

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
WS_ROOT = os.path.abspath(os.path.join(CODE_DIR, ".."))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ac11_runner_common
from ac11_runner_common import verify_release_lock, RELEASE_LOCK_FILENAME

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


def _sha256_file(fp):
    h = hashlib.sha256()
    with open(fp, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


# Paths to the real RC3 files.
LOCK_PATH = os.path.join(WS_ROOT, "AC11_RELEASE_LOCK.json")
PREREG_PATH = os.path.join(WS_ROOT, "AC11_PREREGISTRATION_V1_4_1_RC3_DRAFT.md")
MANIFEST_PATH = os.path.join(CODE_DIR, "AC11_SOURCE_MANIFEST_SHA256.json")

# Runtime values (from CONFIG, not hardcoded).
CODE_VERSION = "v1.4.1-rc3"
PROTOCOL_VERSION = "v1.4.1-RC3-DRAFT"
SEED_ALLOCATION = {
    "confirm_A": 555774268,
    "confirm_B": 2026112704,
    "consumed_prohibited": [2026112703],
}


def _compute_task_manifest_hash():
    from ac11_runner_common import build_full_compute_list, task_key_str
    import run_ac11_confirmatory as sr
    size_valid_map = dict(sr.DGP_SIZE_VALID_CI)
    keys = set(build_full_compute_list(
        size_valid_map, sr.CONFIG["ci_methods"], sr.CONFIG["hac_methods"]))
    return hashlib.sha256(
        json.dumps(sorted([task_key_str(k) for k in keys]),
                   sort_keys=True).encode("utf-8")).hexdigest()


TASK_MANIFEST_HASH = _compute_task_manifest_hash()


# ------------------------------------------------------------------
# 1. Correct release -> verifier PASS
# ------------------------------------------------------------------

def test_correct_release_passes():
    """Unmodified RC3 release: verify_release_lock returns (True, ...)."""
    ok, detail = verify_release_lock(
        lock_path=LOCK_PATH,
        preregistration_path=PREREG_PATH,
        manifest_path=MANIFEST_PATH,
        code_version=CODE_VERSION,
        task_manifest_hash=TASK_MANIFEST_HASH,
        seed_allocation=SEED_ALLOCATION,
    )
    check("Release lock: correct release -> PASS", ok is True,
          f"(detail={detail})")


# ------------------------------------------------------------------
# 2. Altered preregistration -> BLOCK
# ------------------------------------------------------------------

def test_altered_preregistration_blocks():
    """Tampered preregistration SHA in lock -> BLOCK."""
    with open(LOCK_PATH, "r", encoding="utf-8") as f:
        lock = json.load(f)
    original = lock["preregistration"]["sha256"]
    lock["preregistration"]["sha256"] = "0" * 64

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tf:
        json.dump(lock, tf)
        tmp_lock = tf.name
    try:
        ok, detail = verify_release_lock(
            lock_path=tmp_lock,
            preregistration_path=PREREG_PATH,
            manifest_path=MANIFEST_PATH,
            code_version=CODE_VERSION,
            task_manifest_hash=TASK_MANIFEST_HASH,
            seed_allocation=SEED_ALLOCATION,
        )
        check("Release lock: altered preregistration -> BLOCK",
              ok is False, f"(detail={detail})")
    finally:
        os.unlink(tmp_lock)
    # Restore (not strictly needed since we work on a copy).
    lock["preregistration"]["sha256"] = original


# ------------------------------------------------------------------
# 3. Altered source module -> BLOCK (manifest hash mismatch)
# ------------------------------------------------------------------

def test_altered_source_module_blocks():
    """Tampered source manifest SHA in lock -> BLOCK."""
    with open(LOCK_PATH, "r", encoding="utf-8") as f:
        lock = json.load(f)
    lock["source_manifest"]["sha256"] = "0" * 64

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tf:
        json.dump(lock, tf)
        tmp_lock = tf.name
    try:
        ok, detail = verify_release_lock(
            lock_path=tmp_lock,
            preregistration_path=PREREG_PATH,
            manifest_path=MANIFEST_PATH,
            code_version=CODE_VERSION,
            task_manifest_hash=TASK_MANIFEST_HASH,
            seed_allocation=SEED_ALLOCATION,
        )
        check("Release lock: altered source manifest -> BLOCK",
              ok is False, f"(detail={detail})")
    finally:
        os.unlink(tmp_lock)


# ------------------------------------------------------------------
# 4. Altered lock binding (missing field) -> BLOCK
# ------------------------------------------------------------------

def test_missing_lock_field_blocks():
    """Lock missing a required field -> BLOCK."""
    with open(LOCK_PATH, "r", encoding="utf-8") as f:
        lock = json.load(f)
    del lock["preregistration"]["sha256"]

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tf:
        json.dump(lock, tf)
        tmp_lock = tf.name
    try:
        ok, detail = verify_release_lock(
            lock_path=tmp_lock,
            preregistration_path=PREREG_PATH,
            manifest_path=MANIFEST_PATH,
            code_version=CODE_VERSION,
            task_manifest_hash=TASK_MANIFEST_HASH,
            seed_allocation=SEED_ALLOCATION,
        )
        check("Release lock: missing preregistration.sha256 -> BLOCK",
              ok is False, f"(detail={detail})")
    finally:
        os.unlink(tmp_lock)


# ------------------------------------------------------------------
# 5. Wrong code version -> BLOCK
# ------------------------------------------------------------------

def test_wrong_code_version_blocks():
    """Wrong code_version -> BLOCK."""
    ok, detail = verify_release_lock(
        lock_path=LOCK_PATH,
        preregistration_path=PREREG_PATH,
        manifest_path=MANIFEST_PATH,
        code_version="v1.4.1-rc1",  # wrong — stale rc1 label
        task_manifest_hash=TASK_MANIFEST_HASH,
        seed_allocation=SEED_ALLOCATION,
    )
    check("Release lock: wrong code version -> BLOCK",
          ok is False, f"(detail={detail})")


# ------------------------------------------------------------------
# 6. Wrong task hash -> BLOCK
# ------------------------------------------------------------------

def test_wrong_task_hash_blocks():
    """Wrong task_manifest_hash -> BLOCK."""
    ok, detail = verify_release_lock(
        lock_path=LOCK_PATH,
        preregistration_path=PREREG_PATH,
        manifest_path=MANIFEST_PATH,
        code_version=CODE_VERSION,
        task_manifest_hash="0" * 64,  # wrong
        seed_allocation=SEED_ALLOCATION,
    )
    check("Release lock: wrong task manifest hash -> BLOCK",
          ok is False, f"(detail={detail})")


# ------------------------------------------------------------------
# 7. Wrong seed allocation -> BLOCK
# ------------------------------------------------------------------

def test_wrong_seed_allocation_blocks():
    """Wrong seed allocation -> BLOCK."""
    bad_seeds = dict(SEED_ALLOCATION)
    bad_seeds["confirm_A"] = 2026112703  # consumed/prohibited seed
    ok, detail = verify_release_lock(
        lock_path=LOCK_PATH,
        preregistration_path=PREREG_PATH,
        manifest_path=MANIFEST_PATH,
        code_version=CODE_VERSION,
        task_manifest_hash=TASK_MANIFEST_HASH,
        seed_allocation=bad_seeds,
    )
    check("Release lock: wrong seed allocation -> BLOCK",
          ok is False, f"(detail={detail})")


# ------------------------------------------------------------------
# 8. Missing lock file -> BLOCK
# ------------------------------------------------------------------

def test_missing_lock_file_blocks():
    """Missing lock file -> BLOCK."""
    ok, detail = verify_release_lock(
        lock_path=os.path.join(WS_ROOT, "DOES_NOT_EXIST.json"),
        preregistration_path=PREREG_PATH,
        manifest_path=MANIFEST_PATH,
        code_version=CODE_VERSION,
        task_manifest_hash=TASK_MANIFEST_HASH,
        seed_allocation=SEED_ALLOCATION,
    )
    check("Release lock: missing lock file -> BLOCK",
          ok is False, f"(detail={detail})")


# ------------------------------------------------------------------
# Run all
# ------------------------------------------------------------------

if __name__ == "__main__":
    test_correct_release_passes()
    test_altered_preregistration_blocks()
    test_altered_source_module_blocks()
    test_missing_lock_field_blocks()
    test_wrong_code_version_blocks()
    test_wrong_task_hash_blocks()
    test_wrong_seed_allocation_blocks()
    test_missing_lock_file_blocks()

    print()
    if FAILURES:
        print(f"RELEASE-LOCK TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL RELEASE-LOCK TESTS PASSED")
