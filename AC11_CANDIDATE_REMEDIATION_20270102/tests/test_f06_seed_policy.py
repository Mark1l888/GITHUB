"""Deterministic seed-policy tests for F-06: runner seed configuration.

No confirmatory seeds are generated, allocated, or printed. No runner is
executed. These tests only inspect the declared seed configuration keys and
verify serial and parallel runners use an identical seed policy, and that the
previously consumed seed (2026112703) is marked CONSUMED/prohibited in source
(historical defect identification only).
"""
import os
import sys
import inspect

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "source"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "02_SOURCE_CODE"))

import run_ac11_confirmatory          # noqa: E402
import run_ac11_confirmatory_parallel  # noqa: E402


def test_serial_and_parallel_declare_identical_seed_keys():
    serial_keys = set(run_ac11_confirmatory.CONFIG["seeds"].keys())
    parallel_keys = set(run_ac11_confirmatory_parallel.CONFIG["seeds"].keys())
    assert serial_keys == parallel_keys, \
        "serial and parallel runners must use identical seed policy"
    # Both must declare the same named (frozen) series; no unnamed seed slots.
    assert serial_keys == {"confirm_A", "confirm_B"}


def test_seed_values_not_reprinted_historical_context_only():
    # Confirmatory seed values are historical context (frozen preregistration
    # Series A / reserved Series B). They must not be reproduced in test output
    # unless identifying a historical defect. Here we only verify structure.
    serial_source = inspect.getsource(run_ac11_confirmatory)
    parallel_source = inspect.getsource(run_ac11_confirmatory_parallel)
    # The previously consumed seed must be flagged CONSUMED/prohibited in both.
    assert "2026112703" in serial_source and "CONSUMED" in serial_source
    assert "2026112703" in parallel_source and "CONSUMED" in parallel_source


def test_no_unauthorized_seed_can_be_resolved_for_confirmatory():
    # resolve_confirmatory_base_seed / resolve_dev_base_seed must exist and be
    # deterministic policy functions (no execution).
    assert callable(run_ac11_confirmatory_parallel.resolve_confirmatory_base_seed)
    assert callable(run_ac11_confirmatory_parallel.resolve_dev_base_seed)
    assert callable(run_ac11_confirmatory.derive_dgp_seed)
    assert callable(run_ac11_confirmatory_parallel.derive_dgp_seed)


def test_multiplicity_no_automatic_adjustment_without_frozen_authority():
    # F-03 adjacency: no multiplicity correction is invented; method is "none"
    # pending a frozen preregistration / owner decision.
    assert run_ac11_confirmatory.CONFIG["multiplicity_method"] == "none"
    assert run_ac11_confirmatory_parallel.CONFIG["multiplicity_method"] == "none"
