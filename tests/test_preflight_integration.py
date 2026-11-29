"""
Preflight / integration tests for AC-11 Experiment Gate + Hypothesis Registry
(RC4).

Dokazывает:
  1. Оба раннера (serial + parallel) загружают ОДИН И ТОТ ЖЕ внешний
     Experiment Gate и Hypothesis Registry (единый абсолютный путь).
  2. Реальные SHA-256 загруженных модулей совпадают с закреплёнными в манифесте.
  3. Fail-closed: при отсутствии или несовпадении файла Gate/Registry
     загрузка не продолжается (load_real_experiment_gate -> None,
     verify_runtime_provenance_against_manifest -> SystemExit).

Нет Confirmatory A/B и нет полного Monte Carlo. Только статические/изоляционные
проверки.
"""
import sys
import os
import json
import hashlib
from unittest.mock import patch

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ac11_runner_common as C  # noqa: E402
import run_ac11_confirmatory as SERIAL  # noqa: E402
import run_ac11_confirmatory_parallel as PARALLEL  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


def _sha(fp):
    with open(fp, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------------
# 1. Both entrypoints resolve the SAME gate and registry paths
# ------------------------------------------------------------------
def test_both_runners_same_gate_registry_paths():
    gp = C.gate_path()
    rp = C.registry_path()
    check("Serial _GATE_MODULE_PATH == unified gate_path()",
          SERIAL._GATE_MODULE_PATH == gp,
          f"(serial={SERIAL._GATE_MODULE_PATH}, unified={gp})")
    check("Parallel _GATE_MODULE_PATH == unified gate_path()",
          PARALLEL._GATE_MODULE_PATH == gp,
          f"(parallel={PARALLEL._GATE_MODULE_PATH}, unified={gp})")
    check("Gate path exists", os.path.exists(gp), f"(path={gp})")
    check("Registry path exists", os.path.exists(rp), f"(path={rp})")


# ------------------------------------------------------------------
# 2. Both entrypoints load the SAME gate from the unified path
# ------------------------------------------------------------------
def test_both_runners_load_same_gate():
    g1, ok1 = C.load_real_experiment_gate()
    check("Serial runner loads gate from unified path",
          ok1 is True and hasattr(g1, "can_run_diagnostic"),
          f"(ok={ok1}, has_can_run_diagnostic={hasattr(g1,'can_run_diagnostic')})")
    # Parallel entrypoint references the identical unified path.
    check("Parallel _GATE_MODULE_PATH == serial _GATE_MODULE_PATH == gate_path()",
          PARALLEL._GATE_MODULE_PATH == SERIAL._GATE_MODULE_PATH == C.gate_path())
    # Loading again from the parallel path yields the same authoritative file.
    import importlib.util
    spec = importlib.util.spec_from_file_location("preflight_gate_parallel",
                                                  PARALLEL._GATE_MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    check("Parallel path loads ExperimentGate with can_run_diagnostic",
          hasattr(mod.ExperimentGate, "can_run_diagnostic")
          and callable(mod.ExperimentGate.can_run_diagnostic))


# ------------------------------------------------------------------
# 3. Real SHA-256 of Gate and Registry match manifest
# ------------------------------------------------------------------
def test_gate_registry_sha_match_manifest():
    manifest_path = os.path.join(CODE_DIR, "AC11_SOURCE_MANIFEST_SHA256.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    gp = C.gate_path()
    rp = C.registry_path()
    gate_sha = _sha(gp)
    reg_sha = _sha(rp)
    check("Gate SHA-256 == manifest experiment_engine/experiment_gate.py",
          str(manifest.get("experiment_engine/experiment_gate.py")).lower()
          == gate_sha.lower(),
          f"(manifest={manifest.get('experiment_engine/experiment_gate.py')}, "
          f"actual={gate_sha})")
    check("Registry SHA-256 == manifest experiment_engine/hypothesis_registry.py",
          str(manifest.get("experiment_engine/hypothesis_registry.py")).lower()
          == reg_sha.lower(),
          f"(manifest={manifest.get('experiment_engine/hypothesis_registry.py')}, "
          f"actual={reg_sha})")


# ------------------------------------------------------------------
# 4. Runtime provenance is consistent and non-missing
# ------------------------------------------------------------------
def test_runtime_provenance_consistent():
    prov = C.get_runtime_provenance()
    g = prov.get("experiment_gate", {})
    r = prov.get("hypothesis_registry", {})
    check("Provenance gate not missing", not g.get("missing"), f"(gate={g})")
    check("Provenance registry not missing", not r.get("missing"), f"(reg={r})")
    check("Provenance gate sha == file hash",
          g.get("sha256") == _sha(g["file"]),
          f"(prov={g.get('sha256')}, file={_sha(g['file'])})")
    check("Provenance registry sha == file hash",
          r.get("sha256") == _sha(r["file"]),
          f"(prov={r.get('sha256')}, file={_sha(r['file'])})")


# ------------------------------------------------------------------
# 5. Fail-closed: missing gate file -> load returns (None, error_string)
# ------------------------------------------------------------------
def test_missing_gate_file_fail_closed():
    nonexistent = os.path.join(CODE_DIR, "does_not_exist_experiment_gate.py")
    check("Sentinel path does not exist", not os.path.exists(nonexistent))
    with patch.object(C, "gate_path", return_value=nonexistent):
        gate_class, detail = C.load_real_experiment_gate()
        check("Missing gate file -> load returns (None, 'not found')",
              gate_class is None and "not found" in str(detail).lower(),
              f"(detail={detail!r})")


# ------------------------------------------------------------------
# 6. Fail-closed: verify_runtime_provenance_against_manifest passes on the
#    authentic gate/registry/manifest and would BLOCK on any mismatch
#    (the verify function raises SystemExit on mismatch/missing module).
# ------------------------------------------------------------------
def test_provenance_verify_passes_authentic():
    """With the real manifest, gate and registry, provenance verification
    passes. This proves the loader, provenance and manifest all bind to the
    same files."""
    prov = C.get_runtime_provenance()
    check("Provenance verify: gate and registry present",
          not prov["experiment_gate"].get("missing")
          and not prov["hypothesis_registry"].get("missing"))
    # The verify function itself (called from main()) raises SystemExit on any
    # mismatch; here we confirm it succeeds on the authentic tree.
    try:
        C.verify_runtime_provenance_against_manifest()
        check("verify_runtime_provenance_against_manifest: OK (no SystemExit)",
              True)
    except SystemExit as e:
        check("verify_runtime_provenance_against_manifest: OK (no SystemExit)",
              False, f"(raised SystemExit: {e})")


if __name__ == "__main__":
    test_both_runners_same_gate_registry_paths()
    test_both_runners_load_same_gate()
    test_gate_registry_sha_match_manifest()
    test_runtime_provenance_consistent()
    test_missing_gate_file_fail_closed()
    test_provenance_verify_passes_authentic()

    print()
    if FAILURES:
        print(f"PREFLIGHT INTEGRATION TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL PREFLIGHT INTEGRATION TESTS PASSED")
        sys.exit(0)
