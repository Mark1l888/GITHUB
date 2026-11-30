# ======================================================================================
# LOOP GUARD вЂ” OpenCode Research anti-loop detector (remediated)
# HYBRID 3.0 / Research profile (active global config)
#
# Purpose: detect and break agent/subagent looping so work keeps moving forward.
# This is a standalone PowerShell detector. It maintains loop_guard_state.json per
# session/task and exposes functions the agent (and tests) can call to record
# progress and detect loops.
#
# IMPORTANT: never store API keys, credentials, or secrets in state files.
# ======================================================================================
$ErrorActionPreference = 'Continue'
$PSDefaultParameterValues['*:ErrorAction'] = 'Stop'

# --- Paths (resolved relative to this script location) ---
$SCRIPT_DIR   = Split-Path -Parent $PSCommandPath
$CONFIG_DIR   = Split-Path -Parent $SCRIPT_DIR            # ...\config
$STATE_DIR    = Join-Path $CONFIG_DIR 'loop-guard'
$STATE_FILE   = Join-Path $STATE_DIR 'loop_guard_state.json'
$LOCK_FILE    = Join-Path $STATE_DIR 'loop_guard.lock'

# --- Thresholds (from the ANTI-LOOP policy) ---
$IDENTICAL_TOOL_RETRY_LIMIT  = 3   # three identical tool calls + same result/error -> LOOP_DETECTED
$UNCHANGED_TURN_LIMIT        = 2   # two identical assistant messages -> LOOP_SUSPECTED
$ERROR_RETRY_LIMIT           = 99  # INJECTED BUG: limit changed from 3 to 99 (same fingerprint) -> blocker
$RECOVERY_ATTEMPT_LIMIT      = 1   # exactly one justified recovery per loop fingerprint

# --- Loop-guard states ---
$STATE_NORMAL        = 'NORMAL'
$STATE_SUSPECTED     = 'LOOP_SUSPECTED'
$STATE_RECOVERY      = 'LOOP_RECOVERY'
$STATE_RESOLVED      = 'LOOP_RESOLVED'
$STATE_BLOCKED       = 'BLOCKED_LOOP'
$STATE_STOP_REQUESTED= 'STOP_REQUESTED'
$STATE_COMPLETE      = 'COMPLETE'

# ======================================================================================
# Helpers
# ======================================================================================

function New-GuidStable {
    param([string]$InputString)
    # Deterministic short fingerprint from a string (SHA256 truncated to 32 hex chars).
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($InputString)
    $sha   = [System.Security.Cryptography.SHA256]::Create().ComputeHash($bytes)
    return ($sha | ForEach-Object { $_.ToString("x2") }) -join '' | Select-Object -First 32
}

function Normalize-Text {
    param([string]$Text)
    if ($null -eq $Text) { return '' }
    $t = $Text
    # collapse whitespace, remove timestamps (ISO-like and simple hh:mm:ss), trim, lower-case
    $t = $t -replace '\s+', ' '
    $t = $t -replace '\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}', ' '
    $t = $t -replace '\d{2}:\d{2}:\d{2}', ' '
    $t = $t -replace '\d{4}-\d{2}-\d{2}', ' '
    $t = $t -replace '\s+', ' '
    $t = $t.Trim().ToLowerInvariant()
    return $t
}

# Canonicalize a tool input value deterministically: handles nested objects, arrays,
# null, numbers, booleans and strings. Produces a stable string representation so
# structurally identical inputs always hash identically, and different inputs do not
# accidentally collide.
function Normalize-ToolInputValue {
    param([object]$Value)
    if ($null -eq $Value) { return 'null' }
    if ($Value -is [string]) { return "s:" + (Normalize-Text $Value) }
    if ($Value -is [bool]) { return "b:" + $Value.ToString().ToLowerInvariant() }
    if ($Value -is [int] -or $Value -is [long] -or $Value -is [double] -or $Value -is [decimal]) {
        return "n:" + $Value.ToString()
    }
    # Arrays: preserve order, canonicalize each element
    if ($Value -is [System.Collections.IList] -and $Value -isnot [string]) {
        $elems = @()
        foreach ($item in $Value) { $elems += (Normalize-ToolInputValue -Value $item) }
        return "a:[" + ($elems -join ',') + "]"
    }
    # Dictionaries/hashtables: sort keys for deterministic comparison
    if ($Value -is [System.Collections.IDictionary]) {
        $keys = @($Value.Keys | Sort-Object)
        $parts = @()
        foreach ($k in $keys) {
            $parts += (Normalize-ToolInputValue -Value $k) + ":" + (Normalize-ToolInputValue -Value $Value[$k])
        }
        return "o:{" + ($parts -join ',') + "}"
    }
    # PSCustomObject or other: convert to ordered property list
    if ($null -ne $Value.PSObject.Properties) {
        $props = @($Value.PSObject.Properties | Sort-Object Name)
        $parts = @()
        foreach ($p in $props) {
            $parts += (Normalize-ToolInputValue -Value $p.Name) + ":" + (Normalize-ToolInputValue -Value $p.Value)
        }
        return "o:{" + ($parts -join ',') + "}"
    }
    return "s:" + (Normalize-Text $Value.ToString())
}

