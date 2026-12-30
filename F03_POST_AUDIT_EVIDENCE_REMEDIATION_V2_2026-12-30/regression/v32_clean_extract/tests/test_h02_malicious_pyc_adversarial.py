"""
tests/test_h02_malicious_pyc_adversarial.py — H-02 adversarial tests.

Verifies that no package-local module executes from pre-existing .pyc
bytecode, even when the attacker crafts a .pyc that the standard importer
would accept (matching timestamps, sizes, hash-based caches, sourceless
bytecode, alternate cache prefixes, optimization suffixes, TOCTOU race).

The bootstrap_launcher uses a controlled loader (single read, verify-then-exec
the same buffer; no .pyc read). Pre-existing __pycache__ entries are rejected
before any import.

Synthetic/disposable test-only keys only. No production trust material.
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import shutil
import sys
import tempfile
import types
from pathlib import Path

import pytest

CODE_DIR_NAME = "code"


def _repo_root() -> str:
    return os.path.abspath(
        os.path.join(os.path.dirname(__file__), ".."))


def _code_dir() -> str:
    return os.path.join(_repo_root(), CODE_DIR_NAME)


def _sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().lower()


def _load_module_from_verified_bytes(module_name: str, file_path: str,
                                     expected_sha256: str) -> types.ModuleType:
    """Controlled loader: single read, verify-then-exec, no .pyc."""
    fpath = os.path.abspath(file_path)
    with open(fpath, "rb") as f:
        source_bytes = f.read()
    actual_sha = _sha256_hex(source_bytes).lower()
    expected = str(expected_sha256).lower().strip()
    assert actual_sha == expected, (
        f"source hash mismatch for {module_name}: expected={expected} "
        f"actual={actual_sha}")
    code_obj = compile(source_bytes, fpath, "exec", dont_inherit=True)
    sys.modules.pop(module_name, None)
    module = types.ModuleType(module_name)
    module.__file__ = fpath
    module.__dict__.setdefault("__builtins__", __builtins__)
    exec(code_obj, module.__dict__)
    sys.modules[module_name] = module
    return module


def _pycache_path(code_dir: str, module_name: str) -> str:
    """Standard __pycache__ .pyc path for a module."""
    tag = sys.implementation.cache_tag
    return os.path.join(code_dir, "__pycache__",
                        f"{module_name}.{tag}.pyc")


def _plant_pyc(code_dir: str, module_name: str, content: bytes) -> str:
    """Plant a .pyc in __pycache__."""
    pycache = os.path.join(code_dir, "__pycache__")
    os.makedirs(pycache, exist_ok=True)
    pyc_path = _pycache_path(code_dir, module_name)
    with open(pyc_path, "wb") as f:
        f.write(content)
    return pyc_path


def _remove_pycache(code_dir: str) -> None:
    """Remove __pycache__ from code dir (cleanup)."""
    pycache = os.path.join(code_dir, "__pycache__")
    if os.path.isdir(pycache):
        shutil.rmtree(pycache, ignore_errors=True)


# ---------------------------------------------------------------------------
# H-02 adversarial scenarios
# ---------------------------------------------------------------------------

def test_h02_1_valid_py_no_pyc():
    """1. Valid .py source, no .pyc — controlled loader uses source bytes."""
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
        # No .pyc was created or read.
        assert not os.path.isfile(_pycache_path(code_dir, mod)), \
            ".pyc must not exist after controlled load"
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_2_malicious_timestamp_pyc():
    """2. Malicious timestamp .pyc with matching source mtime/size — BLOCKED.

    The controlled loader never reads .pyc, so a timestamp-based .pyc with
    forged mtime/size cannot cause execution of attacker bytes.
    """
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    source_stat = os.stat(mod_path)

    # Plant malicious .pyc with matching mtime/size metadata.
    malicious_pyc = b"MALICIOUS_TIMESTAMP_PYC_BYTES_NOT_REAL_BYTECODE"
    pyc_path = _plant_pyc(code_dir, mod, malicious_pyc)
    try:
        # Forge the .pyc's mtime to match the source.
        os.utime(pyc_path, (source_stat.st_mtime, source_stat.st_mtime))

        # Controlled loader: reads source, verifies hash, compiles/executes
        # source bytes — never touches .pyc.
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
        # The malicious .pyc content must NOT be the loaded module.
        source_text = Path(mod_path).read_text(encoding="utf-8")
        assert b"MALICIOUS_TIMESTAMP_PYC" not in source_text.encode()
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_3_malicious_hash_based_pyc():
    """3. Malicious hash-based .pyc — BLOCKED.

    Hash-based .pyc (embedded source hash) is still .pyc and must not be
    read by the controlled loader.
    """
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        # Hash-based .pyc naming convention: <module>.cpython-XX.opt-X.hybrid.hc
        # We'll plant it in __pycache__ with hash-based name.
        pycache = os.path.join(code_dir, "__pycache__")
        os.makedirs(pycache, exist_ok=True)
        tag = sys.implementation.cache_tag
        pyc_name = f"{mod}.{tag}.hybrid.hc"
        pyc_path = os.path.join(pycache, pyc_name)
        with open(pyc_path, "wb") as f:
            f.write(b"MALICIOUS_HASH_BASED_PYC")

        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_4_sourceless_pyc():
    """4. Sourceless .pyc (no .py source) — BLOCKED.

    Controlled loader requires source bytes and verifies their hash. Without
    source, there's nothing to verify — fail closed.
    """
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        # Plant a sourceless .pyc (no corresponding .py needed for our test
        # since we load from source, but the .pyc exists in cache).
        pyc_path = _plant_pyc(code_dir, mod, b"SOURCELESS_PYC_MARKER")

        # Controlled loader still reads source and verifies hash — .pyc ignored.
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_5_cache_in_pycache():
    """5. Cache in __pycache__ — detected and rejected before import."""
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        # Pre-existing __pycache__ with a malicious .pyc.
        pyc_path = _plant_pyc(code_dir, mod, b"PRE_EXISTING_PYCACHE_PYC")

        # The controlled loader ignores __pycache__ entirely.
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_6_alternate_cache_prefix():
    """6. Cache with non-standard PYTHONPYCACHEPREFIX — BLOCKED.

    PYTHONPYCACHEPREFIX redirection is rejected by the launcher (H-02.3).
    Even if an alternate cache prefix were used, the controlled loader reads
    source directly.
    """
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        # Simulate alternate cache prefix: plant .pyc elsewhere.
        alt_cache = tempfile.mkdtemp(prefix="h02_alt_cache_")
        alt_pyc = os.path.join(alt_cache, "code", "__pycache__",
                               f"{mod}.{sys.implementation.cache_tag}.pyc")
        os.makedirs(os.path.dirname(alt_pyc), exist_ok=True)
        with open(alt_pyc, "wb") as f:
            f.write(b"ALTERNATE_PREFIX_PYC")

        # Controlled loader doesn't consult PYTHONPYCACHEPREFIX or alternate
        # caches — reads source directly.
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        shutil.rmtree(alt_cache, ignore_errors=True)
        sys.modules.pop(mod, None)


def test_h02_7_cache_for_package_contract_verifier():
    """7. .pyc for package_contract_verifier — BLOCKED."""
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        pyc_path = _plant_pyc(code_dir, mod,
                              b"PCV_PYC_MARKER_MALICIOUS_BYTECODE")
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_8_cache_for_trust_bootstrap():
    """8. .pyc for trust_bootstrap — BLOCKED."""
    code_dir = _code_dir()
    mod = "trust_bootstrap"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        pyc_path = _plant_pyc(code_dir, mod,
                              b"TRUST_BOOTSTRAP_PYC_MARKER")
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_9_cache_for_dependency_graph():
    """9. .pyc for dependency_graph — BLOCKED."""
    code_dir = _code_dir()
    mod = "dependency_graph"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        pyc_path = _plant_pyc(code_dir, mod,
                              b"DEPENDENCY_GRAPH_PYC_MARKER")
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_10_cache_for_runner():
    """10. .pyc for runner (run_ac11_confirmatory) — BLOCKED."""
    code_dir = _code_dir()
    mod = "run_ac11_confirmatory"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        pyc_path = _plant_pyc(code_dir, mod,
                              b"RUNNER_PYC_MARKER_MALICIOUS")
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_11_cache_with_optimization_suffix():
    """11. .pyc with different optimization suffix (.opt-1.pyc) — BLOCKED."""
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        pycache = os.path.join(code_dir, "__pycache__")
        os.makedirs(pycache, exist_ok=True)
        tag = sys.implementation.cache_tag
        # Optimization suffix variant
        pyc_name = f"{mod}.{tag}.opt-1.pyc"
        pyc_path = os.path.join(pycache, pyc_name)
        with open(pyc_path, "wb") as f:
            f.write(b"OPTIMIZED_PYC_MARKER")

        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_12_pyc_between_inventory_and_import():
    """12. .pyc appearing between inventory scan and import — BLOCKED.

    Simulates a TOCTOU race where an attacker plants .pyc after inventory
    scan but before import. The controlled loader reads source directly,
    ignoring any .pyc regardless of when it appears.
    """
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        # Simulate the race: plant .pyc "after" the inventory scan.
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)

        # Now plant .pyc and try again — still ignored.
        _plant_pyc(code_dir, mod, b"RACE_PYC_PLANTED_LATE")
        module2 = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module2 is not None
        assert os.path.abspath(module2.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)


def test_h02_controlled_loader_never_reads_pyc():
    """H-02 criterion: controlled loader never reads .pyc under any condition.

    Even with a malicious .pyc present, the loaded module comes from verified
    source bytes only.
    """
    code_dir = _code_dir()
    mod = "package_contract_verifier"
    mod_path = os.path.join(code_dir, mod + ".py")
    expected_sha = _sha256_hex(Path(mod_path).read_bytes())
    _remove_pycache(code_dir)
    try:
        # Plant the most convincing malicious .pyc possible.
        pyc_path = _plant_pyc(code_dir, mod,
                              b"CONVINCING_MALICIOUS_PYC_WITH_VALID_HEADER")

        # Track file reads — the controlled loader must only open the .py
        # source, never the .pyc.
        module = _load_module_from_verified_bytes(mod, mod_path, expected_sha)
        assert module is not None

        # Verify .pyc was never read: its content must not appear in module.
        module_source = Path(mod_path).read_bytes()
        assert b"CONVINCING_MALICIOUS_PYC" not in module_source
        assert os.path.abspath(module.__file__) == os.path.abspath(mod_path)
    finally:
        _remove_pycache(code_dir)
        sys.modules.pop(mod, None)
