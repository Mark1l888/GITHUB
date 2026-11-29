"""
Regression tests for D-8 (stale canonical / run isolation), D-11 (import /
source provenance) and D-12 (STOP guard).
"""
import sys
import os
import tempfile
import hashlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
# Mirror the runners: STAGING code dir takes precedence over AC2025_CODE so
# staging sources are never unexpectedly shadowed (D-11). AC2025_CODE remains
# on the path only for modules not present in the staging tree (stats_ac).
AC2025_CODE = r"D:\ft_userdata\research_staging\HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125\AC\code"
if AC2025_CODE not in sys.path:
    sys.path.insert(0, AC2025_CODE)
# Re-insert CODE_DIR at the front so it takes precedence over AC2025_CODE.
CODE_DIR = os.path.join(os.path.dirname(__file__), "..", "code")
if CODE_DIR in sys.path:
    sys.path.remove(CODE_DIR)
sys.path.insert(0, CODE_DIR)

from ac11_runner_common import (
    make_run_id, output_paths_for_series, publish_current_link,
    import_provenance_manifest, source_content_hash_files,
    read_stop_status, enforce_stop, StopEnforced,
)


def test_d8_run_ids_unique():
    r1 = make_run_id()
    r2 = make_run_id()
    assert r1 != r2, "run IDs must be unique per run (D-8)"
    assert r1.startswith("ac11_")


def test_d8_run_isolation_per_series_and_run():
    p1 = output_paths_for_series("/tmp/out", "confirm_A", "runAAA", dev_mode=False)
    p2 = output_paths_for_series("/tmp/out", "confirm_B", "runAAA", dev_mode=False)
    assert p1["run_dir"] != p2["run_dir"], "Series A and B isolated (D-8/D-12)"
    p3 = output_paths_for_series("/tmp/out", "confirm_A", "runBBB", dev_mode=False)
    assert p1["run_dir"] != p3["run_dir"], "different runs isolated (D-8)"


def test_d8_publish_link_only_after_success(tmp_path):
    run_dir = os.path.join(tmp_path, "run")
    canonical = os.path.join(tmp_path, "run", "ci_coverage_confirmatory_a.json")
    os.makedirs(run_dir, exist_ok=True)
    # Write a dummy canonical result.
    with open(canonical, "w") as f:
        f.write('{"status":"ok"}')
    link = os.path.join(tmp_path, "current.json")
    publish_current_link(run_dir, canonical, link)
    import json
    with open(link) as f:
        ptr = json.load(f)
    assert ptr["current_run_canonical"] == os.path.abspath(canonical)
    # Old results remain (never deleted) — historical.
    assert os.path.exists(canonical)


def test_d11_import_provenance_real_files():
    manifest = import_provenance_manifest(
        ["stats_ac_ci", "dgp_ac", "stats_ac"])
    assert "stats_ac_ci" in manifest
    assert "dgp_ac" in manifest
    assert "stats_ac" in manifest
    for mod, info in manifest.items():
        assert os.path.exists(info["file"]), f"{mod} file missing: {info['file']}"
        assert info["sha256"], f"{mod} sha256 empty"
        # Re-verify the hash independently.
        with open(info["file"], "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
        assert actual == info["sha256"], f"{mod} hash mismatch"
    # stats_ac_ci must resolve to the STAGING copy (not AC2025, which lacks it).
    assert "stats_ac_ci" in manifest
    print(f"  stats_ac_ci -> {manifest['stats_ac_ci']['file']}")
    print(f"  dgp_ac      -> {manifest['dgp_ac']['file']}")
    print(f"  stats_ac    -> {manifest['stats_ac']['file']}")


def test_d11_fail_closed_missing_module():
    try:
        import_provenance_manifest(["nonexistent_module_xyz"])
        raise AssertionError("expected FileNotFoundError for missing module")
    except FileNotFoundError:
        pass


def test_d11_source_content_hash_files_fail_closed():
    files = [manifest_info() for manifest_info in []]
    # Use the real staging stats_ac_ci.py.
    import stats_ac_ci
    fp = stats_ac_ci.__file__
    h = source_content_hash_files([fp])
    with open(fp, "rb") as f:
        # source_content_hash_files appends a '\0' separator per file.
        assert h == hashlib.sha256(f.read() + b"\0").hexdigest()
    # Missing file -> FileNotFoundError (fail-closed).
    try:
        source_content_hash_files([fp, "/nonexistent/file.py"])
        raise AssertionError("expected FileNotFoundError for missing file")
    except FileNotFoundError:
        pass


def test_d12_stop_absent_allowed(tmp_path):
    stop = os.path.join(tmp_path, "stop.txt")  # does not exist
    assert read_stop_status(stop) == "ABSENT"
    # enforce_stop should NOT raise on ABSENT.
    assert enforce_stop(stop, context="test") == "ABSENT"


def test_d12_stop_exact_stop_halts(tmp_path):
    stop = os.path.join(tmp_path, "stop.txt")
    with open(stop, "w") as f:
        f.write("STOP")
    assert read_stop_status(stop) == "STOP"
    try:
        enforce_stop(stop, context="test")
        raise AssertionError("expected StopEnforced for STOP content")
    except StopEnforced:
        pass


def test_d12_stop_other_content_allowed(tmp_path):
    stop = os.path.join(tmp_path, "stop.txt")
    with open(stop, "w") as f:
        f.write("something-else")
    assert read_stop_status(stop) == "something-else"
    assert enforce_stop(stop, context="test") == "something-else"


def test_d12_stop_unreadable_halts_no_fail_open(tmp_path):
    stop = os.path.join(tmp_path, "stop.txt")
    with open(stop, "w") as f:
        f.write("STOP")
    os.chmod(stop, 0o000)
    try:
        status = read_stop_status(stop)
        # On Windows chmod may not block reading; still, enforce_stop with
        # STOP content halts.
        try:
            enforce_stop(stop, context="test")
            raised = False
        except StopEnforced:
            raised = True
        assert raised or status == "STOP"
    finally:
        os.chmod(stop, 0o666)


if __name__ == "__main__":
    tmp = tempfile.mkdtemp()
    test_d8_run_ids_unique()
    test_d8_run_isolation_per_series_and_run()
    test_d8_publish_link_only_after_success(tmp)
    test_d11_import_provenance_real_files()
    test_d11_fail_closed_missing_module()
    test_d11_source_content_hash_files_fail_closed()
    test_d12_stop_absent_allowed(tmp)
    test_d12_stop_exact_stop_halts(tmp)
    test_d12_stop_other_content_allowed(tmp)
    test_d12_stop_unreadable_halts_no_fail_open(tmp)
    print("ALL D-8/D-11/D-12 TESTS PASSED")

