"""
tests/test_runtime_environment.py — F-07 runtime environment fingerprint
enforcement.

Canonical schema (v2): the reproducibility fingerprint binds the fields that
affect statistical reproducibility:

  * schema_version
  * interpreter.implementation, interpreter.version_info
  * numerical_packages.python.version, numpy.version, scipy.version
  * architecture.machine
  * operating_system.system, operating_system.release

Informational only (NOT part of the fingerprint):
  * interpreter.executable, interpreter.version (full build string),
    interpreter.architecture.processor / platform, operating_system.version,
    operating_system.platform, python_path_first_entries, captured_utc.

OS system/release ARE bound because the OS can materially affect
numerical/statistical results (different kernels, C libraries, threading).
"""

from __future__ import annotations

import copy
import json

import pytest

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "code"))

import capture_runtime_environment as cre  # noqa: E402
import ac11_release_lock as arl  # noqa: E402

EXPECTED_SCHEMA = "ac11-runtime-environment-v2"


def _capture():
    return cre.capture()


def _fingerprint(env):
    return cre.canonical_fingerprint(env)


def test_runtime_environment_capture_is_deterministic():
    env1 = _capture()
    env2 = _capture()
    assert env1["fingerprint_sha256"] == env2["fingerprint_sha256"]
    assert env1["reproducibility_fields"] == env2["reproducibility_fields"]


def test_runtime_environment_schema_is_v2():
    env = _capture()
    assert env["schema_version"] == EXPECTED_SCHEMA


def test_runtime_environment_fingerprint_matches_external_pin():
    """The live fingerprint must equal the externally pinned value (F-07 #4)."""
    env = _capture()
    assert env["fingerprint_sha256"] == arl.RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256


def test_runtime_environment_pin_has_canonical_format():
    pin = arl.RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256
    assert len(pin) == 64
    assert all(c in "0123456789abcdef" for c in pin.lower())


def test_reproducibility_fields_include_os_identity_v2():
    """Operating-system system/release ARE reproducibility fields (v2) and
    are included in the extracted fields (F-07 #3)."""
    fields = cre.reproducibility_fields(_capture())
    assert set(fields) == {
        "schema_version", "interpreter", "numerical_packages",
        "architecture", "operating_system",
    }
    interp = fields["interpreter"]
    assert set(interp) <= {"implementation", "version_info"}
    assert "executable" not in interp
    pkgs = fields["numerical_packages"]
    assert set(pkgs) <= {"python", "numpy", "scipy"}
    arch = fields["architecture"]
    assert set(arch) <= {"machine"}
    os_info = fields["operating_system"]
    # OS contributes system + release only; version/platform are informational.
    assert set(os_info) <= {"system", "release"}
    assert os_info["system"] == "Windows"
    assert os_info["release"] == "11"


def test_reproducibility_fields_exclude_informational_attributes():
    """Informational interpreter/OS/path attributes must not influence the
    fingerprint (F-07 #8)."""
    fields = cre.reproducibility_fields(_capture())
    interp = fields["interpreter"]
    assert "executable" not in interp
    assert "version" not in interp  # full build string is informational
    arch = fields["architecture"]
    assert "processor" not in arch
    assert "platform" not in arch
    os_info = fields["operating_system"]
    assert "version" not in os_info
    assert "platform" not in os_info


def test_verify_runtime_environment_matching():
    env = _capture()
    result = cre.verify_runtime_environment(
        arl.RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256, env)
    assert result["ok"] is True
    assert result["fingerprint_sha256"] == arl.RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256


def test_verify_runtime_environment_mismatch_blocked():
    env = _capture()
    tampered = copy.deepcopy(env)
    tampered["interpreter"]["version_info"] = list(env["interpreter"]["version_info"][:3]) + [999]
    result = cre.verify_runtime_environment(
        arl.RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256, tampered)
    assert result["ok"] is False
    assert "RUNTIME_ENVIRONMENT_PIN_MISMATCH" in result["reason"]


def test_verify_runtime_environment_missing_pin_blocked():
    env = _capture()
    result = cre.verify_runtime_environment("", env)
    assert result["ok"] is False


def test_os_system_change_changes_fingerprint():
    """Changing operating_system.system must change the fingerprint (F-07 #6).

    Uses a guaranteed-distinct tamper value (__AC11_TAMPERED_OS_IDENTITY__) so
    the test is not host-dependent: setting system to "Linux" is a no-op on a
    Linux host and would not change the fingerprint there.
    """
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["operating_system"]["system"] = "__AC11_TAMPERED_OS_IDENTITY__"
    assert _fingerprint(tampered) != base


def test_os_release_change_changes_fingerprint():
    """Changing operating_system.release must change the fingerprint (F-07 #6)."""
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["operating_system"]["release"] = "99"
    assert _fingerprint(tampered) != base


def test_python_version_change_changes_fingerprint():
    """Changing interpreter.version_info must change the fingerprint (F-07 #7)."""
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["interpreter"]["version_info"] = [3, 11, 0, "final", 0]
    assert _fingerprint(tampered) != base


def test_numpy_version_change_changes_fingerprint():
    """Changing numpy.version must change the fingerprint (F-07 #7)."""
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["numerical_packages"]["numpy"]["version"] = "9.9.9"
    assert _fingerprint(tampered) != base


def test_scipy_version_change_changes_fingerprint():
    """Changing scipy.version must change the fingerprint (F-07 #7)."""
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["numerical_packages"]["scipy"]["version"] = "9.9.9"
    assert _fingerprint(tampered) != base


def test_architecture_machine_change_changes_fingerprint():
    """Changing architecture.machine must change the fingerprint (F-07 #7)."""
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["interpreter"]["architecture"]["machine"] = "arm64"
    assert _fingerprint(tampered) != base


def test_informational_fields_do_not_alter_fingerprint():
    """Changing only informational fields must NOT change the fingerprint
    (F-07 #8)."""
    env = _capture()
    base = _fingerprint(env)
    tampered = copy.deepcopy(env)
    tampered["interpreter"]["executable"] = "/other/path/python.exe"
    tampered["interpreter"]["version"] = "99.99.99 (tampered)"
    tampered["operating_system"]["version"] = "99.99"
    tampered["operating_system"]["platform"] = "tampered-platform"
    tampered["captured_utc"] = "2099-01-01T00:00:00Z"
    tampered["python_path_first_entries"] = ["\\\\other\\path"]
    assert _fingerprint(tampered) == base


def test_runtime_environment_json_ships_in_package():
    """The deterministic report ships inside the package (informational copy)."""
    import json as _json
    p = Path(__file__).resolve().parents[1] / "code" / "runtime_environment.json"
    assert p.is_file()
    doc = _json.loads(p.read_text(encoding="utf-8"))
    assert doc["schema_version"] == EXPECTED_SCHEMA
    assert doc["fingerprint_sha256"] == arl.RUNTIME_ENVIRONMENT_FINGERPRINT_SHA256
    assert doc["numerical_packages"]["numpy"]["version"] == "2.5.4"
    assert doc["numerical_packages"]["scipy"]["version"] == "1.18.1"
    # The shipped report's OS must match this host (informational consistency).
    assert doc["operating_system"]["system"] == "Windows"
    assert doc["operating_system"]["release"] == "11"
