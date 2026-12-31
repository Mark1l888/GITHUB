"""
capture_runtime_environment.py — deterministic runtime environment identity (F-07 / T-G).

Reproducibility contract (exact identity fields):
  * schema_version
  * interpreter.implementation, interpreter.version_info
  * numerical_packages.python.version, numpy.version, scipy.version
  * architecture.machine
  * operating_system.system, operating_system.release

Informational only (NOT part of the fingerprint):
  * interpreter.executable, interpreter.version (full build string),
    interpreter.architecture.processor / platform, operating_system.version,
    operating_system.platform, python_path_first_entries, captured_utc.

T-G: operating_system.system and operating_system.release are bound into the
fingerprint because the OS can materially affect numerical/statistical results
(e.g., different OS kernels, C library implementations, and threading behavior
can change floating-point results). A schema version bump records this change.

Canonical fingerprint: SHA-256 over
json.dumps(reproducibility_fields(env), sort_keys=True, separators=(",", ":"),
           ensure_ascii=False).encode("utf-8")

The authoritative expected fingerprint is externally pinned in
code/ac11_release_lock.py (RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256), never
computed from the runtime_environment.json report being verified.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import platform
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))  # code/
SCHEMA_VERSION = "ac11-runtime-environment-v2"

REPRODUCIBILITY_FIELDS_NOTE = (
    "schema_version, interpreter.implementation, interpreter.version_info, "
    "numerical_packages.python.version, numerical_packages.numpy.version, "
    "numerical_packages.scipy.version, architecture.machine, "
    "operating_system.system, operating_system.release"
)
INFORMATIONAL_FIELDS_NOTE = (
    "interpreter.executable, interpreter.version (full build string), "
    "interpreter.architecture.processor/platform, operating_system.version, "
    "operating_system.platform, python_path_first_entries, captured_utc"
)


def _module_version(name):
    try:
        mod = importlib.import_module(name)
    except ImportError:
        return {"present": False, "version": None}
    version = getattr(mod, "__version__", None)
    return {"present": True, "version": str(version) if version is not None else None}


def capture() -> dict:
    """Capture live runtime environment with explicit field roles."""
    numpy_info = _module_version("numpy")
    scipy_info = _module_version("scipy")

    env = {
        "schema_version": SCHEMA_VERSION,
        "captured_utc": None,  # wall-clock is informational; never hashed
        "interpreter": {
            "implementation": platform.python_implementation(),
            "version": sys.version,
            "version_info": list(sys.version_info),
            "executable": sys.executable,
            "architecture": {
                "machine": platform.machine(),
                "processor": platform.processor(),
                "platform": platform.platform(),
            },
        },
        "operating_system": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "platform": platform.platform(),
        },
        "numerical_packages": {
            "python": {"present": True, "version": sys.version.split(" ")[0]},
            "numpy": numpy_info,
            "scipy": scipy_info,
        },
        "python_path_first_entries": list(sys.path[:5]),
    }
    env["reproducibility_fields"] = REPRODUCIBILITY_FIELDS_NOTE
    env["informational_fields"] = INFORMATIONAL_FIELDS_NOTE
    env["fingerprint_sha256"] = canonical_fingerprint(env)
    return env


def reproducibility_fields(env: dict) -> dict:
    """Extract only the exact reproducibility fields from an environment dict."""
    interp = env.get("interpreter") or {}
    pkgs = env.get("numerical_packages") or {}
    arch = interp.get("architecture") or {}
    os_info = env.get("operating_system") or {}
    return {
        "schema_version": env.get("schema_version"),
        "interpreter": {
            "implementation": interp.get("implementation"),
            "version_info": interp.get("version_info"),
        },
        "numerical_packages": {
            "python": {
                "present": bool((pkgs.get("python") or {}).get("present")),
                "version": (pkgs.get("python") or {}).get("version"),
            },
            "numpy": {
                "present": bool((pkgs.get("numpy") or {}).get("present")),
                "version": (pkgs.get("numpy") or {}).get("version"),
            },
            "scipy": {
                "present": bool((pkgs.get("scipy") or {}).get("present")),
                "version": (pkgs.get("scipy") or {}).get("version"),
            },
        },
        "architecture": {"machine": arch.get("machine")},
        "operating_system": {
            "system": os_info.get("system"),
            "release": os_info.get("release"),
        },
    }


def canonical_fingerprint(env: dict) -> str:
    """Compute the canonical SHA-256 fingerprint of reproducibility fields."""
    canonical = json.dumps(
        reproducibility_fields(env), sort_keys=True, separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def verify_runtime_environment(expected_fingerprint: str, env: dict | None = None) -> dict:
    """Fail-closed live environment check against an externally pinned fingerprint."""
    live = capture() if env is None else env
    actual = canonical_fingerprint(live)
    expected = str(expected_fingerprint or "").lower().strip()
    ok = len(expected) == 64 and actual == expected
    return {
        "ok": ok,
        "fingerprint_sha256": actual,
        "expected_fingerprint_sha256": expected,
        "reproducibility_fields": reproducibility_fields(live),
        "reason": (
            "runtime environment matches pinned reproducibility identity"
            if ok else
            "RUNTIME_ENVIRONMENT_PIN_MISMATCH: live fingerprint "
            f"{actual!r} != external pin {expected!r} — fail-closed"),
    }


if __name__ == "__main__":
    env = capture()
    out = os.path.join(ROOT, "runtime_environment.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(env, f, indent=2, ensure_ascii=False, sort_keys=True)
    print("wrote", out)
    print("fingerprint:", env["fingerprint_sha256"])
    print(json.dumps(env["numerical_packages"], indent=2))
    print("platform:", env["operating_system"]["platform"])
    print("machine:", env["interpreter"]["architecture"]["machine"])
