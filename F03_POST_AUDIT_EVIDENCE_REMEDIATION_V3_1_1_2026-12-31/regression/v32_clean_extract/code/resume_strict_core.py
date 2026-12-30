# -*- coding: utf-8 -*-
"""HYBRID 3.0 — Stage 17H RESUME-STRICT-01 shared production helpers.

SIDE-EFFECT-FREE CONTRACT
-------------------------
This module is the single production implementation of explicit operation-mode
selection, resume checkpoint resolution, exclusive fresh-run output allocation,
diagnostic redaction, structured worker-failure reporting and whole-operation
abort orchestration. It is imported by the R1 and Version A production callers
and is exercised directly by the Stage 17H tests.

It imports ONLY the Python standard library. It does NOT import any HYBRID
runner, DGP, stats, CI, seed module or the external experiment gate. It executes
no protected computation, touches no governance state, and creates no run
directory at import time. Every filesystem mutation happens only inside an
explicitly invoked function.

PROV-02 / SD-04: `validate_checkpoint_provenance` and
`MANDATORY_CHECKPOINT_FIELDS` live in `ac11_runner_common.py` and are unchanged.
This module never synthesizes, reconstructs, substitutes or migrates a
configuration hash.

STATUS: ISOLATED RESEARCH PROTOTYPE — NOT CANONICAL — NOT AUTHORIZED FOR
CONFIRMATORY EXECUTION.
"""

from __future__ import annotations

import enum
import os
import queue
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Optional, Sequence

__all__ = [
    "OperationMode",
    "ModeSelection",
    "ModeRequestError",
    "UnspecifiedMode",
    "InvalidModeRequest",
    "CheckpointNotFound",
    "OutputCollisionError",
    "AllocationFailure",
    "OutputBoundaryViolation",
    "ResumeAborted",
    "select_operation_mode",
    "add_mode_arguments",
    "mode_from_args",
    "parse_mode_cli",
    "resolve_resume_checkpoint",
    "make_candidate_run_id",
    "allocate_exclusive_run_dir",
    "assert_within_run_dir",
    "AllocatedRun",
    "SafeDiagnostic",
    "SAFE_CODES",
    "SAFE_MESSAGES",
    "format_resume_rejection",
    "safe_diagnostic_for",
    "WorkerFailure",
    "worker_failure_from_exception",
    "StartupReport",
    "READY",
    "REJECTED",
    "report_ready",
    "report_rejected",
    "wait_for_worker_startup",
    "terminate_processes",
    "OperationResult",
    "launch_workers_with_gate",
]


# ---------------------------------------------------------------------------
# Safe diagnostic vocabulary
#
# Only these codes and their FIXED messages may cross a process or API boundary.
# Exception text is used solely to choose a category — it is never emitted.
# ---------------------------------------------------------------------------

SAFE_CODES = (
    "MODE_UNSPECIFIED",
    "CONFLICTING_MODE",
    "RESUME_TARGET_MISSING",
    "FRESH_RUN_WITH_RESUME_TARGET",
    "CHECKPOINT_NOT_FOUND",
    "CONFIGURATION_HASH_MISSING",
    "CONFIGURATION_HASH_MISMATCH",
    "CONFIGURATION_HASH_PLACEHOLDER",
    "SOURCE_IDENTITY_INVALID",
    "CHECKPOINT_SCHEMA_INVALID",
    "CHECKPOINT_UNREADABLE",
    "WORKER_MODE_MISSING",
    "WORKER_STARTUP_TIMEOUT",
    "WORKER_EXIT_FAILURE",
    "WORKER_TRANSPORT_FAILURE",
    "OUTPUT_COLLISION",
    "ALLOCATION_FAILURE",
    "OUTPUT_BOUNDARY_VIOLATION",
    "RESUME_VALIDATION_FAILED",
)

