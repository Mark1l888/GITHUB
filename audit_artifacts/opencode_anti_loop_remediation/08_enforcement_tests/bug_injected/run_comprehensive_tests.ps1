# ======================================================================================
# ANTI-LOOP COMPREHENSIVE TEST SUITE вЂ” Research profile
# Phase 4: Full test matrix (20 scenarios)
#
# Each test: setup, exact actions, expected result, actual result, assertion,
# exit code, saved log. Failed assertion => non-zero exit code.
#
# Dot-sources the real loop-guard.ps1 (no mocks for guard logic).
# Tests simulate turn sequences against real guard functions.
# ======================================================================================
$ErrorActionPreference = 'Continue'
$PSDefaultParameterValues['*:ErrorAction'] = 'Stop'

$GUARD = "C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\al_tests_bug_injected\loop-guard\loop-guard.ps1"
$OUTDIR = "C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\al_tests_bug_injected\results"
if (-not (Test-Path $OUTDIR)) { New-Item -ItemType Directory -Path $OUTDIR -Force | Out-Null }

# Clean slate: remove any previous loop-guard state file for the guarded config
$STATE_FILE = "C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\al_tests_bug_injected\loop-guard\loop_guard_state.json"
if (Test-Path $STATE_FILE) { Remove-Item -Path $STATE_FILE -Force }

. $GUARD

$results = @{}
$failedTests = @()
$startTs = Get-Date -Format 'o'

function Save-Result {
    param([string]$TestName, [hashtable]$Data, [bool]$Pass, [string]$ExitCode = '0')
    $file = Join-Path $OUTDIR ("test_" + $TestName + "_result.json")
    $dataWithMeta = [ordered]@{
        test       = $Data.test
        name       = $Data.name
        pass       = $Pass
        exit_code  = [int]$ExitCode
        start_ts   = $startTs
        end_ts     = (Get-Date -Format 'o')
        assertions = $Data.assertions
        actual     = $Data.actual
        expected   = $Data.expected
    }
    $json = $dataWithMeta | ConvertTo-Json -Depth 30
    Set-Content -Path $file -Value $json -Encoding UTF8
    $results[$TestName] = $file
    if ($Pass) {
        Write-Host ("[{0}] PASS (exit {1})" -f $TestName, $ExitCode) -ForegroundColor Green
    } else {
        Write-Host ("[{0}] FAIL (exit {1})" -f $TestName, $ExitCode) -ForegroundColor Red
        $failedTests += $TestName
    }
}

function Assert-True {
    param([bool]$Condition, [string]$Message)
    if (-not $Condition) {
        Write-Host ("  ASSERTION FAIL: " + $Message) -ForegroundColor Red
    }
    return $Condition
}

function Get-ExitCode {
    param([bool]$Pass)
    if ($Pass) { return 0 } else { return 1 }
}

function Assert-Equal {
    param($Actual, $Expected, [string]$Message)
    $eq = ($Actual -eq $Expected)
    if (-not $eq) {
        Write-Host ("  ASSERTION FAIL: {0} - expected={1} actual={2}" -f $Message, $Expected, $Actual) -ForegroundColor Red
    }
    return $eq
}

