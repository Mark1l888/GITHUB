import json
import hashlib
import os

files = [
    "stats_ac_ci.py",
    "dgp_ac.py",
    "runner_ac_ci.py",
    "run_ac11_confirmatory.py",
    "run_ac11_confirmatory_parallel.py",
    "dev_tasks.py",
]
code_dir = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\code"
manifest = {}
for f in files:
    fp = os.path.join(code_dir, f)
    h = hashlib.sha256()
    with open(fp, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    manifest[f] = h.hexdigest()

# Overall manifest hash
h_all = hashlib.sha256()
for f in sorted(files):
    h_all.update(manifest[f].encode("utf-8"))
    h_all.update(b"\0")
manifest["_manifest_hash"] = h_all.hexdigest()

out_path = r"D:\ft_userdata\research_staging\AC11_CI_COVERAGE_STAGING_REMEDIATED\SHA256_MANIFEST_REMEDIATED.json"
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2, sort_keys=True)

print("SHA-256 manifest written to:", out_path)
for f in sorted(files):
    print(f"  {f}: {manifest[f]}")
print(f"  _manifest_hash: {manifest['_manifest_hash']}")
