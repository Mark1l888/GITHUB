# HYBRID 3.0 — Anti-Loop Remediation: Final Acceptance Report

## Publication / Git state

| Field | Value |
|---|---|
| Full branch name | `opencode-anti-loop-remediation` |
| Full commit SHA (publication) | `b40913f7cbd6f5e609c39788f4ba3979fd414b3a` |
| Parent commit SHA | `17735ce7bfbed18a3f1fe98d9a831e348c71e460` (`opencode-anti-loop-audit`) |
| Merge base | `17735ce7bfbed18a3f1fe98d9a831e348c71e460` (direct parent; verified descent) |
| Remote | `https://github.com/Mark1l888/GITHUB.git` |
| Push command | `git push -u origin opencode-anti-loop-remediation` (normal, non-force) |
| Remote verification | `git ls-remote origin refs/heads/opencode-anti-loop-remediation` -> `b40913f7cbd6f5e609c39788f4ba3979fd414b3a` |
| Audit branch immutable | `opencode-anti-loop-audit` still at `17735ce7bfbed18a3f1fe98d9a831e348c71e460` |
| GitHub API | IP rate-limited (403) and repo is private (anonymous web 404). Remote ref verified via authenticated `git ls-remote`; pushed tree verified locally with `git ls-tree`. |

Note: a second verification commit on this same branch adds the version-pinned
runtime and enforcement evidence described below; its SHA is recorded in the Git
log after `git push`.

## Exact versions

| Item | Exact value | Evidence |
|---|---|---|
| OpenCode CLI | `v2.2.5` | `opencode --version`, `ctx.app.version=2.2.5` in live plugin setup |
| Node runtime | `v24.18.0` | `Get-Command node` / node runtime |
| `@opencode/plugin` (version-pinned PoC) | `2.2.5` | `06_version_pinned/package-lock.json`, integrity `sha512-DHtmC55UM5NbtZwyayLxI/ygTMt3n+6xXYYBkOdNxmZ+rLcIbpjmeJvySqdxFmT3K7Pk/2pHsuocxhquu6sysA==` (registry tarball `plugin-2.2.5.tgz`) |
| Old PoC SDK (superseded) | `2.4.3` | `04_poc/poc-plugin-package.json`; its `poc-direct-api-result.json` has `all_checks=false` and used a mock context — not accepted as evidence |

## Acceptance statuses (A–G)

**A. Source remediation complete — COMPLETE.**
Detector fixes present in `01_loop-guard/loop-guard.ps1` (error retry counting,
separate result/error fingerprints, nested input canonicalization, `LOOP_RESOLVED`
return-to-NORMAL, subagent handoff classification, corrupt-state backup,
inter-process locking, non-zero test exits). Original audit files under
`audit_artifacts/opencode_anti_loop/` unchanged.

**B. Unit/regression tests complete — COMPLETE.**
25/25 isolated rerun from published source (20 scenarios + 5 regressions), exit 0.
Bug injection (`ERROR_RETRY_LIMIT 3 -> 99`) produced exit 1 with a specific failed
assertion. See `08_enforcement_tests/`.

**C. Exact-version plugin compatibility verified — COMPLETE.**
`@opencode/plugin@2.2.5` installed pinned in an isolated directory with lockfile
and integrity hash; version-pinned plugin loaded inside the actual v2.2.5 host;
setup and all hooks registered. Independent SDK type/adapter comparison against
2.4.3 is in `06_version_pinned/SDK_VERSION_DIFF.md`.

**D. Live runtime hooks verified — COMPLETE (with documented limits).**
Real isolated server (`serve --port 29001`), real model turn, real tool execution
and failure, six hook types firing with counts, event subscription, child
lifecycle, child interrupt, parent continuation, and storage persistence across
three restarts. See `07_live_runtime/LIVE_RUNTIME_REPORT.md` and raw JSONL.

**E. Enforcement behavior verified — COMPLETE.**
`permission.hook("evaluate")` changed `allow` -> `deny`, tool completed as `error`,
`AL_CONTROLLED_DENY` visible to the agent; the action did not execute successfully.
Throwing from `tool.execute.before` prevented execution (no `execute.after`).
Unrelated `subagent` action and subsequent `shell` calls continued normally.

**F. Parent/child isolation verified — PARTIAL.**
A real child session was created, targeted with `session.interrupt({resume:false})`,
and the parent remained operational (accepted a new prompt and reached idle).
Full multi-child parallel isolation and the pre-existing-explicit-deny shortcut
interaction were not separately instrumented; not claimed.

**G. Production installation readiness — NOT ASSESSED / NO GO.**
No production config, ADMINCHIK profile, main, RC3/RC4, workers, watchdogs, or
STOP files were changed. No merge or install performed. This task explicitly does
not issue a GO.

## Child-only interruption

Proven in the narrow sense: a targeted child session was interrupted and the
parent continued. Not proven in the broader sense of simultaneous independent
children remaining unaffected — listed as a limitation.

## Production configuration changed

**No.** All runtime work used an isolated temp profile outside `D:\ft_userdata`
with `OPENCODE_CONFIG_DIR` override only.

## Multi-agent work (policy A–G)

Per the HYBRID 3.0 multi-agent policy, one independent background subagent was
used for the SDK type/adapter comparison (a genuinely independent, bounded task):

| Agent | Purpose | Session ID | Result |
|---|---|---|---|
| `general` (background) | Independent `@opencode/plugin` 2.2.5 vs 2.4.3 type/adapter audit, read-only | `ses_dd35e5131ffemsKXO3AnCiutwF` | `SDK_VERSION_DIFF.md`: no loop-enforcement capability gated behind 2.4.3; 2.2.5 supports permission-deny and tool-cancel at SDK level |

Coordinator performed the live runtime, enforcement tests, publication, and final
synthesis. No subagent modified production config or committed changes. The
subagent's audit is type/adapter-level only; runtime behavior was established
separately by the coordinator's live-server evidence in `07_live_runtime/`.

## Remaining limitations

1. No offline deterministic local model was available; an already-authorized
   free model was used with no credential copying.
2. Pre-existing explicit deny short-circuit not separately instrumented.
3. Multi-child parallel isolation not separately instrumented.
4. `experimental.idle` not a pre-completion veto; integration must avoid synthetic
   prompt loops.
5. Detector-to-hook integration is NOT installed in production.
6. GitHub API verification blocked by IP rate limit; remote ref verified via git.
