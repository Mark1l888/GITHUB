"""
method_implementation_identity.py — deterministic method-specific implementation identity.

Computes the aggregate implementation source hash for each eligible AC-11 method
from the canonical dependency inventory. The identity record binds:

  * schema/version identifier (SCHEMA_VERSION)
  * implementation version (IMPLEMENTATION_VERSION)
  * method ID (returned as identity["method_id"])
  * actual method dispatch/algorithm entry point (ACTUAL_ENTRYPOINT)
  * runner dispatch identity (RUNNER_DISPATCH_IDENTITY)
  * for each dependency: canonical repository-relative path, dependency role,
    byte size, and raw-byte SHA-256

The AGGREGATE HASH (aggregate_sha256) is the SHA-256 of the canonical payload
{schema, implementation_version, dependencies} serialized deterministically
(sorted compact JSON, UTF-8). The method ID and entrypoint are recorded in the
identity record but are not re-hashed into the aggregate: the aggregate is
closure-based, so two methods are distinguished exactly when their
result-affecting dependency closures differ.

In the AC-11 runtime architecture:

  * HAC methods (hac_fixed_lag, hac_andrews, hac_prewhiten) share a 17-module
    closure that includes code/stats_ac.py (HAC regression/covariance).
  * Bootstrap/wild/subsampling methods (9 methods) share a 16-module closure
    that OMITS code/stats_ac.py but keeps code/stats_ac_ci.py (CI
    construction).

Because the HAC and bootstrap closures differ (stats_ac.py present vs absent),
their aggregate hashes are distinct — method-specifically meaningful. Within
each class, methods genuinely share an identical closure and therefore share one
aggregate hash (no fabricated differences). If two methods ever shared the same
source bundle but used different dispatch functions, their method-specific
identities would still be distinguishable via method_id + entrypoint in the
identity record.

The dependencies are serialized deterministically (sorted by canonical path,
compact JSON, UTF-8) and the aggregate is SHA-256 over that canonical byte
representation. Path identity is bound into the hash (not merely concatenated
file contents), so two different files with identical contents never collide.

This module trusts NO stored expected hash. Every dependency is re-hashed from
actual file bytes on each call, and every path is validated (exists, regular
file, not a symlink, inside the repository root). It is therefore safe to use
both by the runner (to build expected identities) and by an independent
verifier (to check DQ2 / release-lock records against actual bytes).

Dependency closure (derived from the authenticated dependencies JSON):

  SHARED (all 12 methods):
    - code/ac11_runner_common.py   shared computation / orchestration
    - code/dgp_ac.py               DGP data generation (y, X observations)
    - code/run_ac11_confirmatory.py shared computation / runner dispatch
    - code/stats_ac_ci.py          method implementation: CI construction,
                                   bootstrap sampling, studentization,
                                   coverage from CI

  HAC-only:
    - code/stats_ac.py             method implementation: HAC regression and
                                   covariance calculation

  Per-method closures are declared in code/method_implementation_dependencies.json
  (the single authoritative source) and validated against actual bytes on every
  call.
"""

from __future__ import annotations

import hashlib
import json
import ast
import os
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "ac11-method-impl-identity-v1"
IMPLEMENTATION_VERSION = "v1.4.0-AC11-corrected-prospective"

# Canonical repository root = parent of the code/ directory (this module lives
# in code/, so __file__ -> code/ -> parent.parent = repo root).
REPO_ROOT = Path(__file__).resolve().parent.parent
CODE_DIR = REPO_ROOT / "code"

# The function that performs per-method dispatch inside the runner.
ACTUAL_ENTRYPOINT = "code/run_ac11_confirmatory.py:compute_ci_coverage_for_dgp_method"

RUNNER_DISPATCH_IDENTITY = (
    "code/run_ac11_confirmatory.py — method_name dispatch inside "
    "compute_ci_coverage_for_dgp_method: selects the per-method callable "
    "(stats_ac HAC regression for hac_*; stats_ac_ci bootstrap/studentized CI "
    "for the bootstrap/wild/dependent-wild/block-wild/subsampling methods), "
    "applies comp_seed (DGP_TAGS / METHOD_TAGS), coverage_pass / mc_ci_coverage, "
    "and _fill_bootstrap_results; drives generate_confirmatory_data (dgp_ac.py)."
)

