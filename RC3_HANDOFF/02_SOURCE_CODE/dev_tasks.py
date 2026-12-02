"""
Development task subset for AC-11 parallel benchmark (staging-only).

These tasks are used ONLY for the development benchmark (seed 2026112701).
They are NOT confirmatory tasks and NOT a substitute for the full AC-11
compute list. Ordered slowest-first so that round-robin distribution across
workers is reasonably balanced (DWB/block-wild Mammen dominate runtime).

Each entry: (dgp_id, kind, beta1_true, method_name)
"""
DEV_SEED = 2026112701

DEV_TASKS = [
    # Slowest: dependent wild bootstrap Mammen (~6 min each)
    ("AC-N1", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N4", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    # Block wild bootstrap Mammen (~6 min)
    ("AC-N1", "negative", 0.0, "block_wild_bootstrap_studentized_mammen"),
    # Wild bootstrap Mammen (~2.7 min)
    ("AC-N1", "negative", 0.0, "wild_bootstrap_studentized_mammen"),
    # Block bootstrap (~3.2 min)
    ("AC-N1", "negative", 0.0, "block_bootstrap_studentized"),
    # Stationary bootstrap (~2.5 min)
    ("AC-N1", "negative", 0.0, "stationary_bootstrap_studentized"),
    # Dependent wild bootstrap Rademacher (~2 min)
    ("AC-N2", "negative", 0.0, "dependent_wild_bootstrap_studentized_rademacher"),
    # Wild bootstrap Mammen on positive control (~2.7 min)
    ("AC-P4", "positive", 0.10, "wild_bootstrap_studentized_mammen"),
    # HAC methods (< 0.5 s each)
    ("AC-N1", "negative", 0.0, "hac_fixed_lag"),
    ("AC-N1", "negative", 0.0, "hac_andrews"),
    ("AC-N2", "negative", 0.0, "hac_prewhiten"),
    # Subsampling (~0.6-1 s each)
    ("AC-N1", "negative", 0.0, "subsampling_studentized"),
    ("AC-N2", "negative", 0.0, "subsampling_studentized"),
    # --- Additional development tasks for improved benchmark representativeness ---
    # Cover underrepresented DGPs (AC-N3, AC-N6, AC-N8, AC-N12, AC-P1) and method
    # families (persistent-predictor DWB, serial+hetero DWB, heavy-tail Wild,
    # combined-only Subsampling, IID positive-control Block bootstrap).
    ("AC-N3", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),  # ~6 min
    ("AC-N6", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),  # ~6 min
    ("AC-N8", "negative", 0.0, "wild_bootstrap_studentized_mammen"),            # ~3 min
    ("AC-N12", "negative", 0.0, "subsampling_studentized"),                 # ~1 s
    ("AC-P1", "positive", 0.10, "block_bootstrap_studentized"),                # ~4 min
]

DEV_EXPECTED_KEYS = {(t[0], t[1], t[2], t[3]) for t in DEV_TASKS}

# ---------------------------------------------------------------------------
# Independent development expected manifest (D-7).
#
# This manifest is declared INDEPENDENTLY of DEV_TASKS (the subset actually
# executed). Completeness checks for development runs compare the executed
# tasks against THIS manifest, never against DEV_TASKS itself, so that a bug
# in DEV_TASKS cannot silently make the dev check pass. The content lists the
# same 18 development tasks but is maintained separately.
#
# Each entry: (dgp_id, kind, beta1_true, method_name)
# ---------------------------------------------------------------------------
DEV_EXPECTED_MANIFEST = [
    ("AC-N1", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N4", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N1", "negative", 0.0, "block_wild_bootstrap_studentized_mammen"),
    ("AC-N1", "negative", 0.0, "wild_bootstrap_studentized_mammen"),
    ("AC-N1", "negative", 0.0, "block_bootstrap_studentized"),
    ("AC-N1", "negative", 0.0, "stationary_bootstrap_studentized"),
    ("AC-N2", "negative", 0.0, "dependent_wild_bootstrap_studentized_rademacher"),
    ("AC-P4", "positive", 0.10, "wild_bootstrap_studentized_mammen"),
    ("AC-N1", "negative", 0.0, "hac_fixed_lag"),
    ("AC-N1", "negative", 0.0, "hac_andrews"),
    ("AC-N2", "negative", 0.0, "hac_prewhiten"),
    ("AC-N1", "negative", 0.0, "subsampling_studentized"),
    ("AC-N2", "negative", 0.0, "subsampling_studentized"),
    ("AC-N3", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N6", "negative", 0.0, "dependent_wild_bootstrap_studentized_mammen"),
    ("AC-N8", "negative", 0.0, "wild_bootstrap_studentized_mammen"),
    ("AC-N12", "negative", 0.0, "subsampling_studentized"),
    ("AC-P1", "positive", 0.10, "block_bootstrap_studentized"),
]