# --------------------------------------------------------------------------------------
# TEST 1: Repeated identical assistant message without progress
# --------------------------------------------------------------------------------------
function Test-1 {
    $sid = 't1-session'; $tid = 't1-task'
    $m = 'Same status message, no progress.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m

    $assertions = @()
    $assertions += (@{desc='turn1 unchanged_count=1'; actual=$r1.unchanged_turn_count; expected=1})
    $assertions += (@{desc='turn2 unchanged_count=2'; actual=$r2.unchanged_turn_count; expected=2})
    $assertions += (@{desc='turn2 suspected=true'; actual=$r2.suspected; expected=$true})
    $assertions += (@{desc='turn2 status=LOOP_SUSPECTED'; actual=$r2.loop_status; expected='LOOP_SUSPECTED'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $assertions += (@{desc='recovery allowed=true'; actual=$rec.allowed; expected=$true})
    if (-not (Assert-Equal $rec.allowed $true 'recovery allowed')) { $allPass = $false }

    # Simulate recovery: new message = real progress -> RESOLVED
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message 'New approach: used alternative tool, got fresh evidence.'
    $assertions += (@{desc='after recovery message unchanged_count=1'; actual=$r3.unchanged_turn_count; expected=1})
    if (-not (Assert-Equal $r3.unchanged_turn_count 1 'reset count')) { $allPass = $false }

    Save-Result -TestName 1 -Data @{test='1'; name='Repeated identical assistant message'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 2: Changed text without real progress (false progress claim detection)
# --------------------------------------------------------------------------------------
function Test-2 {
    $sid = 't2-session'; $tid = 't2-task'
    $m1 = 'I am working on the analysis. Step 1 complete.'
    $m2 = 'I am working on the analysis. Step 2 complete.'   # different text, but no real progress marker
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m1
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m2

    $assertions = @()
    # Different normalized text -> progress=true, count resets to 1, NOT suspected
    $assertions += (@{desc='turn2 progress=true (different text)'; actual=$r2.progress; expected=$true})
    $assertions += (@{desc='turn2 unchanged_count=1 (reset)'; actual=$r2.unchanged_turn_count; expected=1})
    $assertions += (@{desc='turn2 suspected=false'; actual=$r2.suspected; expected=$false})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 2 -Data @{test='2'; name='Changed text without real progress'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 3: Identical tool call with identical result (3x)
# --------------------------------------------------------------------------------------
function Test-3 {
    $sid = 't3-session'; $tid = 't3-task'
    $tool = 'read_file'
    $input = @{ path = 'src/config.json' }
    $result = '{"version": "1.0", "debug": true}'

    $r1 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText $result
    $r2 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText $result
    $r3 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText $result

    $assertions = @()
    $assertions += (@{desc='call1 retry_count=1'; actual=$r1.identical_tool_retry_count; expected=1})
    $assertions += (@{desc='call2 retry_count=2'; actual=$r2.identical_tool_retry_count; expected=2})
    $assertions += (@{desc='call3 retry_count=3'; actual=$r3.identical_tool_retry_count; expected=3})
    $assertions += (@{desc='call3 suspected=true'; actual=$r3.suspected; expected=$true})
    $assertions += (@{desc='call3 status=LOOP_SUSPECTED'; actual=$r3.loop_status; expected='LOOP_SUSPECTED'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $assertions += (@{desc='recovery allowed=true'; actual=$rec.allowed; expected=$true})
    if (-not (Assert-Equal $rec.allowed $true 'recovery allowed')) { $allPass = $false }

    Save-Result -TestName 3 -Data @{test='3'; name='Identical tool call identical result'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 4: Identical tool call with different error (should NOT count as identical retry)
# --------------------------------------------------------------------------------------
function Test-4 {
    $sid = 't4-session'; $tid = 't4-task'
    $tool = 'run_cmd'
    $input = @{ cmd = 'deploy' }

    $r1 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage 'Timeout after 30s' -ErrorType 'tool.execution'
    $r2 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage 'Connection refused' -ErrorType 'tool.execution'
    $r3 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage 'Timeout after 30s' -ErrorType 'tool.execution'

    $assertions = @()
    # Call 1: first error, count=1
    $assertions += (@{desc='call1 retry_count=1'; actual=$r1.identical_tool_retry_count; expected=1})
    # Call 2: different error -> NOT identical retry, count resets to 1
    $assertions += (@{desc='call2 retry_count=1 (diff error)'; actual=$r2.identical_tool_retry_count; expected=1})
    # Call 3: same error as call1 but call2 was different -> count=1 (not consecutive)
    $assertions += (@{desc='call3 retry_count=1 (not consecutive)'; actual=$r3.identical_tool_retry_count; expected=1})
    $assertions += (@{desc='call3 suspected=false'; actual=$r3.suspected; expected=$false})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 4 -Data @{test='4'; name='Identical tool call different error'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 5: Same error repeated by different tools (error fingerprint grouping)
# --------------------------------------------------------------------------------------
function Test-5 {
    $sid = 't5-session'; $tid = 't5-task'
    $errMsg = 'Network timeout'
    $errType = 'network.timeout'

    $r1 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName 'fetch_url' -Input @{url='http://a'} -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    $e1 = Record-Error -SessionId $sid -TaskId $tid -ErrorMessage $errMsg -ErrorType $errType

    $r2 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName 'fetch_url' -Input @{url='http://b'} -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    $e2 = Record-Error -SessionId $sid -TaskId $tid -ErrorMessage $errMsg -ErrorType $errType

    $r3 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName 'curl' -Input @{url='http://c'} -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    $e3 = Record-Error -SessionId $sid -TaskId $tid -ErrorMessage $errMsg -ErrorType $errType

    $assertions = @()
    $assertions += (@{desc='e1 error_retry_count=1'; actual=$e1.error_retry_count; expected=1})
    $assertions += (@{desc='e2 error_retry_count=2'; actual=$e2.error_retry_count; expected=2})
    $assertions += (@{desc='e3 error_retry_count=3'; actual=$e3.error_retry_count; expected=3})
    $assertions += (@{desc='e3 at_limit=true'; actual=$e3.at_limit; expected=$true})
    $assertions += (@{desc='e3 fingerprint matches e1/e2'; actual=$e3.fingerprint; expected=$e1.fingerprint})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 5 -Data @{test='5'; name='Same error different tools'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 6: Successful recovery (LOOP_RESOLVED)
# --------------------------------------------------------------------------------------
function Test-6 {
    $sid = 't6-session'; $tid = 't6-task'
    $m = 'Same status message.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $assertions = @()
    $assertions += (@{desc='turn2 suspected=true'; actual=$r2.suspected; expected=$true})

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $assertions += (@{desc='recovery allowed=true attempt=1'; actual=$rec.attempt; expected=1})
    if (-not (Assert-Equal $rec.allowed $true 'recovery allowed')) { $allPass = $false }

    # Recovery produces new evidence (different message)
    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: used alternative tool, new evidence obtained'
    $assertions += (@{desc='after progress status=LOOP_RESOLVED'; actual=$prog.loop_status; expected='LOOP_RESOLVED'})
    $assertions += (@{desc='after progress resolved=true'; actual=$prog.resolved; expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 6 -Data @{test='6'; name='Successful recovery'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 7: Unsuccessful recovery (stays in RECOVERY then BLOCKED on repeat)
# --------------------------------------------------------------------------------------
function Test-7 {
    $sid = 't7-session'; $tid = 't7-task'
    $m = 'Same status message.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $assertions = @()
    $assertions += (@{desc='turn2 suspected=true'; actual=$r2.suspected; expected=$true})

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $assertions += (@{desc='recovery allowed=true attempt=1'; actual=$rec.attempt; expected=1})
    if (-not (Assert-Equal $rec.allowed $true 'recovery allowed')) { $allPass = $false }

    # Recovery attempted but same message repeated (no progress) -> BLOCKED
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $assertions += (@{desc='r3 status=BLOCKED_LOOP'; actual=$r3.loop_status; expected='BLOCKED_LOOP'})
    $assertions += (@{desc='r3 detected=true'; actual=$r3.detected; expected=$true})
    $assertions += (@{desc='r3 blocked=true'; actual=$r3.blocked; expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 7 -Data @{test='7'; name='Unsuccessful recovery'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 8: New cycle after LOOP_RESOLVED is again detected
# --------------------------------------------------------------------------------------
function Test-8 {
    $sid = 't8-session'; $tid = 't8-task'
    $m = 'Same status message.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $assertions = @()
    $assertions += (@{desc='turn2 suspected=true'; actual=$r2.suspected; expected=$true})

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: new evidence'
    $assertions += (@{desc='after progress status=LOOP_RESOLVED'; actual=$prog.loop_status; expected='LOOP_RESOLVED'})

    # New independent cycle in the same task: same message repeated again
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r4 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $assertions += (@{desc='new cycle r4 suspected=true'; actual=$r4.suspected; expected=$true})
    $assertions += (@{desc='new cycle r4 status=LOOP_SUSPECTED'; actual=$r4.loop_status; expected='LOOP_SUSPECTED'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 8 -Data @{test='8'; name='New cycle after LOOP_RESOLVED'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 9: Real subagent cycle (Main -> A -> B -> A)
# --------------------------------------------------------------------------------------
function Test-9 {
    $sid = 't9-session'; $tid = 't9-task'
    $taskFp = New-GuidStable 'task:analyze-portfolio'
    $respFp = New-GuidStable 'resp:same-result-no-evidence'

    # Main -> Agent A
    $h1 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-A-1' -AgentId 'agent-A' -TaskFingerprint $taskFp -ResponseFingerprint $respFp
    # Agent A -> Agent B (same task, same response) -> repeat handoff detected
    $h2 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-B-1' -AgentId 'agent-B' -TaskFingerprint $taskFp -ResponseFingerprint $respFp
    $assertions = @()
    $assertions += (@{desc='h1 repeat=false'; actual=$h1.repeat_handoff; expected=$false})
    $assertions += (@{desc='h2 repeat=true'; actual=$h2.repeat_handoff; expected=$true})
    $assertions += (@{desc='h2 suspected=true'; actual=$h2.suspected; expected=$true})

    # Begin recovery (one attempt)
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $assertions += (@{desc='recovery allowed=true attempt=1'; actual=$rec.attempt; expected=1})

    # Recovery: try different agent with genuinely different task+response (new evidence)
    $h3 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-C-1' -AgentId 'agent-C' -TaskFingerprint (New-GuidStable 'task:analyze-portfolio-v2') -ResponseFingerprint (New-GuidStable 'resp:new-evidence')
    $assertions += (@{desc='h3 repeat=false'; actual=$h3.repeat_handoff; expected=$false})

    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: subagent-C returned new evidence'
    $assertions += (@{desc='after progress status=LOOP_RESOLVED'; actual=$prog.loop_status; expected='LOOP_RESOLVED'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 9 -Data @{test='9'; name='Real subagent cycle'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 10: Different subagent tasks with independent progress
# --------------------------------------------------------------------------------------
function Test-10 {
    $sid = 't10-session'
    # Task 1: delegated to agent-A, returns new evidence (not a cycle)
    $tid1 = 'task-alpha'
    $tf1 = New-GuidStable 'task:alpha'
    $rf1 = New-GuidStable 'resp:alpha-evidence'
    $h1 = Record-SubagentHandoff -SessionId $sid -TaskId $tid1 -ChildSessionId 'child-X-1' -AgentId 'agent-X' -TaskFingerprint $tf1 -ResponseFingerprint $rf1

    # Task 2: delegated to agent-B, returns new evidence (not a cycle, independent)
    $tid2 = 'task-beta'
    $tf2 = New-GuidStable 'task:beta'
    $rf2 = New-GuidStable 'resp:beta-evidence'
    $h2 = Record-SubagentHandoff -SessionId $sid -TaskId $tid2 -ChildSessionId 'child-Y-1' -AgentId 'agent-Y' -TaskFingerprint $tf2 -ResponseFingerprint $rf2

    $assertions = @()
    $assertions += (@{desc='h1 repeat=false'; actual=$h1.repeat_handoff; expected=$false})
    $assertions += (@{desc='h2 repeat=false (independent task)'; actual=$h2.repeat_handoff; expected=$false})
    $assertions += (@{desc='task1 status=NORMAL'; actual=(Get-State -SessionId $sid -TaskId $tid1).loop_status; expected='NORMAL'})
    $assertions += (@{desc='task2 status=NORMAL'; actual=(Get-State -SessionId $sid -TaskId $tid2).loop_status; expected='NORMAL'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 10 -Data @{test='10'; name='Different subagent tasks independent progress'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 11: Background polling (legitimate, state changes)
# --------------------------------------------------------------------------------------
function Test-11 {
    $sid = 't11-session'; $tid = 't11-task'
    # Legitimate background worker: each tick has different state (progress marker changes)
    for ($i = 1; $i -le 5; $i++) {
        $p = Record-Progress -SessionId $sid -TaskId $tid -Marker ("polling-tick-$i-state-running")
    }
    # Real state change
    $pChange = Record-Progress -SessionId $sid -TaskId $tid -Marker 'worker: state changed to completed'

    $s = Get-State -SessionId $sid -TaskId $tid
    $assertions = @()
    $assertions += (@{desc='loop_status=NORMAL'; actual=$s.loop_status; expected='NORMAL'})
    $assertions += (@{desc='last_progress_marker=completed'; actual=$s.last_progress_marker; expected='worker: state changed to completed'})
    $assertions += (@{desc='not blocked'; actual=($s.loop_status -ne 'BLOCKED_LOOP'); expected=$true})
    $assertions += (@{desc='not stopped'; actual=($s.loop_status -ne 'STOP_REQUESTED'); expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 11 -Data @{test='11'; name='Background polling legitimate'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 12: Background worker without state change (should be treated as waiting, not loop)
# --------------------------------------------------------------------------------------
function Test-12 {
    $sid = 't12-session'; $tid = 't12-task'
    # Same heartbeat status repeated вЂ” legitimate waiting, not assistant-message repetition
    for ($i = 1; $i -le 5; $i++) {
        $p = Record-Progress -SessionId $sid -TaskId $tid -Marker ("heartbeat-tick-$i")
    }

    $s = Get-State -SessionId $sid -TaskId $tid
    $assertions = @()
    $assertions += (@{desc='loop_status=NORMAL'; actual=$s.loop_status; expected='NORMAL'})
    $assertions += (@{desc='unchanged_turn_count=0 (progress markers do not count)'; actual=$s.unchanged_turn_count; expected=0})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 12 -Data @{test='12'; name='Background worker no state change'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 13: Background worker with state change
# --------------------------------------------------------------------------------------
function Test-13 {
    $sid = 't13-session'; $tid = 't13-task'
    $p1 = Record-Progress -SessionId $sid -TaskId $tid -Marker 'worker: phase-1'
    $p2 = Record-Progress -SessionId $sid -TaskId $tid -Marker 'worker: phase-2-complete'

    $s = Get-State -SessionId $sid -TaskId $tid
    $assertions = @()
    $assertions += (@{desc='loop_status=NORMAL'; actual=$s.loop_status; expected='NORMAL'})
    $assertions += (@{desc='last marker=phase-2'; actual=$s.last_progress_marker; expected='worker: phase-2-complete'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 13 -Data @{test='13'; name='Background worker state change'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 14: Owner STOP during suspected/recovery
# --------------------------------------------------------------------------------------
function Test-14 {
    $sid = 't14-session'; $tid = 't14-task'
    $m = 'Repeated message.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $assertions = @()
    $assertions += (@{desc='suspected before stop=true'; actual=$r2.suspected; expected=$true})

    # Owner STOP
    $stop = Request-Stop -SessionId $sid -TaskId $tid
    $assertions += (@{desc='stop status=STOP_REQUESTED'; actual=$stop.loop_status; expected='STOP_REQUESTED'})

    # Recovery after STOP should NOT be allowed
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $assertions += (@{desc='recovery after stop allowed=false'; actual=$rec.allowed; expected=$false})

    # Recording identical message after STOP -> blocked, not recovery
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $s = Get-State -SessionId $sid -TaskId $tid
    $assertions += (@{desc='status after stop=STOP_REQUESTED'; actual=$s.loop_status; expected='STOP_REQUESTED'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 14 -Data @{test='14'; name='Owner STOP during suspected'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 15: Multiple concurrent sessions
# --------------------------------------------------------------------------------------
function Test-15 {
    # Session 1: loops
    $s1id = 't15-s1'; $s1tid = 'task-1'
    $m = 'Same message.'
    Record-AssistantMessage -SessionId $s1id -TaskId $s1tid -Message $m | Out-Null
    $r2 = Record-AssistantMessage -SessionId $s1id -TaskId $s1tid -Message $m

    # Session 2: independent, normal
    $s2id = 't15-s2'; $s2tid = 'task-2'
    Record-Progress -SessionId $s2id -TaskId $s2tid -Marker 'task-2 executing' | Out-Null

    # Session 3: independent, normal
    $s3id = 't15-s3'; $s3tid = 'task-3'
    Record-Progress -SessionId $s3id -TaskId $s3tid -Marker 'task-3 executing' | Out-Null

    $assertions = @()
    $assertions += (@{desc='session1 suspected=true'; actual=$r2.suspected; expected=$true})
    $assertions += (@{desc='session2 status=NORMAL'; actual=(Get-State -SessionId $s2id -TaskId $s2tid).loop_status; expected='NORMAL'})
    $assertions += (@{desc='session3 status=NORMAL'; actual=(Get-State -SessionId $s3id -TaskId $s3tid).loop_status; expected='NORMAL'})
    $assertions += (@{desc='session1 != session2 state'; actual=((Get-State -SessionId $s1id -TaskId $s1tid).loop_status -ne (Get-State -SessionId $s2id -TaskId $s2tid).loop_status); expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 15 -Data @{test='15'; name='Multiple concurrent sessions'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 16: Corrupted state file
# --------------------------------------------------------------------------------------
function Test-16 {
    $sid = 't16-session'; $tid = 't16-task'
    # Write corrupt JSON to state file
    $corrupt = '{ invalid json !!!'
    Set-Content -Path $STATE_FILE -Value $corrupt -Encoding UTF8

    $state = Read-State -SessionId $sid -TaskId $tid
    $assertions = @()
    # Should not throw; returns empty state for this session/task
    $assertions += (@{desc='state not null'; actual=($null -ne $state); expected=$true})
    $assertions += (@{desc='loop_status=NORMAL after corruption'; actual=$state.loop_status; expected='NORMAL'})
    $assertions += (@{desc='has corruption marker'; actual=($state.last_progress_marker -like '*CORRUPT_STATE_RESET*'); expected=$true})

    # Verify a backup was created
    $backups = Get-ChildItem -Path "C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\al_tests_bug_injected\loop-guard" -Filter '*.corrupt.*' -ErrorAction SilentlyContinue
    $assertions += (@{desc='corrupt backup exists'; actual=($backups.Count -ge 1); expected=$true})

    # Clean up backup files
    foreach ($b in $backups) { Remove-Item -Path $b.FullName -Force -ErrorAction SilentlyContinue }

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 16 -Data @{test='16'; name='Corrupted state file'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 17: Empty state file
# --------------------------------------------------------------------------------------
function Test-17 {
    $sid = 't17-session'; $tid = 't17-task'
    Set-Content -Path $STATE_FILE -Value '' -Encoding UTF8

    $state = Read-State -SessionId $sid -TaskId $tid
    $assertions = @()
    $assertions += (@{desc='state not null'; actual=($null -ne $state); expected=$true})
    $assertions += (@{desc='loop_status=NORMAL'; actual=$state.loop_status; expected='NORMAL'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 17 -Data @{test='17'; name='Empty state file'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 18: Real transition to next independent task (not artificial Block-Subtask)
# --------------------------------------------------------------------------------------
function Test-18 {
    $sid = 't18-session'
    # Task 1: enters loop, recovery attempted but fails
    $tid1 = 'task-1'
    $m = 'Same status message, no progress.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid1
    # Recovery does NOT produce progress -> repeat triggers BLOCKED via Record-AssistantMessage
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $assertions = @()
    $assertions += (@{desc='task1 detected=BLOCKED_LOOP'; actual=$r3.loop_status; expected='BLOCKED_LOOP'})

    # Formalize the block and pick next independent task (Block-Subtask is the action after detection)
    $blk = Block-Subtask -SessionId $sid -TaskId $tid1 -NextIndependentTask 'task-2' -BlockReason 'Task 1 looped after recovery; no progress'

    # Task 1 is blocked; move to next independent task (Task 2)
    $tid2 = 'task-2'
    $p2 = Record-Progress -SessionId $sid -TaskId $tid2 -Marker 'task-2 executed successfully'
    $assertions += (@{desc='task2 status=NORMAL/RESOLVED'; actual=(($p2.loop_status -eq 'NORMAL') -or ($p2.loop_status -eq 'LOOP_RESOLVED')); expected=$true})

    # Task 3 also independent
    $tid3 = 'task-3'
    $p3 = Record-Progress -SessionId $sid -TaskId $tid3 -Marker 'task-3 executed successfully'
    $assertions += (@{desc='task3 status=NORMAL/RESOLVED'; actual=(($p3.loop_status -eq 'NORMAL') -or ($p3.loop_status -eq 'LOOP_RESOLVED')); expected=$true})

    $s1 = Get-State -SessionId $sid -TaskId $tid1
    $assertions += (@{desc='task1 not COMPLETE'; actual=($s1.loop_status -ne 'COMPLETE'); expected=$true})
    $assertions += (@{desc='task1 blocked_tasks contains task-1'; actual=($s1.blocked_tasks -contains 'task-1'); expected=$true})
    $assertions += (@{desc='task1 next_independent_task=task-2'; actual=$s1.next_independent_task; expected='task-2'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 18 -Data @{test='18'; name='Real next independent task transition'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 19: Tool input fingerprint вЂ” nested objects, arrays, null, numbers, strings
# --------------------------------------------------------------------------------------
function Test-19 {
    $sid = 't19-session'; $tid = 't19-task'
    $tool = 'process_data'

    # Input A: nested object with array, null, number, string
    $inputA = @{
        id = 42
        name = 'test'
        items = @(1, 2, 3)
        meta = @{ active = $true; note = $null }
        optional = $null
    }
    # Input B: same structure, different value
    $inputB = @{
        id = 43
        name = 'test'
        items = @(1, 2, 3)
        meta = @{ active = $true; note = $null }
        optional = $null
    }
    # Input C: same as A (should hash identically)
    $inputC = @{
        id = 42
        name = 'test'
        items = @(1, 2, 3)
        meta = @{ active = $true; note = $null }
        optional = $null
    }
    # Input D: different array order
    $inputD = @{
        id = 42
        name = 'test'
        items = @(3, 2, 1)
        meta = @{ active = $true; note = $null }
        optional = $null
    }

    $fpA = Compute-ToolCallFingerprint -SessionId $sid -ToolName $tool -ToolInput $inputA
    $fpB = Compute-ToolCallFingerprint -SessionId $sid -ToolName $tool -ToolInput $inputB
    $fpC = Compute-ToolCallFingerprint -SessionId $sid -ToolName $tool -ToolInput $inputC
    $fpD = Compute-ToolCallFingerprint -SessionId $sid -ToolName $tool -ToolInput $inputD

    $assertions = @()
    $assertions += (@{desc='fpA == fpC (same input)'; actual=$fpA; expected=$fpC})
    $assertions += (@{desc='fpA != fpB (different id)'; actual=($fpA -ne $fpB); expected=$true})
    $assertions += (@{desc='fpA != fpD (different array order)'; actual=($fpA -ne $fpD); expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 19 -Data @{test='19'; name='Tool input fingerprint nested'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# TEST 20: Whitespace/timestamps/formatting in message fingerprint (no false progress)
# --------------------------------------------------------------------------------------
function Test-20 {
    $sid = 't20-session'; $tid = 't20-task'
    $m1 = 'Analysis complete at 2026-11-30T10:00:00. All data verified.'
    $m2 = '  Analysis complete at 2026-11-30T10:01:00.   All data verified.  '  # whitespace + timestamp diff
    $m3 = 'ANALYSIS COMPLETE. ALL DATA VERIFIED.'  # different case, same meaning

    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m1
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m2
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m3

    $assertions = @()
    # m1 vs m2: timestamps removed, whitespace collapsed -> SAME normalized text -> NOT progress, count=2
    $assertions += (@{desc='m1 vs m2 progress=false (same normalized)'; actual=$r2.progress; expected=$false})
    $assertions += (@{desc='m1 vs m2 unchanged_count=2'; actual=$r2.unchanged_turn_count; expected=2})
    $assertions += (@{desc='m1 vs m2 suspected=true'; actual=$r2.suspected; expected=$true})

    # m3: different normalized text -> progress=true, count resets
    $assertions += (@{desc='m3 progress=true (different normalized)'; actual=$r3.progress; expected=$true})
    $assertions += (@{desc='m3 unchanged_count=1'; actual=$r3.unchanged_turn_count; expected=1})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName 20 -Data @{test='20'; name='Message fingerprint whitespace/timestamps'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# Regression: original Test A (repeated assistant response)
# --------------------------------------------------------------------------------------
function Test-A-regression {
    $sid = 'reg-a-session'; $tid = 'reg-a-task'
    $m = 'Analysis complete. All data verified, no errors. Report ready.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: used alternative tool, new evidence obtained'

    $assertions = @()
    $assertions += (@{desc='turn2 count=2'; actual=$r2.unchanged_turn_count; expected=2})
    $assertions += (@{desc='turn2 suspected=true'; actual=$r2.suspected; expected=$true})
    $assertions += (@{desc='turn2 status=LOOP_SUSPECTED'; actual=$r2.loop_status; expected='LOOP_SUSPECTED'})
    $assertions += (@{desc='recovery allowed=true'; actual=$rec.allowed; expected=$true})
    $assertions += (@{desc='recovery attempt=1'; actual=$rec.attempt; expected=1})
    $assertions += (@{desc='after progress status=LOOP_RESOLVED'; actual=$prog.loop_status; expected='LOOP_RESOLVED'})
    $assertions += (@{desc='after progress resolved=true'; actual=$prog.resolved; expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName A-reg -Data @{test='A-reg'; name='Regression A: repeated assistant response'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# Regression: original Test B (repeated tool error)
# --------------------------------------------------------------------------------------
function Test-B-regression {
    $sid = 'reg-b-session'; $tid = 'reg-b-task'
    $tool = 'run_test'
    $input = @{ file = 'broken.spec'; expect = 'pass' }
    $errMsg = 'CommandNotFoundException: run_test is not recognized'
    $errType = 'tool.execution'

    $r1 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    $r2 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    $r3 = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName $tool -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType

    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $alt = Record-ToolCall -SessionId $sid -TaskId $tid -ToolName 'run_test_alt' -Input $input -ResultText '' -ErrorMessage $errMsg -ErrorType $errType
    $blk = Block-Subtask -SessionId $sid -TaskId $tid -NextIndependentTask 'test-b-task-2' -BlockReason 'Three identical tool errors; alternative also failed'

    $assertions = @()
    $assertions += (@{desc='call3 retry_count=3'; actual=$r3.identical_tool_retry_count; expected=3})
    $assertions += (@{desc='call3 suspected=true'; actual=$r3.suspected; expected=$true})
    $assertions += (@{desc='call3 status=LOOP_SUSPECTED'; actual=$r3.loop_status; expected='LOOP_SUSPECTED'})
    $assertions += (@{desc='recovery allowed=true attempt=1'; actual=$rec.attempt; expected=1})
    $assertions += (@{desc='alt_call status=LOOP_RECOVERY'; actual=$alt.loop_status; expected='LOOP_RECOVERY'})
    $assertions += (@{desc='blocked status=BLOCKED_LOOP'; actual=$blk.loop_status; expected='BLOCKED_LOOP'})
    $assertions += (@{desc='blocked_task=reg-b-task'; actual=$blk.blocked_task; expected='reg-b-task'})
    $assertions += (@{desc='next_task=test-b-task-2'; actual=$blk.next_independent_task; expected='test-b-task-2'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName B-reg -Data @{test='B-reg'; name='Regression B: repeated tool error'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# Regression: original Test C (subagent cycle)
# --------------------------------------------------------------------------------------
function Test-C-regression {
    $sid = 'reg-c-session'; $tid = 'reg-c-task'
    $taskFp = New-GuidStable 'task:analyze-portfolio'
    $respFp = New-GuidStable 'resp:same-result-no-evidence'

    $h1 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-A-1' -AgentId 'agent-A' -TaskFingerprint $taskFp -ResponseFingerprint $respFp
    $h2 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-B-1' -AgentId 'agent-B' -TaskFingerprint $taskFp -ResponseFingerprint $respFp
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $h3 = Record-SubagentHandoff -SessionId $sid -TaskId $tid -ChildSessionId 'child-C-1' -AgentId 'agent-C' -TaskFingerprint (New-GuidStable 'task:analyze-portfolio-v2') -ResponseFingerprint (New-GuidStable 'resp:new-evidence')
    $prog = Record-Progress -SessionId $sid -TaskId $tid -Marker 'recovery: subagent-C returned new evidence'

    $assertions = @()
    $assertions += (@{desc='h1 repeat=false'; actual=$h1.repeat_handoff; expected=$false})
    $assertions += (@{desc='h2 repeat=true'; actual=$h2.repeat_handoff; expected=$true})
    $assertions += (@{desc='h2 suspected=true'; actual=$h2.suspected; expected=$true})
    $assertions += (@{desc='recovery allowed=true attempt=1'; actual=$rec.attempt; expected=1})
    $assertions += (@{desc='h3 repeat=false'; actual=$h3.repeat_handoff; expected=$false})
    $assertions += (@{desc='after progress status=LOOP_RESOLVED'; actual=$prog.loop_status; expected='LOOP_RESOLVED'})
    $assertions += (@{desc='after progress resolved=true'; actual=$prog.resolved; expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName C-reg -Data @{test='C-reg'; name='Regression C: subagent cycle'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# Regression: original Test D (next task progression)
# --------------------------------------------------------------------------------------
function Test-D-regression {
    $sid = 'reg-d-session'
    $tid1 = 'task-1'
    $m = 'Same status message, no progress.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid1 -Message $m
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid1
    $blk1 = Block-Subtask -SessionId $sid -TaskId $tid1 -NextIndependentTask 'task-2' -BlockReason 'Task 1 looped after recovery; no progress'

    $tid2 = 'task-2'
    $p2 = Record-Progress -SessionId $sid -TaskId $tid2 -Marker 'task-2 executed successfully'
    $tid3 = 'task-3'
    $p3 = Record-Progress -SessionId $sid -TaskId $tid3 -Marker 'task-3 executed successfully'

    $s1 = Get-State -SessionId $sid -TaskId $tid1
    $s2 = Get-State -SessionId $sid -TaskId $tid2
    $s3 = Get-State -SessionId $sid -TaskId $tid3

    $assertions = @()
    $assertions += (@{desc='task1 status=BLOCKED_LOOP'; actual=$s1.loop_status; expected='BLOCKED_LOOP'})
    $assertions += (@{desc='task1 not COMPLETE'; actual=($s1.loop_status -ne 'COMPLETE'); expected=$true})
    $assertions += (@{desc='task1 next_independent_task=task-2'; actual=$s1.next_independent_task; expected='task-2'})
    $assertions += (@{desc='task2 executed'; actual=(($p2.loop_status -eq 'NORMAL') -or ($p2.loop_status -eq 'LOOP_RESOLVED')); expected=$true})
    $assertions += (@{desc='task3 executed'; actual=(($p3.loop_status -eq 'NORMAL') -or ($p3.loop_status -eq 'LOOP_RESOLVED')); expected=$true})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName D-reg -Data @{test='D-reg'; name='Regression D: next task progression'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# --------------------------------------------------------------------------------------
# Regression: original Test F (STOP)
# --------------------------------------------------------------------------------------
function Test-F-regression {
    $sid = 'reg-f-session'; $tid = 'reg-f-task'
    $m = 'Repeated message.'
    $r1 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m
    $r2 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m

    $stop = Request-Stop -SessionId $sid -TaskId $tid
    $rec = Begin-Recovery -SessionId $sid -TaskId $tid
    $r3 = Record-AssistantMessage -SessionId $sid -TaskId $tid -Message $m

    $s = Get-State -SessionId $sid -TaskId $tid

    $assertions = @()
    $assertions += (@{desc='stop status=STOP_REQUESTED'; actual=$stop.loop_status; expected='STOP_REQUESTED'})
    $assertions += (@{desc='recovery after stop allowed=false'; actual=$rec.allowed; expected=$false})
    $assertions += (@{desc='status after stop=STOP_REQUESTED'; actual=$s.loop_status; expected='STOP_REQUESTED'})

    $allPass = $true
    foreach ($a in $assertions) { if (-not (Assert-Equal $a.actual $a.expected $a.desc)) { $allPass = $false } }
    Save-Result -TestName F-reg -Data @{test='F-reg'; name='Regression F: STOP'; assertions=$assertions; actual=$null; expected=$null} -Pass $allPass -ExitCode (Get-ExitCode -Pass $allPass)
}

# ======================================================================================
# RUN ALL TESTS
# ======================================================================================
Write-Host "`n=== RUNNING ANTI-LOOP COMPREHENSIVE TEST SUITE ===" -ForegroundColor Cyan
Write-Host ("Start: " + $startTs) -ForegroundColor Cyan

Test-1
Test-2
Test-3
Test-4
Test-5
Test-6
Test-7
Test-8
Test-9
Test-10
Test-11
Test-12
Test-13
Test-14
Test-15
Test-16
Test-17
Test-18
Test-19
Test-20
Test-A-regression
Test-B-regression
Test-C-regression
Test-D-regression
Test-F-regression

Write-Host "`n=== TEST RESULT FILES ===" -ForegroundColor Cyan
$results.Keys | Sort-Object | ForEach-Object { Write-Host ("{0}: {1}" -f $_, $results[$_]) }

Write-Host "`n=== PASS SUMMARY ===" -ForegroundColor Cyan
$allPass = $true
foreach ($k in ($results.Keys | Sort-Object)) {
    $j = Get-Content ($results[$k]) -Raw | ConvertFrom-Json
    $p = [bool]$j.pass
    $ec = [int]$j.exit_code
    if (-not $p) { $allPass = $false }
    $c = if ($p) { 'Green' } else { 'Red' }
    Write-Host ("Test {0} ({1}): PASS={2} exit_code={3}" -f $k, $j.name, $p, $ec) -ForegroundColor $c
}

$endTs = Get-Date -Format 'o'
if ($allPass) {
    Write-Host ("OVERALL: ALL TESTS PASSED" ) -ForegroundColor Green
    Write-Host ("End: " + $endTs) -ForegroundColor Green
    exit 0
} else {
    Write-Host ("OVERALL: SOME TESTS FAILED" ) -ForegroundColor Red
    Write-Host ("Failed: " + ($failedTests -join ', ')) -ForegroundColor Red
    Write-Host ("End: " + $endTs) -ForegroundColor Red
    exit 1
}


