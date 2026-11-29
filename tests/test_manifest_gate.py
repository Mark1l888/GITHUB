"""
Tests for SHA-256 manifest consistency (DEFECT-015) and Experiment Gate
integration (DEFECT-007).
"""
import sys
import os
import json
import hashlib
import importlib.util

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

# Unified HYBRID root resolution (RC4 path-remediation).
import ac11_runner_common  # noqa: E402
HYBRID_ROOT = ac11_runner_common.hybrid_root()

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ===========================================================================
# DEFECT-015: SHA-256 manifest consistency
# ===========================================================================

def _resolve_manifest_file(fname):
    """Resolve the actual file path for a manifest entry.

    Staging modules live under CODE_DIR. External runtime modules (Experiment
    Gate, Hypothesis Registry) are loaded from research_platform by file path,
    so their manifest keys are path-relative (e.g.
    "experiment_engine/experiment_gate.py") and must be resolved against
    research_platform, not CODE_DIR.

    Uses the unified HYBRID root (hybrid_root()) so the same resolution works
    in GITHUB and RC staging layouts.
    """
    fp_staging = os.path.join(CODE_DIR, fname)
    if os.path.exists(fp_staging):
        return fp_staging
    # External module: resolve under research_platform/experiment_engine via
    # the unified HYBRID root, not a hardcoded number of ".." transitions.
    fp_rp = os.path.join(HYBRID_ROOT, "research_platform", fname)
    if os.path.exists(fp_rp):
        return fp_rp
    return None


def test_manifest_matches_actual_files():
    """SHA256_MANIFEST.json must match the actual content of each source file."""
    manifest_path = os.path.join(CODE_DIR, "SHA256_MANIFEST.json")
    assert os.path.exists(manifest_path), "SHA256_MANIFEST.json missing"

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    manifest_hash = manifest.pop("_manifest_hash", None)

    for fname, recorded_hash in manifest.items():
        fp = _resolve_manifest_file(fname)
        assert fp is not None, f"Manifest lists {fname} but file missing"
        with open(fp, "rb") as fh:
            actual = hashlib.sha256(fh.read()).hexdigest()
        check(f"DEFECT-015: {fname} hash matches manifest",
              actual == recorded_hash,
              f"(recorded={recorded_hash[:16]}... actual={actual[:16]}...)")

    h_all = hashlib.sha256()
    for f in sorted(manifest.keys()):
        h_all.update(manifest[f].encode("utf-8"))
        h_all.update(b"\0")
    computed_manifest_hash = h_all.hexdigest()
    check("DEFECT-015: _manifest_hash matches recomputed hash",
          computed_manifest_hash == manifest_hash,
          f"(recorded={manifest_hash[:16]}... computed={computed_manifest_hash[:16]}...)")


