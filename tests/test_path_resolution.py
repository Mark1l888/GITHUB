"""
Regression tests for unified HYBRID root path resolution (RC4).

Verifies that ONE resolved absolute path is used for Experiment Gate loading,
Hypothesis Registry loading, runtime provenance and manifest SHA-256
verification, for BOTH the GITHUB and the RC-staging layouts.

No simulations are run. Static/structural tests plus one subprocess
fail-closed check.
"""
import sys
import os
import subprocess
import hashlib

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

import ac11_runner_common as C  # noqa: E402

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ------------------------------------------------------------------
# 1. Unified root resolves for the GITHUB layout
# ------------------------------------------------------------------
def test_github_layout_root():
    root = C.hybrid_root()
    check("GITHUB layout: HYBRID root == D:\\ft_userdata",
          os.path.abspath(root) == os.path.abspath(r"D:\ft_userdata"),
          f"(got {root})")
    gp = C.gate_path()
    check("GITHUB layout: gate path exists", os.path.exists(gp), f"(path={gp})")
    rp = C.registry_path()
    check("GITHUB layout: registry path exists", os.path.exists(rp), f"(path={rp})")
    check("GITHUB layout: stop path exists", os.path.exists(C.stop_path()),
          f"(path={C.stop_path()})")
    check("GITHUB layout: governance state path exists",
          os.path.exists(C.governance_state_path()),
          f"(path={C.governance_state_path()})")
    check("GITHUB layout: project root is parent of code dir",
          os.path.abspath(C._project_root()) == os.path.abspath(
              os.path.join(CODE_DIR, os.pardir)))


# ------------------------------------------------------------------
# 2. Same path for load + provenance + manifest (no split loads)
# ------------------------------------------------------------------
def test_single_canonical_gate_path():
    gate_class, ok = C.load_real_experiment_gate()
    check("load_real_experiment_gate: loads real gate", ok is True,
          f"(ok={ok})")
    check("gate has can_run_diagnostic",
          hasattr(gate_class, "can_run_diagnostic"))
    gp = C.gate_path()
    prov = C.get_runtime_provenance()
    check("provenance uses same gate file as loader",
          prov["experiment_gate"]["file"] == gp,
          f"(provenance={prov['experiment_gate']['file']}, loader={gp})")
    check("provenance gate sha is not None and not missing",
          prov["experiment_gate"].get("sha256") is not None
          and not prov["experiment_gate"].get("missing"))
    # Manifest binding: manifest entry for experiment_engine/experiment_gate.py
    # must equal the hash of the file at gate_path().
    manifest_path = os.path.join(CODE_DIR, "AC11_SOURCE_MANIFEST_SHA256.json")
    import json
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    gate_sha = hashlib.sha256(open(gp, "rb").read()).hexdigest()
    check("manifest gate sha == hash of gate_path() file",
          str(manifest.get("experiment_engine/experiment_gate.py")).lower()
          == gate_sha.lower(),
          f"(manifest={manifest.get('experiment_engine/experiment_gate.py')}, "
          f"file={gate_sha})")


# ------------------------------------------------------------------
# 3. Registry path consistency
# ------------------------------------------------------------------
def test_registry_path_consistency():
    rp = C.registry_path()
    check("registry path exists", os.path.exists(rp), f"(path={rp})")
    prov = C.get_runtime_provenance()
    check("provenance registry file == registry_path()",
          prov["hypothesis_registry"].get("file") == rp,
          f"(provenance={prov['hypothesis_registry'].get('file')}, registry={rp})")


# ------------------------------------------------------------------
# 4. Fail-closed: bad HYBRID_ROOT blocks import
# ------------------------------------------------------------------
def test_bad_hybrid_root_fail_closed():
    snippet = (
        "import os, sys\n"
        "os.environ['HYBRID_ROOT'] = r'D:\\nonexistent_root'\n"
        "sys.path.insert(0, r'" + CODE_DIR + "')\n"
        "try:\n"
        "    import ac11_runner_common\n"
        "    print('NO_BLOCK')\n"
        "except SystemExit:\n"
        "    print('BLOCKED')\n"
    )
    res = subprocess.run([sys.executable, "-c", snippet],
                         capture_output=True, text=True)
    check("bad HYBRID_ROOT -> fail-closed (SystemExit on import)",
          "BLOCKED" in res.stdout and "NO_BLOCK" not in res.stdout,
          f"(stdout={res.stdout.strip()!r})")


# ------------------------------------------------------------------
# 5. RC-staging layout also resolves to the same root
# ------------------------------------------------------------------
def test_rc4_layout_same_root():
    rc4_code = r"D:\ft_userdata\research_staging\AC11_AUTONOMOUS_RELEASE_v1.4.1-rc4\code"
    snippet = (
        "import os, sys\n"
        "sys.path.insert(0, r'" + rc4_code + "')\n"
        "import ac11_runner_common as C\n"
        "print(C.hybrid_root())\n"
    )
    res = subprocess.run([sys.executable, "-c", snippet],
                         capture_output=True, text=True)
    check("RC4 layout: resolves to D:\\ft_userdata",
          "D:\\ft_userdata" in res.stdout,
          f"(stdout={res.stdout.strip()!r})")


if __name__ == "__main__":
    test_github_layout_root()
    test_single_canonical_gate_path()
    test_registry_path_consistency()
    test_bad_hybrid_root_fail_closed()
    test_rc4_layout_same_root()

    print()
    if FAILURES:
        print(f"PATH RESOLUTION TESTS FAILED: {FAILURES}")
        sys.exit(1)
    else:
        print("ALL PATH RESOLUTION TESTS PASSED")
        sys.exit(0)
