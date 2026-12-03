# AC11_CONFIRMATORY_UNREACHABILITY_ANALYSIS

**HYBRID 3.0 / AC-11 — Confirmatory unreachability analysis**  
**Date:** 2026-12-03  
**Method:** static analysis only (read / recursive grep). No confirmatory function was invoked. No holdout access; no production keys; no Confirmatory seeds consumed.

---

## 1. Claim being verified

Previous report asserted: live `research_platform` does not use `RC3_HANDOFF` components, and Confirmatory execution is unreachable. This analysis verifies that claim systemically.

---

## 2. Confirmatory components that EXIST

`ExperimentGate.can_run_confirmatory()` is **defined** in `research_platform/experiment_engine/experiment_gate.py`. It requires (all must hold):
1. hypothesis registered;
2. hypothesis status in `{REGISTERED, VALIDATION_PENDING}`;
3. independent critic signoff == `APPROVED` with matching `critic_id`;
4. fixed `data_version` matching registered;
5. fixed `params` matching pre-registered params;
6. metrics defined (primary metric);
7. protocol approved (non-empty);
8. data source permitted and not holdout;
9. Phase A n_eff/mde/expected_power/hypothesis_family_id/multiplicity_method/family_size_m (mandatory for quantitative primary).

This is a **strong, correctly designed confirmatory gate** — but it is **dormant**: nothing in the live entrypoint calls it.

---

## 3. Live entrypoint call graph

`research_platform/run_exploratory.py::main()`:
1. `run_preflight_checks()` (STOP → Release Lock → Runtime provenance).
2. `ExperimentGate.can_run_exploratory(...)` — **the only gate called**.
3. On ALLOW: `issue_gate_token()`, `set_gate_context()`, `TrialLedger.record_trial()`.
4. Optional sandboxed research script (within `research_platform/`, holdout/config/strategies blocked).

`can_run_confirmatory()` is **never invoked** anywhere in this path.

---

## 4. Confirmatory entrypoint sources — absent from live

Recursive scan of `research_platform` for `run_ac11_confirmatory.py`, `run_ac11_confirmatory_parallel.py`, `run_main_wrapper.py`:
- **None found as source in `research_platform`.**
- These exist only in the archival `GITHUB` repo (`02_SOURCE_CODE/`) and in staging copies — not part of the live entrypoint.

`run_exploratory.py` imports only from `experiment_engine` (`ExperimentGate, HoldoutGuard, HypothesisRegistry, TrialLedger, ALLOW, BLOCK, GateVerdict, issue_gate_token`) and `experiment_engine.gate_token` (`GATE_CONTEXT, clear_gate_context, set_gate_context, verify_token`). No confirmatory module is imported.

---

## 5. Static scan results

Recursive search of `research_platform` for `can_run_confirmatory` / `run_ac11_confirmatory` found matches only in:
- `experiment_engine/experiment_gate.py` — **definition only** (never called live);
- `experiment_engine/tests/test_experiment_gate.py` and `test_exploratory_gate.py` — **unit tests** calling the function with synthetic inputs (no confirmatory side effects, no holdout, no Confirmatory seeds);
- documentation `.md` files;
- `__pycache__` compiled artifacts.

No live script imports or calls a confirmatory entrypoint.

---

## 6. What is NOT done (and why that is the correct state)

- Confirmatory A/B **not run** (forbidden by mandate).
- `run_ac11_confirmatory.py` / `run_ac11_confirmatory_parallel.py` **not run** (forbidden).
- Confirmatory seeds **not consumed** (`2026112703` CONSUMED, `555774268` ALLOCATED/EXPOSED, `2026112704` RESERVED/EXPOSED — none reused).
- Holdout **not opened**.

---

## 7. Conclusion

**Confirmatory execution is unreachable via any live entrypoint.** The confirmatory gate exists as a correctly designed but dormant function; no live code path reaches it, and no confirmatory entrypoint source is present in `research_platform`. The RC3_HANDOFF confirmatory components are archival only and not used by the live platform.

**Status:** CONFIRMATORY UNREACHABLE — VERIFIED via static analysis.