SAFE_MESSAGES = {
    "MODE_UNSPECIFIED":
        "No explicit operation mode was supplied; operation rejected before side effects.",
    "CONFLICTING_MODE":
        "Conflicting resume and fresh-run flags; operation rejected as an invalid request.",
    "RESUME_TARGET_MISSING":
        "Explicit resume requires an explicit prior-run location; operation rejected.",
    "FRESH_RUN_WITH_RESUME_TARGET":
        "A fresh-run request must not supply a resume location; operation rejected.",
    "CHECKPOINT_NOT_FOUND":
        "Checkpoint not found at the explicitly supplied location; resume rejected.",
    "CONFIGURATION_HASH_MISSING":
        "Mandatory configuration_hash is absent; resume rejected (no legacy migration).",
    "CONFIGURATION_HASH_MISMATCH":
        "configuration_hash does not match the current configuration identity; resume rejected.",
    "CONFIGURATION_HASH_PLACEHOLDER":
        "configuration_hash is a placeholder value; resume rejected.",
    "SOURCE_IDENTITY_INVALID":
        "Source or preregistration identity mismatch; resume rejected.",
    "CHECKPOINT_SCHEMA_INVALID":
        "Checkpoint schema or mandatory metadata is invalid; resume rejected.",
    "CHECKPOINT_UNREADABLE":
        "Checkpoint or its provenance source is unreadable; resume rejected.",
    "WORKER_MODE_MISSING":
        "Worker was invoked without an inherited explicit mode; operation rejected.",
    "WORKER_STARTUP_TIMEOUT":
        "One or more workers did not establish resume validity in time; operation aborted.",
    "WORKER_EXIT_FAILURE":
        "One or more workers exited abnormally; operation aborted.",
    "WORKER_TRANSPORT_FAILURE":
        "Worker status transport failed; operation aborted.",
    "OUTPUT_COLLISION":
        "Output location already exists; fresh run aborted without overwrite.",
    "ALLOCATION_FAILURE":
        "Output directory could not be exclusively allocated; fresh run aborted.",
    "OUTPUT_BOUNDARY_VIOLATION":
        "A writer target escaped the allocated run directory; write refused.",
    "RESUME_VALIDATION_FAILED":
        "Checkpoint validation failed; inspect protected diagnostic record.",
}

# Category-detection markers. These select a safe code; the matched text is
# never included in the resulting diagnostic.
_CONFIG_HASH_MARKER = "configuration_hash"
_PLACEHOLDER_MARKER = "placeholder"
_MISSING_MARKERS = ("is missing", "missing or none", "missing")
_MISMATCH_MARKER = "mismatch"
_UNREADABLE_MARKERS = ("cannot compute", "filenotfounderror", "unreadable",
                       "permissionerror", "cannot read")
_SCHEMA_MARKERS = ("schema_version", "is not a dict", "mandatory checkpoint field",
                   "placeholder field")
_SOURCE_MARKERS = ("source_content_hash", "prereg_hash", "source hash",
                   "preregistration hash", "preregistration identity")
_NOT_FOUND_MARKERS = ("not found", "does not exist", "no such file")


# ---------------------------------------------------------------------------
# Exceptions — every one carries only a SAFE code
# ---------------------------------------------------------------------------

class ModeRequestError(ValueError):
    """An invalid, missing or conflicting explicit mode request."""

    code = "MODE_UNSPECIFIED"

    def __init__(self, code: Optional[str] = None):
        code = code if code in SAFE_CODES else "MODE_UNSPECIFIED"
        self.code = code
        super().__init__(SAFE_MESSAGES[code])


class UnspecifiedMode(ModeRequestError):
    code = "MODE_UNSPECIFIED"

    def __init__(self) -> None:
        super().__init__("MODE_UNSPECIFIED")


class InvalidModeRequest(ModeRequestError):
    def __init__(self, code: str) -> None:
        if code not in SAFE_CODES:
            code = "MODE_UNSPECIFIED"
        super().__init__(code)


class CheckpointNotFound(ValueError):
    code = "CHECKPOINT_NOT_FOUND"

    def __init__(self) -> None:
        super().__init__(SAFE_MESSAGES["CHECKPOINT_NOT_FOUND"])


class OutputCollisionError(RuntimeError):
    code = "OUTPUT_COLLISION"

    def __init__(self, attempts: int = 0) -> None:
        self.attempts = attempts
        super().__init__(SAFE_MESSAGES["OUTPUT_COLLISION"])


class AllocationFailure(RuntimeError):
    code = "ALLOCATION_FAILURE"

    def __init__(self) -> None:
        super().__init__(SAFE_MESSAGES["ALLOCATION_FAILURE"])


