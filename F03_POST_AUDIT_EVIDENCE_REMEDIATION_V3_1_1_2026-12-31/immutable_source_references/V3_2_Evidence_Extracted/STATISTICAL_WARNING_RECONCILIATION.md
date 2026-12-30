# STATISTICAL WARNING RECONCILIATION — AC-11 V7 V3.2
# F-STAT-01

## Summary

Pytest reports **6 warning events** across **3 distinct warning sites/messages**.
These are expected numerical-limit behavior at 1e308 boundary inputs in
test_ci_nonfinite.py. They are NOT suppressed and are covered by existing
assertions.

## Warning Events vs Warning Sites

| Metric | Count | Explanation |
|--------|-------|-------------|
| Warning events | 6 | Total number of RuntimeWarning occurrences during the test run |
| Distinct warning sites | 3 | Unique source code locations where warnings originate |
| Warning-summary lines | 3 | Lines in pytest warnings summary section |
| Associated test nodes | 6 | Test nodes that produced warnings |

**Distinction:** 6 warning events ≠ 6 distinct warning lines. Multiple tests can
trigger warnings from the same source location. The 3 warning-summary lines
correspond to the 3 distinct sites, while 6 events are counted across all
test nodes.

## Warning Sites

| # | Location | Message | Source |
|---|----------|---------|--------|
| 1 | `code/stats_ac_ci.py:660` | `RuntimeWarning: overflow encountered in multiply` | AC-11 CI computation |
| 2 | `code/stats_ac_ci.py:661` | `RuntimeWarning: overflow encountered in multiply` | AC-11 CI computation |
| 3 | `numpy/lib/_function_base_impl.py:4609` | `RuntimeWarning: overflow encountered in subtract` | NumPy internal |

## Associated Test Nodes

The 6 warning events are associated with these test nodes in
`tests/test_ci_nonfinite.py`:

1. `test_hac_ci_1e308_overflow`
2. `test_hac_ci_overflow_lower_and_upper`
3. `test_bootstrap_t_ci_endpoint_overflow`
4. `test_basic_bootstrap_ci_endpoint_overflow`

## JUnit XML

**JUnit does NOT contain a warnings summary.** The JUnit XML reports
`tests="659", failures="0", errors="0", skipped="3"` with no warning
information. Do not state that JUnit contains warning information.

## Raw Log

The raw pytest log contains **3 warning-summary lines** (one per distinct site)
and **6 associated warning events** across the 4 test nodes above.

## Behaviour

Overflowed confidence interval endpoints become NaN and are marked invalid.
This is expected numerical-limit behavior at deliberate 1e308 boundary inputs.
The warnings are covered by existing assertions and are NOT suppressed.

## V3.2 Status

- Warnings preserved: YES
- Warnings suppressed: NO
- Numerical logic changed: NO (no defect identified; warnings are expected)
- JUnit contains warnings: NO
- Warning events: 6
- Distinct warning sites: 3