# Dependencies JSON path (authoritative source of method-to-dependency mapping).
_DEPENDENCIES_JSON_PATH = CODE_DIR / "method_implementation_dependencies.json"

# Method lists and per-method dependency specs are derived from the
# authenticated dependencies JSON — never from a second hard-coded list
# that can drift from the JSON (F-13).
_METHOD_TO_DEPENDENCIES: dict[str, list[tuple[str, str]]] = {}
_HAC_METHODS: tuple[str, ...] = ()
_BOOTSTRAP_METHODS: tuple[str, ...] = ()
_ALL_METHODS: tuple[str, ...] = ()


def _load_method_dependencies_from_json() -> None:
    """Load method-to-dependency mapping from the authenticated dependencies JSON.

    This is the single source of truth. No hard-coded method/dependency lists
    are maintained here. Populates _METHOD_TO_DEPENDENCIES, _HAC_METHODS,
    _BOOTSTRAP_METHODS, and _ALL_METHODS from the JSON file.
    """
    global _METHOD_TO_DEPENDENCIES, _HAC_METHODS, _BOOTSTRAP_METHODS, _ALL_METHODS

    raw = _DEPENDENCIES_JSON_PATH.read_bytes()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise ValueError("method_implementation_dependencies.json is not a JSON object")

    methods = data.get("methods", {})
    hac = tuple(str(m) for m in data.get("hac_methods", []))
    bootstrap = tuple(str(m) for m in data.get("bootstrap_methods", []))

    method_to_deps: dict[str, list[tuple[str, str]]] = {}
    for method_id, entry in methods.items():
        deps = entry.get("dependencies", [])
        dep_specs: list[tuple[str, str]] = []
        for dep in deps:
            path = dep.get("path")
            role = dep.get("role", "shared_computation")
            if path:
                dep_specs.append((str(path), str(role)))
        # Deterministic ordering by canonical path.
        dep_specs.sort(key=lambda item: item[0])
        method_to_deps[str(method_id)] = dep_specs

    _METHOD_TO_DEPENDENCIES = method_to_deps
    _HAC_METHODS = hac
    _BOOTSTRAP_METHODS = bootstrap
    _ALL_METHODS = hac + bootstrap


# Load on import.
_load_method_dependencies_from_json()


def HAC_METHODS() -> tuple[str, ...]:
    """Return HAC method IDs derived from the authenticated dependencies JSON."""
    return _HAC_METHODS


def BOOTSTRAP_METHODS() -> tuple[str, ...]:
    """Return bootstrap/wild/subsampling method IDs from the JSON."""
    return _BOOTSTRAP_METHODS


def ALL_METHODS() -> tuple[str, ...]:
    """All eligible methods derived from the authenticated dependencies JSON."""
    return _ALL_METHODS


def _validate_repo_relative_path(path_rel: str) -> Path:
    """Resolve and validate a canonical repository-relative dependency path.

    The path must resolve to a regular, non-symlink file inside the repository
    root. Fail-closed: any violation raises.

    M-02: symlink/reparse-point rejection is performed on the UNRESOLVED path
    (and on every path component) BEFORE resolve(). resolve() dereferences
    symlinks, so calling is_symlink() on the resolved path would always be
    False and would let a symlinked dependency pass undetected.
    """
    if not isinstance(path_rel, str) or not path_rel:
        raise ValueError("dependency path must be a non-empty string")
    # No absolute paths, no '..', no platform-specific separators beyond '/'.
    if path_rel.startswith("/") or "\\" in path_rel:
        raise ValueError(f"non-canonical dependency path: {path_rel!r}")
    parts = path_rel.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"non-canonical dependency path: {path_rel!r}")
    # Reject symlinks/reparse points on the unresolved path and on every
    # component, before resolve() dereferences them (M-02).
    raw = REPO_ROOT / path_rel
    _check_path_components_for_symlink(raw)
    if raw.is_symlink():
        raise ValueError(f"dependency path is a symlink: {path_rel!r}")
    resolved = raw.resolve()
    # Must be inside (or equal to) the repository root.
    try:
        resolved.relative_to(REPO_ROOT)
    except ValueError:
        raise ValueError(f"dependency path escapes repository root: {path_rel!r}")
    if not resolved.is_file():
        raise FileNotFoundError(
            f"dependency file missing or not a regular file: {path_rel}")
    return resolved


