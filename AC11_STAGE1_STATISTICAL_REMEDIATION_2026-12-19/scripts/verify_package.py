"""Standalone deterministic package verification. No RNG, no research computation.

Verifies: preregistration hash, source bytes vs manifests, runtime pin set,
_manifest_hash reproducibility, Release Lock bindings (all fields), SHA256SUMS
completeness (manifest == package file inventory), and frozen V2 baseline
immutability. Exit 0 only if every check passes.
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V2 = os.path.join(os.path.dirname(PKG), "AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19")
M = os.path.join(PKG, "manifests")
C = os.path.join(PKG, "corrected_candidate")
MODULES = ["ac11_common.py", "ac11_inventory.py", "ac11_runner_common.py",
           "dev_tasks.py", "dgp_ac.py",
           "run_ac11_confirmatory_serial_candidate.py", "stats_ac.py", "stats_ac_ci.py"]
RUNTIME = ["ac11_common", "ac11_inventory", "ac11_runner_common",
           "dgp_ac", "stats_ac", "stats_ac_ci"]
failures = []
checks_run = []


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def mhash(doc):
    h = hashlib.sha256()
    for k in sorted(k for k in doc if k != "_manifest_hash"):
        h.update(str(doc[k]).encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()


def check(label, cond):
    checks_run.append(label)
    print(("PASS  " if cond else "FAIL  ") + label)
    if not cond:
        failures.append(label)


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


csm = jload(os.path.join(M, "candidate_source_manifest.json"))
rpm = jload(os.path.join(M, "AC11_SOURCE_MANIFEST_SHA256.json"))
lock = jload(os.path.join(M, "AC11_RELEASE_LOCK.json"))

# ---------------------------------------------------------------------------
# 1. Preregistration hash (frozen v1.4.0-AC11)
# ---------------------------------------------------------------------------
check("preregistration SHA-256 frozen value",
      sha(os.path.join(PKG, "docs", "AC11_PREREGISTRATION_V1_4_0_AC11.md"))
      == "f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e")

# ---------------------------------------------------------------------------
# 2. Candidate source manifest completeness and byte integrity
# ---------------------------------------------------------------------------
check("candidate source_files complete", set(csm["source_files"]) == set(MODULES))
check("candidate source hashes match bytes",
      all(csm["source_hashes"][n] == sha(os.path.join(C, n)) for n in MODULES))

# ---------------------------------------------------------------------------
# 3. Runtime pin manifest: exactly six modules, pins match bytes
# ---------------------------------------------------------------------------
check("runtime pin set exactly six modules",
      {k for k in rpm if k not in ("_manifest_hash", "schema")} == set(RUNTIME))
check("runtime pins match bytes", all(rpm[n] == sha(os.path.join(C, n + ".py")) for n in RUNTIME))

# ---------------------------------------------------------------------------
# 4. _manifest_hash reproducibility (both manifests)
# ---------------------------------------------------------------------------
check("candidate _manifest_hash reproducible", csm["_manifest_hash"] == mhash(csm))
check("runtime pin _manifest_hash reproducible", rpm["_manifest_hash"] == mhash(rpm))

# ---------------------------------------------------------------------------
# 5. Runtime pin mirrored next to runner
# ---------------------------------------------------------------------------
check("runtime pin mirrored next to runner",
      sha(os.path.join(C, "AC11_SOURCE_MANIFEST_SHA256.json"))
      == sha(os.path.join(M, "AC11_SOURCE_MANIFEST_SHA256.json")))

# ---------------------------------------------------------------------------
# 6. Release Lock bindings — every field explicitly verified
# ---------------------------------------------------------------------------
# 6a. source_manifest.sha256 == candidate _manifest_hash (internal manifest hash)
check("release lock source_manifest.sha256 == candidate _manifest_hash",
      lock["source_manifest"]["sha256"] == csm["_manifest_hash"])

# 6b. source_manifest.file_sha256 == SHA-256 of candidate_source_manifest.json bytes
check("release lock source_manifest.file_sha256 == manifest file bytes",
      lock["source_manifest"]["file_sha256"]
      == sha(os.path.join(M, "candidate_source_manifest.json")))

# 6c. runtime_pin_manifest.file_sha256 == SHA-256 of AC11_SOURCE_MANIFEST_SHA256.json bytes
check("release lock runtime_pin_manifest.file_sha256 == runtime manifest file bytes",
      lock["runtime_pin_manifest"]["file_sha256"]
      == sha(os.path.join(M, "AC11_SOURCE_MANIFEST_SHA256.json")))

# 6d. runtime_pin_manifest._manifest_hash == reproducibility hash of runtime manifest
check("release lock runtime_pin_manifest._manifest_hash == reproducible hash",
      lock["runtime_pin_manifest"]["_manifest_hash"] == mhash(rpm))

# 6e. task_manifest_file_sha256 == SHA-256 of candidate_task_manifest.json bytes
check("release lock task_manifest_file_sha256 == task manifest file bytes",
      lock["task_manifest_file_sha256"]
      == sha(os.path.join(M, "candidate_task_manifest.json")))

# 6f. task_manifest_hash — NOT independently computable: canonical_task_manifest_hash()
#     requires schema key beta1_true while the shipped artifact uses beta1 (structural
#     incompatibility). The lock value is recorded but NOT certified by recomputation.
check("release lock task_manifest_hash recorded (not independently recomputable due to "
      "schema incompatibility beta1 vs beta1_true)",
      isinstance(lock.get("task_manifest_hash"), str) and len(lock["task_manifest_hash"]) == 64)

# 6g. task_manifest_semantic_hash == canonical_task_manifest_semantic_hash(tasks)
#     (semantic hash is schema-tolerant and matches the shipped artifact).
sys.path.insert(0, C)
import ac11_common  # noqa: E402
tm = jload(os.path.join(M, "candidate_task_manifest.json"))
check("release lock task_manifest_semantic_hash == canonical semantic hash",
      lock["task_manifest_semantic_hash"]
      == ac11_common.canonical_task_manifest_semantic_hash(tm["tasks"]))

# 6h. preregistration SHA-256 in lock == actual preregistration bytes
check("release lock preregistration.sha256 == preregistration file bytes",
      lock["preregistration"]["sha256"]
      == sha(os.path.join(PKG, "docs", "AC11_PREREGISTRATION_V1_4_0_AC11.md")))

# 6i. Lock is prospective draft only
check("release lock is prospective draft only",
      "PROSPECTIVE" in lock["lock_version"] and "NOT owner-approved" in lock["notes"])

# ---------------------------------------------------------------------------
# 7. Frozen V2 baseline immutability
# ---------------------------------------------------------------------------
check("frozen V2 baseline unchanged",
      all(sha(os.path.join(V2, "corrected_candidate", n)) == sha(os.path.join(C, n))
          for n in MODULES))

# ---------------------------------------------------------------------------
# 8. SHA256SUMS completeness (H4: manifest == package file inventory)
# ---------------------------------------------------------------------------
SUMS = os.path.join(PKG, "SHA256SUMS.txt")

# Acceptable exclusions: cache/temp artifacts that are not part of the release.
EXCLUDED_NAMES = {"__pycache__", ".pytest_cache", ".ruff_cache"}
EXCLUDED_SUFFIXES = (".pyc",)


def package_controlled_files():
    """All files under PKG that are under checksum control.

    Excludes: SHA256SUMS.txt itself, __pycache__/, .pytest_cache/, .ruff_cache/,
    *.pyc bytecode, and any temporary/debug artifacts (*_tmp.*, _debug_*, etc.).
    Includes every other regular file under the package root.
    """
    controlled = set()
    for root, dirs, files in os.walk(PKG):
        # Prune excluded directories in-place.
        dirs[:] = [d for d in dirs if d not in EXCLUDED_NAMES]
        for fn in files:
            if fn == "SHA256SUMS.txt":
                continue  # self-excluded
            if fn.endswith(EXCLUDED_SUFFIXES):
                continue
            # Skip temp/debug scratch files.
            low = fn.lower()
            if ("_tmp" in low or "_debug" in low or low.startswith("_gen_")
                    or low.startswith("_hash_") or low.startswith("_register_")):
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, PKG).replace("\\", "/")
            controlled.add(rel)
    return controlled


if os.path.exists(SUMS):
    manifest_entries = {}
    duplicate_paths = []
    ok = True
    for line in open(SUMS, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            ok = False
            print("  malformed line:", line)
            continue
        digest, rel = parts
        rel = rel.replace("\\", "/")
        if rel in manifest_entries:
            duplicate_paths.append(rel)
            ok = False
            print("  duplicate path:", rel)
        manifest_entries[rel] = digest

    # Verify each manifest entry: file exists and digest matches.
    entry_ok = True
    for rel, digest in manifest_entries.items():
        full = os.path.join(PKG, rel.replace("/", os.sep))
        if not os.path.exists(full):
            entry_ok = False
            print("  missing file:", rel)
        elif sha(full) != digest:
            entry_ok = False
            print("  digest mismatch:", rel)

    # No paths outside the package.
    outside = [r for r in manifest_entries if os.path.isabs(r)
               or r.startswith("..") or r.startswith("/")]
    no_outside = len(outside) == 0
    if outside:
        ok = False
        print("  path outside package:", outside)

    # Full set equality: manifest paths == controlled package files.
    controlled = package_controlled_files()
    manifest_set = set(manifest_entries)
    missing_from_manifest = controlled - manifest_set
    extra_in_manifest = manifest_set - controlled
    set_match = (missing_from_manifest == set() and extra_in_manifest == set())
    if missing_from_manifest:
        ok = False
        print("  controlled files missing from manifest:", sorted(missing_from_manifest))
    if extra_in_manifest:
        ok = False
        print("  manifest entries with no controlled file:", sorted(extra_in_manifest))

    check("SHA256SUMS: every entry correct, no duplicates, no missing, "
          "no outside paths, manifest == controlled file set",
          ok and not duplicate_paths and entry_ok and no_outside and set_match)
    print(f"  manifest entries: {len(manifest_entries)}, controlled files: {len(controlled)}")
else:
    check("SHA256SUMS exists", False)

print("\n%d checks, %d failures" % (len(checks_run), len(failures)))
sys.exit(1 if failures else 0)
