"""
Regression tests for AC-11 defect fixes (DEFECT-001 through DEFECT-015).

These tests verify that the fixes are in place and that the OLD (defective)
behaviour is no longer possible. Tests use synthetic data only — no
confirmatory Monte Carlo is executed.
"""
import sys
import os
import math
import inspect

CODE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code"))
if CODE_DIR not in sys.path:
    sys.path.insert(0, CODE_DIR)

FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name} {detail}")
    if not condition:
        FAILURES.append(name)


# ===========================================================================
# DEFECT-002: v1 DWB wrong centering removed
# ===========================================================================

def test_defect002_v1_dwb_removed():
    """dependent_wild_bootstrap_studentized_ci_samples (v1, wrong centering)
    must NOT be importable — only v2 with correct centering remains."""
    import stats_ac_ci
    has_v1 = hasattr(stats_ac_ci, "dependent_wild_bootstrap_studentized_ci_samples")
    has_v2 = hasattr(stats_ac_ci, "dependent_wild_bootstrap_studentized_ci_samples_v2")
    check("DEFECT-002: v1 DWB (wrong centering) removed",
          not has_v1 and has_v2,
          f"(v1={has_v1}, v2={has_v2})")


# ===========================================================================
# DEFECT-003: legacy subsampling wrong centering removed
# ===========================================================================

def test_defect003_legacy_subsampling_removed():
    """subsampling_ci_samples (legacy, wrong centering) must NOT be importable.
    Only subsampling_studentized_ci_samples (v2, correct centering) remains."""
    import stats_ac_ci
    has_legacy = hasattr(stats_ac_ci, "subsampling_ci_samples")
    has_v2 = hasattr(stats_ac_ci, "subsampling_studentized_ci_samples")
    check("DEFECT-003: legacy subsampling (wrong centering) removed",
          not has_legacy and has_v2,
          f"(legacy={has_legacy}, v2={has_v2})")


# ===========================================================================
# DEFECT-004: block length defaults match preregistration
# ===========================================================================

def test_defect004_block_len_defaults():
    """Block/bootstrap/block-wild default block_len = 11 (not 7).
    Subsampling default block_len = 6 (not 7)."""
    import stats_ac_ci
    import numpy as np

    # Create tiny synthetic data
    rng = np.random.default_rng(42)
    R, n, k = 3, 50, 2
    y = rng.standard_normal((R, n))
    X = np.empty((R, n, k))
    X[:, :, 0] = 1.0
    X[:, :, 1] = rng.standard_normal((R, n))

    # block_bootstrap_studentized_ci_samples default block_len
    out = stats_ac_ci.block_bootstrap_studentized_ci_samples(y, X, seed=42)
    check("DEFECT-004: block_bootstrap default block_len = 11",
          out["block_len"] == 11, f"(got {out['block_len']})")

    # stationary_bootstrap_studentized_ci_samples default p = 1/11
    out = stats_ac_ci.stationary_bootstrap_studentized_ci_samples(y, X, seed=42)
    check("DEFECT-004: stationary_bootstrap default p = 1/11",
          abs(out["p"] - 1.0/11.0) < 1e-12, f"(got {out['p']})")

    # block_wild_bootstrap_studentized_ci_samples default block_len
    out = stats_ac_ci.block_wild_bootstrap_studentized_ci_samples(y, X, seed=42)
    check("DEFECT-004: block_wild_bootstrap default block_len = 11",
          out["block_len"] == 11, f"(got {out['block_len']})")

    # subsampling_studentized_ci_samples default block_len = floor(n^(1/3))
    # For n=300: floor(300^(1/3)) = 6 (preregistration v1.3.0-AC11 §2 element 8)
    out = stats_ac_ci.subsampling_studentized_ci_samples(y, X, seed=42)
    # Verify formula is floor(n^(1/3)), not round(n^(1/3)) = 7
    expected_b = max(2, int(math.floor(n ** (1.0 / 3.0))))
    check("DEFECT-004: subsampling default block_len = floor(n^(1/3))",
          out["block_len"] == expected_b,
          f"(got {out['block_len']}, expected {expected_b} for n={n})")

    # Also verify with n=300: floor(300^(1/3)) = 6 (preregistered value)
    y300 = rng.standard_normal((R, 300))
    X300 = np.empty((R, 300, k))
    X300[:, :, 0] = 1.0
    X300[:, :, 1] = rng.standard_normal((R, 300))
    out300 = stats_ac_ci.subsampling_studentized_ci_samples(y300, X300, seed=42)
    check("DEFECT-004: subsampling block_len = 6 for n=300 (preregistered)",
          out300["block_len"] == 6, f"(got {out300['block_len']})")


# ===========================================================================
# DEFECT-005: MC CI uses fixed n_rep, not n_valid
# ===========================================================================