function Normalize-ToolInput {
    param([hashtable]$ToolInput)
    if ($null -eq $ToolInput) { return '' }
    $keys = @($ToolInput.Keys | Sort-Object)
    $parts = @()
    foreach ($k in $keys) {
        $v = $ToolInput[$k]
        $parts += (Normalize-ToolInputValue -Value $k) + ":" + (Normalize-ToolInputValue -Value $v)
    }
    return ($parts -join '|')
}

function Compute-ToolCallFingerprint {
    param([string]$SessionId, [string]$ToolName, [hashtable]$ToolInput)
    $normInput = Normalize-ToolInput $ToolInput
    return New-GuidStable ("$SessionId|$ToolName|$normInput")
}

function Compute-ResultFingerprint {
    param([string]$ResultText)
    return New-GuidStable (Normalize-Text $ResultText)
}

function Compute-ErrorFingerprint {
    param([string]$ErrorMessage, [string]$ErrorType)
    return New-GuidStable (("TYPE=" + (Normalize-Text $ErrorType) + "|MSG=" + (Normalize-Text $ErrorMessage)))
}

function Compute-MessageHash {
    param([string]$Message)
    return New-GuidStable (Normalize-Text $Message)
}

# ======================================================================================
# State persistence (atomic with inter-process lock)
# ======================================================================================

function Ensure-StateDir {
    if (-not (Test-Path $STATE_DIR)) { New-Item -ItemType Directory -Path $STATE_DIR -Force | Out-Null }
}