def test_manifest_includes_all_executable_modules():
    """Manifest must include every .py module that is imported/executed."""
    manifest_path = os.path.join(CODE_DIR, "SHA256_MANIFEST.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    manifest.pop("_manifest_hash", None)

    code_files = set(f for f in os.listdir(CODE_DIR)
                     if f.endswith(".py") and f not in ("gen_manifest.py", "make_manifest.py"))
    manifest_files = set(manifest.keys())
    missing = code_files - manifest_files
    check("DEFECT-015: manifest includes all executable modules",
          len(missing) == 0, f"(missing={missing})")


# ===========================================================================
# Regression test: source_content_hash_manifest covers all executed modules
# ===========================================================================

def test_source_hash_includes_runner_common():
    """source_content_hash_manifest() must include ac11_runner_common and
    run_ac11_confirmatory so that changes to any executed module are
    detected by checkpoint/resume provenance validation."""
    import run_ac11_confirmatory_parallel as pr

    h = pr.source_content_hash_manifest()
    assert h, "source hash must not be empty"

    # Verify each expected module is included by recomputing individual hashes.
    import sys, hashlib
    expected_modules = ["ac11_runner_common", "dgp_ac", "stats_ac_ci",
                        "stats_ac", "dev_tasks", "run_ac11_confirmatory_parallel"]
    if "run_ac11_confirmatory" in sys.modules:
        expected_modules.append("run_ac11_confirmatory")

    h_combined = hashlib.sha256()
    for mod_name in sorted(expected_modules):
        mod = sys.modules.get(mod_name)
        assert mod is not None, f"module {mod_name} not imported"
        mod_file = getattr(mod, "__file__", None)
        assert mod_file is not None and os.path.exists(mod_file), \
            f"module {mod_name} has no real file: {mod_file!r}"
        with open(mod_file, "rb") as fh:
            content_hash = hashlib.sha256(fh.read()).hexdigest()
        h_combined.update(content_hash.encode("utf-8"))
        h_combined.update(b"\0")

    check("source hash includes ac11_runner_common + all executed modules",
          h == h_combined.hexdigest(),
          f"(computed={h[:16]}..., expected={h_combined.hexdigest()[:16]}...)")


def test_source_hash_detects_runner_common_change():
    """source_content_hash_manifest() must change if ac11_runner_common.py
    is modified (provenance gap fix: previously ac11_runner_common was not
    hashed, so changes to it were invisible to checkpoint validation)."""
    import run_ac11_confirmatory_parallel as pr

    h1 = pr.source_content_hash_manifest()

    # Recompute hash excluding ac11_runner_common (old behaviour).
    import sys, hashlib
    h_combined_without_common = hashlib.sha256()
    for mod_name in sorted(["dgp_ac", "stats_ac_ci", "stats_ac", "dev_tasks",
                            "run_ac11_confirmatory_parallel"]):
        mod = sys.modules.get(mod_name)
        mod_file = getattr(mod, "__file__", None)
        with open(mod_file, "rb") as fh:
            content_hash = hashlib.sha256(fh.read()).hexdigest()
        h_combined_without_common.update(content_hash.encode("utf-8"))
        h_combined_without_common.update(b"\0")

    check("source hash differs from old 5-module hash (ac11_runner_common now included)",
          h1 != h_combined_without_common.hexdigest(),
          f"(new={h1[:16]}..., old-5mod={h_combined_without_common.hexdigest()[:16]}...)")


# ===========================================================================
# DEFECT-007: Experiment Gate integration
# ===========================================================================

def test_experiment_gate_imported_in_runners():
    """Both runners must have _HAS_EXPERIMENT_GATE = True (gate loaded)."""
    for mod_name in ["run_ac11_confirmatory", "run_ac11_confirmatory_parallel"]:
        mod = __import__(mod_name)
        has_gate = getattr(mod, "_HAS_EXPERIMENT_GATE", False)
        check(f"DEFECT-007 [{mod_name}]: Experiment Gate loaded",
              has_gate)


def test_experiment_gate_module_loadable():
    """ExperimentGate module file must exist and be loadable by file path."""
    gate_path = ac11_runner_common.gate_path()
    available = os.path.exists(gate_path)
    check("DEFECT-007: Experiment Gate module file exists",
          available, f"(path={gate_path})")
    if available:
        try:
            spec = importlib.util.spec_from_file_location("gate_test", gate_path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            has_class = hasattr(mod, "ExperimentGate")
            has_method = has_class and hasattr(mod.ExperimentGate, "can_run_confirmatory")
            check("DEFECT-007: Experiment Gate class and method present",
                  has_class and has_method,
                  f"(class={has_class}, method={has_method})")
        except Exception as e:
            check("DEFECT-007: Experiment Gate module loads without error",
                  False, f"(error: {e})")


def test_experiment_gate_blocks_without_approval():
    """ExperimentGate.can_run_confirmatory must BLOCK when critic_signoff is
    not APPROVED (no self-approval allowed)."""
    gate_path = ac11_runner_common.gate_path()
    if not os.path.exists(gate_path):
        check("DEFECT-007: Gate blocks without approval", False,
              "(gate module file missing)")
        return
    try:
        spec = importlib.util.spec_from_file_location("gate_test2", gate_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        gate = mod.ExperimentGate()
        verdict = gate.can_run_confirmatory(
            hypothesis_id="AC-11-TEST",
            data_version="v1.3.0-AC11",
            params={"n_rep": 10000},
            data_source="synthetic",
            protocol="test",
            metrics={"primary_metric": "ci_coverage"},
            critic_signoff=None,
            critic_id=None,
        )
        check("DEFECT-007: Gate BLOCKs without critic signoff",
              verdict.verdict == mod.BLOCK,
              f"(verdict={verdict.verdict})")
    except Exception as e:
        check("DEFECT-007: Gate blocks without approval", False,
              f"(error: {e})")


def test_serial_runner_has_gate_check():
    """Serial runner main() must contain Experiment Gate check."""
    src_path = os.path.join(CODE_DIR, "run_ac11_confirmatory.py")
    with open(src_path, "r", encoding="utf-8") as f:
        src = f.read()
    check("DEFECT-007: Serial runner has Experiment Gate check",
          "Experiment Gate" in src and "can_run_confirmatory" in src,
          "(gate check present in source)")


def test_parallel_runner_has_gate_check():
    """Parallel runner main() must contain Experiment Gate check."""
    src_path = os.path.join(CODE_DIR, "run_ac11_confirmatory_parallel.py")
    with open(src_path, "r", encoding="utf-8") as f:
        src = f.read()
    check("DEFECT-007: Parallel runner has Experiment Gate check",
          "Experiment Gate" in src and "can_run_confirmatory" in src,
          "(gate check present in source)")


# ===========================================================================
# Run all
# ===========================================================================

if __name__ == "__main__":
    test_manifest_matches_actual_files()
    test_manifest_includes_all_executable_modules()
    test_source_hash_includes_runner_common()
    test_source_hash_detects_runner_common_change()
    test_experiment_gate_imported_in_runners()
    test_experiment_gate_module_loadable()
    test_experiment_gate_blocks_without_approval()
    test_serial_runner_has_gate_check()
    test_parallel_runner_has_gate_check()

    print()
    if FAILURES:
        print(f"MANIFEST/GATE TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL MANIFEST/GATE TESTS PASSED")