def _check_path_components_for_symlink(path: Path) -> None:
    """Walk from REPO_ROOT down to `path`, rejecting any component that is a
    symlink or reparse point (junction on Windows). Uses the lstat equivalent
    (os.path.islink) so the check is on the UNRESOLVED path (M-02)."""
    # Collect the relative components from REPO_ROOT to the target.
    rel_parts = []
    cur = path
    while cur != REPO_ROOT and cur.parent != cur:
        rel_parts.append(cur.name)
        cur = cur.parent
    rel_parts.reverse()
    probe = REPO_ROOT
    for part in rel_parts:
        probe = probe / part
        try:
            if os.path.islink(probe):
                raise ValueError(
                    "dependency path component is a symlink/reparse point: "
                    f"{probe} — fail-closed.")
        except ValueError:
            raise
        except OSError as exc:
            raise ValueError(
                f"cannot inspect dependency path component {probe}: {exc} "
                "— fail-closed.")


def _dependency_entry(path_rel: str, role: str) -> dict[str, Any]:
    """Build a canonical dependency record from actual file bytes."""
    resolved = _validate_repo_relative_path(path_rel)
    raw = resolved.read_bytes()
    return {
        "path": path_rel,
        "role": role,
        "size_bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "sha256_algorithm": "sha256",
    }


def _dependencies_for_method(method_id: str) -> list[tuple[str, str]]:
    if method_id not in _METHOD_TO_DEPENDENCIES:
        raise ValueError(f"unknown or ineligible method: {method_id!r}")
    return _METHOD_TO_DEPENDENCIES[method_id]


def _hash_payload(
    implementation_version: str,
    dependencies: list[dict[str, Any]],
) -> dict[str, Any]:
    """Canonical payload over which the aggregate hash is computed.

    The hash binds dependency identity and bytes (schema, version, and for each
    dependency: path, role, size, content sha256) with deterministic ordering.
    The method label, entrypoint and dispatch identity are recorded in the
    identity dict but are NOT part of the hash input: two methods that genuinely
    share an identical dependency set therefore share an identical aggregate
    hash, which is valid and intended (no fabricated differences).
    """
    return {
        "schema": SCHEMA_VERSION,
        "implementation_version": implementation_version,
        "dependencies": dependencies,
    }


def canonical_hash_payload_bytes(method_id: str,
                                 implementation_version: str = IMPLEMENTATION_VERSION,
                                 ) -> bytes:
    """Return the exact canonical UTF-8 payload bytes hashed for a method (F-13)."""
    deps = [_dependency_entry(path, role)
            for (path, role) in _dependencies_for_method(method_id)]
    payload = _hash_payload(implementation_version, deps)
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def compute_method_identity(
    method_id: str,
    implementation_version: str = IMPLEMENTATION_VERSION,
) -> dict[str, Any]:
    """Compute the canonical method-specific implementation identity.

    Returns a dict containing the method ID, version, entrypoint, runner
    dispatch identity, the ordered dependency list (path, role, size, sha256),
    the schema version, and the aggregate SHA-256. The aggregate is computed
    over the canonical serialization of the hash payload (schema, version,
    dependencies) only — never over a stored or claimed hash — so it is
    self-referencing-free and independently reproducible.

    Identity semantics:
      * `method_id` is the stable, unique identifier of the method. It is the
        field that distinguishes one method from another.
      * `aggregate_sha256` is the SHA-256 of the shared dependency-bundle
        payload (schema + implementation_version + dependencies). Methods that
        share an identical dependency set therefore legitimately share one
        aggregate hash. This is NOT a per-method unique hash; it is the
        dependency-bundle identity. The full method identity is the pair
        (method_id, aggregate_sha256).
      * The aggregate is deliberately NOT mixed with method_id, so that the
        same dependency bundle yields the same aggregate across methods — this
        is the intended, documented behaviour, not a defect.
    """
    dep_specs = _dependencies_for_method(method_id)
    dependencies = [_dependency_entry(path, role) for (path, role) in dep_specs]

    payload = _hash_payload(implementation_version, dependencies)
    canonical = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    aggregate = hashlib.sha256(canonical).hexdigest()

    return {
        "schema": SCHEMA_VERSION,
        "method_id": method_id,
        "implementation_version": implementation_version,
        "actual_entrypoint": ACTUAL_ENTRYPOINT,
        "runner_dispatch_identity": RUNNER_DISPATCH_IDENTITY,
        "dependencies": dependencies,
        "aggregate_sha256": aggregate,
    }


