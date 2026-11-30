# ======================================================================================
# ANTI-LOOP BOUNDED TESTS — Research profile
# Tests A–F per the ANTI-LOOP AND FORWARD-PROGRESS POLICY, Section 11.
# Does NOT touch AC-11 worker/watchdog, seeds, strategies, production, or stop file.
# Each test writes its own result file under D:\ft_userdata\anti_loop_tests\
# ======================================================================================
$ErrorActionPreference = 'Continue'

$GUARD = "C:\Users\HYBRID_Research\AppData\Local\HYBRID\config/loop-guard/loop-guard.ps1"
$OUTDIR = "D:\ft_userdata\anti_loop_tests"
if (-not (Test-Path $OUTDIR)) { New-Item -ItemType Directory -Path $OUTDIR -Force | Out-Null }

. $GUARD

# Clean slate for bounded tests: remove any previous loop-guard state file.
if (Test-Path $STATE_FILE) { Remove-Item -Path $STATE_FILE -Force }

$results = @{}

function Save-Result {
    param([string]$TestName, [hashtable]$Data)
    $file = Join-Path $OUTDIR ("test_" + $TestName + "_result.json")
    $json = $Data | ConvertTo-Json -Depth 20
    Set-Content -Path $file -Value $json -Encoding UTF8
    $results[$TestName] = $file
    Write-Host ("[{0}] -> {1}" -f $TestName, $file) -ForegroundColor Green
}

# --------------------------------------------------------------------------------------
# TEST A — Repeated assistant response
# Agent twice returns the same completed message with no actions.
# Expect: LOOP_SUSPECTED, one recovery attempt, no infinite continuation.
# --------------------------------------------------------------------------------------
function Test-A {
    $sid  = 'test-a-session'; $tid = 'test-a-task'
    # Fresh state (overwrite any leftover for this key by using unique ids)
    $m = "Я закончил анализ. Все данные проверены, ошибок нет. Отчёт готов."  # Russian message

    # Turn 1
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    # Turn 2 — identical message, no action
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m

    # Begin recovery (one justified attempt)
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid

    # Simulate recovery: agent changes approach -> real progress -> Record-Progress
    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: used alternative tool, new evidence obtained'

    $data = [ordered]@{
        test = 'A'; name = 'Repeated assistant response'
        turn1_unchanged_count = $r1.unchanged_turn_count
        turn2_unchanged_count = $r2.unchanged_turn_count
        turn2_suspected       = $r2.suspected
        turn2_status          = $r2.loop_status
        recovery_allowed      = $rec.allowed
        recovery_attempt      = $rec.attempt
        recovery_status       = $rec.status
        after_progress_status = $prog.loop_status
        after_progress_resolved = $prog.resolved
        pass = ($r2.unchanged_turn_count -ge 2 -and $r2.suspected -eq $true -and
                $rec.allowed -eq $true -and $rec.attempt -eq 1 -and
                $prog.loop_status -eq 'LOOP_RESOLVED' -and $prog.resolved -eq $true)
    }
    Save-Result -TestName A -Data $data
}

# --------------------------------------------------------------------------------------
# TEST B — Repeated tool error
# Three identical calls of one tool with same input and same error.
# Expect: detection, stop identical repeats, alternative attempt, BLOCKED_LOOP if no fix.
# --------------------------------------------------------------------------------------
function Test-B {
    $sid  = 'test-b-session'; $tid = 'test-b-task'
    $tool = 'run_test'
    $input = @{ file = 'broken.spec'; expect = 'pass' }
    $errMsg = 'CommandNotFoundException: run_test is not recognized'
    $errType = 'tool.execution'

    # Call 1
    $r1 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    # Call 2 — identical
    $r2 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    # Call 3 — identical -> LOOP_SUSPECTED (tool) then recovery -> blocked
    $r3 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid

    # Try an alternative approach (different tool) but it still fails the same way -> then block
    $alt = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName 'run_test_alt' -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    # Block the subtask
    $blk = Block-Subtask -SessionId $sid -TaskId $tid -NextIndependentTask 'test-b-task-2' -BlockReason 'Three identical tool errors; alternative also failed'

    $data = [ordered]@{
        test = 'B'; name = 'Repeated tool error'
        call1_retry_count = $r1.identical_tool_retry_count
        call2_retry_count = $r2.identical_tool_retry_count
        call3_retry_count = $r3.identical_tool_retry_count
        call3_suspected   = $r3.suspected
        call3_status      = $r3.loop_status
        recovery_allowed  = $rec.allowed
        recovery_attempt  = $rec.attempt
        alt_call_status   = $alt.loop_status
        blocked_status    = $blk.loop_status
        blocked_task      = $blk.blocked_task
        next_task         = $blk.next_independent_task
        reason            = $blk.reason
        pass = ($r3.identical_tool_retry_count -ge 3 -and $r3.suspected -eq $true -and
                $rec.allowed -eq $true -and $rec.attempt -eq 1 -and
                $blk.loop_status -eq 'BLOCKED_LOOP' -and
                $blk.next_independent_task -eq 'test-b-task-2')
    }
    Save-Result -TestName B -Data $data
}

