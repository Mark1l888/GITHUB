"""Standalone deterministic package verification. No RNG, no research computation.

Verifies: preregistration hash, source bytes vs manifests, runtime pin set,
_manifest_hash reproducibility, Release Lock bindings (all fields), SHA256SUMS
completeness (manifest == package file inventory), and frozen V2 baseline
immutability. Exit 0 only if every independently verifiable check passes.

Fields that cannot be independently recomputed under the shipped schema (notably
task_manifest_hash, which requires schema key beta1_true while the shipped
artifact uses beta1) are reported as NOT CERTIFIABLE and are kept separate from
the PASS / FAIL counts. They are never counted as a verified binding.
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
not_certifiable = []


class ChecksumManifestError(Exception):
    """Raised by verify_checksum_manifest when a checksum manifest fails any check."""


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


def note(label, reason):
    not_certifiable.append((label, reason))
    print("NOTE  " + label + " — " + reason)


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Checksum manifest verification (H4): shared by the CLI and unit tests.
# ---------------------------------------------------------------------------

EXCLUDED_DIR_NAMES = {"__pycache__", ".pytest_cache", ".ruff_cache"}
EXCLUDED_FILE_SUFFIXES = (".pyc",)


def _is_temp_or_debug_filename(fn):
    low = fn.lower()
    return ("_tmp" in low or "_debug" in low or low.startswith("_gen_")
            or low.startswith("_hash_") or low.startswith("_register_"))


def package_controlled_files(package_root=PKG):
    """All files under package_root under checksum control.

    Excludes: the checksum manifest itself (self-exclusion), __pycache__/,
    .pytest_cache/, .ruff_cache/, *.pyc bytecode, and temporary/debug scratch
    files (*_tmp.*, _debug_*, _gen_*, _hash_*, _register_*). Includes every
    other regular file under the package root.
    """
    controlled = set()
    for root, dirs, files in os.walk(package_root):
        dirs[:] = [d for d in dirs if d not in EXCLUDED_DIR_NAMES]
        for fn in files:
            if fn == "SHA256SUMS.txt":
                continue  # self-exclusion of the checksum manifest
            if fn.endswith(EXCLUDED_FILE_SUFFIXES):
                continue
            if _is_temp_or_debug_filename(fn):
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, package_root).replace("\\", "/")
            controlled.add(rel)
    return controlled


def _validate_rel_path(rel, package_root):
    """Validate a manifest path: no absolute, no traversal, stays inside root.

    Returns the normalized relative path. Raises ChecksumManifestError on any
    violation, including embedded '..' segments.
    """
    if rel is None or rel == "":
        raise ChecksumManifestError("manifest entry has an empty path")
    if os.path.isabs(rel):
        raise ChecksumManifestError(f"absolute path in manifest: {rel!r}")
    if rel.startswith("/") or rel.startswith("\\"):
        raise ChecksumManifestError(f"root path in manifest: {rel!r}")
    # Reject any '..' segment, both as written and after normalization.
    orig_segs = rel.replace("\\", "/").split("/")
    norm = os.path.normpath(rel)
    norm_segs = norm.split(os.sep)
    if (any(seg == ".." for seg in orig_segs)
            or any(seg == ".." for seg in norm_segs)
            or norm == ".."):
        raise ChecksumManifestError(
            f"path traversal ('..' segment) in manifest: {rel!r}")
    # Resolve and confirm the file lives inside the package root.
    resolved = os.path.realpath(os.path.join(package_root, rel))
    pkg_real = os.path.realpath(package_root)
    if resolved != pkg_real and not resolved.startswith(pkg_real + os.sep):
        raise ChecksumManifestError(
            f"path outside package root in manifest: {rel!r}")
    return norm


_HEX = set("0123456789abcdef")


def verify_checksum_manifest(package_root, manifest_path, controlled_files=None):
    """Verify a SHA256SUMS-style checksum manifest against the package inventory.

    Checks (raises ChecksumManifestError on any failure):
      1. Valid checksum syntax (<64-hex-digest>  <path>).
      2. No duplicate paths.
      3. No missing files.
      4. No incorrect digests.
      5. No paths outside the package.
      6. No path traversal, including embedded '..' segments.
      7. No unexpected extra entries.
      8. Exact equality between manifest path set and controlled-file inventory.
      9. Explicit, narrowly defined exclusions (manifest itself, caches, pyc,
         temp/debug scratch files).
      10. Self-exclusion of the checksum manifest.

    Returns a dict with summary information on success.
    """
    package_root = os.path.abspath(package_root)
    manifest_path = os.path.abspath(manifest_path)
    manifest_rel = os.path.relpath(manifest_path, package_root).replace("\\", "/")

    entries = {}
    with open(manifest_path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = stripped.split("  ", 1)
            if len(parts) != 2:
                raise ChecksumManifestError(
                    f"{manifest_path}:{lineno}: malformed line "
                    f"(expected '<64-hex-digest>  <path>'): {stripped!r}")
            digest, rel = parts
            digest = digest.strip().lower()
            rel = rel.strip().replace("\\", "/")
            if len(digest) != 64 or any(c not in _HEX for c in digest):
                raise ChecksumManifestError(
                    f"{manifest_path}:{lineno}: invalid checksum digest {digest!r}")
            if rel == "":
                raise ChecksumManifestError(f"{manifest_path}:{lineno}: empty path")
            if rel in entries:
                raise ChecksumManifestError(
                    f"{manifest_path}:{lineno}: duplicate path {rel!r}")
            entries[rel] = digest

    # Path validation + existence + digest for each manifest entry.
    for rel, digest in entries.items():
        _validate_rel_path(rel, package_root)
        full = os.path.join(package_root, rel.replace("/", os.sep))
        if not os.path.isfile(full):
            raise ChecksumManifestError(
                f"{manifest_path}: missing file listed in manifest: {rel}")
        if sha(full) != digest:
            raise ChecksumManifestError(
                f"{manifest_path}: digest mismatch for {rel}")

    # Self-exclusion: the checksum manifest must not list itself.
    if manifest_rel in entries:
        raise ChecksumManifestError(
            f"{manifest_path}: manifest lists itself ({manifest_rel}); "
            f"the checksum manifest is self-excluded")

    # Controlled-file inventory (exact set the manifest must match).
    if controlled_files is None:
        controlled = package_controlled_files(package_root)
    else:
        controlled = set(controlled_files)
    # Belt-and-suspenders: never count the manifest itself as controlled.
    controlled.discard(manifest_rel)

    manifest_set = set(entries)
    missing_from_manifest = sorted(controlled - manifest_set)
    extra_in_manifest = sorted(manifest_set - controlled)

    if missing_from_manifest:
        raise ChecksumManifestError(
            f"{manifest_path}: controlled files missing from manifest: {missing_from_manifest}")
    if extra_in_manifest:
        raise ChecksumManifestError(
            f"{manifest_path}: manifest entries with no controlled file: {extra_in_manifest}")

    return {
        "package_root": package_root,
        "manifest_path": manifest_path,
        "manifest_entries": len(entries),
        "controlled_files": len(controlled),
        "ok": True,
    }


def run_verifier():
    csm = jload(os.path.join(M, "candidate_source_manifest.json"))
    rpm = jload(os.path.join(M, "AC11_SOURCE_MANIFEST_SHA256.json"))
    lock = jload(os.path.join(M, "AC11_RELEASE_LOCK.json"))

    # -------------------------------------------------------------------
    # 1. Preregistration hash (frozen v1.4.0-AC11)
    # -------------------------------------------------------------------
    check("preregistration SHA-256 frozen value",
          sha(os.path.join(PKG, "docs", "AC11_PREREGISTRATION_V1_4_0_AC11.md"))
          == "f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e")

    # -------------------------------------------------------------------
    # 2. Candidate source manifest completeness and byte integrity
    # -------------------------------------------------------------------
    check("candidate source_files complete", set(csm["source_files"]) == set(MODULES))
    check("candidate source hashes match bytes",
          all(csm["source_hashes"][n] == sha(os.path.join(C, n)) for n in MODULES))

    # -------------------------------------------------------------------
    # 3. Runtime pin manifest: exactly six modules, pins match bytes
    # -------------------------------------------------------------------
    check("runtime pin set exactly six modules",
          {k for k in rpm if k not in ("_manifest_hash", "schema")} == set(RUNTIME))
    check("runtime pins match bytes", all(rpm[n] == sha(os.path.join(C, n + ".py")) for n in RUNTIME))

    # -------------------------------------------------------------------
    # 4. _manifest_hash reproducibility (both manifests)
    # -------------------------------------------------------------------
    check("candidate _manifest_hash reproducible", csm["_manifest_hash"] == mhash(csm))
    check("runtime pin _manifest_hash reproducible", rpm["_manifest_hash"] == mhash(rpm))

    # -------------------------------------------------------------------
    # 5. Runtime pin mirrored next to runner
    # -------------------------------------------------------------------
    check("runtime pin mirrored next to runner",
          sha(os.path.join(C, "AC11_SOURCE_MANIFEST_SHA256.json"))
          == sha(os.path.join(M, "AC11_SOURCE_MANIFEST_SHA256.json")))

    # -------------------------------------------------------------------
    # 6. Release Lock bindings
    # -------------------------------------------------------------------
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

    # 6f. task_manifest_hash — NOT independently recomputable: canonical_task_manifest_hash()
    #     requires schema key beta1_true while the shipped artifact uses beta1 (structural
    #     incompatibility). The lock value is recorded but NOT certified by recomputation.
    #     Kept separate from PASS / FAIL as NOT CERTIFIABLE.
    note("release lock task_manifest_hash",
         "NOT CERTIFIABLE — canonical structural hash schema mismatch (beta1 vs beta1_true); "
         "value recorded in lock, not independently recomputed")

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

    # -------------------------------------------------------------------
    # 7. Frozen V2 baseline immutability
    # -------------------------------------------------------------------
    check("frozen V2 baseline unchanged",
          all(sha(os.path.join(V2, "corrected_candidate", n)) == sha(os.path.join(C, n))
              for n in MODULES))

    # -------------------------------------------------------------------
    # 8. SHA256SUMS completeness (H4: manifest == package file inventory)
    # -------------------------------------------------------------------
    SUMS = os.path.join(PKG, "SHA256SUMS.txt")
    if os.path.exists(SUMS):
        try:
            result = verify_checksum_manifest(PKG, SUMS)
            check("SHA256SUMS: every entry correct, no duplicates, no missing, "
                  "no outside paths, manifest == controlled file set", True)
            print(f"  manifest entries: {result['manifest_entries']}, "
                  f"controlled files: {result['controlled_files']}")
        except ChecksumManifestError as exc:
            check("SHA256SUMS: every entry correct, no duplicates, no missing, "
                  "no outside paths, manifest == controlled file set", False)
            print(f"  {exc}")
    else:
        check("SHA256SUMS exists", False)

    print("\n%d checks, %d failures, %d not certifiable" % (
        len(checks_run), len(failures), len(not_certifiable)))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    run_verifier()
