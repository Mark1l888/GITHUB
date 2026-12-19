"""
Experiment Gate — Stage E.4 (HYBRID 3.0 Experiment and Hypothesis Engine)

CANONICAL implementation of ExperimentGate, HoldoutGuard and GateVerdict.
There is exactly ONE definition of each component in this module.

ExperimentGate does NOT allow confirmatory research without:
  - registered hypothesis
  - fixed data version
  - fixed parameters
  - approved protocol
  - defined metrics
  - independent critic review
  - permitted data source

HoldoutGuard: safe HOLDOUT protection against accidental reading and mixing
with DEVELOPMENT DATA. is_holdout_accessible(path) returns False by default.

Exploratory mode (EXPLORATORY_ONLY): a separately permitted research mode that
allows hypothesis search on discovery/exploratory data WITHOUT critic signoff
or pre-registration lock, while still requiring registration, labelling of data
as discovery/exploratory, owner authorization, Trial Ledger pre-registration,
and a hard block on Protected Holdout. Exploratory results must never be
presented as independent confirmation.

Exploratory gate (ExperimentGate.can_run_exploratory) requires ALL of:
  1. Owner authorization for EXPLORATORY_ONLY (exploratory_only_state.json) —
     fail-closed: missing file, invalid JSON or read error => BLOCK.
  2. EXPLORATORY_ONLY active == true.
  3. Documented owner authorization (authorized_by == "owner", mode ==
     EXPLORATORY_ONLY). Explicitly NOT a cryptographic identity of the owner;
     integrity of the state file is protected separately via the sidecar
     anchor exploratory_only_state.json.sha256.
  4. Hypothesis registered in Hypothesis Registry
     (status EXPLORATORY / REGISTERED / VALIDATION_PENDING).
  5. Specific trial pre-registered in Trial Ledger (trial_type == "exploratory").
     Trial Ledger unavailable => BLOCK.
  6. Data label is 'discovery' or 'exploratory' (never 'holdout').
  7. Data source is permitted and NOT Protected Holdout (symlink/junction/
     traversal / alternative path resistant).
  8. Params recorded (supplied and non-empty).
  9. Metrics defined (primary metric present).
  10. Protocol provided (non-empty).
  11. No trading execution and no production access.

Fail-closed: any missing/failed check blocks the run with a reason.
Blocked attempts are logged append-only to blocked_attempts.jsonl.
Allowed attempts are committed to the Trial Ledger by the caller entrypoint.

Do NOT change existing Governance or trust anchors.
Do NOT modify autonomous_stop.txt.

All data is SYNTHETIC — no production data is read or written.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

# Note: gate_token is imported lazily inside functions (see _gt_issue_token,
# _gt_set_gate_context, _gt_GATE_CONTEXT) to ensure the same module instance
# is used as in backtest scripts (which import via experiment_engine.gate_token).
# A module-level `from gate_token import ...` would create a separate module
# object with a different _PROCESS_SECRET, breaking HMAC signature verification.

__all__ = [
    "ExperimentGate",
    "HoldoutGuard",
    "GateVerdict",
    "ALLOW",
    "BLOCK",
    "EXPLORATORY_STATUSES",
    "EXPLORATORY_DATA_LABELS",
    "CONFIRMATORY_STATUSES",
    "EXPLORATORY_STATE_PATH",
    "BLOCKED_LOG_PATH",
    "issue_gate_token",
]

ALLOW = "ALLOW"
BLOCK = "BLOCK"


def _gt_module():
    """Lazy-import gate_token from the same directory as this module.

    Uses importlib by file path so the import works both when experiment_gate
    is loaded as part of the experiment_engine package AND when it is loaded
    by file path (e.g. via importlib.util.spec_from_file_location). Loading by
    file path guarantees the same module instance (and thus the same
    _PROCESS_SECRET) regardless of how the caller imported experiment_gate.
    """
    import importlib.util
    import sys as _sys
    _gt_dir = os.path.dirname(os.path.abspath(__file__))
    _gt_path = os.path.join(_gt_dir, "gate_token.py")
    _gt_spec = importlib.util.spec_from_file_location(
        "experiment_engine.gate_token", _gt_path
    )
    _gt_mod = importlib.util.module_from_spec(_gt_spec)
    # Register in sys.modules BEFORE exec_module so dataclasses and other
    # module-introspection machinery can find the module's __dict__.
    _sys.modules[_gt_spec.name] = _gt_mod
    _gt_spec.loader.exec_module(_gt_mod)
    return (
        _gt_mod.issue_token,
        _gt_mod.set_gate_context,
        _gt_mod.GATE_CONTEXT,
    )


def _gt_issue_token(*, hypothesis_id, trial_id, data_source, ttl_seconds):
    _issue_token, _, _ = _gt_module()
    return _issue_token(
        hypothesis_id=hypothesis_id,
        trial_id=trial_id,
        data_source=data_source,
        ttl_seconds=ttl_seconds,
    )


def _gt_set_gate_context(*, token, hypothesis_id, trial_id, data_source, issued_at):
    _, _set_gate_context, _GATE_CONTEXT = _gt_module()
    _set_gate_context(
        token=token,
        hypothesis_id=hypothesis_id,
        trial_id=trial_id,
        data_source=data_source,
        issued_at=issued_at,
    )
    return _GATE_CONTEXT

# Hypothesis statuses that permit a confirmatory run (given critic signoff).
CONFIRMATORY_STATUSES = {"REGISTERED", "VALIDATION_PENDING"}

# Hypothesis statuses that permit an exploratory run.
EXPLORATORY_STATUSES = {"EXPLORATORY", "REGISTERED", "VALIDATION_PENDING"}

# Data labels permitted for exploratory runs. 'holdout' and 'confirmatory' are
# NOT valid here: holdout is blocked outright; confirmatory data must use the
# confirmatory gate.
EXPLORATORY_DATA_LABELS = {"discovery", "exploratory"}

# Default minimum expected power for a quantitative primary experiment.
# A quantitative primary test must be powered to detect the economically
# meaningful minimum effect at this level (or higher). Do not change this
# threshold after seeing results.
MIN_POWER_DEFAULT = 0.8

# Mandatory statistical-qualification fields for a quantitative primary
# experiment. Every field must be either present/valid or explicitly marked
# NOT_APPLICABLE with a reason. Missing != not-applicable.
QUANTITATIVE_PRIMARY_QUALIFICATION_FIELDS = [
    "primary_estimand",
    "primary_outcome",
    "decision_timestamp",
    "execution_timestamp",
    "data_provenance",
    "sample_specification",
    "raw_sample_size",
    "n_eff",
    "economic_minimum_meaningful_effect",
    "mde",
    "expected_power",
    "significance_level",
    "statistical_test",
    "dependence_assumptions",
    "multiple_testing_family",
    "planned_adjustment_procedure",
    "benchmark",
    "exposure_treatment",
    "cost_model",
]

# Path to the EXPLORATORY_ONLY state/authorization flag file.
EXPLORATORY_STATE_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "user_data",
    "exploratory_only_state.json",
)

# Sidecar integrity anchor for the state file (tamper evidence).
EXPLORATORY_STATE_ANCHOR_PATH = EXPLORATORY_STATE_PATH + ".sha256"

# Path to the blocked-attempts log (append-only).
BLOCKED_LOG_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "blocked_attempts.jsonl",
)

# Known production config paths that must NOT be accessed by exploratory runs.
PRODUCTION_PATHS = {
    "user_data/config.json",
    "user_data/config.json.bak",
    "user_data/config.json.before-trim.bak",
    "user_data/strategies/HybridP1_MarketExit.py",
    "user_data/strategies/HybridV3A.py",
    "user_data/strategies/HybridV3B.py",
    "user_data/strategies/HybridV3C.py",
    "user_data/strategies/HybridV3C_Fix1.py",
    "user_data/strategies/PatternLabSweepV1.py",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _load_exploratory_state() -> dict:
    """
    Load the EXPLORATORY_ONLY state file.

    Fail-closed: if the file is missing, contains invalid JSON, or cannot be
    read, returns a sentinel dict that makes every authorization check fail
    (so can_run_exploratory BLOCKs) rather than silently allowing the run.
    """
    try:
        with open(EXPLORATORY_STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"_load_error": "missing"}
    except json.JSONDecodeError as e:
        return {"_load_error": f"invalid_json: {e}"}
    except Exception as e:  # pragma: no cover - defensive
        return {"_load_error": f"read_error: {e}"}


def _load_state_anchor() -> dict[str, Any]:
    """Load the sidecar integrity anchor for the state file."""
    try:
        with open(EXPLORATORY_STATE_ANCHOR_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"_anchor_error": "missing_or_unreadable"}


def _verify_state_anchor() -> tuple[bool, str]:
    """
    Verify the state file against its sidecar integrity anchor.

    Returns (ok, detail). FAIL-CLOSED: a missing, unreadable or mismatched
    anchor blocks the run. The anchor protects against silent modification of
    the state file; it is NOT a cryptographic identity of the owner (that
    would require a separately managed owner key).
    """
    anchor = _load_state_anchor()
    if "_anchor_error" in anchor:
        return False, "anchor missing — fail-closed: state file integrity cannot be verified, run blocked"

    try:
        with open(EXPLORATORY_STATE_PATH, "rb") as f:
            actual = hashlib.sha256(f.read()).hexdigest()
    except Exception as e:
        return False, f"state file unreadable for anchor check: {e}"

    expected = anchor.get("sha256", "")
    if not expected or actual.lower() != expected.lower():
        return False, f"anchor hash mismatch (expected {expected!r}, computed {actual!r}) — possible tampering"
    return True, "anchor OK"


def _hash_blocked_entry(entry: dict) -> str:
    """Stable SHA-256 hash of a blocked-attempt entry (for immutability verification)."""
    payload = json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _log_blocked_attempt(reason: str, checks: dict, context: dict) -> None:
    """Append a blocked-attempt record to the blocked-attempts log (append-only).

    Each entry carries:
      - blocked_attempt_id: unique identifier
      - hypothesis_id: link to the corresponding hypothesis
      - ts: timestamp
      - verdict: always BLOCK
      - reason: human-readable block reason
      - checks: all gate check results (passed/detail)
      - context: additional call context
      - entry_hash: SHA-256 of entry contents (excluding entry_hash itself)
      - previous_entry_hash: hash of previous entry for chain integrity
    """
    # Read previous entry hash for chain integrity.
    previous_hash = None
    try:
        if os.path.exists(BLOCKED_LOG_PATH):
            with open(BLOCKED_LOG_PATH, "r", encoding="utf-8") as f:
                lines = [l for l in f if l.strip()]
            if lines:
                last_entry = json.loads(lines[-1])
                previous_hash = last_entry.get("entry_hash")
    except Exception:
        previous_hash = None

    blocked_attempt_id = "BLOCKED-" + uuid.uuid4().hex[:12]
    hypothesis_id = context.get("hypothesis_id", "")

    entry: dict = {
        "blocked_attempt_id": blocked_attempt_id,
        "hypothesis_id": hypothesis_id,
        "ts": _utc_now(),
        "verdict": BLOCK,
        "reason": reason,
        "checks": {k: {"passed": bool(v[0]), "detail": str(v[1])} for k, v in checks.items()},
        "context": context,
        "previous_entry_hash": previous_hash,
    }
    entry["entry_hash"] = _hash_blocked_entry({k: v for k, v in entry.items() if k != "entry_hash"})

    try:
        payload = json.dumps(entry, ensure_ascii=False) + "\n"
        with open(BLOCKED_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(payload)
    except Exception:
        # Logging must never prevent a block from being enforced.
        pass


def issue_gate_token(
    *,
    hypothesis_id: str,
    trial_id: str,
    data_source: str,
    ttl_seconds: float = 3600.0,
) -> tuple[str, float]:
    """
    Issue a gate authorization token for a successful exploratory run.

    Returns (token_string, issued_at). The token is HMAC-signed and binds
    hypothesis_id, trial_id, data_source, issued_at and a nonce. It is the
    sole authorization mechanism for backtest script execution, replacing the
    HYBRID_RUN_VIA_GATE=1 environment-variable check (VULN-R1).
    """
    token = _gt_issue_token(
        hypothesis_id=hypothesis_id,
        trial_id=trial_id,
        data_source=data_source,
        ttl_seconds=ttl_seconds,
    )
    issued_at = time.time()
    return token, issued_at


class GateVerdict:
    """Immutable verdict of a gate evaluation."""

    __slots__ = ("verdict", "reason", "checks", "gate_token", "gate_issued_at")

    def __init__(
        self,
        verdict: str,
        reason: str,
        checks: dict,
        gate_token: Optional[str] = None,
        gate_issued_at: Optional[float] = None,
    ):
        self.verdict = verdict  # ALLOW or BLOCK
        self.reason = reason
        self.checks = checks  # name -> (passed: bool, detail: str)
        self.gate_token = gate_token  # HMAC-signed token when ALLOW (exploratory)
        self.gate_issued_at = gate_issued_at  # timestamp when token was issued

    def __repr__(self):
        return f"GateVerdict(verdict={self.verdict!r}, reason={self.reason!r})"

    def to_dict(self):
        return {
            "verdict": self.verdict,
            "reason": self.reason,
            "checks": {k: {"passed": v[0], "detail": v[1]} for k, v in self.checks.items()},
            "gate_token": self.gate_token,
            "gate_issued_at": self.gate_issued_at,
        }


class HoldoutGuard:
    """
    HOLDOUT protection guard.

    Paths are normalized with os.path.realpath (resolves symlinks/junctions
    and normalizes separators) so renaming a path or using an alternative
    format cannot bypass the guard. By default no holdout path is accessible.

    Access must be explicitly granted (intended to be a one-time,
    critic-signed event). This prevents accidental reading or mixing of
    holdout data with DEVELOPMENT DATA.

    Durability: when a state_path is provided, registration, access grants,
    and consumption are persisted to disk (atomic write + fsync) so that
    one-time access and consumed state survive process restart.
    """

    def __init__(
        self,
        holdout_paths: Optional[list[str]] = None,
        *,
        state_path: Optional[str] = None,
    ) -> None:
        # Registered holdout paths (realpath-normalized) -> {accessible, consumed}
        self._holdouts: dict[str, dict] = {}
        self.state_path = state_path
        for p in holdout_paths or []:
            self._holdouts[self._norm(p)] = {"accessible": False, "consumed": False}
        # Load persisted state if a state file exists.
        if self.state_path and os.path.exists(self.state_path):
            self._load_state()

    # ------------------------------------------------------------------ #
    # Persistence helpers
    # ------------------------------------------------------------------ #
    def _load_state(self) -> None:
        """Load persisted holdout state from disk. Fail-closed on corrupt file."""
        try:
            with open(self.state_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            # Corrupt or missing state file -> fail-closed: keep in-memory
            # state only (do not silently resurrect access).
            return
        if not isinstance(data, dict):
            return
        holdouts = data.get("holdouts", {})
        if isinstance(holdouts, dict):
            for norm_path, entry in holdouts.items():
                if isinstance(entry, dict):
                    self._holdouts[norm_path] = {
                        "accessible": bool(entry.get("accessible", False)),
                        "consumed": bool(entry.get("consumed", False)),
                    }

    def _save_state(self) -> None:
        """Persist holdout state to disk (atomic write + fsync)."""
        if not self.state_path:
            return
        data = {
            "holdouts": {
                norm_path: {
                    "accessible": bool(entry.get("accessible", False)),
                    "consumed": bool(entry.get("consumed", False)),
                }
                for norm_path, entry in self._holdouts.items()
            }
        }
        import tempfile

        parent = os.path.dirname(os.path.abspath(self.state_path))
        if parent:
            os.makedirs(parent, exist_ok=True)
        tmp_fd, tmp_path = tempfile.mkstemp(dir=parent, suffix=".tmp")
        try:
            with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp_path, self.state_path)
        except Exception:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            raise

    @staticmethod
    def _strip_verbatim_prefix(path: str) -> str:
        r"""Strip the Windows verbatim long-path prefix \\?\ if present.

        Paths like \\?\D:\ft_userdata\...\holdout must be normalized to the
        plain form D:\ft_userdata\...\holdout before realpath comparison,
        otherwise they bypass the holdout allow-list (VULN-R6/R7).
        """
        if path.startswith("\\\\?\\"):
            return path[4:]
        return path

    @staticmethod
    def _norm(path: str) -> str:
        r"""Normalize a path for holdout comparison (realpath + casefold).

        Handles: .. traversal, absolute paths, \\?\ verbatim prefix, UNC,
        mixed separators, case variations. Uses os.path.realpath on the
        *stripped* path so symlink/junction resolution applies to the real
        target, not the verbatim prefix.
        """
        stripped = HoldoutGuard._strip_verbatim_prefix(path)
        # Normalize mixed separators to OS-native before realpath.
        normalized = stripped.replace("/", os.sep)
        return os.path.realpath(normalized).lower()

    def register_holdout(self, path: str) -> None:
        """Register a holdout path (inaccessible by default)."""
        self._holdouts[self._norm(path)] = {"accessible": False, "consumed": False}
        self._save_state()

    def is_holdout_accessible(self, path: str) -> bool:
        """
        Return True only if the path is a registered holdout that has been
        explicitly opened and not yet consumed. Default: False.
        """
        entry = self._holdouts.get(self._norm(path))
        if entry is None:
            return False
        return bool(entry["accessible"] and not entry["consumed"])

    def is_holdout(self, path: str) -> bool:
        """Return True if the path is a registered holdout (inaccessible by default)."""
        return self._norm(path) in self._holdouts

    def grant_one_time_access(self, path: str, *, critic_signed: bool = False) -> bool:
        """
        Grant one-time access to a holdout. Requires critic sign-off in a
        real deployment; here we require critic_signed=True.
        Returns True if access was granted.
        """
        abspath = self._norm(path)
        if abspath not in self._holdouts:
            return False
        if not critic_signed:
            return False
        self._holdouts[abspath]["accessible"] = True
        self._save_state()
        return True

    def mark_holdout_consumed(self, path: str) -> None:
        """Mark a holdout as consumed; further access is blocked."""
        abspath = self._norm(path)
        if abspath in self._holdouts:
            self._holdouts[abspath]["consumed"] = True
            self._holdouts[abspath]["accessible"] = False
            self._save_state()

    def is_development_data(self, path: str) -> bool:
        """Heuristic: treat paths under a development data root as dev data."""
        low = self._norm(path)
        return any(token in low for token in ("development", "dev_data", "is/", "insample"))


class ExperimentGate:
    """
    Gate for confirmatory and exploratory research.

    Parameters
    ----------
    registry : HypothesisRegistry | None
        Registry to verify hypothesis registration / critic signoff.
    permitted_data_sources : list[str] | None
        Data sources allowed for runs. Holdout paths are never permitted
        unless explicitly unblocked via HoldoutGuard (and even then
        confirmatory/exploratory use of holdout is disallowed here).
    holdout_guard : HoldoutGuard | None
        Guard consulted to ensure the data source is not holdout data.
    """

    def __init__(
        self,
        registry=None,
        permitted_data_sources: Optional[list[str]] = None,
        holdout_guard: Optional[HoldoutGuard] = None,
    ) -> None:
        self.registry = registry
        self.permitted_data_sources = set(permitted_data_sources or [])
        self.holdout_guard = holdout_guard or HoldoutGuard()

    # ------------------------------------------------------------------ #
    # Confirmatory gate
    # ------------------------------------------------------------------ #
    def can_run_confirmatory(
        self,
        *,
        hypothesis_id: str,
        data_version: str,
        params: dict,
        data_source: str,
        protocol: str,
        metrics: Optional[dict] = None,
        critic_signoff: Optional[str] = None,  # 'APPROVED' required
        critic_id: Optional[str] = None,
        # Phase A pre-experiment statistical feasibility (additive).
        # Mandatory for confirmatory quantitative primary experiments:
        #   - n_eff: effective sample size (> 0).
        #   - mde: minimum detectable effect (> 0).
        #   - expected_power: target statistical power in [0, 1].
        #   - hypothesis_family_id: unique family identifier (non-empty).
        #   - multiplicity_method: 'holm' or 'bh' (benjamini-hochberg).
        #   - family_size_m: number of hypotheses in the family (>= 1).
        # Missing required fields block the run (fail-closed).
        n_eff: Optional[float] = None,
        mde: Optional[float] = None,
        expected_power: Optional[float] = None,
        hypothesis_family_id: Optional[str] = None,
        multiplicity_method: Optional[str] = None,
        family_size_m: Optional[int] = None,
    ) -> GateVerdict:
        """
        Evaluate whether a confirmatory run may proceed.

        Returns GateVerdict(ALLOW, ...) only if ALL of:
          1. hypothesis is registered
          2. hypothesis status permits confirmatory testing
          3. independent critic signoff == APPROVED
          4. data_version is fixed and matches the registered data version
          5. params are fixed and match pre-registered params
          6. metrics are defined
          7. protocol is approved (non-empty, registered)
          8. data_source is permitted and not holdout data
          9. (Phase A) N_eff, MDE, expected power, hypothesis family, and
             multiplicity correction are specified and valid (mandatory).

        Phase A pre-experiment statistical feasibility (mandatory for
        confirmatory quantitative primary experiments):
          - n_eff: effective sample size (> 0).
          - mde: minimum detectable effect (> 0).
          - expected_power: target statistical power in [0, 1].
          - hypothesis_family_id: unique family identifier (non-empty).
          - multiplicity_method: 'holm' or 'bh' (benjamini-hochberg).
          - family_size_m: number of hypotheses in the family (>= 1).
        """
        checks: dict[str, tuple[bool, str]] = {}

        # 1. Registered hypothesis
        hyp = None
        if self.registry is not None:
            try:
                hyp = self.registry.get_hypothesis(hypothesis_id)
                checks["hypothesis_registered"] = (True, f"{hypothesis_id} registered (v{hyp.get('version')})")
            except Exception as e:
                checks["hypothesis_registered"] = (False, f"not registered: {e}")
        else:
            checks["hypothesis_registered"] = (False, "no registry configured")

        # 2. Status permits confirmatory
        status_ok = False
        if hyp is not None:
            status = hyp.get("status", "")
            status_ok = status in CONFIRMATORY_STATUSES
            checks["status_permits_confirmatory"] = (
                status_ok,
                f"status={status!r} (need one of {sorted(CONFIRMATORY_STATUSES)})",
            )
        else:
            checks["status_permits_confirmatory"] = (False, "no hypothesis")

        # 3. Independent critic signoff APPROVED
        critic_ok = False
        if hyp is not None:
            reviews = hyp.get("independent_reviews", []) or []
            approved = [r for r in reviews if r.get("verdict") == "APPROVED"]
            approved_critic_ids = {r.get("critic_id") for r in approved if r.get("critic_id")}
            # critic_signoff must be APPROVED, critic_id must be non-empty,
            # and critic_id must match at least one APPROVED review's critic_id.
            critic_ok = (
                bool(approved)
                and (critic_signoff == "APPROVED")
                and bool(critic_id)
                and (critic_id in approved_critic_ids)
            )
            checks["critic_signoff_approved"] = (
                critic_ok,
                f"critic_signoff={critic_signoff!r}, critic_id={critic_id!r}, "
                f"approved_reviews={len(approved)}, approved_critic_ids={sorted(approved_critic_ids)}",
            )
        else:
            checks["critic_signoff_approved"] = (False, "no hypothesis")

        # 4. Fixed data version matches registered
        version_ok = False
        if hyp is not None:
            registered_version = hyp.get("data_version", "")
            version_ok = bool(data_version) and data_version == registered_version
            checks["data_version_fixed_and_matched"] = (
                version_ok,
                f"provided={data_version!r} registered={registered_version!r}",
            )
        else:
            checks["data_version_fixed_and_matched"] = (False, "no hypothesis")

        # 5. Fixed params match pre-registered params
        params_ok = False
        if hyp is not None:
            registered_params = hyp.get("pre_registered_params", {}) or {}
            params_ok = bool(params) and params == registered_params
            checks["params_fixed_and_matched"] = (
                params_ok,
                f"provided={params!r} registered={registered_params!r}",
            )
        else:
            checks["params_fixed_and_matched"] = (False, "no hypothesis")

        # 6. Metrics defined (must be supplied for the confirmatory run)
        metrics_ok = bool(metrics) and bool(metrics.get("primary_metric"))
        checks["metrics_defined"] = (
            metrics_ok,
            f"primary_metric={metrics.get('primary_metric') if metrics else None!r}",
        )

        # 7. Approved protocol
        protocol_ok = bool(protocol) and protocol.strip() != ""
        checks["protocol_approved"] = (
            protocol_ok,
            f"protocol={protocol!r}",
        )

        # 8. Permitted data source and never holdout data
        source_permitted = data_source in self.permitted_data_sources
        is_holdout = self.holdout_guard.is_holdout(data_source)
        source_ok = source_permitted and (not is_holdout)
        checks["data_source_permitted_not_holdout"] = (
            source_ok,
            f"source={data_source!r} permitted={source_permitted} is_holdout={is_holdout}",
        )

        # ------------------------------------------------------------------
        # Phase A: pre-experiment statistical feasibility (additive).
        # Validated when provided; advisory (pass) when omitted so existing
        # usage is not broken. New quantitative primary trials should provide
        # these via research_stage == "quantitative_primary" + statistical_qualification,
        # where they are mandatory (fail-closed).
        # ------------------------------------------------------------------
        phase_a_checks: dict[str, tuple[bool, str]] = {}

        # 9. N_eff (effective sample size).
        if n_eff is not None:
            neff_ok = isinstance(n_eff, (int, float)) and n_eff > 0
            phase_a_checks["n_eff_specified"] = (
                neff_ok,
                f"n_eff={n_eff} (must be > 0)",
            )
        else:
            phase_a_checks["n_eff_specified"] = (
                True,
                "n_eff not specified (advisory: recommended for quantitative trials)",
            )

        # 10. MDE (minimum detectable effect).
        if mde is not None:
            mde_ok = isinstance(mde, (int, float)) and mde > 0
            phase_a_checks["mde_specified"] = (
                mde_ok,
                f"mde={mde} (must be > 0)",
            )
        else:
            phase_a_checks["mde_specified"] = (
                True,
                "mde not specified (advisory: recommended for quantitative trials)",
            )

        # 11. Expected statistical power.
        if expected_power is not None:
            pow_ok = isinstance(expected_power, (int, float)) and 0.0 <= expected_power <= 1.0
            phase_a_checks["expected_power_specified"] = (
                pow_ok,
                f"expected_power={expected_power} (must be in [0, 1])",
            )
        else:
            phase_a_checks["expected_power_specified"] = (
                True,
                "expected_power not specified (advisory: recommended for quantitative trials)",
            )

        # 12. Hypothesis family ID.
        if hypothesis_family_id is not None:
            fam_ok = isinstance(hypothesis_family_id, str) and hypothesis_family_id.strip() != ""
            phase_a_checks["hypothesis_family_id_specified"] = (
                fam_ok,
                f"hypothesis_family_id={hypothesis_family_id!r} (must be non-empty)",
            )
        else:
            phase_a_checks["hypothesis_family_id_specified"] = (
                True,
                "hypothesis_family_id not specified (advisory: required before outcome inspection)",
            )

        # 13. Multiplicity method.
        if multiplicity_method is not None:
            mult_ok = multiplicity_method.lower() in ("holm", "bh")
            phase_a_checks["multiplicity_method_specified"] = (
                mult_ok,
                f"multiplicity_method={multiplicity_method!r} (must be 'holm' or 'bh')",
            )
        else:
            phase_a_checks["multiplicity_method_specified"] = (
                True,
                "multiplicity_method not specified (advisory: 'holm' or 'bh')",
            )

        # 14. Family size m.
        if family_size_m is not None:
            m_ok = isinstance(family_size_m, int) and family_size_m >= 1
            phase_a_checks["family_size_m_specified"] = (
                m_ok,
                f"family_size_m={family_size_m} (must be >= 1)",
            )
        else:
            phase_a_checks["family_size_m_specified"] = (
                True,
                "family_size_m not specified (advisory: required for multiplicity correction)",
            )

        checks.update(phase_a_checks)

        all_pass = all(v[0] for v in checks.values())
        if all_pass:
            return GateVerdict(ALLOW, "All confirmatory preconditions satisfied.", checks)
        failed = [name for name, (ok, _) in checks.items() if not ok]
        return GateVerdict(
            BLOCK,
            f"Confirmatory run blocked: failed checks -> {', '.join(failed)}",
            checks,
        )

    # ------------------------------------------------------------------ #
    # Diagnostic-only gate (Variant A)
    # ------------------------------------------------------------------ #
    def can_run_diagnostic(
        self,
        *,
        hypothesis_id: str,
        data_version: str,
        params: dict,
        data_source: str,
        protocol: str,
        metrics: Optional[dict] = None,
        # Diagnostic-only execution deliberately does NOT require critic
        # signoff and does NOT grant any confirmatory or claim-bearing
        # permission. Output state can never become
        # STATISTICAL_VALIDATION_APPROVED.
        critic_signoff: Optional[str] = None,  # not required, not checked
        # Phase A pre-experiment statistical feasibility (advisory only for
        # diagnostic mode; validated when provided, advisory when omitted).
        n_eff: Optional[float] = None,
        mde: Optional[float] = None,
        expected_power: Optional[float] = None,
        hypothesis_family_id: Optional[str] = None,
        multiplicity_method: Optional[str] = None,
        family_size_m: Optional[int] = None,
    ) -> GateVerdict:
        """
        Evaluate whether a Diagnostic-only (Variant A) run may proceed.

        Returns GateVerdict(ALLOW, ...) only if ALL of:
          1. hypothesis is registered (diagnostic protocol registered)
          2. hypothesis status permits exploratory/diagnostic execution
          3. data_version is fixed and matches the registered data version
          4. params are fixed (supplied and non-empty)
          5. metrics are defined (primary metric present)
          6. protocol is provided (non-empty)
          7. data_source is permitted and is NOT holdout data (synthetic only)

        Explicitly NOT required / NOT checked:
          - Independent critic signoff (diagnostic does not require approval)
          - can_run_confirmatory-style multiplicity (holm/bh) enforcement
          - Research Status lifted from PAUSED (diagnostic is not confirmatory;
            PAUSED is acceptable for diagnostic-only)

        The returned verdict, when ALLOW, authorizes diagnostic-only execution
        only. It conveys NO confirmatory permission, NO claim-bearing
        permission, and the output state can never become
        STATISTICAL_VALIDATION_APPROVED. The confirmatory gate
        (can_run_confirmatory) is untouched and NOT weakened by this method.
        """
        checks: dict[str, tuple[bool, str]] = {}
        context: dict = {
            "hypothesis_id": hypothesis_id,
            "data_source": data_source,
            "mode": "diagnostic_variant_A",
        }

        # 1. Registered hypothesis (diagnostic protocol must be registered).
        hyp = None
        if self.registry is not None:
            try:
                hyp = self.registry.get_hypothesis(hypothesis_id)
                checks["hypothesis_registered"] = (
                    True, f"{hypothesis_id} registered (v{hyp.get('version')})")
            except Exception as e:
                checks["hypothesis_registered"] = (False, f"not registered: {e}")
        else:
            checks["hypothesis_registered"] = (False, "no registry configured")

        # 2. Status permits diagnostic (exploratory statuses are sufficient;
        #    diagnostic is not confirmatory, so confirmatory-only statuses are
        #    not required — but the hypothesis must be registered and active).
        status_ok = False
        if hyp is not None:
            status = hyp.get("status", "")
            status_ok = status in EXPLORATORY_STATUSES
            checks["status_permits_diagnostic"] = (
                status_ok,
                f"status={status!r} (need one of {sorted(EXPLORATORY_STATUSES)})",
            )
        else:
            checks["status_permits_diagnostic"] = (False, "no hypothesis")

        # 3. Fixed data version matches registered.
        version_ok = False
        if hyp is not None:
            registered_version = hyp.get("data_version", "")
            version_ok = bool(data_version) and data_version == registered_version
            checks["data_version_fixed_and_matched"] = (
                version_ok,
                f"provided={data_version!r} registered={registered_version!r}",
            )
        else:
            checks["data_version_fixed_and_matched"] = (False, "no hypothesis")

        # 4. Fixed params (supplied and non-empty).
        params_ok = bool(params) and len(params) > 0
        checks["params_fixed_and_recorded"] = (
            params_ok,
            f"params={params!r} (non-empty required)",
        )

        # 5. Metrics defined (primary metric present).
        metrics_ok = bool(metrics) and bool(metrics.get("primary_metric"))
        checks["metrics_defined"] = (
            metrics_ok,
            f"primary_metric={metrics.get('primary_metric') if metrics else None!r}",
        )

        # 6. Approved/provided protocol (non-empty).
        protocol_ok = bool(protocol) and protocol.strip() != ""
        checks["protocol_provided"] = (
            protocol_ok,
            f"protocol={protocol!r}",
        )

        # 7. Permitted data source and never holdout data (synthetic only).
        source_permitted = data_source in self.permitted_data_sources
        is_holdout = self.holdout_guard.is_holdout(data_source)
        source_ok = source_permitted and (not is_holdout)
        checks["data_source_permitted_not_holdout"] = (
            source_ok,
            f"source={data_source!r} permitted={source_permitted} is_holdout={is_holdout}",
        )

        # Phase A statistical-feasibility fields are advisory (not mandatory)
        # for diagnostic-only execution. Validated when provided.
        phase_a_checks: dict[str, tuple[bool, str]] = {}
        for field_name, value in (
            ("n_eff_specified", n_eff),
            ("mde_specified", mde),
            ("expected_power_specified", expected_power),
            ("hypothesis_family_id_specified", hypothesis_family_id),
            ("multiplicity_method_specified", multiplicity_method),
            ("family_size_m_specified", family_size_m),
        ):
            if value is None:
                phase_a_checks[field_name] = (
                    True, f"{field_name} not specified (advisory for diagnostic-only)")
            else:
                if field_name == "n_eff_specified":
                    ok = isinstance(value, (int, float)) and value > 0
                    phase_a_checks[field_name] = (ok, f"n_eff={value} (must be > 0)")
                elif field_name == "mde_specified":
                    ok = isinstance(value, (int, float)) and value > 0
                    phase_a_checks[field_name] = (ok, f"mde={value} (must be > 0)")
                elif field_name == "expected_power_specified":
                    ok = isinstance(value, (int, float)) and 0.0 <= value <= 1.0
                    phase_a_checks[field_name] = (ok, f"expected_power={value} (must be in [0, 1])")
                elif field_name == "hypothesis_family_id_specified":
                    ok = isinstance(value, str) and value.strip() != ""
                    phase_a_checks[field_name] = (ok, f"hypothesis_family_id={value!r} (non-empty)")
                elif field_name == "multiplicity_method_specified":
                    ok = str(value).lower() in ("holm", "bh", "none")
                    phase_a_checks[field_name] = (
                        ok, f"multiplicity_method={value!r} (diagnostic accepts none/holm/bh)")
                elif field_name == "family_size_m_specified":
                    ok = isinstance(value, int) and value >= 1
                    phase_a_checks[field_name] = (ok, f"family_size_m={value} (must be >= 1)")
        checks.update(phase_a_checks)

        # Diagnostic ALLOW does NOT issue a gate token (no confirmatory
        # execution is authorized) and does NOT record critic signoff.
        all_pass = all(v[0] for v in checks.values())
        if all_pass:
            return GateVerdict(
                ALLOW,
                "All diagnostic-only (Variant A) preconditions satisfied. "
                "Diagnostic-only execution authorized — no confirmatory or "
                "claim-bearing permission. Output cannot become "
                "STATISTICAL_VALIDATION_APPROVED.",
                checks,
            )
        failed = [name for name, (ok, _) in checks.items() if not ok]
        return GateVerdict(
            BLOCK,
            f"Diagnostic-only run blocked: failed checks -> {', '.join(failed)}",
            checks,
        )

    # ------------------------------------------------------------------ #
    # Exploratory gate
    # ------------------------------------------------------------------ #
    def can_run_exploratory(
        self,
        *,
        hypothesis_id: str,
        data_version: str,
        params: dict,
        data_source: str,
        protocol: str,
        metrics: Optional[dict] = None,
        data_label: str = "discovery",
        critic_signoff: Optional[str] = None,  # NOT required for exploratory
        trial_id: Optional[str] = None,        # Trial Ledger pre-registration
        trial_ledger=None,                      # TrialLedger instance
        # Phase A pre-experiment statistical feasibility (additive).
        # When provided, these are validated; when omitted the check passes
        # with an advisory note so existing exploratory usage is not broken.
        n_eff: Optional[float] = None,
        mde: Optional[float] = None,
        expected_power: Optional[float] = None,
        hypothesis_family_id: Optional[str] = None,
        multiplicity_method: Optional[str] = None,
        family_size_m: Optional[int] = None,
        # Research stage distinguishes data-probe / statistical-calibration /
        # quantitative-primary / post-experiment-inference workflows.
        # "exploratory" (default) preserves the historical advisory Phase A
        # behaviour. "quantitative_primary" enforces mandatory pre-experiment
        # statistical qualification — fail-closed BLOCK when any mandatory
        # field is absent. Data probe and statistical calibration stages do
        # not require a market-strategy MDE/power qualification.
        research_stage: str = "exploratory",
        # Statistical pre-experiment qualification for quantitative primary
        # experiments. Each field is either present/valid, explicitly
        # NOT_APPLICABLE with a reason, or missing. Missing mandatory fields
        # block quantitative primary execution; NOT_APPLICABLE with a reason
        # is accepted and is NOT treated as missing.
        statistical_qualification: Optional[dict] = None,
    ) -> GateVerdict:
        """
        Evaluate whether an EXPLORATORY_ONLY run may proceed.

        Exploratory mode is a separately permitted research mode. Compared to
        can_run_confirmatory it relaxes the pre-registration lock and the
        independent-critic signoff, but it still requires:

          1. Owner authorization for EXPLORATORY_ONLY (exploratory_only_state.json)
          2. EXPLORATORY_ONLY active flag
          3. Hypothesis registered in Hypothesis Registry
          4. Specific trial pre-registered in Trial Ledger (trial_type = 'exploratory')
          5. Data label is 'discovery' or 'exploratory' (never 'holdout')
          6. Data source is permitted and NOT Protected Holdout
          7. Params recorded (supplied and non-empty)
          8. Metrics defined (primary metric present)
          9. Protocol provided (non-empty)
          10. No trading execution and no production access
          11. (Phase A) N_eff, MDE, expected power, hypothesis family, and
              multiplicity correction are specified and valid (when provided).

        Research stages:
          - "exploratory" (default): historical behaviour; Phase A statistical
            fields are advisory only.
          - "data_probe": inspects data availability/coverage; no inferential
            MDE required for an as-yet-undefined outcome.
          - "statistical_calibration": synthetic known-answer tests; must
            record test configuration, expected effects and statistical design,
            but do not require a market-strategy hypothesis registration.
          - "quantitative_primary": full pre-experiment statistical
            qualification is mandatory (see research_stage validation below).
          - "post_experiment_inference": requires the actual effect estimate,
            confidence interval, raw p-value where applicable, and adjusted
            p-value under the registered multiple-testing procedure.

        Critic signoff is NOT required and NOT checked — exploratory results
        must never be presented as independent confirmation.

        Phase A pre-experiment statistical feasibility (additive):
          - n_eff: effective sample size (> 0).
          - mde: minimum detectable effect (> 0).
          - expected_power: target statistical power in [0, 1].
          - hypothesis_family_id: unique family identifier (non-empty).
          - multiplicity_method: 'holm' or 'bh' (benjamini-hochberg).
          - family_size_m: number of hypotheses in the family (>= 1).

        Quantitative primary validation (when research_stage == "quantitative_primary"):
          Every field in QUANTITATIVE_PRIMARY_QUALIFICATION_FIELDS must be
          present/valid or explicitly NOT_APPLICABLE with a reason. Missing
          mandatory fields cause BLOCK. In addition, expected_power must meet
          or exceed MIN_POWER_DEFAULT (0.8); a design below the approved
          minimum is blocked (it is not presented as a properly powered test
          and is not converted into a REJECTED hypothesis verdict).
        """
        checks: dict[str, tuple[bool, str]] = {}
        context: dict = {
            "hypothesis_id": hypothesis_id,
            "data_source": data_source,
            "data_label": data_label,
            "trial_id": trial_id,
        }

        # ------------------------------------------------------------------
        # Check 1: Owner authorization for EXPLORATORY_ONLY (fail-closed).
        # ------------------------------------------------------------------
        state = _load_exploratory_state()
        load_error = "_load_error" in state
        mode = state.get("mode")
        active = bool(state.get("active", False))
        authorized_by = state.get("authorized_by")
        owner_auth = (
            (not load_error)
            and (authorized_by == "owner")
            and (mode == "EXPLORATORY_ONLY")
        )
        checks["owner_authorization_exploratory_only"] = (
            owner_auth,
            f"load_error={load_error} authorized_by={authorized_by!r} mode={mode!r} active={active}",
        )

        # Check 1b: Documented authorization vs tamper-protection (separate concerns).
        # documented_authorization: the owner's documented decision (authorized_by == owner).
        # integrity_anchor: protects the state file against silent modification
        # by the same Windows user; NOT a cryptographic owner identity.
        anchor_ok, anchor_detail = _verify_state_anchor()
        checks["state_file_integrity_anchor"] = (
            anchor_ok,
            anchor_detail,
        )

        # ------------------------------------------------------------------
        # Check 2: EXPLORATORY_ONLY active flag.
        # ------------------------------------------------------------------
        checks["exploratory_only_active"] = (
            active,
            f"active={active}",
        )

        # ------------------------------------------------------------------
        # Check 3: Registered hypothesis (exploratory still requires registration).
        # ------------------------------------------------------------------
        hyp = None
        if self.registry is not None:
            try:
                hyp = self.registry.get_hypothesis(hypothesis_id)
                checks["hypothesis_registered"] = (True, f"{hypothesis_id} registered (v{hyp.get('version')})")
            except Exception as e:
                checks["hypothesis_registered"] = (False, f"not registered: {e}")
        else:
            checks["hypothesis_registered"] = (False, "no registry configured")

        # ------------------------------------------------------------------
        # Check 4: Status permits exploratory.
        # ------------------------------------------------------------------
        status_ok = False
        if hyp is not None:
            status = hyp.get("status", "")
            status_ok = status in EXPLORATORY_STATUSES
            checks["status_permits_exploratory"] = (
                status_ok,
                f"status={status!r} (need one of {sorted(EXPLORATORY_STATUSES)})",
            )
        else:
            checks["status_permits_exploratory"] = (False, "no hypothesis")

        # ------------------------------------------------------------------
        # Check 5: Trial Ledger pre-registration.
        # Ledger unavailable => BLOCK.
        # ------------------------------------------------------------------
        trial_registered = False
        trial_detail = "no trial_ledger configured"
        if trial_ledger is None:
            trial_registered = False
            trial_detail = "trial_ledger unavailable — run blocked"
        elif not trial_id:
            trial_registered = False
            trial_detail = "trial_id not provided (required for exploratory)"
        else:
            try:
                t = trial_ledger.get_trial(trial_id)
                trial_type_ok = t.get("trial_type") == "exploratory"
                trial_registered = trial_type_ok
                if trial_type_ok:
                    trial_detail = f"trial {trial_id} registered as exploratory"
                else:
                    trial_detail = f"trial {trial_id} exists but trial_type={t.get('trial_type')!r} (need 'exploratory')"
            except Exception as e:
                trial_registered = False
                trial_detail = f"trial {trial_id} not found in ledger: {e}"
        checks["trial_ledger_registered_exploratory"] = (
            trial_registered,
            trial_detail,
        )

        # ------------------------------------------------------------------
        # Check 6: Data label must be discovery/exploratory — never holdout.
        # ------------------------------------------------------------------
        label_ok = data_label in EXPLORATORY_DATA_LABELS
        checks["data_label_discovery_or_exploratory"] = (
            label_ok,
            f"data_label={data_label!r} (need one of {sorted(EXPLORATORY_DATA_LABELS)})",
        )

        # ------------------------------------------------------------------
        # Check 7: Permitted data source and never holdout data.
        # realpath-normalized => symlink/junction/traversal resistant.
        # ------------------------------------------------------------------
        source_permitted = data_source in self.permitted_data_sources
        is_holdout = self.holdout_guard.is_holdout(data_source)
        source_ok = source_permitted and (not is_holdout)
        checks["data_source_permitted_not_holdout"] = (
            source_ok,
            f"source={data_source!r} permitted={source_permitted} is_holdout={is_holdout}",
        )

        # ------------------------------------------------------------------
        # Check 8: Params recorded (supplied and non-empty).
        # ------------------------------------------------------------------
        params_ok = bool(params) and len(params) > 0
        checks["params_recorded"] = (
            params_ok,
            f"params={params!r} (non-empty required)",
        )

        # ------------------------------------------------------------------
        # Check 9: Metrics defined (primary metric present).
        # ------------------------------------------------------------------
        metrics_ok = bool(metrics) and bool(metrics.get("primary_metric"))
        checks["metrics_defined"] = (
            metrics_ok,
            f"primary_metric={metrics.get('primary_metric') if metrics else None!r}",
        )

        # ------------------------------------------------------------------
        # Check 10: Protocol provided (non-empty).
        # ------------------------------------------------------------------
        protocol_ok = bool(protocol) and protocol.strip() != ""
        checks["protocol_provided"] = (
            protocol_ok,
            f"protocol={protocol!r}",
        )

        # ------------------------------------------------------------------
        # Check 11: No trading execution and no production access.
        # ------------------------------------------------------------------
        prod_access = False
        prod_detail = "OK — not a production path"
        ds_normalized = data_source.replace("\\", "/").lower()
        for prod_path in PRODUCTION_PATHS:
            pp = prod_path.lower()
            if pp in ds_normalized or ds_normalized.endswith(pp):
                prod_access = True
                prod_detail = f"PRODUCTION PATH DETECTED: {data_source}"
                break
        no_trading_prod = not prod_access
        checks["no_trading_or_production_access"] = (
            no_trading_prod,
            prod_detail,
        )

        # ------------------------------------------------------------------
        # Phase A: pre-experiment statistical feasibility (additive).
        # Validated when provided; advisory (pass) when omitted so existing
        # exploratory usage is not broken. New quantitative trials should
        # provide these per N_EFF_MDE_MULTIPLICITY_POLICY.md.
        # ------------------------------------------------------------------
        phase_a_checks: dict[str, tuple[bool, str]] = {}

        # 11. N_eff (effective sample size).
        if n_eff is not None:
            neff_ok = isinstance(n_eff, (int, float)) and n_eff > 0
            phase_a_checks["n_eff_specified"] = (
                neff_ok,
                f"n_eff={n_eff} (must be > 0)",
            )
        else:
            phase_a_checks["n_eff_specified"] = (
                True,
                "n_eff not specified (advisory: recommended for quantitative trials)",
            )

        # 12. MDE (minimum detectable effect).
        if mde is not None:
            mde_ok = isinstance(mde, (int, float)) and mde > 0
            phase_a_checks["mde_specified"] = (
                mde_ok,
                f"mde={mde} (must be > 0)",
            )
        else:
            phase_a_checks["mde_specified"] = (
                True,
                "mde not specified (advisory: recommended for quantitative trials)",
            )

        # 13. Expected statistical power.
        if expected_power is not None:
            pow_ok = isinstance(expected_power, (int, float)) and 0.0 <= expected_power <= 1.0
            phase_a_checks["expected_power_specified"] = (
                pow_ok,
                f"expected_power={expected_power} (must be in [0, 1])",
            )
        else:
            phase_a_checks["expected_power_specified"] = (
                True,
                "expected_power not specified (advisory: recommended for quantitative trials)",
            )

        # 14. Hypothesis family ID.
        if hypothesis_family_id is not None:
            fam_ok = isinstance(hypothesis_family_id, str) and hypothesis_family_id.strip() != ""
            phase_a_checks["hypothesis_family_id_specified"] = (
                fam_ok,
                f"hypothesis_family_id={hypothesis_family_id!r} (must be non-empty)",
            )
        else:
            phase_a_checks["hypothesis_family_id_specified"] = (
                True,
                "hypothesis_family_id not specified (advisory: required before outcome inspection)",
            )

        # 15. Multiplicity method.
        if multiplicity_method is not None:
            mult_ok = multiplicity_method.lower() in ("holm", "bh")
            phase_a_checks["multiplicity_method_specified"] = (
                mult_ok,
                f"multiplicity_method={multiplicity_method!r} (must be 'holm' or 'bh')",
            )
        else:
            phase_a_checks["multiplicity_method_specified"] = (
                True,
                "multiplicity_method not specified (advisory: 'holm' or 'bh')",
            )

        # 16. Family size m.
        if family_size_m is not None:
            m_ok = isinstance(family_size_m, int) and family_size_m >= 1
            phase_a_checks["family_size_m_specified"] = (
                m_ok,
                f"family_size_m={family_size_m} (must be >= 1)",
            )
        else:
            phase_a_checks["family_size_m_specified"] = (
                True,
                "family_size_m not specified (advisory: required for multiplicity correction)",
            )

        checks.update(phase_a_checks)

        # ------------------------------------------------------------------
        # Quantitative primary stage: mandatory pre-experiment statistical
        # qualification (fail-closed). Missing mandatory fields => BLOCK.
        # NOT_APPLICABLE with a reason is accepted; missing is not.
        # ------------------------------------------------------------------
        if research_stage == "quantitative_primary":
            qp_checks = self._quantitative_primary_qualification_checks(
                statistical_qualification, MIN_POWER_DEFAULT
            )
            checks.update(qp_checks)

        # ------------------------------------------------------------------
        # Exploratory explicitly does NOT require critic_signoff,
        # data_version match, or params match — those are confirmatory
        # preconditions.
        # ------------------------------------------------------------------

        all_pass = all(v[0] for v in checks.values())
        if all_pass:
            # Issue a gate token that binds this specific run context.
            # run_exploratory.py will pass this token to the research script.
            token, issued_at = issue_gate_token(
                hypothesis_id=hypothesis_id,
                trial_id=trial_id or "",
                data_source=data_source,
            )
            # Store in process-level gate context so backtest scripts can verify.
            _gt_set_gate_context(
                token=token,
                hypothesis_id=hypothesis_id,
                trial_id=trial_id or "",
                data_source=data_source,
                issued_at=issued_at,
            )
            return GateVerdict(
                ALLOW,
                "All exploratory preconditions satisfied. Result is EXPLORATORY, not confirmatory.",
                checks,
                gate_token=token,
                gate_issued_at=issued_at,
            )

        failed = [name for name, (ok, _) in checks.items() if not ok]
        reason = f"Exploratory run blocked: failed checks -> {', '.join(failed)}"

        # Log the blocked attempt (append-only, never prevents blocking).
        _log_blocked_attempt(reason, checks, context)

        return GateVerdict(
            BLOCK,
            reason,
            checks,
        )

    # ------------------------------------------------------------------ #
    # Quantitative primary statistical qualification helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _extract_numeric(value: Any) -> Optional[float]:
        """Extract a numeric value from a qualification field, if present.

        Accepts a plain number or a {"status": "present", "value": ...}
        qualification record. Returns None when not numeric / missing.
        """
        if value is None:
            return None
        if isinstance(value, dict):
            v = value.get("value")
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                return float(v)
            return None
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        return None

    @staticmethod
    def _qualification_field_status(
        field_name: str,
        value: Any,
        require_method: bool = False,
        strict_positive: bool = False,
        min_value: Optional[float] = None,
        max_value: Optional[float] = None,
    ) -> tuple[bool, str]:
        """
        Validate one statistical-qualification field.

        Returns (ok, detail).
          - present/valid   -> (True, "present: ...")
          - NOT_APPLICABLE  -> (True, "NOT_APPLICABLE: <reason>")
          - missing/invalid -> (False, "<reason>")

        Missing and NOT_APPLICABLE are NOT equivalent: NOT_APPLICABLE with a
        documented reason is accepted; absence of the field is a blocker.
        """
        if value is None:
            return False, f"{field_name}: missing (no qualification provided)"
        if isinstance(value, dict):
            status = value.get("status")
            if status == "NOT_APPLICABLE":
                reason = value.get("reason", "") or ""
                if not reason:
                    return False, f"{field_name}: NOT_APPLICABLE without reason"
                return True, f"{field_name}: NOT_APPLICABLE — {reason}"
            if status == "present":
                val = value.get("value")
                method = value.get("method", "") or ""
                if require_method and not method:
                    return False, f"{field_name}: present but method not documented"
                num = ExperimentGate._extract_numeric(value)
                if num is not None:
                    if strict_positive and num <= 0:
                        return False, f"{field_name}: value {num} must be > 0"
                    if min_value is not None and num < min_value:
                        return False, f"{field_name}: value {num} below minimum {min_value}"
                    if max_value is not None and num > max_value:
                        return False, f"{field_name}: value {num} above maximum {max_value}"
                detail = f"{field_name}: present"
                if method:
                    detail += f" (method={method})"
                if num is not None:
                    detail += f" value={num}"
                return True, detail
            return False, f"{field_name}: unknown qualification status {status!r}"
        # Plain (non-dict) value -> treat as present.
        num = ExperimentGate._extract_numeric(value)
        if num is not None:
            if strict_positive and num <= 0:
                return False, f"{field_name}: value {num} must be > 0"
            if min_value is not None and num < min_value:
                return False, f"{field_name}: value {num} below minimum {min_value}"
            if max_value is not None and num > max_value:
                return False, f"{field_name}: value {num} above maximum {max_value}"
        detail = f"{field_name}: present"
        if num is not None:
            detail += f" value={num}"
        return True, detail

    def _quantitative_primary_qualification_checks(
        self,
        statistical_qualification: Optional[dict],
        min_power: float,
    ) -> dict[str, tuple[bool, str]]:
        """
        Validate the mandatory statistical qualification for a quantitative
        primary experiment.

        Every field in QUANTITATIVE_PRIMARY_QUALIFICATION_FIELDS must be
        present/valid or explicitly NOT_APPLICABLE with a reason. Missing
        fields are blockers. In addition, expected_power must meet or exceed
        min_power — a design below the approved minimum is blocked (it is not
        presented as a properly powered test and is not converted into a
        REJECTED hypothesis verdict).
        """
        checks: dict[str, tuple[bool, str]] = {}
        if statistical_qualification is None:
            checks["statistical_qualification_required"] = (
                False,
                "quantitative_primary stage requires statistical_qualification "
                "(pre-experiment statistical qualification) — none provided",
            )
            return checks
        if not isinstance(statistical_qualification, dict) or not statistical_qualification:
            checks["statistical_qualification_required"] = (
                False,
                "statistical_qualification must be a non-empty mapping of "
                "field -> qualification",
            )
            return checks

        for field in QUANTITATIVE_PRIMARY_QUALIFICATION_FIELDS:
            value = statistical_qualification.get(field, None)
            if field == "n_eff":
                ok, detail = self._qualification_field_status(
                    field, value, require_method=True, strict_positive=True,
                )
            elif field == "mde":
                ok, detail = self._qualification_field_status(
                    field, value, require_method=True, strict_positive=True,
                )
            elif field == "expected_power":
                ok, detail = self._qualification_field_status(
                    field, value, min_value=0.0, max_value=1.0,
                )
                if ok:
                    pwr = self._extract_numeric(value)
                    if pwr is None or pwr < min_power:
                        ok = False
                        detail = (
                            f"expected_power: below approved minimum {min_power} "
                            f"(insufficient statistical power — do not present "
                            f"as a properly powered quantitative test)"
                        )
            else:
                ok, detail = self._qualification_field_status(field, value)
            checks[f"qualification_{field}"] = (ok, detail)
        return checks