def test_defect005_mc_ci_uses_n_rep():
    """_mc_ci_coverage must use fixed n_rep=10000, not n_valid.
    With n_rep=10000 the band is narrow; with small n_valid it would be wide."""
    import stats_ac_ci

    nominal = 0.95
    # Fixed n_rep=10000 -> narrow band
    lo_10k, hi_10k, se_10k = stats_ac_ci._mc_ci_coverage(nominal, 10000)
    # Small n_valid (old behaviour) -> wide band
    lo_small, hi_small, se_small = stats_ac_ci._mc_ci_coverage(nominal, 100)

    check("DEFECT-005: MC CI uses n_rep=10000 (narrow band)",
          hi_10k - lo_10k < hi_small - lo_small,
          f"(width_10k={hi_10k-lo_10k:.6f}, width_100={hi_small-lo_small:.6f})")

    # Verify the exact preregistered band for n_rep=10000, nominal=0.95
    # 95% = [0.9457, 0.9543] per preregistration v1.3.0-AC11 §2 element 12
    check("DEFECT-005: 95% band at n_rep=10000 matches preregistration",
          abs(lo_10k - 0.9457) < 0.001 and abs(hi_10k - 0.9543) < 0.001,
          f"(lo={lo_10k:.4f}, hi={hi_10k:.4f})")


# ===========================================================================
# DEFECT-006: coverage denominator is TOTAL (invalid counted as non-covered)
# ===========================================================================

def test_defect006_coverage_denominator_total():
    """_coverage_from_ci must compute coverage = covered / TOTAL,
    not covered / n_valid. Invalid CIs count as non-covered."""
    import stats_ac_ci
    import numpy as np

    # 10 replications: 8 valid + covered, 1 valid + not covered, 1 invalid (NaN)
    ci_lo = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, np.nan])
    ci_hi = np.array([0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, np.nan])
    true_beta = 0.5

    result = stats_ac_ci._coverage_from_ci(ci_lo, ci_hi, true_beta)

    # valid = 9 (all except NaN), total = 10
    # covered = replications where ci_lo <= 0.5 <= ci_hi among valid:
    #   idx 0: [0.0, 0.2] -> 0.5 not in [0.0, 0.2] -> NO
    #   idx 1: [0.1, 0.3] -> NO
    #   idx 2: [0.2, 0.4] -> NO
    #   idx 3: [0.3, 0.5] -> YES (0.5 <= 0.5)
    #   idx 4: [0.4, 0.6] -> YES
    #   idx 5: [0.5, 0.7] -> YES
    #   idx 6: [0.6, 0.8] -> NO
    #   idx 7: [0.7, 0.9] -> NO
    #   idx 8: [0.8, 1.0] -> NO
    # covered = 3, total = 10, coverage = 0.3
    check("DEFECT-006: coverage denominator = TOTAL (invalid counted)",
          result["total"] == 10 and result["valid"] == 9 and result["invalid"] == 1,
          f"(total={result['total']}, valid={result['valid']}, invalid={result['invalid']})")
    check("DEFECT-006: coverage = covered/total = 3/10 = 0.3",
          abs(result["coverage"] - 0.3) < 1e-12,
          f"(coverage={result['coverage']})")

    # Old behaviour would give 3/9 = 0.333... which is wrong
    check("DEFECT-006: coverage != covered/n_valid (old buggy behaviour)",
          abs(result["coverage"] - (3.0 / 9.0)) > 1e-12)


# ===========================================================================
# DEFECT-009: _make_rng requires seed
# ===========================================================================

def test_defect009_make_rng_requires_seed():
    """_make_rng must require a seed; calling with seed=None must raise."""
    import dgp_ac

    # With seed -> works
    rng = dgp_ac._make_rng(42)
    check("DEFECT-009: _make_rng(seed=42) returns RNG",
          rng is not None)

    # Without seed -> should raise TypeError (missing required arg)
    try:
        dgp_ac._make_rng()
        check("DEFECT-009: _make_rng() without seed raises TypeError",
              False, "(no exception raised)")
    except TypeError:
        check("DEFECT-009: _make_rng() without seed raises TypeError", True)


# ===========================================================================
# DEFECT-010: _ar1_vectorized has no unused unseeded RNG
# ===========================================================================

def test_defect010_ar1_no_unused_rng():
    """_ar1_vectorized must not accept or use a seed parameter (innov and
    init_draws are pre-drawn by the caller)."""
    import dgp_ac
    import numpy as np

    sig = inspect.signature(dgp_ac._ar1_vectorized)
    params = list(sig.parameters.keys())
    check("DEFECT-010: _ar1_vectorized has no 'seed' parameter",
          "seed" not in params, f"(params={params})")

    # Function works without seed
    innov = np.random.default_rng(1).standard_normal((2, 10))
    init = np.random.default_rng(2).standard_normal(2)
    x = dgp_ac._ar1_vectorized(10, 2, 0.5, innov, init)
    check("DEFECT-010: _ar1_vectorized works without seed",
          x.shape == (2, 10), f"(shape={x.shape})")


