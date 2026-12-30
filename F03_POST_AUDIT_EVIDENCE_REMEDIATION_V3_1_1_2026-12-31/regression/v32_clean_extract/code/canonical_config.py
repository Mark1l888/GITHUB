"""
canonical_config.py — deterministic, collision-safe configuration serialization.

Provides a single authoritative serializer used by the canonical runner,
the release lock, lock verification, and tests so that every component
computes the same runtime configuration identity.

The serializer preserves the semantics of tuple-keyed configuration entries
(e.g. CONFIG["m04_inapplicable"]) without relying on json.dumps default=str
(which does not convert dictionary keys and raises TypeError for tuple keys).

Canonical form:
  * deterministic JSON serialization (sort_keys, compact separators)
  * UTF-8 encoding
  * every dictionary key encoded with an explicit type tag so that different
    key types can never collide:
      - string key "k"      -> {"kt":"str","kv":"k"}
      - tuple key (a,b,c)   -> {"kt":"tuple","kv":[<encoded elements>]}
      - int key 1           -> {"kt":"int","kv":1}
      - float key 1.0       -> {"kt":"float","kv":1.0}
      - bool key True       -> {"kt":"bool","kv":true}
  * tuple element types preserved (int vs float vs str are distinct)
  * unsupported key/value types are rejected (fail-closed), never coerced
  * duplicate canonical encodings are detected and rejected
  * identical configurations (different insertion order) -> identical bytes
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


# Supported scalar key types. bool must be checked before int because
# bool is a subclass of int in Python.
_KEY_TYPE_STR = "str"
_KEY_TYPE_TUPLE = "tuple"
_KEY_TYPE_INT = "int"
_KEY_TYPE_FLOAT = "float"
_KEY_TYPE_BOOL = "bool"


def _encode_value(value: Any) -> Any:
    """Recursively encode a configuration value.

    Preserves scalar types as JSON-native values. Dicts are re-keyed through
    _encode_key so every key carries an explicit type tag. Lists are encoded
    element-wise. Unsupported types raise ValueError (fail-closed).
    """
    if isinstance(value, dict):
        encoded: dict[str, Any] = {}
        for key, val in value.items():
            encoded_key = _encode_key(key)
            if encoded_key in encoded:
                raise ValueError(
                    f"canonical_config: duplicate canonical key encoding "
                    f"{encoded_key!r} — key collision detected"
                )
            encoded[encoded_key] = _encode_value(val)
        return encoded
    if isinstance(value, list):
        return [_encode_value(item) for item in value]
    if isinstance(value, tuple):
        # Tuples as *values* (not keys) are encoded as typed arrays.
        return {"vt": "tuple", "vs": [_encode_value(item) for item in value]}
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return value
    if value is None:
        return None
    raise ValueError(
        f"canonical_config: unsupported value type {type(value).__name__} "
        f"for value {value!r} — fail-closed (no silent coercion)"
    )


def _encode_key(key: Any) -> str:
    """Encode a dictionary key as a JSON string with an explicit type tag.

    Different key types produce different encoded strings even when their
    str() representations would be identical (e.g. int 1 vs str "1").
    """
    # bool must be checked before int (bool is a subclass of int).
    if isinstance(key, bool):
        encoded = {"kt": _KEY_TYPE_BOOL, "kv": key}
    elif isinstance(key, str):
        encoded = {"kt": _KEY_TYPE_STR, "kv": key}
    elif isinstance(key, int):
        encoded = {"kt": _KEY_TYPE_INT, "kv": key}
    elif isinstance(key, float):
        encoded = {"kt": _KEY_TYPE_FLOAT, "kv": key}
    elif isinstance(key, tuple):
        encoded = {
            "kt": _KEY_TYPE_TUPLE,
            "kv": [_encode_value(item) for item in key],
        }
    else:
        raise ValueError(
            f"canonical_config: unsupported key type {type(key).__name__} "
            f"for key {key!r} — fail-closed (no silent coercion)"
        )
    return json.dumps(
        encoded, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    )


def canonical_config_bytes(cfg: dict) -> bytes:
    """Return deterministic UTF-8 bytes for a configuration dict.

    Every dictionary key is encoded with an explicit type tag, so string
    keys, tuple keys, int keys, float keys and bool keys can never collide.
    Tuple element types are preserved. Identical configurations (even with
    different dictionary insertion order) produce identical bytes.

    Fail-closed: unsupported key/value types or duplicate canonical encodings
    raise ValueError.
    """
    canonical = _encode_value(cfg)
    return json.dumps(
        canonical,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def canonical_config_sha256(cfg: dict) -> str:
    """Return uppercase SHA-256 hex digest of the canonical configuration."""
    return hashlib.sha256(canonical_config_bytes(cfg)).hexdigest().upper()