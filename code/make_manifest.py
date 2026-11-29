import json
import hashlib
import os
import sys

# Unified HYBRID root resolution (RC4 path-remediation): resolve the code dir
# from this module's location, then the HYBRID root via ac11_runner_common.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ac11_runner_common  # noqa: E402

CODE_DIR = os.path.dirname(os.path.abspath(__file__))
HYBRID_ROOT = ac11_runner_common.hybrid_root()

# Canonical source modules to hash (same set as SHA256_MANIFEST.json).
files = [
    "stats_ac_ci.py",
    "dgp_ac.py",
    "run_ac11_confirmatory.py",
    "run_ac11_confirmatory_parallel.py",
    "dev_tasks.py",
    "ac11_runner_common.py",
    "stats_ac.py",
]

manifest = {}
for f in files:
    fp = os.path.join(CODE_DIR, f)
    if not os.path.exists(fp):
        print(f"WARNING: manifest source missing: {fp}", file=sys.stderr)
        continue
    h = hashlib.sha256()
    with open(fp, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    manifest[f] = h.hexdigest()

# Overall manifest hash (acyclic: excludes _manifest_hash itself).
h_all = hashlib.sha256()
for f in sorted(manifest):
    h_all.update(manifest[f].encode("utf-8"))
    h_all.update(b"\0")
manifest["_manifest_hash"] = h_all.hexdigest()

out_path = os.path.join(CODE_DIR, "SHA256_MANIFEST.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, sort_keys=True)

print("SHA-256 manifest written to:", out_path)
for f in sorted(manifest):
    print(f"  {f}: {manifest[f]}")
print(f"  _manifest_hash: {manifest['_manifest_hash']}")
print(f"  HYBRID_ROOT: {HYBRID_ROOT}")
