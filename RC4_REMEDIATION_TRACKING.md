AC-11 RC4 REMEDIATION TRACKING
=============================
Date: 2026-11-30
Branch: ac11-rc4-remediation (HEAD b71c059 RC3, working tree has RC4 changes)
Repo: D:\ft_userdata\GITHUB

VERIFIED FACTS:
- Source files identical between research_staging rc4 and GITHUB (only __pycache__ differs)
- Actual task count = 275 (lock says stale 278)
- Actual task_manifest_hash = 959504f0... (lock says stale 37ac882e...)
- Actual manifest _manifest_hash = 26e5c0f5... (lock source_manifest.sha256 says stale ee77ae1e...)
- Lock prereg sha == actual RC3 draft sha: OK
- STOP file = "STOP" (SHA 61178BCE...)
- Research Status = PAUSED, confirmatory_status = BLOCKED
- AC-11-CI-DIAGNOSTIC NOT registered in real hypothesis registry
- Diagnostic path fail-closed (SystemExit) in both runners

TODO:
[ ] Update release lock (task_count 275, task_manifest_hash, source_manifest.sha256)
[ ] Update sidecar AC11_PREREGISTRATION_SHA256.txt (lock SHA, task count)
[ ] Create diagnostic seed allocation file (crypto RNG)
[ ] Register AC-11-CI-DIAGNOSTIC in real hypothesis registry
[ ] Fix serial main(): move check_global_research_status into confirmatory branch
[ ] Enable run_diagnostic (serial) with diagnostic allocation seed
[ ] Enable run_diagnostic_serial (parallel) with diagnostic allocation seed
[ ] Fix diagnostic seed routing (not confirmatory/dev seeds)
[ ] Update test_diagnostic_seed_block.py for new allocation behavior
[ ] Remove temp files (_count_tasks_tmp.py, _verify_lock_tmp.py)
[ ] Run all 26 test suites
[ ] Run release gate checks (compile, git diff --check, manifest hashes)
[ ] Temporarily change STOP, run AC-11 Variant A diagnostic, restore STOP
[ ] Commit + publish branch ac11-rc4-remediation
[ ] Final report (A-D)
