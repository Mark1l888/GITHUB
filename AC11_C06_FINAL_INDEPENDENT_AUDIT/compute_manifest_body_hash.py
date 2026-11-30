"""Compute manifest body SHA-256.

Convention (documented in the manifest hash_convention field):
  manifest body = manifest object with `package_sha256` and `manifest_sha256`
  fields removed, serialized with json.dumps(body, indent=2) + "\n" (UTF-8).
  manifest_sha256 = SHA-256(manifest body bytes).
"""
import json
import hashlib
import sys

if __name__ == "__main__":
    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        m = json.load(f)
    body = {k: v for k, v in m.items() if k not in ("package_sha256", "manifest_sha256")}
    body_bytes = (json.dumps(body, indent=2) + "\n").encode("utf-8")
    print(hashlib.sha256(body_bytes).hexdigest().upper())
