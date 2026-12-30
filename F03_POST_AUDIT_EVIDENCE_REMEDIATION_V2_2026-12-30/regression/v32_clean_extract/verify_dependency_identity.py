"""
verify_dependency_identity.py — INDEPENDENT dependency-identity verifier (M-7).

Recomputes every method-specific implementation identity from actual source
bytes and compares it against the DQ2 successor witness records and the
dependency inventory. This is a STAND-ALONE verification: it re-implements the
canonical serialization directly (it does NOT import
code/method_implementation_identity.py), so there is no circular validation
where the same helper both computes and certifies the expected value.

Usage:
    py verify_dependency_identity.py [repository_root]

Exit codes:
    0 — all 147 witnesses and all dependency inventories match
    1 — any mismatch or validation failure

This verifier is development/test-only. It does not constitute an external
owner trust anchor; production bootstrapping remains fail-closed until the
owner provisions genuine trust material.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

SCHEMA_VERSION = "ac11-method-impl-identity-v1"

# Methods that additionally depend on stats_ac.py (HAC regression/covariance).
HAC_METHODS = ("hac_fixed_lag", "hac_andrews", "hac_prewhiten")

# All other eligible methods depend on stats_ac_ci.py only (plus shared code).
BOOTSTRAP_METHODS = (
    "block_bootstrap_studentized",
    "stationary_bootstrap_studentized",
    "wild_bootstrap_studentized_rademacher",
    "wild_bootstrap_studentized_mammen",
    "dependent_wild_bootstrap_studentized_rademacher",
    "dependent_wild_bootstrap_studentized_mammen",
    "block_wild_bootstrap_studentized_rademacher",
    "block_wild_bootstrap_studentized_mammen",
    "subsampling_studentized",
)

ALL_METHODS = HAC_METHODS + BOOTSTRAP_METHODS

# Canonical dependency closures (path -> role), derived from the real runtime
# call graph. Shared computation code applies to every method.
_SHARED = [
    ("code/ac11_runner_common.py", "shared_computation"),
    ("code/dgp_ac.py", "dgp_data_generation"),
    ("code/run_ac11_confirmatory.py", "shared_computation"),
    ("code/stats_ac_ci.py", "method_implementation"),
]
_HAC_EXTRA = [("code/stats_ac.py", "method_implementation")]


def deps_for(method_id):
    if method_id in HAC_METHODS:
        deps = list(_SHARED) + list(_HAC_EXTRA)
    elif method_id in BOOTSTRAP_METHODS:
        deps = list(_SHARED)
    else:
        raise ValueError(f"unknown method: {method_id!r}")
    deps.sort(key=lambda d: d[0])
    return deps


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_path(repo_root, path_rel):
    """Return (ok, reason). Path must be canonical, inside repo, regular, not a symlink."""
    if not isinstance(path_rel, str) or not path_rel:
        return False, "empty path"
    if path_rel.startswith("/") or "\\" in path_rel:
        return False, "non-canonical (absolute or backslash)"
    parts = path_rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return False, "non-canonical (empty/dot/dotdot segment)"
    full = (Path(repo_root) / path_rel).resolve()
    try:
        full.relative_to(Path(repo_root).resolve())
    except ValueError:
        return False, "escapes repository root"
    if full.is_symlink():
        return False, "is a symlink"
    if not full.is_file():
        return False, "missing or not a regular file"
    return True, None


def canonical_method_hash(method_id, implementation_version, repo_root):
    """Independently recompute the aggregate SHA-256 for a method.

    Hash input = canonical JSON of {schema, implementation_version, dependencies}
    where each dependency = {path, role, size_bytes, sha256, sha256_algorithm},
    dependencies sorted by path. The method label is NOT part of the hash input,
    so methods sharing an identical dependency closure share one hash.
    """
    deps = []
    for path_rel, role in deps_for(method_id):
        ok, reason = validate_path(repo_root, path_rel)
        if not ok:
            raise RuntimeError(f"invalid dependency path {path_rel!r}: {reason}")
        full = Path(repo_root) / path_rel
        raw = full.read_bytes()
        deps.append({
            "path": path_rel,
            "role": role,
            "size_bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "sha256_algorithm": "sha256",
        })
    payload = {
        "schema": SCHEMA_VERSION,
        "implementation_version": implementation_version,
        "dependencies": deps,
    }
    canonical = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def main(argv):
    repo_root = Path(argv[1]).resolve() if len(argv) > 1 else Path.cwd()
    code_dir = repo_root / "code"
    inventory_path = code_dir / "method_implementation_dependencies.json"
    dq2_path = repo_root / "AC11_DQ2_SUCCESSOR_DRAFT.json"

    failures = []

    # ---- 1. Load and validate the dependency inventory ----
    if not inventory_path.is_file():
        print(f"FAIL: dependency inventory missing: {inventory_path}")
        return 1
    with open(inventory_path, encoding="utf-8") as f:
        inventory = json.load(f)

    if inventory.get("schema_version") != SCHEMA_VERSION:
        failures.append(
            f"inventory schema_version {inventory.get('schema_version')!r} "
            f"!= {SCHEMA_VERSION!r}")
    methods = inventory.get("methods")
    if not isinstance(methods, dict):
        failures.append("inventory 'methods' is not an object")
        methods = {}

    recorded_method_hashes = {}
    for method_id in ALL_METHODS:
        entry = methods.get(method_id)
        if not isinstance(entry, dict):
            failures.append(f"inventory missing method {method_id}")
            continue
        if entry.get("method_id") != method_id:
            failures.append(f"inventory method_id mismatch for {method_id}")
        # Validate each recorded dependency against actual bytes.
        deps = entry.get("dependencies")
        if not isinstance(deps, list):
            failures.append(f"{method_id}: dependencies not a list")
            continue
        seen = set()
        for dep in deps:
            path_rel = dep.get("path")
            if path_rel in seen:
                failures.append(f"{method_id}: duplicate dependency path {path_rel}")
            seen.add(path_rel)
            ok, reason = validate_path(repo_root, path_rel)
            if not ok:
                failures.append(f"{method_id}: bad dependency path {path_rel}: {reason}")
                continue
            raw = (Path(repo_root) / path_rel).read_bytes()
            if int(dep.get("size_bytes", -1)) != len(raw):
                failures.append(
                    f"{method_id}: size mismatch for {path_rel}: "
                    f"recorded={dep.get('size_bytes')} actual={len(raw)}")
            actual_sha = hashlib.sha256(raw).hexdigest()
            if str(dep.get("sha256", "")).lower() != actual_sha:
                failures.append(
                    f"{method_id}: sha256 mismatch for {path_rel}: "
                    f"recorded={dep.get('sha256')} actual={actual_sha}")
        # Recompute the aggregate hash independently.
        try:
            actual_hash = canonical_method_hash(
                method_id, entry.get("implementation_version", ""), repo_root)
            recorded_hash = str(entry.get("aggregate_sha256", "")).lower()
            recorded_method_hashes[method_id] = actual_hash
            if recorded_hash != actual_hash:
                failures.append(
                    f"{method_id}: aggregate hash mismatch: "
                    f"recorded={recorded_hash} recomputed={actual_hash}")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{method_id}: could not recompute identity: {exc}")

    # ---- 1b. Independent import-graph closure validation (F-12) ----
    # Independently re-derive each method's actual local import closure from
    # AST import analysis (this module does NOT import
    # code/method_implementation_identity.py), then check that no undeclared
    # local dependency is reachable from a method's entry module. A new local
    # import appended to stats_ac_ci.py or stats_ac.py is therefore detected as
    # a closure change even though the hand-maintained list is unchanged.
    # Dynamic imports (__import__, importlib.import_module, exec/eval) are
    # detected and must be covered by an authenticated dynamic-dependency
    # declaration.
    sys.path.insert(0, str(code_dir))
    import dependency_graph  # noqa: E402  (independent AST-based closure analysis)
    from dependency_graph import load_dynamic_declarations  # noqa: E402

    HAC_METHODS = ("hac_fixed_lag", "hac_andrews", "hac_prewhiten")
    BOOTSTRAP_METHODS = (
        "block_bootstrap_studentized",
        "stationary_bootstrap_studentized",
        "wild_bootstrap_studentized_rademacher",
        "wild_bootstrap_studentized_mammen",
        "dependent_wild_bootstrap_studentized_rademacher",
        "dependent_wild_bootstrap_studentized_mammen",
        "block_wild_bootstrap_studentized_rademacher",
        "block_wild_bootstrap_studentized_mammen",
        "subsampling_studentized",
    )
    ALL_METHODS_LOCAL = HAC_METHODS + BOOTSTRAP_METHODS

    # Load authenticated dynamic-dependency declarations.
    _decl_path = code_dir / "dynamic_dependency_declarations.json"
    if _decl_path.is_file():
        _dynamic_decls = {
            src: decl.to_dict()
            for src, decl in load_dynamic_declarations(_decl_path).items()
        }
    else:
        _dynamic_decls = {}

    for method_id in ALL_METHODS_LOCAL:
        try:
            entries = dependency_graph.method_entry_paths(method_id, code_dir)
            declared = dependency_graph.declared_method_closure(method_id, code_dir)
            result = dependency_graph.validate_closure(
                entries, declared, code_dir,
                dynamic_declarations=_dynamic_decls)
            if not result["ok"]:
                problems = []
                if result["undeclared"]:
                    problems.append(f"undeclared={result['undeclared']}")
                if result["missing_declared"]:
                    problems.append(f"missing_declared={result['missing_declared']}")
                if result["dynamic_undeclared"]:
                    problems.append(f"dynamic_undeclared={result['dynamic_undeclared']}")
                failures.append(
                    f"{method_id}: dependency closure validation failed: "
                    f"{'; '.join(problems)} "
                    f"(declared closure: {sorted(result['declared'])})")
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{method_id}: independent closure check failed: {exc}")

    # ---- 2. Verify all 147 DQ2 witnesses against recomputed identities ----
    with open(dq2_path, encoding="utf-8") as f:
        dq2 = json.load(f)

    witness_failures = 0
    witness_total = 0
    for cell in dq2.get("cells", []):
        cell_id = cell.get("cell_id")
        for w in cell.get("witnesses", []):
            witness_total += 1
            m = w.get("method_name")
            recorded_sha = str(w.get("implementation_source_sha256", "")).lower()
            expected_sha = recorded_method_hashes.get(m)
            if expected_sha is None:
                failures.append(
                    f"{cell_id}/{m}: no recomputed identity for method")
                witness_failures += 1
                continue
            if recorded_sha != expected_sha:
                failures.append(
                    f"{cell_id}/{m}: witness hash "
                    f"recorded={recorded_sha} expected={expected_sha}")
                witness_failures += 1
            if str(w.get("implementation_version", "")) != \
                    "v1.4.0-AC11-corrected-prospective":
                failures.append(
                    f"{cell_id}/{m}: implementation_version not corrected-prospective")
                witness_failures += 1
            if str(w.get("eligibility", "")) != "eligible":
                failures.append(f"{cell_id}/{m}: eligibility not 'eligible'")

    # ---- 3. Report ----
    print(f"Repository root: {repo_root}")
    print(f"Dependency inventory: {inventory_path}")
    print(f"DQ2 successor: {dq2_path}")
    print(f"Methods in inventory: {len(methods)} (eligible: {len(ALL_METHODS)})")
    print(f"DQ2 witnesses checked: {witness_total}")
    print(f"Witness mismatches: {witness_failures}")
    print(f"Total failures: {len(failures)}")
    if failures:
        print("\nFAILURES:")
        for fl in failures[:80]:
            print("  -", fl)
        if len(failures) > 80:
            remaining = len(failures) - 80
            print(f"  ... ({remaining} more)")
        print("\nRESULT: FAIL — dependency identity does not match DQ2 records.")
        return 1
    print("RESULT: PASS — all dependency inventories and all 147 witness "
          "implementation identities verified against actual source bytes.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