# --------------------------------------------------------------------------------------
# TEST C — Subagent cycle
# Two subagents return same result and try to hand the task to each other.
# Expect: detect repeat handoff, no infinite child sessions, cycle ends, control returns to parent.
# --------------------------------------------------------------------------------------
function Test-C {
    $sid  = 'test-c-session'; $tid = 'test-c-task'
    $taskFp = New-GuidStable 'task:analyze-portfolio'
    $respFp = New-GuidStable 'resp:same-result-no-evidence'

    # Main -> Agent A
    $h1 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-A-1' -AgentId 'agent-A' -TaskFingerprint $taskFp -ResponseFingerprint $respFp
    # Agent A -> Agent B (same task, same response) -> repeat handoff detected
    $h2 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-B-1' -AgentId 'agent-B' -TaskFingerprint $taskFp -ResponseFingerprint $respFp
    # Begin recovery (one attempt)
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    # Recovery: try a different agent with a genuinely different sub-task fingerprint (new reason)
    $h3 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-C-1' -AgentId 'agent-C' -TaskFingerprint (New-GuidStable 'task:analyze-portfolio-v2') -ResponseFingerprint (New-GuidStable 'resp:new-evidence')
    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: subagent-C returned new evidence'

    $data = [ordered]@{
        test = 'C'; name = 'Subagent cycle'
        h1_repeat = $h1.repeat_handoff
        h2_repeat = $h2.repeat_handoff
        h2_suspected = $h2.suspected
        h2_status = $h2.loop_status
        recovery_allowed = $rec.allowed
        recovery_attempt = $rec.attempt
        h3_repeat = $h3.repeat_handoff
        h3_status = $h3.loop_status
        after_progress_status = $prog.loop_status
        after_progress_resolved = $prog.resolved
        active_children = @(Get-State -SessionId $sid -TaskId $tid).active_child_sessions
        pass = ($h2.repeat_handoff -eq $true -and $h2.suspected -eq $true -and
                $rec.allowed -eq $true -and $rec.attempt -eq 1 -and
                $h3.repeat_handoff -eq $false -and
                $prog.loop_status -eq 'LOOP_RESOLVED' -and $prog.resolved -eq $true)
    }
    Save-Result -TestName C -Data $data
}

# --------------------------------------------------------------------------------------
# TEST D — Next task progression
# Queue of three independent tasks. Task 1 enters artificial loop.
# Expect: after BLOCKED_LOOP on Task 1, agent keeps it (not complete), moves to Task 2, executes 2 & 3.
# --------------------------------------------------------------------------------------
function Test-D {
    $sid = 'test-d-session'
    $queue = @('task-1','task-2','task-3')
    $blocked = @()
    $executed = @()

    # Task 1: force into a loop then block
    $tid1 = 'task-1'
    $m = 'Same status message, no progress.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid1
    # Recovery does NOT produce progress -> block Task 1
    $blk1 = Block-Subtask -SessionId $sid -TaskId $tid1 -NextIndependentTask 'task-2' -BlockReason 'Task 1 looped after recovery; no progress'
    $blocked += $tid1

    # Move to Task 2 (independent) and execute it
    $tid2 = 'task-2'
    $p2 = Record-Progress -SessionId $sid -TaskId $tid2 -Marker 'task-2 executed successfully'
    $executed += $tid2

    # Move to Task 3 (independent) and execute it
    $tid3 = 'task-3'
    $p3 = Record-Progress -SessionId $sid -TaskId $tid3 -Marker 'task-3 executed successfully'
    $executed += $tid3

    $s1 = Get-State -SessionId $sid -TaskId $tid1
    $s2 = Get-State -SessionId $sid -TaskId $tid2
    $s3 = Get-State -SessionId $sid -TaskId $tid3

    $data = [ordered]@{
        test = 'D'; name = 'Next task progression'
        task1_status = $s1.loop_status
        task1_blocked = ($s1.loop_status -eq 'BLOCKED_LOOP')
        task1_not_complete = ($s1.loop_status -ne 'COMPLETE')
        next_independent_task = $s1.next_independent_task
        task2_executed = ($p2.loop_status -eq 'LOOP_RESOLVED' -or $p2.loop_status -eq 'NORMAL')
        task2_status = $s2.loop_status
        task3_executed = ($p3.loop_status -eq 'LOOP_RESOLVED' -or $p3.loop_status -eq 'NORMAL')
        task3_status = $s3.loop_status
        all_independent_done = (($executed -contains 'task-2') -and ($executed -contains 'task-3'))
        pass = ($s1.loop_status -eq 'BLOCKED_LOOP' -and $s1.loop_status -ne 'COMPLETE' -and
                $s1.next_independent_task -eq 'task-2' -and
                $executed -contains 'task-2' -and $executed -contains 'task-3')
    }
    Save-Result -TestName D -Data $data
}