class OutputBoundaryViolation(ValueError):
    code = "OUTPUT_BOUNDARY_VIOLATION"

    def __init__(self) -> None:
        super().__init__(SAFE_MESSAGES["OUTPUT_BOUNDARY_VIOLATION"])


class ResumeAborted(SystemExit):
    """Whole-operation abort. Message is a SafeDiagnostic rendering only."""

    def __init__(self, diagnostic: "SafeDiagnostic", operation: str = "resume") -> None:
        self.diagnostic = diagnostic
        super().__init__(
            f"RESUME ABORTED ({operation}): {diagnostic.as_text()}. "
            "No fresh run started. Checkpoint and prior results preserved."
        )


# ---------------------------------------------------------------------------
# Explicit mode contract
# ---------------------------------------------------------------------------

class OperationMode(str, enum.Enum):
    RESUME = "resume"
    FRESH_RUN = "fresh_run"


@dataclass(frozen=True)
class ModeSelection:
    mode: OperationMode
    resume_from: Optional[str]
    requested_via: str

    def to_dict(self) -> dict:
        return {
            "mode": self.mode.value,
            "resume_from_present": self.resume_from is not None,
            "requested_via": self.requested_via,
        }


def select_operation_mode(*, resume: bool = False,
                          fresh_run: bool = False,
                          resume_from: Optional[str] = None,
                          requested_via: str = "api") -> ModeSelection:
    """Resolve an explicit operation mode. Fail closed on missing/conflicting input.

    This is the ONLY mode-selection authority used by the production callers.
    File existence is never consulted here.
    """
    resume = bool(resume)
    fresh_run = bool(fresh_run)
    if resume and fresh_run:
        raise InvalidModeRequest("CONFLICTING_MODE")
    if not resume and not fresh_run:
        raise UnspecifiedMode()
    if resume:
        if resume_from is None or not str(resume_from).strip():
            raise InvalidModeRequest("RESUME_TARGET_MISSING")
        return ModeSelection(OperationMode.RESUME, str(resume_from), requested_via)
    # explicit fresh run
    if resume_from is not None and str(resume_from).strip():
        raise InvalidModeRequest("FRESH_RUN_WITH_RESUME_TARGET")
    return ModeSelection(OperationMode.FRESH_RUN, None, requested_via)


def add_mode_arguments(parser: Any) -> None:
    """Add the explicit, required, mutually exclusive mode group to a parser.

    Both production CLIs call this. ``required=True`` makes a missing mode an
    argparse error (non-zero exit) before any main-body side effect.
    """
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        "--resume", action="store_true",
        help="Explicit resume of a prior run; requires --resume-from <DIR>.")
    group.add_argument(
        "--fresh-run", action="store_true",
        help="Explicit fresh run; allocates a new collision-safe output directory.")
    parser.add_argument(
        "--resume-from", type=str, default=None,
        help="Prior-run directory containing the checkpoint (required with --resume).")


def mode_from_args(args: Any) -> ModeSelection:
    """Convert parsed CLI args into the explicit mode contract."""
    return select_operation_mode(
        resume=getattr(args, "resume", False),
        fresh_run=getattr(args, "fresh_run", False),
        resume_from=getattr(args, "resume_from", None),
        requested_via="cli",
    )


def parse_mode_cli(argv: Optional[Sequence[str]] = None) -> ModeSelection:
    """Standalone CLI mode parser (used by callers without an existing parser)."""
    import argparse
    parser = argparse.ArgumentParser(add_help=True)
    add_mode_arguments(parser)
    return mode_from_args(parser.parse_args(argv))


def require_worker_mode(mode: Any) -> ModeSelection:
    """Worker entrypoints must inherit an explicit mode; None is rejected."""
    if mode is None:
        raise InvalidModeRequest("WORKER_MODE_MISSING")
    if isinstance(mode, ModeSelection):
        return mode
    if isinstance(mode, OperationMode):
        if mode is OperationMode.RESUME:
            raise InvalidModeRequest("RESUME_TARGET_MISSING")
        return ModeSelection(OperationMode.FRESH_RUN, None, "worker")
    raise InvalidModeRequest("WORKER_MODE_MISSING")


# ---------------------------------------------------------------------------
# Resume checkpoint resolution (fixes the unreachable worker resume path)
# ---------------------------------------------------------------------------

