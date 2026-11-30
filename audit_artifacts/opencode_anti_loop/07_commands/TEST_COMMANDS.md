# Commands used to run the Anti-Loop tests

All commands executed in Windows PowerShell 5.1.

## 1. Test runner (tests A–F)

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\ft_userdata\anti_loop_tests\run_tests.ps1"
```

What it does:
- Dot-sources `C:\Users\HYBRID_Research\AppData\Local\HYBRID\config/loop-guard/loop-guard.ps1`
- Deletes any previous `loop_guard_state.json` (clean slate)
- Runs Test A (Repeated assistant response), Test B (Repeated tool error), Test C (Subagent cycle), Test D (Next task progression), Test E (Legitimate background monitoring), Test F (STOP)
- Writes `test_<LETTER>_result.json` per test under `D:\ft_userdata\anti_loop_tests\`
- Prints per-test PASS/FAIL and an overall summary

## 2. Captured run (for this audit package) — stdout/stderr/exit code/timestamps

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\ft_userdata\anti_loop_tests\run_tests.ps1" > "D:\ft_userdata\anti_loop_tests\run_tests_stdout.log" 2> "D:\ft_userdata\anti_loop_tests\run_tests_stderr.log"
```

Followed by recording:

```
EXIT_CODE=$LASTEXITCODE   # 0
START_TS=2026-11-30T15:05:37.5538523+03:00
END_TS=2026-11-30T15:05:40.0507392+03:00
```

Captured artifacts exported to `05_tests/`:
- `run_tests_stdout.log` (complete stdout, 2240 bytes)
- `run_tests_stderr.log` (empty, 0 bytes)
- `run_tests_exitcode.txt` (EXIT_CODE=0 + timestamps)

## 3. SHA-256 manifest generation (run after all files are in place)

```
Get-ChildItem -Recurse audit_artifacts/opencode_anti_loop -File | Get-FileHash -Algorithm SHA256 | Format-Table -AutoSize | Out-File audit_artifacts/opencode_anti_loop/08_manifest/SHA256_MANIFEST.txt -Encoding UTF8
```

## 4. Repository operations (this branch only; main / RC3 / RC4 / AC-11 untouched)

```
git -C "D:\ft_userdata\GITHUB" checkout -b opencode-anti-loop-audit
git -C "D:\ft_userdata\GITHUB" add audit_artifacts/opencode_anti_loop/
git -C "D:\ft_userdata\GITHUB" commit -m "export: OpenCode Anti-Loop audit artifacts"
git -C "D:\ft_userdata\GITHUB" push origin opencode-anti-loop-audit
```

## 5. Verification commands

```
git -C "D:\ft_userdata\GITHUB" diff --check --cached        # whitespace/check cleanliness
git -C "D:\ft_userdata\GITHUB" status --short                # confirm only new audit files staged
Get-FileHash <file> -Algorithm SHA256                        # per-file spot check against manifest
```