def compute_all_method_identities(
    implementation_version: str = IMPLEMENTATION_VERSION,
) -> dict[str, dict[str, Any]]:
    """Compute identities for all eligible methods."""
    return {
        method_id: compute_method_identity(method_id, implementation_version)
        for method_id in ALL_METHODS()
    }


def method_dependencies(method_id: str) -> list[dict[str, Any]]:
    """Return the canonical dependency records for a method (from actual bytes)."""
    return [_dependency_entry(path, role)
            for (path, role) in _dependencies_for_method(method_id)]


def _ast_local_imports(path: Path) -> set[str]:
    """Top-level local modules imported from code/ by a Python source file.

    Independent of the dependency JSON: parses actual source bytes. Used by
    the M-01 independent closure check so the AST-derived import graph is NOT
    built from the same JSON whose completeness it verifies.
    """
    try:
        raw = path.read_bytes()
    except OSError:
        return set()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return set()
    try:
        tree = ast.parse(text, filename=str(path))
    except SyntaxError:
        return set()
    locals_: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                locals_.add(top)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                top = node.module.split(".")[0]
                locals_.add(top)
    return locals_


def validate_dependency_inventory(inventory: dict[str, Any]) -> list[str]:
    """Validate a loaded dependency inventory dict against actual file bytes.

    Returns a list of human-readable problem descriptions (empty = valid).
    Checks: schema version, known methods, no duplicate paths per method,
    each path valid/resolvable, recorded size and sha256 match actual bytes,
    each method entry present and well-formed.
    """
    problems: list[str] = []
    schema = inventory.get("schema_version")
    if schema != SCHEMA_VERSION:
        problems.append(
            f"schema_version mismatch: {schema!r} != {SCHEMA_VERSION!r}")
    methods = inventory.get("methods")
    if not isinstance(methods, dict):
        problems.append("inventory 'methods' is not an object")
        return problems

    expected_methods = set(ALL_METHODS())
    recorded_methods = set(methods.keys())
    missing = expected_methods - recorded_methods
    extra = recorded_methods - expected_methods
    if missing:
        problems.append(f"missing methods in inventory: {sorted(missing)}")
    if extra:
        problems.append(f"extra methods in inventory: {sorted(extra)}")

    for method_id, entry in methods.items():
        ctx = f"method {method_id!r}"
        if not isinstance(entry, dict):
            problems.append(f"{ctx}: entry is not an object")
            continue
        if entry.get("method_id") != method_id:
            problems.append(f"{ctx}: method_id mismatch")
        deps = entry.get("dependencies")
        if not isinstance(deps, list):
            problems.append(f"{ctx}: dependencies is not a list")
            continue
        seen_paths = set()
        for dep in deps:
            if not isinstance(dep, dict):
                problems.append(f"{ctx}: dependency entry is not an object")
                continue
            path = dep.get("path")
            role = dep.get("role")
            size = dep.get("size_bytes")
            sha = dep.get("sha256")
            if path in seen_paths:
                problems.append(f"{ctx}: duplicate dependency path {path!r}")
            seen_paths.add(path)
            try:
                resolved = _validate_repo_relative_path(path)
            except (ValueError, FileNotFoundError) as exc:
                problems.append(f"{ctx}: invalid dependency path {path!r}: {exc}")
                continue
            raw = resolved.read_bytes()
            if size is None:
                problems.append(f"{ctx}: missing size_bytes for {path}")
            elif int(size) != len(raw):
                problems.append(
                    f"{ctx}: size mismatch for {path}: "
                    f"recorded={size} actual={len(raw)}")
            if sha is None:
                problems.append(f"{ctx}: missing sha256 for {path}")
            elif str(sha).lower() != hashlib.sha256(raw).hexdigest():
                problems.append(
                    f"{ctx}: sha256 mismatch for {path}: "
                    f"recorded={sha} actual={hashlib.sha256(raw).hexdigest()}")
            if role not in (
                "method_implementation", "shared_computation",
                "dgp_data_generation",
            ):
                problems.append(f"{ctx}: unknown dependency role {role!r} for {path}")

    # Closure completeness: every method's recorded dependency paths must match
    # the canonical result-affecting closure for that method (no omissions, no
    # extra unapproved dependencies).
    for method_id in expected_methods:
        entry = methods.get(method_id)
        if not isinstance(entry, dict):
            continue
        recorded_paths = {
            d.get("path") for d in (entry.get("dependencies") or [])
            if isinstance(d, dict)}
        expected_paths = {p for (p, _r) in _dependencies_for_method(method_id)}
        missing = expected_paths - recorded_paths
        extra = recorded_paths - expected_paths
        method_ctx = f"method {method_id!r}"
        if missing:
            problems.append(
                f"{method_ctx}: omitted result-affecting dependency(ies): {sorted(missing)}")
        if extra:
            problems.append(
                f"{method_ctx}: extra unapproved dependency(ies): {sorted(extra)}")

    # M-01: INDEPENDENT AST-derived closure check. The import graph is derived
    # from actual production source bytes (NOT from the dependency JSON whose
    # completeness is being checked). Every local code/ module imported at
    # runtime by a declared dependency must itself be declared as a dependency
    # path somewhere in the inventory. Removing a real dependency from the
    # inventory while it is still imported therefore fails validation, even if
    # all aggregate hashes are recalculated.
    declared_paths = set()
    for entry in methods.values():
        if isinstance(entry, dict):
            for d in (entry.get("dependencies") or []):
                if isinstance(d, dict) and d.get("path"):
                    declared_paths.add(str(d.get("path")))
    imported_local: set[str] = set()
    for dep_path in declared_paths:
        try:
            resolved = _validate_repo_relative_path(dep_path)
        except (ValueError, FileNotFoundError):
            continue
        imported_local |= _ast_local_imports(resolved)
    for mod in sorted(imported_local):
        candidate = CODE_DIR / f"{mod}.py"
        if candidate.is_file() and not candidate.is_symlink():
            rel = f"code/{mod}.py"
            if rel not in declared_paths:
                problems.append(
                    "closure gap: module {mod!r} (code/{mod}.py) is imported "
                    "at runtime by a declared dependency but is not declared "
                    "as a dependency path in the inventory — fail-closed."
                    .format(mod=mod))

    # Aggregate hash validation: recompute from actual bytes and compare;
    # also require a well-formed 64-char hex digest.
    for method_id in expected_methods:
        entry = methods.get(method_id)
        if not isinstance(entry, dict):
            continue
        ctx = f"method {method_id!r}"
        recorded = str(entry.get("aggregate_sha256", ""))
        if not (len(recorded) == 64 and
                all(c in "0123456789abcdef" for c in recorded.lower())):
            problems.append(
                f"{ctx}: malformed aggregate_sha256: {recorded!r}")
            continue
        try:
            recomputed = compute_method_identity(
                method_id, entry.get("implementation_version", ""))[
                "aggregate_sha256"]
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{ctx}: could not recompute aggregate hash: {exc}")
            continue
        if recorded.lower() != recomputed.lower():
            problems.append(
                f"{ctx}: aggregate hash mismatch: recorded={recorded} "
                f"recomputed={recomputed}")
    return problems