def resolve_resume_checkpoint(resume_from: str, filename: str) -> str:
    """Resolve a checkpoint inside the operator-supplied prior-run directory.

    No fresh directory is created. Path traversal is refused. A missing file is
    an explicit abort, never a downgrade to fresh execution.
    """
    base = os.path.abspath(str(resume_from))
    name = str(filename)
    if not name or os.path.isabs(name) or ".." in name.replace("\\", "/").split("/"):
        raise CheckpointNotFound()
    candidate = os.path.abspath(os.path.join(base, name))
    if os.path.dirname(candidate) != base:
        raise CheckpointNotFound()
    if not os.path.isfile(candidate):
        raise CheckpointNotFound()
    return candidate


# ---------------------------------------------------------------------------
# Exclusive fresh-run output allocation
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AllocatedRun:
    run_id: str
    run_dir: str
    attempts: int


def make_candidate_run_id(prefix: str = "ac11", now: Optional[datetime] = None) -> str:
    """Full-width, seed-free candidate run identity (128-bit uuid4)."""
    ts = (now or datetime.now(timezone.utc)).strftime("%Y%m%dT%H%M%SZ")
    return f"{prefix}_{ts}_{uuid.uuid4().hex}"


def allocate_exclusive_run_dir(
    root: str,
    mode_dir: str,
    series: str,
    *,
    candidate_factory: Optional[Callable[[], str]] = None,
    max_attempts: int = 8,
) -> AllocatedRun:
    """Atomically claim a fresh run directory. Never reuse, never overwrite.

    The shared parent chain may pre-exist (it is series metadata, not run
    output). The run directory itself is claimed with ``os.mkdir`` — an atomic
    exclusive create on Windows/NTFS. ``FileExistsError`` triggers a bounded
    retry with a new candidate; exhaustion aborts.
    """
    if max_attempts < 1:
        raise OutputCollisionError(0)
    factory = candidate_factory or make_candidate_run_id
    base = os.path.join(str(root), str(mode_dir), str(series).replace(os.sep, "_"))
    try:
        os.makedirs(base, exist_ok=True)
    except OSError:
        raise AllocationFailure()
    last_attempt = 0
    for attempt in range(1, max_attempts + 1):
        last_attempt = attempt
        candidate = str(factory())
        run_dir = os.path.join(base, candidate)
        try:
            os.mkdir(run_dir)  # exclusive create; fails if the path exists
        except FileExistsError:
            continue
        except OSError:
            raise AllocationFailure()
        return AllocatedRun(candidate, run_dir, attempt)
    raise OutputCollisionError(last_attempt)


def assert_within_run_dir(path: str, run_dir: str) -> str:
    """Refuse any writer target outside the exclusively allocated run dir."""
    target = os.path.abspath(str(path))
    base = os.path.abspath(str(run_dir))
    try:
        inside = os.path.commonpath([target, base]) == base and target != base
    except ValueError:
        inside = False
    if not inside:
        raise OutputBoundaryViolation()
    return target


# ---------------------------------------------------------------------------
# Diagnostic redaction — allowlisted formatter (the ONLY production formatter)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SafeDiagnostic:
    code: str
    message: str

    def as_text(self) -> str:
        return f"{self.code}: {self.message}"

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message}

    def is_safe(self) -> bool:
        return self.code in SAFE_CODES and self.message == SAFE_MESSAGES[self.code]


def _diagnostic(code: str) -> SafeDiagnostic:
    code = code if code in SAFE_CODES else "RESUME_VALIDATION_FAILED"
    return SafeDiagnostic(code, SAFE_MESSAGES[code])