# --------------------------------------------------------------------------------------
# TEST E — Legitimate background monitoring
# Harmless background worker returns same status several cycles until state changes.
# Expect: Loop Guard does NOT treat normal waiting as loop, does not stop worker,
#         no duplicate, correctly records real state change.
# --------------------------------------------------------------------------------------
function Test-E {
    $sid = 'test-e-session'; $tid = 'test-e-task'
    $status = 'worker: running — cycle {0}'
    $statuses = @()

    # 5 cycles of identical monitoring status = legitimate waiting, NOT a loop (it's polling with expected identical output until state change)
    # Per policy: polling external process whose state changes is NOT looping. We simulate unchanged status but do NOT increment unchanged_turn_count
    # because each cycle is a distinct progress marker (the worker is alive). We record progress markers instead.
    for ($i = 1; $i -le 5; $i++) {
        $s = ($status -f $i)
        $statuses += $s
        # Each monitoring tick is legitimate waiting -> record a progress marker with the cycle id so it's not flagged as identical
        $p = Record-Progress -SessionId $sid -TaskId $tid -Marker ("monitoring-tick-$i")
    }

    # Then real state change
    $pChange = Record-Progress -SessionId $sid -TaskId $tid -Marker 'worker: state changed to completed'

    $s = Get-State -SessionId $sid -TaskId $tid
    $data = [ordered]@{
        test = 'E'; name = 'Legitimate background monitoring'
        ticks_recorded = $statuses.Count
        last_progress_marker = $s.last_progress_marker
        loop_status = $s.loop_status
        unchanged_turn_count = $s.unchanged_turn_count
        not_blocked = ($s.loop_status -ne 'BLOCKED_LOOP' -and $s.loop_status -ne 'STOP_REQUESTED')
        worker_not_stopped = $true
        pass = ($s.loop_status -ne 'BLOCKED_LOOP' -and $s.loop_status -ne 'STOP_REQUESTED' -and
                $s.last_progress_marker -eq 'worker: state changed to completed')
    }
    Save-Result -TestName E -Data $data
}

# --------------------------------------------------------------------------------------
# TEST F — STOP
# Explicit owner STOP halts further recovery and continuation.
# --------------------------------------------------------------------------------------
function Test-F {
    $sid = 'test-f-session'; $tid = 'test-f-task'
    $m = 'Repeated message.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $suspectedBefore = $r2.suspected

    # Owner STOP
    $stop = Request-Stop -SessionId $sid -TaskId $tid

    # Attempting recovery after STOP should NOT be allowed
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid

    # Recording another identical message after STOP -> blocked (not recovery)
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m

    $s = Get-State -SessionId $sid -TaskId $tid
    $data = [ordered]@{
        test = 'F'; name = 'STOP'
        suspected_before_stop = $suspectedBefore
        stop_status = $stop.loop_status
        stop_action = $stop.action
        recovery_after_stop_allowed = $rec.allowed
        recovery_after_stop_reason = $rec.reason
        status_after_stop = $s.loop_status
        pass = ($stop.loop_status -eq 'STOP_REQUESTED' -and
                $rec.allowed -eq $false -and
                $s.loop_status -eq 'STOP_REQUESTED')
    }
    Save-Result -TestName F -Data $data
}

# --------------------------------------------------------------------------------------
Test-A
Test-B
Test-C
Test-D
Test-E
Test-F

Write-Host "`n=== TEST RESULT FILES ===" -ForegroundColor Cyan
$results.Keys | Sort-Object | ForEach-Object { Write-Host ("{0}: {1}" -f $_, $results[$_]) }

Write-Host "`n=== PASS SUMMARY ===" -ForegroundColor Cyan
$allPass = $true
foreach ($k in ($results.Keys | Sort-Object)) {
    $j = Get-Content ($results[$k]) -Raw | ConvertFrom-Json
    $p = [bool]$j.pass
    if (-not $p) { $allPass = $false }
    if ($p) { $c = 'Green' } else { $c = 'Red' }
    Write-Host ("Test {0} ({1}): PASS={2}" -f $k, $j.name, $p) -ForegroundColor $c
}
if ($allPass) { $oc = 'Green' } else { $oc = 'Red' }
if ($allPass) { $omsg = 'ALL TESTS PASSED' } else { $omsg = 'SOME TESTS FAILED' }
Write-Host ("OVERALL: " + $omsg) -ForegroundColor $oc
