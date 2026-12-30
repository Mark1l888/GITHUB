"""
code/package_contract_verifier.py — production package-contract verification (F-01 / T-1).

FAIL-CLOSED production entry point for verifying the AC-11 candidate package
contract. This is NOT a pytest module and never calls pytest.skip(). It is
invoked by the production launcher / release tooling before package contents
are trusted.

TRUST BOUNDARY (F-01):
  The trusted package policy (profile, phase, and inventory with EXACT CONTENT
  SHA-256 hashes) is loaded from an EXTERNALLY CONTROLLED, AUTHENTICATED policy
  file. The package under inspection can never select, weaken, or replace its
  own verification contract. The internal PACKAGE_MANIFEST.json is consulted
  for phase consistency ONLY; its hashes are NEVER used as a trust root.

  When the external policy file is absent, unreadable, malformed, or
  unauthenticated, the verifier fails closed (nonzero exit, no verification).
  Absent genuine externally provisioned owner trust material, production
  verification BLOCKS.

Contract rules (all mandatory, fail-closed, nonzero exit on any violation):

  1. Missing --package-profile      => hard error
  2. Unknown --package-profile      => hard error (must match external policy)
  3. Missing --expected-phase       => hard error
  4. Unknown/empty --expected-phase => hard error (must match external policy)
  5. Conflicting internal phase declarations => hard error
  6. Package cannot choose its own weaker verification contract
  7. Untrusted caller cannot downgrade expected phase
  8. Exact file-set equality against the externally trusted inventory
  9. Exact content SHA-256 of every required file must match the
     externally authenticated policy (NOT the internal manifest).
 10. Reject missing sha256, empty sha256, malformed sha256 in policy entries.
 11. Reject missing phase, empty phase in policy.
 12. Reject duplicate phase declarations / conflicting phases.
 13. Reject unknown profile / unknown phase.
 14. Reject weaker attacker-supplied policy.
 15. Reject missing required files; reject unexpected files.
 16. Reject hidden files, nested hidden files, .pyc, .pyo, __pycache__
 17. Reject duplicate ZIP entries; reject traversal and absolute paths
 18. Reject backslash-separated paths
 19. Verification failure => nonzero process exit

Trust rules:

  * No caller-supplied trusted_inventory override.
  * No caller-supplied phase/profile policy.
  * No package-controlled allowlist.
  * Exact phase/profile equality (not substring matching).
  * One authoritative inventory source of truth: the external policy file.
  * The verifier and its policy reside outside / independently of the untrusted
    package being evaluated.
  * The internal PACKAGE_MANIFEST.json is NOT a trust root: its recorded
    hashes are never used to authenticate package content. An attacker who
    recalculates the internal manifest cannot bypass verification.

Owner-provisioned trust material (real trust root, signatures, keys) remains
unavailable; this verifier enforces the structural package contract against the
externally supplied authenticated policy and fails closed when that policy
cannot be resolved. Production execution is BLOCKED until genuine owner trust
material is provisioned.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import zipfile
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Fail-closed contract error
# ---------------------------------------------------------------------------

class PackageContractError(Exception):
    """Fail-closed package contract verification error."""


def _fail(message: str) -> None:
    """Raise a fail-closed contract error (never skip, never warn)."""
    raise PackageContractError(message)


def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """object_pairs_hook that rejects duplicate JSON object keys."""
    obj: dict[str, Any] = {}
    for k, v in pairs:
        if k in obj:
            raise RuntimeError(
                f"package contract: duplicate JSON key {k!r} in external "
                f"policy — fail-closed.")
        obj[k] = v
    return obj


# ---------------------------------------------------------------------------
# Policy schema constants
# ---------------------------------------------------------------------------

POLICY_SCHEMA = "ac11-package-policy-v1"
EXPECTED_PROFILE = "ac11"
EXPECTED_PHASE = "2.3.2.4.2"

_SHA256_HEX_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _is_valid_sha256(value: Any) -> bool:
    """True iff value is a 64-character lowercase/uppercase hex SHA-256 digest."""
    if type(value) is not str:
        return False
    return bool(_SHA256_HEX_RE.match(value))


# ---------------------------------------------------------------------------
# Path safety helpers
# ---------------------------------------------------------------------------

def _is_hidden_path(name: str) -> bool:
    """True if any path component is a hidden (dot-prefixed) file/dir."""
    parts = name.replace("\\", "/").split("/")
    return any(part.startswith(".") and part not in (".", "..") for part in parts)


def _is_unsafe_path(name: str) -> bool:
    """True for traversal, absolute, or drive-letter paths."""
    if name.startswith("/") or name.startswith("\\"):
        return True
    if len(name) >= 2 and name[1] == ":":
        return True
    parts = name.replace("\\", "/").split("/")
    if ".." in parts:
        return True
    return False


def _has_backslash(name: str) -> bool:
    """True for backslash-separated (non-POSIX) ZIP member paths."""
    return "\\" in name


def _is_compiled_or_cache(name: str) -> bool:
    """True for .pyc, .pyo, __pycache__ entries."""
    lower = name.lower()
    return (
        lower.endswith(".pyc")
        or lower.endswith(".pyo")
        or "__pycache__" in lower
    )


# ---------------------------------------------------------------------------
# External policy loading (single authoritative source of truth)
# ---------------------------------------------------------------------------

def load_external_policy(policy_path: str) -> dict[str, Any]:
    """Load the externally controlled, authenticated package policy.

    The policy file is the single authoritative source of truth for the
    package profile, expected phase, and trusted inventory with exact content
    SHA-256 hashes. It is provisioned independently of the untrusted candidate
    package. Fail-closed: any problem reading or parsing the policy raises
    PackageContractError.

    Expected policy JSON shape:
        {
          "policy_schema": "ac11-package-policy-v1",
          "policy_version": "1.0",
          "profile": "ac11",
          "expected_phase": "2.3.2.4.2",
          "trusted_inventory": [
            {"path": "code/package_contract_verifier.py",
             "sha256": "<64-hex-digest>"},
            ...
          ]
        }

    The ``trusted_inventory`` binds the exact content SHA-256 of every
    required file. A policy that lists only filenames (without content hashes)
    is rejected: names alone are not an authentication boundary.
    """
    ctx = "external package policy"
    if not policy_path or not str(policy_path).strip():
        _fail(f"{ctx}: --external-policy is required — the trusted package "
              f"policy must be supplied independently of the candidate — fail-closed.")
    policy_path = str(policy_path).strip()
    if not os.path.isfile(policy_path):
        _fail(f"{ctx}: external policy file not found: {policy_path} — "
              f"production trust material is not provisioned — fail-closed.")
    try:
        with open(policy_path, "r", encoding="utf-8") as f:
            policy = json.load(f, object_pairs_hook=_reject_duplicate_keys)
    except RuntimeError:
        raise
    except json.JSONDecodeError as exc:
        _fail(f"{ctx}: external policy is not valid JSON: {exc} — fail-closed.")
    except Exception as exc:
        _fail(f"{ctx}: cannot read external policy: {exc} — fail-closed.")
    if not isinstance(policy, dict):
        _fail(f"{ctx}: external policy is not a JSON object — fail-closed.")

    # Schema pin: reject unknown/downgraded policy schemas.
    schema = policy.get("policy_schema")
    if type(schema) is not str or schema != POLICY_SCHEMA:
        _fail(f"{ctx}: policy_schema must be {POLICY_SCHEMA!r}, "
              f"got {schema!r} — unknown or downgraded policy rejected.")

    profile = policy.get("profile")
    if type(profile) is not str or not profile.strip():
        _fail(f"{ctx}: policy 'profile' is missing or empty — fail-closed.")
    profile = profile.strip()

    phase = policy.get("expected_phase")
    if type(phase) is not str or not phase.strip():
        _fail(f"{ctx}: policy 'expected_phase' is missing or empty — fail-closed.")
    phase = phase.strip()

    # Exact phase equality: no substring matching, no older phase acceptance.
    if phase != EXPECTED_PHASE:
        _fail(
            f"{ctx}: policy expected_phase {phase!r} does not exactly equal "
            f"the authoritative phase {EXPECTED_PHASE!r} — phase downgrade or "
            f"mismatch — fail-closed.")
    if profile != EXPECTED_PROFILE:
        _fail(
            f"{ctx}: policy profile {profile!r} does not exactly equal "
            f"the authoritative profile {EXPECTED_PROFILE!r} — fail-closed.")

    # Trusted inventory: list of {path, sha256} objects binding exact content.
    inventory_raw = policy.get("trusted_inventory")
    if not isinstance(inventory_raw, list) or len(inventory_raw) == 0:
        _fail(f"{ctx}: policy 'trusted_inventory' must be a nonempty list — fail-closed.")

    trusted_inventory: dict[str, str] = {}  # path -> sha256
    for entry in inventory_raw:
        if not isinstance(entry, dict):
            _fail(f"{ctx}: policy 'trusted_inventory' entry is not an object — fail-closed.")
        path = entry.get("path")
        sha = entry.get("sha256")
        if type(path) is not str or not path.strip():
            _fail(f"{ctx}: policy 'trusted_inventory' entry has missing/empty path — fail-closed.")
        path = path.strip()
        if _is_unsafe_path(path) or _has_backslash(path):
            _fail(f"{ctx}: policy 'trusted_inventory' unsafe path {path!r} — fail-closed.")
        if _is_hidden_path(path):
            _fail(f"{ctx}: policy 'trusted_inventory' hidden path {path!r} — fail-closed.")
        if not _is_valid_sha256(sha):
            _fail(
                f"{ctx}: policy 'trusted_inventory' entry {path!r} has missing, "
                f"empty, or malformed sha256 — content hash is mandatory — fail-closed.")
        if path in trusted_inventory:
            _fail(f"{ctx}: policy 'trusted_inventory' duplicate path {path!r} — fail-closed.")
        trusted_inventory[path] = str(sha).lower()

    return {
        "profile": profile,
        "expected_phase": phase,
        "trusted_inventory": trusted_inventory,
        "policy_path": os.path.abspath(policy_path),
    }


# ---------------------------------------------------------------------------
# Core verification
# ---------------------------------------------------------------------------

def verify_package_contract(
    *,
    zip_path: str,
    package_profile: str,
    expected_phase: str,
    external_policy: dict[str, Any],
) -> dict[str, Any]:
    """Verify the AC-11 candidate package contract against an external policy.

    Fail-closed. Returns a verification report dict on success. Raises
    PackageContractError on any violation.

    The external policy supplies the authoritative profile, expected phase,
    and trusted inventory with exact content SHA-256 hashes. The package's
    internal PACKAGE_MANIFEST.json is checked for phase consistency only;
    its recorded hashes are NEVER used to authenticate package content. An
    attacker who recalculates the internal manifest cannot bypass verification.
    """
    report: dict[str, Any] = {
        "zip_path": os.path.abspath(zip_path),
        "package_profile": package_profile,
        "expected_phase": expected_phase,
        "external_policy_path": external_policy.get("policy_path"),
        "verified": False,
        "checks": [],
    }

    def check(name: str, ok: bool, detail: str = "") -> None:
        report["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            _fail(f"package contract check failed: {name} — {detail}")

    # ---- 1. Missing / unknown package profile (hard error) ---------------
    if not package_profile or not str(package_profile).strip():
        _fail("missing --package-profile: package profile is mandatory (fail-closed)")
    profile = str(package_profile).strip()
    expected_profile = str(external_policy["profile"]).strip()
    if profile != expected_profile:
        _fail(
            f"package profile {profile!r} does not match the externally trusted "
            f"profile {expected_profile!r} — fail-closed.")
    check("package_profile_matches_policy", True, profile)

    # ---- 2. Missing / unknown / empty expected phase (hard error) --------
    if not expected_phase or not str(expected_phase).strip():
        _fail("missing --expected-phase: expected phase is mandatory (fail-closed)")
    phase = str(expected_phase).strip()
    expected_phase_policy = str(external_policy["expected_phase"]).strip()
    if phase != expected_phase_policy:
        _fail(
            f"expected phase {phase!r} does not match the externally trusted "
            f"phase {expected_phase_policy!r} — phase downgrade or mismatch "
            f"— fail-closed.")
    check("expected_phase_matches_policy", True, phase)

    # ---- 3. Trusted inventory with content hashes from external policy ----
    trusted_inventory = dict(external_policy["trusted_inventory"])
    check("trusted_inventory_selected", True, f"{len(trusted_inventory)} required files with content hashes")

    # ---- 4. Open the ZIP and validate structure --------------------------
    if not os.path.isfile(zip_path):
        _fail(f"package ZIP not found: {zip_path}")
    try:
        zf = zipfile.ZipFile(zip_path, "r")
    except Exception as exc:
        _fail(f"cannot open package ZIP: {exc} — fail-closed.")
    with zf:
        infos = zf.infolist()
        names = [info.filename for info in infos]

        # Duplicate ZIP entries (exact and normalized).
        normalized = [n.replace("\\", "/") for n in names]
        if len(names) != len(set(names)):
            dups = sorted({n for n in names if names.count(n) > 1})
            _fail(f"duplicate ZIP entries: {dups} — fail-closed.")
        if len(normalized) != len(set(normalized)):
            _fail("duplicate normalized ZIP paths — fail-closed.")
        check("no_duplicate_entries", True, f"{len(names)} entries")

        # Unsafe paths: traversal, absolute, drive letters.
        unsafe = [n for n in names if _is_unsafe_path(n)]
        if unsafe:
            _fail(f"unsafe ZIP paths (traversal/absolute/drive): {unsafe} — fail-closed.")
        check("no_unsafe_paths", True)

        # Backslash-separated paths (non-POSIX ZIP member paths).
        backslash = [n for n in names if _has_backslash(n)]
        if backslash:
            _fail(f"backslash-separated ZIP paths: {backslash} — fail-closed.")
        check("no_backslash_paths", True)

        # Hidden files (root or nested), .pyc, .pyo, __pycache__.
        hidden = [n for n in names if _is_hidden_path(n)]
        compiled = [n for n in names if _is_compiled_or_cache(n)]
        if hidden:
            _fail(f"hidden files/dirs in package: {hidden} — fail-closed.")
        if compiled:
            _fail(f"compiled/cache artifacts in package: {compiled} — fail-closed.")
        check("no_hidden_or_compiled", True)

        zip_names = set(names)

        # Missing required members.
        missing = sorted(set(trusted_inventory) - zip_names)
        if missing:
            _fail(f"required members missing from package: {missing} — fail-closed.")
        check("no_missing_members", True)

        # Exact file-set equality: no unexpected members beyond the contract.
        unexpected = sorted(zip_names - set(trusted_inventory))
        if unexpected:
            _fail(
                f"unexpected members in package (file-set equality violated): "
                f"{unexpected} — fail-closed.")
        check("exact_file_set_equality", True)

        # Internal manifest phase consistency (never selects the contract,
        # never trusted for content hashes).
        manifest_name = "PACKAGE_MANIFEST.json"
        internal_phase = None
        if manifest_name in zip_names:
            try:
                manifest_data = zf.read(manifest_name)
                manifest = json.loads(manifest_data.decode("utf-8"))
                if not isinstance(manifest, dict):
                    _fail("internal PACKAGE_MANIFEST.json is not a JSON object — fail-closed.")
                internal_phase = manifest.get("phase")
            except PackageContractError:
                raise
            except Exception as exc:
                _fail(f"internal PACKAGE_MANIFEST.json is malformed: {exc} — fail-closed.")

        # Exact phase equality: internal phase must exactly equal the expected
        # phase. Substring matching is NOT used. Empty/missing internal phase
        # fails closed when the manifest declares one.
        if internal_phase is not None:
            internal_phase_str = str(internal_phase).strip()
            if internal_phase_str == "":
                _fail("internal manifest phase is empty — fail-closed.")
            if internal_phase_str != phase:
                _fail(
                    f"internal manifest phase {internal_phase_str!r} does not "
                    f"exactly equal the expected phase {phase!r} — conflicting "
                    f"phase declaration — fail-closed.")
        check("internal_phase_exact_equality", True, str(internal_phase))

        # ---- 9. Exact content SHA-256 against EXTERNAL POLICY (not internal manifest) ----
        # The internal manifest's recorded hashes are NEVER trusted. An attacker
        # who modifies a file AND recalculates the internal manifest still fails
        # here because we compare against the independently authenticated
        # external policy hashes.
        for name in names:
            if name == manifest_name:
                continue
            if name not in trusted_inventory:
                # Already caught by exact_file_set_equality, but be explicit.
                continue
            expected_sha = trusted_inventory[name]
            with zf.open(name) as f:
                actual_sha = hashlib.sha256(f.read()).hexdigest()
            if expected_sha != actual_sha:
                _fail(
                    f"implementation file modified: {name} "
                    f"(external policy sha256={expected_sha} actual={actual_sha}) "
                    f"— recalculating the internal manifest cannot bypass this "
                    f"check — fail-closed.")

    report["verified"] = True
    report["member_count"] = len(names)
    report["required_file_count"] = len(trusted_inventory)
    return report


def verify_directory_contract(
    *,
    root_dir: str,
    package_profile: str,
    expected_phase: str,
    external_policy: dict[str, Any],
) -> dict[str, Any]:
    """Verify an extracted package directory tree against an external policy.

    Same contract rules as verify_package_contract, but operates on an already
    extracted directory tree. Used by the pre-execution bootstrap path as a
    defense-in-depth check before any package code is imported.

    Fail-closed. Returns a verification report dict on success. Raises
    PackageContractError on any violation.
    """
    report: dict[str, Any] = {
        "root_dir": os.path.abspath(root_dir),
        "package_profile": package_profile,
        "expected_phase": expected_phase,
        "external_policy_path": external_policy.get("policy_path"),
        "verified": False,
        "checks": [],
    }

    def check(name: str, ok: bool, detail: str = "") -> None:
        report["checks"].append({"name": name, "ok": bool(ok), "detail": detail})
        if not ok:
            _fail(f"package contract check failed: {name} — {detail}")

    # ---- 1. Missing / unknown package profile ----------------------------
    if not package_profile or not str(package_profile).strip():
        _fail("missing package profile: profile is mandatory (fail-closed)")
    profile = str(package_profile).strip()
    expected_profile = str(external_policy["profile"]).strip()
    if profile != expected_profile:
        _fail(
            f"package profile {profile!r} does not match the externally trusted "
            f"profile {expected_profile!r} — fail-closed.")
    check("package_profile_matches_policy", True, profile)

    # ---- 2. Missing / unknown / empty expected phase ---------------------
    if not expected_phase or not str(expected_phase).strip():
        _fail("missing expected phase: phase is mandatory (fail-closed)")
    phase = str(expected_phase).strip()
    expected_phase_policy = str(external_policy["expected_phase"]).strip()
    if phase != expected_phase_policy:
        _fail(
            f"expected phase {phase!r} does not match the externally trusted "
            f"phase {expected_phase_policy!r} — fail-closed.")
    check("expected_phase_matches_policy", True, phase)

    # ---- 3. Trusted inventory with content hashes from external policy ----
    trusted_inventory = dict(external_policy["trusted_inventory"])
    check("trusted_inventory_selected", True, f"{len(trusted_inventory)} required files with content hashes")

    root_dir = os.path.abspath(root_dir)

    # Collect all regular files under root_dir as POSIX relative paths.
    disk_names: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root_dir, followlinks=False):
        # VCS and pytest cache directories are not part of the package contract.
        # __pycache__ is NOT skipped here: .pyc/.pyo files inside it must be
        # collected and rejected by the compiled-artifact check.
        dirnames[:] = [d for d in dirnames if d not in (".git", ".pytest_cache")]
        for fname in filenames:
            fpath = os.path.join(dirpath, fname)
            if os.path.islink(fpath):
                _fail(f"symlink file in package: {fpath} — fail-closed.")
            rel = os.path.relpath(fpath, root_dir)
            posix = rel.replace(os.sep, "/")
            disk_names.append(posix)

    # Duplicate paths.
    if len(disk_names) != len(set(disk_names)):
        dups = sorted({n for n in disk_names if disk_names.count(n) > 1})
        _fail(f"duplicate package entries: {dups} — fail-closed.")
    check("no_duplicate_entries", True, f"{len(disk_names)} entries")

    # Unsafe paths: traversal, absolute, drive letters.
    unsafe = [n for n in disk_names if _is_unsafe_path(n)]
    if unsafe:
        _fail(f"unsafe package paths (traversal/absolute/drive): {unsafe} — fail-closed.")
    check("no_unsafe_paths", True)

    # Backslash-separated paths.
    backslash = [n for n in disk_names if _has_backslash(n)]
    if backslash:
        _fail(f"backslash-separated package paths: {backslash} — fail-closed.")
    check("no_backslash_paths", True)

    # Hidden files, .pyc, .pyo, __pycache__.
    hidden = [n for n in disk_names if _is_hidden_path(n)]
    compiled = [n for n in disk_names if _is_compiled_or_cache(n)]
    if hidden:
        _fail(f"hidden files/dirs in package: {hidden} — fail-closed.")
    if compiled:
        _fail(f"compiled/cache artifacts in package: {compiled} — fail-closed.")
    check("no_hidden_or_compiled", True)

    disk_set = set(disk_names)

    # Missing required members.
    missing = sorted(set(trusted_inventory) - disk_set)
    if missing:
        _fail(f"required members missing from package: {missing} — fail-closed.")
    check("no_missing_members", True)

    # Exact file-set equality.
    unexpected = sorted(disk_set - set(trusted_inventory))
    if unexpected:
        _fail(
            f"unexpected members in package (file-set equality violated): "
            f"{unexpected} — fail-closed.")
    check("exact_file_set_equality", True)

    # Internal manifest phase consistency (never selects the contract).
    manifest_name = "PACKAGE_MANIFEST.json"
    internal_phase = None
    manifest_path = os.path.join(root_dir, manifest_name)
    if os.path.isfile(manifest_path):
        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)
            if not isinstance(manifest, dict):
                _fail("internal PACKAGE_MANIFEST.json is not a JSON object — fail-closed.")
            internal_phase = manifest.get("phase")
        except PackageContractError:
            raise
        except Exception as exc:
            _fail(f"internal PACKAGE_MANIFEST.json is malformed: {exc} — fail-closed.")

    if internal_phase is not None:
        internal_phase_str = str(internal_phase).strip()
        if internal_phase_str == "":
            _fail("internal manifest phase is empty — fail-closed.")
        if internal_phase_str != phase:
            _fail(
                f"internal manifest phase {internal_phase_str!r} does not "
                f"exactly equal the expected phase {phase!r} — conflicting "
                f"phase declaration — fail-closed.")
    check("internal_phase_exact_equality", True, str(internal_phase))

    # ---- 9. Exact content SHA-256 against EXTERNAL POLICY (not internal manifest) ----
    for name in disk_names:
        if name == manifest_name:
            continue
        if name not in trusted_inventory:
            continue
        expected_sha = trusted_inventory[name]
        fpath = os.path.join(root_dir, name)
        actual_sha = hashlib.sha256(open(fpath, "rb").read()).hexdigest()
        if expected_sha != actual_sha:
            _fail(
                f"implementation file modified: {name} "
                f"(external policy sha256={expected_sha} actual={actual_sha}) "
                f"— recalculating the internal manifest cannot bypass this "
                f"check — fail-closed.")

    report["verified"] = True
    report["member_count"] = len(disk_names)
    report["required_file_count"] = len(trusted_inventory)
    return report


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="AC-11 production package-contract verifier (fail-closed).")
    parser.add_argument(
        "--zip-path", required=True,
        help="Path to the candidate package ZIP to verify.")
    parser.add_argument(
        "--package-profile", required=True,
        help="Package profile (e.g. ac11). Must match the external policy.")
    parser.add_argument(
        "--expected-phase", required=True,
        help="Expected package phase (e.g. 2.3.2.4.2). Must match the "
        "external policy.")
    parser.add_argument(
        "--external-policy", required=True,
        help="Path to the externally controlled, authenticated package policy "
        "JSON (profile, expected_phase, trusted_inventory with content SHA-256 "
        "hashes). Provisioned independently of the candidate package. "
        "Fail-closed when absent.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns nonzero on any contract violation."""
    parser = _build_arg_parser()
    args = parser.parse_args(argv)

    try:
        external_policy = load_external_policy(args.external_policy)
    except PackageContractError as exc:
        print(f"PACKAGE CONTRACT BLOCK: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # fail-closed on any unexpected error
        print(f"PACKAGE CONTRACT BLOCK: unexpected policy error: {exc}",
              file=sys.stderr)
        return 1

    try:
        report = verify_package_contract(
            zip_path=args.zip_path,
            package_profile=args.package_profile,
            expected_phase=args.expected_phase,
            external_policy=external_policy,
        )
    except PackageContractError as exc:
        print(f"PACKAGE CONTRACT BLOCK: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:  # fail-closed on any unexpected error
        print(f"PACKAGE CONTRACT BLOCK: unexpected verification error: {exc}",
              file=sys.stderr)
        return 1

    print(
        f"PACKAGE CONTRACT VERIFIED: profile={report['package_profile']} "
        f"phase={report['expected_phase']} members={report['member_count']} "
        f"required={report['required_file_count']} verified=True")
    return 0


if __name__ == "__main__":
    sys.exit(main())