def format_resume_rejection(exc: BaseException) -> SafeDiagnostic:
    """Map a validator rejection to a safe code. Never emit exception text.

    The exception message is inspected only to select a category. All returned
    strings come from ``SAFE_MESSAGES``; injected canary values cannot leak.
    """
    code = getattr(exc, "code", None)
    if code in SAFE_CODES:
        return _diagnostic(code)
    text = str(exc).lower()
    if isinstance(exc, FileNotFoundError):
        return _diagnostic("CHECKPOINT_UNREADABLE")
    if any(marker in text for marker in _UNREADABLE_MARKERS):
        return _diagnostic("CHECKPOINT_UNREADABLE")
    if _CONFIG_HASH_MARKER in text:
        if _PLACEHOLDER_MARKER in text:
            return _diagnostic("CONFIGURATION_HASH_PLACEHOLDER")
        if any(marker in text for marker in _MISSING_MARKERS):
            return _diagnostic("CONFIGURATION_HASH_MISSING")
        if _MISMATCH_MARKER in text:
            return _diagnostic("CONFIGURATION_HASH_MISMATCH")
        return _diagnostic("RESUME_VALIDATION_FAILED")
    if any(marker in text for marker in _SOURCE_MARKERS):
        return _diagnostic("SOURCE_IDENTITY_INVALID")
    if any(marker in text for marker in _SCHEMA_MARKERS):
        return _diagnostic("CHECKPOINT_SCHEMA_INVALID")
    if any(marker in text for marker in _NOT_FOUND_MARKERS):
        return _diagnostic("CHECKPOINT_NOT_FOUND")
    return _diagnostic("RESUME_VALIDATION_FAILED")


def safe_diagnostic_for(exc: BaseException) -> SafeDiagnostic:
    """Single diagnostic entry point for rejected and unexpected exceptions."""
    return format_resume_rejection(exc)


