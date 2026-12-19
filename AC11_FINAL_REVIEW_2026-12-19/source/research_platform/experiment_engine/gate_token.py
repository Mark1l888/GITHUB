"""
gate_token.py — HMAC-signed gate authorization tokens for HYBRID 3.0.

Replaces the HYBRID_RUN_VIA_GATE=1 environment-variable check (VULN-R1) with
a cryptographically-bound authorization token issued by ExperimentGate after
can_run_exploratory() returns ALLOW.

Design:
  - A GateToken is issued only by ExperimentGate after ALL checks pass.
  - The token is HMAC-SHA256 signed with a per-process secret derived at
    process start (not stored on disk, not derivable from code).
  - Backtest scripts must present a valid token to execute.
  - Importing a backtest module does NOT confer authorization — the token is
    absent unless the canonical entrypoint (run_exploratory.py) passes it.
  - The token binds hypothesis_id, trial_id, timestamp and a nonce so it
    cannot be replayed across different hypotheses or trials.
  - require_gate() verifies the HMAC signature of the stored token, so setting
    GATE_CONTEXT.authorized = True directly (without a valid token) is rejected.

Limitations: this is a Python-level control. It prevents casual/accidental
bypass (env var, direct import) but cannot stop a determined actor with write
access to the code from disabling the check. See RESIDUAL_SECURITY_RISKS.md.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from dataclasses import dataclass, field
from typing import Optional

# Per-process secret: random bytes generated at import time. Never written to
# disk. A child process started by run_exploratory.py inherits it via the
# execution context (passed explicitly as an argument), not via env var.
_PROCESS_SECRET: bytes = secrets.token_bytes(32)

# Token format version.
TOKEN_VERSION = 1


def _process_secret() -> bytes:
    return _PROCESS_SECRET


def _canonical_payload(
    version: int,
    hypothesis_id: str,
    trial_id: str,
    issued_at: float,
    nonce: str,
    data_source: str,
) -> str:
    payload = {
        "v": version,
        "hypothesis_id": hypothesis_id,
        "trial_id": trial_id,
        "issued_at": issued_at,
        "nonce": nonce,
        "data_source": data_source,
    }
    return json.dumps(payload, sort_keys=True, ensure_ascii=False)


def issue_token(
    *,
    hypothesis_id: str,
    trial_id: str,
    data_source: str,
    ttl_seconds: float = 3600.0,
) -> str:
    """
    Issue a new gate authorization token.

    Called only by ExperimentGate after can_run_exploratory() returns ALLOW.
    Returns a base64url-encoded signed token string.
    """
    issued_at = time.time()
    nonce = secrets.token_urlsafe(16)
    payload = _canonical_payload(
        TOKEN_VERSION, hypothesis_id, trial_id, issued_at, nonce, data_source
    )
    sig = hmac.new(_process_secret(), payload.encode("utf-8"), hashlib.sha256).digest()
    envelope = {
        "payload": payload,
        "sig": base64.urlsafe_b64encode(sig).decode("ascii"),
    }
    return base64.urlsafe_b64encode(json.dumps(envelope).encode("utf-8")).decode("ascii")


def verify_token(
    token: str,
    *,
    expected_hypothesis_id: Optional[str] = None,
    expected_trial_id: Optional[str] = None,
    expected_data_source: Optional[str] = None,
    max_age_seconds: float = 3600.0,
) -> tuple[bool, str]:
    """
    Verify a gate authorization token.

    Returns (ok, detail). Fail-closed: any problem => (False, reason).
    """
    try:
        raw = base64.urlsafe_b64decode(token.encode("ascii"))
        envelope = json.loads(raw.decode("utf-8"))
    except Exception as e:
        return False, f"token decode error: {e}"

    payload_str = envelope.get("payload")
    sig_b64 = envelope.get("sig")
    if not isinstance(payload_str, str) or not isinstance(sig_b64, str):
        return False, "token missing payload or signature"

    try:
        payload = json.loads(payload_str)
    except Exception as e:
        return False, f"payload json error: {e}"

    # Verify HMAC signature.
    try:
        sig = base64.urlsafe_b64decode(sig_b64.encode("ascii"))
    except Exception:
        return False, "signature decode error"
    expected_sig = hmac.new(
        _process_secret(), payload_str.encode("utf-8"), hashlib.sha256
    ).digest()
    if not hmac.compare_digest(sig, expected_sig):
        return False, "signature mismatch"

    # Check version.
    if payload.get("v") != TOKEN_VERSION:
        return False, f"unsupported token version: {payload.get('v')!r}"

    # Check expected fields.
    if expected_hypothesis_id is not None and payload.get("hypothesis_id") != expected_hypothesis_id:
        return False, "hypothesis_id mismatch"
    if expected_trial_id is not None and payload.get("trial_id") != expected_trial_id:
        return False, "trial_id mismatch"
    if expected_data_source is not None and payload.get("data_source") != expected_data_source:
        return False, "data_source mismatch"

    # Check age.
    issued_at = payload.get("issued_at", 0)
    age = time.time() - float(issued_at)
    if age > max_age_seconds:
        return False, f"token expired (age={age:.0f}s > max={max_age_seconds:.0f}s)"

    return True, "token valid"


@dataclass
class GateContext:
    """
    Process-level gate authorization context.

    Populated only by run_exploratory.py after the gate passes. Backtest
    scripts and research modules check this context before executing.
    Importing a module does NOT set this context.
    """

    authorized: bool = False
    token: Optional[str] = None
    hypothesis_id: Optional[str] = None
    trial_id: Optional[str] = None
    data_source: Optional[str] = None
    issued_at: float = 0.0

    def require_authorized(self, label: str = "gate context") -> None:
        """Raise if not authorized through the canonical entrypoint.

        Fail-closed: authorized flag must be True, a token must be present,
        and the token's HMAC signature must verify against the process secret.
        Setting GATE_CONTEXT.authorized = True directly (without a valid
        HMAC-signed token issued by ExperimentGate) is rejected.
        """
        if not self.authorized:
            raise PermissionError(
                f"{label}: not authorized through canonical entrypoint. "
                f"Use run_exploratory.py (EXPLORATORY_ONLY) — direct execution "
                f"and module import are not permitted."
            )
        if not self.token:
            raise PermissionError(
                f"{label}: no gate token present in context. "
                f"Use run_exploratory.py (EXPLORATORY_ONLY) — direct execution "
                f"and module import are not permitted."
            )
        # Verify the token's HMAC signature so a forged `authorized = True`
        # without a valid token cannot bypass the gate.
        ok, detail = verify_token(self.token)
        if not ok:
            raise PermissionError(
                f"{label}: gate token verification failed ({detail}). "
                f"Token is invalid, expired, or was not issued by this "
                f"process's ExperimentGate. Direct execution and module "
                f"import are not permitted."
            )

    def verify_token_for(
        self,
        *,
        expected_hypothesis_id: str,
        expected_trial_id: str,
        expected_data_source: str,
    ) -> tuple[bool, str]:
        """Verify the stored token matches the expected context."""
        if not self.token:
            return False, "no gate token in context"
        return verify_token(
            self.token,
            expected_hypothesis_id=expected_hypothesis_id,
            expected_trial_id=expected_trial_id,
            expected_data_source=expected_data_source,
        )


# Global process-level gate context. Set only by run_exploratory.py.
GATE_CONTEXT = GateContext()


def set_gate_context(
    *,
    token: str,
    hypothesis_id: str,
    trial_id: str,
    data_source: str,
    issued_at: float,
) -> None:
    """Set the gate context. Called only by run_exploratory.py after ALLOW."""
    GATE_CONTEXT.authorized = True
    GATE_CONTEXT.token = token
    GATE_CONTEXT.hypothesis_id = hypothesis_id
    GATE_CONTEXT.trial_id = trial_id
    GATE_CONTEXT.data_source = data_source
    GATE_CONTEXT.issued_at = issued_at


def clear_gate_context() -> None:
    """Clear the gate context (end of authorized run)."""
    GATE_CONTEXT.authorized = False
    GATE_CONTEXT.token = None
    GATE_CONTEXT.hypothesis_id = None
    GATE_CONTEXT.trial_id = None
    GATE_CONTEXT.data_source = None
    GATE_CONTEXT.issued_at = 0.0


def require_gate(label: str = "research computation") -> None:
    """Decorator helper: require gate authorization before proceeding."""
    GATE_CONTEXT.require_authorized(label)


def gate_required(func):
    """Decorator: require gate authorization before calling the function.

    Apply to any function that performs experimental computation. The gate
    is checked on every call, so importing the module does not by itself
    authorize execution — only a call through the decorated function with a
    valid GATE_CONTEXT (set by ExperimentGate via run_exploratory.py) will
    proceed.
    """
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        require_gate(f"{func.__module__}.{func.__qualname__} execution")
        return func(*args, **kwargs)

    return wrapper