# ===========================================================================
# DEFECT-011: method name subsampling_studentized (no b7)
# ===========================================================================

def test_defect011_method_name_no_b7():
    """subsampling_studentized_b7 must be renamed to subsampling_studentized
    in CONFIG, METHOD_TAGS, and DGP_SIZE_VALID_CI."""
    import run_ac11_confirmatory as sr

    # CONFIG ci_methods
    check("DEFECT-011: CONFIG ci_methods uses subsampling_studentized",
          "subsampling_studentized" in sr.CONFIG["ci_methods"],
          f"(methods={sr.CONFIG['ci_methods']})")
    check("DEFECT-011: CONFIG ci_methods does NOT use subsampling_studentized_b7",
          "subsampling_studentized_b7" not in sr.CONFIG["ci_methods"])

    # METHOD_TAGS
    check("DEFECT-011: METHOD_TAGS uses subsampling_studentized",
          "subsampling_studentized" in sr.METHOD_TAGS,
          f"(tags={list(sr.METHOD_TAGS.keys())})")
    check("DEFECT-011: METHOD_TAGS does NOT use subsampling_studentized_b7",
          "subsampling_studentized_b7" not in sr.METHOD_TAGS)

    # DGP_SIZE_VALID_CI entries
    for key, methods in sr.DGP_SIZE_VALID_CI.items():
        check(f"DEFECT-011: DGP_SIZE_VALID_CI[{key}] uses subsampling_studentized",
              "subsampling_studentized_b7" not in methods)


# ===========================================================================
# DEFECT-001: AC-N12 and AC-P10 removed from DGP_SIZE_VALID_CI
# ===========================================================================

def test_defect001_ac_n12_ac_p10_removed():
    """AC-N12 and AC-P10 must NOT appear in DGP_SIZE_VALID_CI
    (preregistration v1.3.0-AC11 §5.3: no CI coverage computed for them)."""
    import run_ac11_confirmatory as sr
    import run_ac11_confirmatory_parallel as pr

    for mod_name, mod in [("serial", sr), ("parallel", pr)]:
        n12_keys = [k for k in mod.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-N12"]
        p10_keys = [k for k in mod.DGP_SIZE_VALID_CI.keys() if k[0] == "AC-P10"]
        check(f"DEFECT-001 [{mod_name}]: AC-N12 not in DGP_SIZE_VALID_CI",
              len(n12_keys) == 0, f"(keys={n12_keys})")
        check(f"DEFECT-001 [{mod_name}]: AC-P10 not in DGP_SIZE_VALID_CI",
              len(p10_keys) == 0, f"(keys={p10_keys})")


# ===========================================================================
# DEFECT-014: DEV_EXPECTED_KEYS uses 4-tuples
# ===========================================================================

def test_defect014_dev_expected_keys_4tuple():
    """DEV_EXPECTED_KEYS must use 4-tuples (dgp_id, kind, beta1_true, method)."""
    import dev_tasks

    for key in dev_tasks.DEV_EXPECTED_KEYS:
        check("DEFECT-014: DEV_EXPECTED_KEYS entries are 4-tuples",
              len(key) == 4, f"(key={key}, len={len(key)})")
        break  # just check one
    else:
        check("DEFECT-014: DEV_EXPECTED_KEYS entries are 4-tuples",
              False, "(set is empty)")

    # Verify a specific key
    expected = ("AC-N1", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen")
    check("DEFECT-014: specific 4-tuple key present",
          expected in dev_tasks.DEV_EXPECTED_KEYS,
          f"(expected={expected})")


# ===========================================================================
# DEFECT-015: SHA-256 manifest consistency (checked in test_manifest)
# ===========================================================================

# ===========================================================================
# DEFECT-007: Experiment Gate integration (checked in test_gate)
# ===========================================================================


# ===========================================================================
# Run all
# ===========================================================================

if __name__ == "__main__":
    test_defect002_v1_dwb_removed()
    test_defect003_legacy_subsampling_removed()
    test_defect004_block_len_defaults()
    test_defect005_mc_ci_uses_n_rep()
    test_defect006_coverage_denominator_total()
    test_defect009_make_rng_requires_seed()
    test_defect010_ar1_no_unused_rng()
    test_defect011_method_name_no_b7()
    test_defect001_ac_n12_ac_p10_removed()
    test_defect014_dev_expected_keys_4tuple()

    print()
    if FAILURES:
        print(f"DEFECT FIX TESTS FAILED: {len(FAILURES)}")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    else:
        print("ALL DEFECT FIX TESTS PASSED")
