"""Standalone deterministic package verification. No RNG, no research computation.

Verifies: preregistration hash, source bytes vs manifests, runtime pin set,
_manifest_hash reproducibility, Release Lock bindings, SHA256SUMS completeness,
and frozen V2 baseline immutability. Exit 0 only if every check passes.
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

check("preregistration SHA-256 frozen value",
      sha(os.path.join(PKG, "docs", "AC11_PREREGISTRATION_V1_4_0_AC11.md"))
      == "f79afaf692e0b11a449174bf6eaf541941f69d08855794eb987de9ce05a5ea2e")
check("candidate source_files complete", set(csm["source_files"]) == set(MODULES))
check("candidate source hashes match bytes",
      all(csm["source_hashes"][n] == sha(os.path.join(C, n)) for n in MODULES))
check("runtime pin set exactly six modules",
      {k for k in rpm if k not in ("_manifest_hash", "schema")} == set(RUNTIME))
check("runtime pins match bytes", all(rpm[n] == sha(os.path.join(C, n + ".py")) for n in RUNTIME))
check("candidate _manifest_hash reproducible", csm["_manifest_hash"] == mhash(csm))
check("runtime pin _manifest_hash reproducible", rpm["_manifest_hash"] == mhash(rpm))
check("runtime pin mirrored next to runner",
      sha(os.path.join(C, "AC11_SOURCE_MANIFEST_SHA256.json"))
      == sha(os.path.join(M, "AC11_SOURCE_MANIFEST_SHA256.json")))
check("release lock bound to candidate _manifest_hash",
      lock["source_manifest"]["sha256"] == csm["_manifest_hash"])
check("release lock bound to manifest file bytes",
      lock["source_manifest"]["file_sha256"]
      == sha(os.path.join(M, "candidate_source_manifest.json")))
check("release lock bound to task manifest bytes",
      lock["task_manifest_file_sha256"]
      == sha(os.path.join(M, "candidate_task_manifest.json")))
check("release lock is prospective draft only",
      "PROSPECTIVE" in lock["lock_version"] and "NOT owner-approved" in lock["notes"])
check("frozen V2 baseline unchanged",
      all(sha(os.path.join(V2, "corrected_candidate", n)) == sha(os.path.join(C, n))
          for n in MODULES))

sums = os.path.join(PKG, "SHA256SUMS.txt")
if os.path.exists(sums):
    seen = set()
    ok = True
    for line in open(sums, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            ok = False
            continue
        digest, rel = parts
        rel = rel.replace("\\", "/")
        seen.add(rel)
        full = os.path.join(PKG, rel.replace("/", os.sep))
        if not os.path.exists(full) or sha(full) != digest:
            ok = False
            print("  mismatch:", rel)
    check("SHA256SUMS covers all files with correct hashes", ok and len(seen) >= 1)
else:
    check("SHA256SUMS exists", False)

print("\n%d checks, %d failures" % (len(checks_run), len(failures)))
sys.exit(1 if failures else 0)