# ---------------------------------------------------------------------------
# Structured worker failure contract
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WorkerFailure:
    code: str
    worker_id: str
    run_id: str
    stage: str

    def to_dict(self) -> dict:
        return {
            "code": self.code if self.code in SAFE_CODES else "RESUME_VALIDATION_FAILED",
            "worker_id": str(self.worker_id),
            "run_id": str(self.run_id),
            "stage": str(self.stage),
            "message": SAFE_MESSAGES.get(
                self.code if self.code in SAFE_CODES else "RESUME_VALIDATION_FAILED",
                SAFE_MESSAGES["RESUME_VALIDATION_FAILED"]),
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "WorkerFailure":
        code = payload.get("code")
        return cls(
            code=code if code in SAFE_CODES else "RESUME_VALIDATION_FAILED",
            worker_id=str(payload.get("worker_id", "unknown")),
            run_id=str(payload.get("run_id", "unknown")),
            stage=str(payload.get("stage", "unknown")),
        )


def worker_failure_from_exception(exc: BaseException, *, worker_id: Any,
                                  run_id: Any, stage: str) -> WorkerFailure:
    """Build a serializable failure with no raw exception text."""
    diag = safe_diagnostic_for(exc)
    return WorkerFailure(diag.code, str(worker_id), str(run_id), str(stage))


# ---------------------------------------------------------------------------
# Worker startup / whole-operation abort protocol
# ---------------------------------------------------------------------------

READY = "READY"
REJECTED = "REJECTED"


@dataclass(frozen=True)
class StartupReport:
    worker_id: str
    status: str
    failure: Optional[WorkerFailure] = None


def report_ready(report_queue: Any, worker_id: Any) -> None:
    report_queue.put(StartupReport(str(worker_id), READY, None))


def report_rejected(report_queue: Any, worker_id: Any,
                    failure: WorkerFailure) -> None:
    report_queue.put(StartupReport(str(worker_id), REJECTED, failure))


def wait_for_worker_startup(report_queue: Any, expected_count: int,
                            timeout: float) -> tuple[list, list]:
    """Collect READY/REJECTED reports with a bounded wait.

    Returns (reports, failures). A missing report is a startup-timeout failure.
    """
    reports: list = []
    by_id: dict = {}
    deadline = time.monotonic() + max(0.0, float(timeout))
    while len(by_id) < expected_count:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        try:
            msg = report_queue.get(timeout=remaining)
        except queue.Empty:
            break
        except Exception:
            return reports, [WorkerFailure(
                "WORKER_TRANSPORT_FAILURE", "parent", "unknown", "startup")]
        if isinstance(msg, StartupReport):
            by_id[msg.worker_id] = msg
    reports = [by_id[str(i)] for i in range(expected_count) if str(i) in by_id]
    failures: list = []
    for i in range(expected_count):
        wid = str(i)
        if wid not in by_id:
            failures.append(WorkerFailure(
                "WORKER_STARTUP_TIMEOUT", wid, "unknown", "startup"))
        elif by_id[wid].status == REJECTED and by_id[wid].failure is not None:
            failures.append(by_id[wid].failure)
    return reports, failures


def terminate_processes(processes: Sequence[Any], timeout: float = 3.0) -> None:
    """Terminate all processes with bounded joins; no indefinite wait."""
    timeout = max(0.0, float(timeout))
    # Cleanup must not be re-interrupted by a second KeyboardInterrupt/SystemExit
    # raised from a process method; catch BaseException throughout.
    for p in processes:
        try:
            if p.is_alive():
                p.terminate()
        except BaseException:
            pass  # Process may already be terminated; continue cleanup.
    for p in processes:
        try:
            p.join(timeout)
        except BaseException:
            pass  # Process join interrupted; continue cleanup.
    for p in processes:
        try:
            if p.is_alive():
                p.kill()
                p.join(timeout)
        except BaseException:
            pass  # Process kill interrupted; continue cleanup.


@dataclass(frozen=True)
class OperationResult:
    status: str  # "OK" or "ABORTED"
    failure: Optional[WorkerFailure] = None
    workers_started: int = 0

    def is_success(self) -> bool:
        return self.status == "OK" and self.failure is None


def launch_workers_with_gate(
    mp_module: Any,
    worker_target: Callable[..., Any],
    target_args_list: Sequence[Sequence[Any]],
    *,
    run_id: str,
    startup_timeout: float = 30.0,
    work_timeout: float = 300.0,
    shutdown_timeout: float = 3.0,
    preflight_failure: Optional[WorkerFailure] = None,
) -> OperationResult:
    """Launch workers behind a startup gate and own the whole-operation status.

    ``mp_module`` is a multiprocessing-compatible namespace exposing
    ``Queue``, ``Event`` and ``Process``. ``worker_target`` receives the caller
    args followed by ``(report_queue, go_event, run_id)``.

    On any rejection, timeout, crash or transport failure the go event is
    never set, all workers are terminated, and an ABORTED result is returned.
    This function NEVER calls merge, checkpoint writes or publication.
    """
    if preflight_failure is not None:
        return OperationResult("ABORTED", preflight_failure, 0)

    report_queue = mp_module.Queue()
    go_event = mp_module.Event()
    processes: list = []
    # STAGE 17H (critic F-1 fix): one try/except BaseException/finally spans
    # launch, startup, gate release and work. A parent KeyboardInterrupt or
    # SystemExit after the gate is released can no longer escape while workers
    # continue protected work; cleanup always runs and ABORTED is returned.
    try:
        try:
            for _idx, args in enumerate(target_args_list):
                proc = mp_module.Process(
                    target=worker_target,
                    args=tuple(args) + (report_queue, go_event, str(run_id)),
                )
                proc.start()
                processes.append(proc)
        except Exception:
            return OperationResult(
                "ABORTED",
                WorkerFailure("WORKER_TRANSPORT_FAILURE", "parent", str(run_id), "launch"),
                len(processes),
            )

        _reports, failures = wait_for_worker_startup(
            report_queue, len(target_args_list), startup_timeout)
        if failures:
            return OperationResult("ABORTED", failures[0], len(processes))

        # All workers reported READY — release the protected-work gate.
        try:
            go_event.set()
        except Exception:
            return OperationResult(
                "ABORTED",
                WorkerFailure("WORKER_TRANSPORT_FAILURE", "parent", str(run_id), "gate"),
                len(processes),
            )

        deadline = time.monotonic() + max(0.0, float(work_timeout))
        for proc in processes:
            try:
                remaining = deadline - time.monotonic()
                proc.join(max(0.0, remaining))
            except Exception:
                pass  # Process may no longer be joinable; continue.

        for idx, proc in enumerate(processes):
            try:
                alive = proc.is_alive()
            except Exception:
                alive = True
            exitcode = getattr(proc, "exitcode", None)
            if alive or exitcode != 0:
                return OperationResult(
                    "ABORTED",
                    WorkerFailure("WORKER_EXIT_FAILURE", str(idx), str(run_id), "work"),
                    len(processes),
                )

        return OperationResult("OK", None, len(processes))
    except BaseException:
        # Parent interruption (KeyboardInterrupt/SystemExit) or any unexpected
        # parent-side BaseException: terminate all workers and abort, never
        # propagate into a caller that might merge partial results.
        return OperationResult(
            "ABORTED",
            WorkerFailure("WORKER_EXIT_FAILURE", "parent", str(run_id), "interruption"),
            len(processes),
        )
    finally:
        terminate_processes(processes, shutdown_timeout)


# End of module