"""Groups 21-23: protected seed proof (no protected value ever reaches an RNG)."""
import numpy as np
import pytest

import dgp_ac
import stats_ac
import stats_ac_ci
from ac11_common import (
    MODULUS, SEED_MULTIPLIER, PROTECTED_SEEDS, ProtectedSeedError,
    comp_seed, derive_dgp_seed, validate_seed_not_protected,
    validate_derived_seed_not_protected,
)

LITERALS = (2026112703, 555774268, 2026112704)


@pytest.mark.parametrize("seed", LITERALS)
def test_literal_protected_seeds_rejected(seed, rng_tripwire):
    with pytest.raises(ProtectedSeedError):
        validate_seed_not_protected(seed)
    with pytest.raises(ProtectedSeedError):
        comp_seed(seed, 1, 1)
    with pytest.raises(ProtectedSeedError):
        derive_dgp_seed(seed, 1)


@pytest.mark.parametrize("seed", LITERALS)
def test_modulo_alias_rejected(seed, rng_tripwire):
    with pytest.raises(ProtectedSeedError):
        validate_seed_not_protected(seed + MODULUS)
    with pytest.raises(ProtectedSeedError):
        validate_seed_not_protected(seed + 3 * MODULUS)


@pytest.mark.parametrize("p", LITERALS)
def test_inverse_derived_collision_rejected_before_rng(p, rng_tripwire):
    inv = pow(SEED_MULTIPLIER, -1, MODULUS)
    base_dgp = ((p - 1) * inv) % MODULUS
    with pytest.raises(ProtectedSeedError):
        derive_dgp_seed(base_dgp, 1)
    base_comp = ((p - 1000) * inv) % MODULUS
    with pytest.raises(ProtectedSeedError):
        comp_seed(base_comp, 1, 0)


@pytest.mark.parametrize("bad", [True, False, 1.0, 1.5, "2026112703",
                                 " 2026112703", None, object()])
def test_malformed_seed_types_rejected(bad, rng_tripwire):
    with pytest.raises(ProtectedSeedError):
        validate_seed_not_protected(bad)


def test_numpy_integer_and_int_subclass_accepted_but_not_protected():
    class MyInt(int):
        pass
    validate_seed_not_protected(np.int64(12345))
    validate_seed_not_protected(MyInt(12345))


def test_frozen_formula_exact_for_valid_inputs():
    for s in (1, 2, 12345, 999999):
        for d in (1, 13, 22):
            for m in (1, 9, 20):
                expected = (s * SEED_MULTIPLIER + d * 1000 + m) % MODULUS
                assert comp_seed(s, d, m) == expected
                assert derive_dgp_seed(s, d) == (s * SEED_MULTIPLIER + d) % MODULUS


def test_direct_dgp_protected_seeds_blocked_before_rng(rng_tripwire):
    for seed in LITERALS:
        with pytest.raises(ProtectedSeedError):
            dgp_ac.dgp_AC_N1_iid(n=4, R=2, seed=seed)
        with pytest.raises(ProtectedSeedError):
            dgp_ac.derive_dgp_seed(seed, 1)


def test_direct_stats_rng_protected_seed_blocked_before_rng(rng_tripwire):
    for seed in LITERALS:
        with pytest.raises(ProtectedSeedError):
            stats_ac._make_rng_protected(seed)
        with pytest.raises(ProtectedSeedError):
            stats_ac_ci._make_rng_protected(seed)
        with pytest.raises(ProtectedSeedError):
            dgp_ac._make_rng(seed)


def test_no_protected_value_passed_to_rng_even_in_positive_path():
    """Nonprotected tiny fixtures may construct RNG; protected values may not."""
    seen = []
    real = np.random.default_rng

    def recording(seed=None):
        seen.append(seed)
        return real(seed)

    np.random.default_rng = recording
    try:
        y, X = dgp_ac.dgp_AC_N1_iid(n=4, R=2, seed=12345)
        assert y.shape == (2, 4)
    finally:
        np.random.default_rng = real
    assert seen and all(s not in PROTECTED_SEEDS for s in seen)