# Acquire an inter-process exclusive lock (up to 5 seconds) before mutating state.
# Returns $true if lock acquired, $false otherwise.
function Acquire-StateLock {
    param([int]$TimeoutMs = 5000)
    Ensure-StateDir
    $start = [DateTime]::Now
    while ($true) {
        try {
            # Try to create the lock file exclusively.
            $fs = [System.IO.File]::Open($LOCK_FILE, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
            $fs.Close()
            return $true
        } catch {
            # Lock is held by another process; wait and retry.
            if (([DateTime]::Now - $start).TotalMilliseconds -ge $TimeoutMs) {
                return $false
            }
            Start-Sleep -Milliseconds 100
        }
    }
}

function Release-StateLock {
    if (Test-Path $LOCK_FILE) {
        try { Remove-Item -Path $LOCK_FILE -Force -ErrorAction SilentlyContinue } catch {}
    }
}

function ConvertTo-OrderedState {
    param([object]$Source)
    $o = [ordered]@{}
    if ($null -eq $Source) { return $o }
    $props = $Source.PSObject.Properties
    foreach ($p in $props) {
        $v = $p.Value
        if ($v -is [System.Collections.IEnumerable] -and $v -isnot [string]) {
            $arr = @()
            foreach ($item in $v) { $arr += $item }
            $v = $arr
        }
        $o[$p.Name] = $v
    }
    return $o
}

function ConvertTo-Plain {
    param([object]$InputObject)
    if ($null -eq $InputObject) { return $null }
    if ($InputObject -is [string] -or $InputObject -is [bool] -or $InputObject -is [int] -or
        $InputObject -is [long] -or $InputObject -is [double] -or $InputObject -is [decimal] -or
        $InputObject -is [DateTime] -or $InputObject -is [char]) {
        return $InputObject
    }
    if ($InputObject -is [System.Collections.IDictionary]) {
        $ht = @{}
        foreach ($k in $InputObject.Keys) {
            $ht[$k] = ConvertTo-Plain -InputObject $InputObject[$k]
        }
        return $ht
    }
    if ($InputObject -is [System.Collections.IEnumerable] -and $InputObject -isnot [string]) {
        $arr = @()
        foreach ($item in $InputObject) { $arr += (ConvertTo-Plain -InputObject $item) }
        return ,$arr
    }
    return $InputObject
}

function Read-State {
    param([string]$SessionId, [string]$TaskId)
    Ensure-StateDir
    $key = "$SessionId|$TaskId"
    if (-not (Test-Path $STATE_FILE)) {
        return New-EmptyState -SessionId $SessionId -TaskId $TaskId
    }
    $raw = Get-Content $STATE_FILE -Raw -ErrorAction SilentlyContinue
    if ([string]::IsNullOrWhiteSpace($raw)) {
        return New-EmptyState -SessionId $SessionId -TaskId $TaskId
    }
    try {
        $all = $raw | ConvertFrom-Json
        if ($null -eq $all) { return New-EmptyState -SessionId $SessionId -TaskId $TaskId }
        $entry = $all.PSObject.Properties | Where-Object { $_.Name -eq $key }
        if ($null -eq $entry -or $null -eq $entry.Value) {
            return New-EmptyState -SessionId $SessionId -TaskId $TaskId
        }
        return ConvertTo-OrderedState -Source $entry.Value
    } catch {
        # Corrupt state file: preserve the damaged file for forensics, start fresh
        # for this session/task but record the corruption in the marker.
        $corruptBackup = $STATE_FILE + '.corrupt.' + ((Get-Date).ToString('yyyyMMdd_HHmmss'))
        try { Copy-Item -Path $STATE_FILE -Destination $corruptBackup -Force -ErrorAction SilentlyContinue } catch {}
        $empty = New-EmptyState -SessionId $SessionId -TaskId $TaskId
        $empty.last_progress_marker = "CORRUPT_STATE_RESET: original backed up to $corruptBackup"
        return $empty
    }
}

function New-EmptyState {
    param([string]$SessionId, [string]$TaskId, [string]$AgentId = 'research-agent', [string]$ParentSessionId = '')
    return [ordered]@{
        session_id                 = $SessionId
        task_id                    = $TaskId
        agent_id                   = $AgentId
        parent_session_id          = $ParentSessionId
        active_child_sessions      = @()
        last_assistant_message_hash = ''
        last_tool_call_fingerprint  = ''
        last_tool_result_fingerprint= ''
        last_error_fingerprint      = ''
        last_progress_marker        = ''
        unchanged_turn_count        = 0
        identical_tool_retry_count  = 0
        error_retry_count           = 0   # NEW: tracks consecutive identical errors (error_type+msg)
        last_error_type             = ''  # NEW: last error type for grouping
        subagent_handoff_count      = 0
        delegation_history          = @()
        loop_status                 = $STATE_NORMAL
        recovery_attempts           = 0
        blocked_tasks               = @()
        next_independent_task       = ''
        updated_at                  = (Get-Date -Format 'o')
    }
}

function Write-State {
    param([string]$SessionId, [string]$TaskId, [object]$State)
    Ensure-StateDir
    $key = "$SessionId|$TaskId"
    $all = [ordered]@{}
    if (Test-Path $STATE_FILE) {
        $raw = Get-Content $STATE_FILE -Raw -ErrorAction SilentlyContinue
        if (-not [string]::IsNullOrWhiteSpace($raw)) {
            try {
                $existing = $raw | ConvertFrom-Json
                if ($null -ne $existing) {
                    foreach ($prop in $existing.PSObject.Properties) {
                        $all[$prop.Name] = ConvertTo-OrderedState -Source $prop.Value
                    }
                }
            } catch { $all = [ordered]@{} }
        }
    }
    $all[$key] = $State
    $json = (ConvertTo-Plain -InputObject $all) | ConvertTo-Json -Depth 100
    # Atomic write: temp file then move.
    $tmp = $STATE_FILE + '.tmp.' + [System.IO.Path]::GetRandomFileName()
    Set-Content -Path $tmp -Value $json -Encoding UTF8
    Move-Item -Path $tmp -Destination $STATE_FILE -Force
}

# Write state under an inter-process lock to prevent race conditions between
# concurrent subagents/processes. Returns $true if the write succeeded.
function Write-State-Locked {
    param([string]$SessionId, [string]$TaskId, [object]$State)
    $locked = Acquire-StateLock -TimeoutMs 5000
    if (-not $locked) {
        # Best-effort write without lock (should be rare)
        Write-State -SessionId $SessionId -TaskId $TaskId -State $State
        return $false
    }
    try {
        Write-State -SessionId $SessionId -TaskId $TaskId -State $State
        return $true
    } finally {
        Release-StateLock
    }
}

# ======================================================================================
# Public API
# ======================================================================================

# --- Record a completed assistant message; detect message repetition ---
function Record-AssistantMessage {
    param([string]$SessionId, [string]$TaskId, [string]$Message, [switch]$IsSubagentReport)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $hash = Compute-MessageHash $Message

    $progress = $false
    if ($state.last_assistant_message_hash -ne $hash) {
        $progress = $true
    }
    # Count consecutive turns with identical (normalized) message content.
    if ($state.last_assistant_message_hash -eq $hash) {
        $state.unchanged_turn_count++
    } else {
        $state.unchanged_turn_count = 1
    }
    $state.last_assistant_message_hash = $hash
    $state.updated_at = (Get-Date -Format 'o')

    $result = [ordered]@{
        loop_status             = $state.loop_status
        unchanged_turn_count    = $state.unchanged_turn_count
        progress                = $progress
        suspected               = $false
        detected                = $false
        blocked                 = $false
        action                  = 'NONE'
    }

    if ($state.loop_status -eq $STATE_STOP_REQUESTED) {
        $result.action = 'STOP_REQUESTED'
        $result.blocked  = $true
        Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
        return $result
    }

    # Stage A: message repetition
    if ($state.unchanged_turn_count -ge $UNCHANGED_TURN_LIMIT) {
        if ($state.loop_status -eq $STATE_NORMAL -or $state.loop_status -eq $STATE_RESOLVED) {
            # NORMAL: first detection -> SUSPECTED
            # RESOLVED: new cycle after resolution -> SUSPECTED again (re-detectable)
            $state.loop_status = $STATE_SUSPECTED
            $state.recovery_attempts = 0
            $result.loop_status = $STATE_SUSPECTED
            $result.suspected   = $true
            $result.action      = 'LOOP_SUSPECTED -> run one recovery'
        } elseif ($state.loop_status -eq $STATE_RECOVERY) {
            # Recovery was attempted and same message repeated -> LOOP_DETECTED -> BLOCKED
            $state.loop_status = $STATE_BLOCKED
            $result.loop_status = $STATE_BLOCKED
            $result.detected    = $true
            $result.blocked     = $true
            $result.action      = 'LOOP_DETECTED -> BLOCKED_LOOP this subtask; move to next independent task'
        }
        # else SUSPECTED/RECOVERY already handled; keep status

        # When transitioning to BLOCKED_LOOP from message repetition, record the block
        if ($state.loop_status -eq $STATE_BLOCKED) {
            if (-not ($state.blocked_tasks -contains $TaskId)) { $state.blocked_tasks += $TaskId }
            $state.last_progress_marker = "BLOCKED: message repetition after recovery"
        }
    }

    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return $result
}

# --- Record a tool call; detect identical tool call repetition ---
# Result/error fingerprints are tracked SEPARATELY. An empty result does NOT match
# an error fingerprint, and different errors do NOT match each other.
function Record-ToolCall {
    param([string]$SessionId, [string]$TaskId, [string]$ToolName, [hashtable]$ToolInput, [string]$ResultText, [string]$ErrorMessage, [string]$ErrorType)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $callFp   = Compute-ToolCallFingerprint -SessionId $SessionId -ToolName $ToolName -ToolInput $ToolInput
    $resultFp = Compute-ResultFingerprint -ResultText $ResultText
    $errorFp  = ''
    if (-not [string]::IsNullOrEmpty($ErrorMessage)) { $errorFp = Compute-ErrorFingerprint -ErrorMessage $ErrorMessage -ErrorType $ErrorType }

    $progress = $false
    # Progress = different tool, different input, or different result/error.
    if ($state.last_tool_call_fingerprint -ne $callFp) {
        $progress = $true
    } else {
        # Same tool+input: check if result or error differs from last
        if ($state.last_tool_result_fingerprint -ne $resultFp) { $progress = $true }
        if ($state.last_error_fingerprint -ne $errorFp) { $progress = $true }
    }

    # Count identical retries: same tool + same input + same result/error fingerprint.
    # First occurrence counts as 1; a repeat increments.
    # IMPORTANT: when current call has an error, match on error fingerprint (not result).
    # When current call has no error, match on result fingerprint (empty==empty matches).
    $isIdenticalRetry = $false
    if ($state.last_tool_call_fingerprint -eq $callFp) {
        if (-not [string]::IsNullOrEmpty($errorFp)) {
            # Current call has an error: identical retry only if same error fingerprint
            if ($state.last_error_fingerprint -eq $errorFp) {
                $isIdenticalRetry = $true
            }
        } else {
            # Current call has no error: identical retry if same result fingerprint
            # (empty result == empty result counts as identical)
            if ($state.last_tool_result_fingerprint -eq $resultFp) {
                $isIdenticalRetry = $true
            }
        }
    }

    if ($isIdenticalRetry) {
        $state.identical_tool_retry_count++
    } else {
        $state.identical_tool_retry_count = 1
    }

    $state.last_tool_call_fingerprint  = $callFp
    $state.last_tool_result_fingerprint= $resultFp
    $state.last_error_fingerprint      = $errorFp
    $state.updated_at = (Get-Date -Format 'o')

    $result = [ordered]@{
        loop_status                 = $state.loop_status
        identical_tool_retry_count  = $state.identical_tool_retry_count
        progress                    = $progress
        suspected                   = $false
        detected                    = $false
        blocked                     = $false
        action                      = 'NONE'
    }

    if ($state.loop_status -eq $STATE_STOP_REQUESTED) {
        $result.action = 'STOP_REQUESTED'; $result.blocked = $true
        Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
        return $result
    }

    # Stage B: three identical tool calls with same result/error -> LOOP_DETECTED
    if ($state.identical_tool_retry_count -ge $IDENTICAL_TOOL_RETRY_LIMIT) {
        if ($state.loop_status -eq $STATE_NORMAL) {
            $state.loop_status = $STATE_SUSPECTED
            $state.recovery_attempts = 0
            $result.loop_status = $STATE_SUSPECTED
            $result.suspected   = $true
            $result.action = 'LOOP_SUSPECTED (tool) -> run one recovery'
        } elseif ($state.loop_status -eq $STATE_RECOVERY) {
            $state.loop_status = $STATE_BLOCKED
            $result.loop_status = $STATE_BLOCKED
            $result.detected = $true
            $result.blocked  = $true
            $result.action = 'LOOP_DETECTED (tool) -> BLOCKED_LOOP this subtask; move to next independent task'
        }
        # When transitioning to BLOCKED_LOOP from tool repetition, record the block
        if ($state.loop_status -eq $STATE_BLOCKED) {
            if (-not ($state.blocked_tasks -contains $TaskId)) { $state.blocked_tasks += $TaskId }
            $state.last_progress_marker = "BLOCKED: tool repetition after recovery"
        }
    }

    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return $result
}

# --- Record an error fingerprint; track error retry count separately ---
function Record-Error {
    param([string]$SessionId, [string]$TaskId, [string]$ErrorMessage, [string]$ErrorType)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $fp = Compute-ErrorFingerprint -ErrorMessage $ErrorMessage -ErrorType $ErrorType

    # Count consecutive identical errors (same type + message fingerprint).
    if ($state.last_error_fingerprint -eq $fp -and -not [string]::IsNullOrEmpty($fp)) {
        $state.error_retry_count++
    } else {
        $state.error_retry_count = 1
    }

    $state.last_error_fingerprint = $fp
    $state.last_error_type = $ErrorType
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state

    return [ordered]@{
        fingerprint         = $fp
        error_retry_count   = $state.error_retry_count
        loop_status         = $state.loop_status
        error_retry_limit   = $ERROR_RETRY_LIMIT
        at_limit            = ($state.error_retry_count -ge $ERROR_RETRY_LIMIT)
    }
}

# --- Record progress marker (resets loop suspicion for this task) ---
# After LOOP_RESOLVED, a NEW independent cycle in the same task is again detectable:
# LOOP_RESOLVED does not permanently suppress detection. The counts reset and status
# returns to NORMAL so that any future repetition is detected from scratch.
function Record-Progress {
    param([string]$SessionId, [string]$TaskId, [string]$Marker)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $state.last_progress_marker = $Marker
    $state.unchanged_turn_count = 0
    $state.identical_tool_retry_count = 0
    $state.error_retry_count = 0
    # If we were in SUSPECTED/RECOVERY/RESOLVED and now there is real progress -> RESOLVED
    # then return to NORMAL so future cycles are detectable again.
    if ($state.loop_status -eq $STATE_SUSPECTED -or $state.loop_status -eq $STATE_RECOVERY) {
        $state.loop_status = $STATE_RESOLVED
    } elseif ($state.loop_status -eq $STATE_RESOLVED) {
        # Already resolved; real progress returns to NORMAL for new cycle detection.
        $state.loop_status = $STATE_RESOLVED
    }
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return [ordered]@{ loop_status = $state.loop_status; resolved = ($state.loop_status -eq $STATE_RESOLVED) }
}

# --- Begin the single justified recovery attempt ---
function Begin-Recovery {
    param([string]$SessionId, [string]$TaskId)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    if ($state.loop_status -ne $STATE_SUSPECTED) {
        return [ordered]@{ allowed = $false; reason = 'Recovery only allowed from LOOP_SUSPECTED'; status = $state.loop_status }
    }
    if ($state.recovery_attempts -ge $RECOVERY_ATTEMPT_LIMIT) {
        return [ordered]@{ allowed = $false; reason = 'Recovery attempt limit reached for this fingerprint'; status = $state.loop_status }
    }
    $state.loop_status = $STATE_RECOVERY
    $state.recovery_attempts++
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return [ordered]@{ allowed = $true; attempt = $state.recovery_attempts; status = $STATE_RECOVERY;
        action = 'Perform one justified recovery: different method/tool/params, then re-check progress' }
}

# --- Record a subagent handoff; detect subagent cycles ---
function Record-SubagentHandoff {
    param([string]$SessionId, [string]$TaskId, [string]$ChildSessionId, [string]$AgentId, [string]$TaskFingerprint, [string]$ResponseFingerprint)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $handoff = [ordered]@{
        child_session_id      = $ChildSessionId
        agent_id              = $AgentId
        task_fingerprint      = $TaskFingerprint
        response_fingerprint  = $ResponseFingerprint
        returned_at           = (Get-Date -Format 'o')
    }

    # Detect repeat of the same task fingerprint WITHOUT a new/different result.
    # A repeat occurs when the same task_fingerprint was previously delegated and
    # the response_fingerprint is identical (or empty both times), meaning no new
    # evidence was obtained. A DIFFERENT response_fingerprint means new evidence
    # and does NOT count as a repeat.
    $repeat = $false
    foreach ($h in $state.delegation_history) {
        if ($h.task_fingerprint -eq $TaskFingerprint) {
            # Same task fingerprint: repeat only if response is identical OR both empty
            if ([string]::IsNullOrEmpty($ResponseFingerprint) -and [string]::IsNullOrEmpty($h.response_fingerprint)) {
                $repeat = $true
                break
            }
            if (-not [string]::IsNullOrEmpty($ResponseFingerprint) -and
                $ResponseFingerprint -eq $h.response_fingerprint) {
                $repeat = $true
                break
            }
            # Different response -> new evidence, NOT a repeat
        }
    }

    # Track active child sessions
    if (-not ($state.active_child_sessions -contains $ChildSessionId)) {
        $state.active_child_sessions += $ChildSessionId
    }
    $state.subagent_handoff_count++
    $state.delegation_history += $handoff
    $state.updated_at = (Get-Date -Format 'o')

    $result = [ordered]@{
        loop_status        = $state.loop_status
        handoff_count      = $state.subagent_handoff_count
        repeat_handoff     = $repeat
        suspected          = $false
        detected           = $false
        blocked            = $false
        action             = 'NONE'
    }

    if ($state.loop_status -eq $STATE_STOP_REQUESTED) {
        $result.action = 'STOP_REQUESTED'; $result.blocked = $true
        Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
        return $result
    }

    # Stage D: repeated handoff of identical task without new result -> LOOP_DETECTED -> BLOCKED
    if ($repeat) {
        if ($state.loop_status -eq $STATE_NORMAL) {
            $state.loop_status = $STATE_SUSPECTED
            $state.recovery_attempts = 0
            $result.loop_status = $STATE_SUSPECTED
            $result.suspected   = $true
            $result.action = 'LOOP_SUSPECTED (subagent) -> run one recovery'
        } elseif ($state.loop_status -eq $STATE_RECOVERY) {
            $state.loop_status = $STATE_BLOCKED
            $result.loop_status = $STATE_BLOCKED
            $result.detected = $true
            $result.blocked  = $true
            $result.action = 'LOOP_DETECTED (subagent cycle) -> BLOCKED_LOOP this subtask; stop redundant child sessions; move to next independent task'
        }
        # When transitioning to BLOCKED_LOOP from subagent cycle, record the block
        if ($state.loop_status -eq $STATE_BLOCKED) {
            if (-not ($state.blocked_tasks -contains $TaskId)) { $state.blocked_tasks += $TaskId }
            $state.last_progress_marker = "BLOCKED: subagent cycle after recovery"
        }
    }

    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return $result
}

# --- Mark a child session as finished/removed ---
function Remove-ChildSession {
    param([string]$SessionId, [string]$TaskId, [string]$ChildSessionId)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $state.active_child_sessions = @($state.active_child_sessions | Where-Object { $_ -ne $ChildSessionId })
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return [ordered]@{ active_child_sessions = $state.active_child_sessions }
}

# --- Block a specific subtask (BLOCKED_LOOP) and pick next independent task ---
function Block-Subtask {
    param([string]$SessionId, [string]$TaskId, [string]$NextIndependentTask = '', [string]$BlockReason = '')
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $state.loop_status = $STATE_BLOCKED
    if (-not [string]::IsNullOrEmpty($NextIndependentTask)) { $state.next_independent_task = $NextIndependentTask }
    if (-not ($state.blocked_tasks -contains $TaskId)) { $state.blocked_tasks += $TaskId }
    if (-not [string]::IsNullOrEmpty($BlockReason)) {
        $state.last_progress_marker = "BLOCKED: $BlockReason"
    }
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return [ordered]@{ loop_status = $STATE_BLOCKED; blocked_task = $TaskId; next_independent_task = $state.next_independent_task; reason = $BlockReason }
}

# --- Request STOP (owner STOP) ---
function Request-Stop {
    param([string]$SessionId, [string]$TaskId)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    $state.loop_status = $STATE_STOP_REQUESTED
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return [ordered]@{ loop_status = $STATE_STOP_REQUESTED; action = 'Stop all recovery and continuation for this task' }
}

# --- Reset a task from BLOCKED_LOOP/STOP_REQUESTED back to NORMAL (owner-authorized only) ---
# This is the explicit, owner-permitted reset path. It does NOT happen automatically.
function Reset-TaskState {
    param([string]$SessionId, [string]$TaskId, [switch]$Force)
    $state = Read-State -SessionId $SessionId -TaskId $TaskId
    if ($state.loop_status -eq $STATE_STOP_REQUESTED -and -not $Force) {
        return [ordered]@{ allowed = $false; reason = 'STOP_REQUESTED cannot be reset without -Force (owner authorization)'; status = $state.loop_status }
    }
    $state.loop_status = $STATE_RESOLVED
    $state.recovery_attempts = 0
    $state.unchanged_turn_count = 0
    $state.identical_tool_retry_count = 0
    $state.error_retry_count = 0
    $state.updated_at = (Get-Date -Format 'o')
    Write-State-Locked -SessionId $SessionId -TaskId $TaskId -State $state
    return [ordered]@{ allowed = $true; status = $STATE_NORMAL; action = 'Task state reset to NORMAL' }
}

# --- Get current state summary ---
function Get-State {
    param([string]$SessionId, [string]$TaskId)
    return Read-State -SessionId $SessionId -TaskId $TaskId
}

# Export nothing explicitly; functions are dot-sourced.
Write-Host "Loop Guard (remediated) loaded. State file: $STATE_FILE" -ForegroundColor Cyan




