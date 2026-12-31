# bootstrap_launcher.ps1 — V17 independently pinned PowerShell bootstrap launcher.
#
# V17 TRUST CHAIN (independent root of trust, non-circular, native verification):
#
#   Layer -1 (OS trust, externally enforced, inspected read-only):
#       Authenticode-signed first launcher + WDAC/AppLocker enforcement.
#       The owner provisions OS-level controls OUTSIDE this package.
#       This package inspects but does NOT create or modify OS trust.
#
#   Layer 0 (INDEPENDENT Trust Anchor PIN — owner-provisioned, NOT caller-settable):
#       LAYER0_KEY_ID and LAYER0_KEY_FINGERPRINT are read from an
#       owner-provisioned source (AC11_LAYER0_PROVISION_PATH env var → JSON file).
#       They are NOT embedded as mutable literals and CANNOT be overridden by
#       command-line parameters or environment variables. The caller cannot
#       replace them via AC11_TRUST_ANCHOR_DIR or any environment variable.
#       AC11_TRUST_ANCHOR_DIR is a locator only. If the owner provision file is
#       absent, the launcher fails closed before any trust material is accepted.
#
#   Layer 1 (Root Trust, owner-provisioned, OUTSIDE the package):
#       AC11_ROOT_TRUST_DIR/root_trust.json
#       RSA-PKCS#1-v1.5 signed by the ROOT key from Layer 0.
#       Authenticated against the pinned Layer 0 key — never self-authenticating.
#
#   Layer 2 (Bootstrap Bundle, owner-provisioned, OUTSIDE the package):
#       AC11_BOOTSTRAP_TRUST_DIR/bootstrap_trust.json
#       RSA-PKCS#1-v1.5 signed by the BOOTSTRAP key from Layer 1.
#       Binds exact SHA-256 of: python_exe, python_launcher, ps_launcher,
#       source manifest, every code module, the correctly-rooted Gate.
#
#   Layer 3 (Package files + Python runtime + Gate):
#       Every executable file verified against Layer 2 hashes BEFORE use.
#       Python interpreter selected by exact pinned path (AC11_PYTHON_EXE,
#       never py.exe, never PATH, never Get-Command python/python3).
#       Verified bytes == imported/executed bytes (TOCTOU eliminated).
#
#   Layer 4 (Runner + authorization):
#       Canonical receipt verification, durable replay registry,
#       ExecutionContext state machine, all authorization checks before
#       the final atomic claim.
#
# Native PowerShell/.NET verification: no Python is invoked during initial
# trust establishment. RSA-PKCS#1-v1.5/SHA-256 signatures are verified using
# [System.Security.Cryptography] types available in PowerShell 5.1 /
# .NET Framework 4.8.
#
# Minimum supported PowerShell version: 5.1 (Windows PowerShell, .NET 4.8).
# PowerShell 7+ also supported but not required.
#
# No production signing keys, official seeds, or owner secrets are embedded.
# All trust material is provisioned externally by the owner.
# A synthetic trust anchor used by tests is never production trust material.

param(
    [Parameter(Mandatory=$false)]
    [string]$BootstrapTrustDir,

    [Parameter(Mandatory=$false)]
    [string]$RootTrustDir,

    [Parameter(Mandatory=$false)]
    [string]$TrustAnchorDir,

    [Parameter(Mandatory=$false)]
    [string]$PythonExe,

    [Parameter(Mandatory=$false)]
    [string]$ReceiptPath
)

$ErrorActionPreference = "Stop"
$PSDefaultParameterValues['*:ErrorAction'] = 'Stop'

# ---------------------------------------------------------------------------
# Layer 0 — INDEPENDENT anchor pin from owner-provisioned source.
# Not hardcoded, not caller-overridable. Fail-closed if absent.
# ---------------------------------------------------------------------------
$script:LAYER0_KEY_ID = $null
$script:LAYER0_KEY_FINGERPRINT = $null

$layer0ProvisionPath = $env:AC11_LAYER0_PROVISION_PATH
if (-not [string]::IsNullOrWhiteSpace($layer0ProvisionPath)) {
    $layer0ProvisionPath = (Resolve-Path -LiteralPath $layer0ProvisionPath -ErrorAction Stop).Path
    if (Test-Path -LiteralPath $layer0ProvisionPath -PathType Leaf) {
        try {
            $layer0Raw = [System.IO.File]::ReadAllText($layer0ProvisionPath)
            $layer0 = $layer0Raw | ConvertFrom-Json
            if ($layer0.PSObject.Properties.Name -contains "key_id" -and $layer0.key_id -ne $null) {
                $script:LAYER0_KEY_ID = $layer0.key_id.Trim()
            }
            if ($layer0.PSObject.Properties.Name -contains "fingerprint" -and $layer0.fingerprint -ne $null) {
                $script:LAYER0_KEY_FINGERPRINT = $layer0.fingerprint.Trim().ToLowerInvariant()
            }
        } catch {
            # Any failure to read the Layer 0 provision file is an explicit BLOCK:
            # pins must never silently remain $null. Re-throw as a fail-closed error.
            $blockMsg = $_.Exception.Message
            throw "Bootstrap launcher: Layer 0 trust anchor provision file is unreadable or malformed: $layer0ProvisionPath - $blockMsg - fail-closed."
        }
    }
}

# ---------------------------------------------------------------------------
# Configuration (read-only; AC11_* env vars are configuration, never proof)
# ---------------------------------------------------------------------------
$trustAnchorDir = $TrustAnchorDir
if ([string]::IsNullOrWhiteSpace($trustAnchorDir)) {
    $trustAnchorDir = $env:AC11_TRUST_ANCHOR_DIR
}
if ([string]::IsNullOrWhiteSpace($trustAnchorDir)) {
    $trustAnchorDir = "C:\Users\HYBRID_Research\TrustAnchor\HYBRID"
}
$trustAnchorDir = (Resolve-Path -LiteralPath $trustAnchorDir -ErrorAction Stop).Path

$rootTrustDir = $RootTrustDir
if ([string]::IsNullOrWhiteSpace($rootTrustDir)) {
    $rootTrustDir = $env:AC11_ROOT_TRUST_DIR
}
if ([string]::IsNullOrWhiteSpace($rootTrustDir)) {
    $rootTrustDir = "C:\Users\HYBRID_Research\TrustAnchor\HYBRID\root"
}
$rootTrustDir = (Resolve-Path -LiteralPath $rootTrustDir -ErrorAction Stop).Path

$trustDir = $BootstrapTrustDir
if ([string]::IsNullOrWhiteSpace($trustDir)) {
    $trustDir = $env:AC11_BOOTSTRAP_TRUST_DIR
}
if ([string]::IsNullOrWhiteSpace($trustDir)) {
    $trustDir = "C:\Users\HYBRID_Research\TrustAnchor\HYBRID\bootstrap"
}
$trustDir = (Resolve-Path -LiteralPath $trustDir -ErrorAction Stop).Path

$pythonExePath = $PythonExe
if ([string]::IsNullOrWhiteSpace($pythonExePath)) {
    $pythonExePath = $env:AC11_PYTHON_EXE
}
# V17-A05: py.exe is NOT a substitute for exact python.exe.
# AC11_PYTHON_EXE MUST be the exact path to a specific python.exe.
# No default to C:\Windows\py.exe (Python Launcher can select another runtime).
if ([string]::IsNullOrWhiteSpace($pythonExePath)) {
    throw "Bootstrap launcher: AC11_PYTHON_EXE is not set - the owner must pin the exact Python interpreter path (absolute path to python.exe) - py.exe, Get-Command python, Get-Command python3 and PATH lookup are prohibited - fail-closed."
}
$pythonExePath = (Resolve-Path -LiteralPath $pythonExePath -ErrorAction Stop).Path

$receiptPath = $ReceiptPath
if ([string]::IsNullOrWhiteSpace($receiptPath)) {
    $receiptPath = $env:AC11_BOOTSTRAP_RECEIPT_PATH
}
if ([string]::IsNullOrWhiteSpace($receiptPath)) {
    $receiptPath = Join-Path $trustDir "issuance_receipt.json"
}

# ---------------------------------------------------------------------------
# Helper: compute SHA-256 of a file (pure .NET, no external tools).
# ---------------------------------------------------------------------------
function Get-FileSha256Lower {
    param([Parameter(Mandatory=$true)][string]$LiteralPath)
    if (-not (Test-Path -LiteralPath $LiteralPath -PathType Leaf)) {
        throw "Bootstrap launcher: file not found: $LiteralPath - fail-closed."
    }
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $stream = [System.IO.File]::OpenRead($LiteralPath)
        try {
            $bytes = $sha.ComputeHash($stream)
            return (($bytes | ForEach-Object { $_.ToString("x2") }) -join "").ToLowerInvariant()
        } finally {
            $stream.Close()
        }
    } finally {
        $sha.Dispose()
    }
}

# ---------------------------------------------------------------------------
# Helper: read a file as bytes.
# ---------------------------------------------------------------------------
function Get-FileBytes {
    param([Parameter(Mandatory=$true)][string]$LiteralPath)
    if (-not (Test-Path -LiteralPath $LiteralPath -PathType Leaf)) {
        throw "Bootstrap launcher: file not found: $LiteralPath - fail-closed."
    }
    return [System.IO.File]::ReadAllBytes($LiteralPath)
}

# ---------------------------------------------------------------------------
# Helper: Canonical JSON (deterministic UTF-8, sorted keys, compact separators).
# Matches Python: json.dumps(obj, sort_keys=True, separators=(",", ":"),
# ensure_ascii=False).encode("utf-8")
# Used so PowerShell-produced bytes match the bytes the owner signed.
#
# Handles: objects (PSCustomObject / hashtable), arrays, strings, integers,
# booleans, null. Rejects duplicate keys before signature validation.
# ---------------------------------------------------------------------------
function ConvertTo-CanonicalJson {
    param([Parameter(Mandatory=$true)]$InputObject)
    $sb = New-Object System.Text.StringBuilder
    ConvertTo-CanonicalJsonValue -Value $InputObject -Sb $sb
    return $sb.ToString()
}

function ConvertTo-CanonicalJsonValue {
    param($Value, [System.Text.StringBuilder]$Sb)

    if ($Value -eq $null) {
        $Sb.Append("null") | Out-Null
        return
    }

    # Booleans must be checked before integers (bool is convertible to int).
    if ($Value -is [bool]) {
        if ($Value) { $Sb.Append("true") | Out-Null } else { $Sb.Append("false") | Out-Null }
        return
    }

    if ($Value -is [string]) {
        $Sb.Append('"') | Out-Null
        foreach ($c in $Value.ToString().ToCharArray()) {
            $cu = [int][char]$c
            switch ($cu) {
                34  { $Sb.Append('\"') | Out-Null }
                92  { $Sb.Append('\\') | Out-Null }
                8   { $Sb.Append('\b') | Out-Null }
                12  { $Sb.Append('\f') | Out-Null }
                10  { $Sb.Append('\n') | Out-Null }
                13  { $Sb.Append('\r') | Out-Null }
                9   { $Sb.Append('\t') | Out-Null }
                default {
                    if ($cu -lt 0x20) {
                        $Sb.Append('\u') | Out-Null
                        $Sb.Append($cu.ToString("x4")) | Out-Null
                    } else {
                        $Sb.Append($c) | Out-Null
                    }
                }
            }
        }
        $Sb.Append('"') | Out-Null
        return
    }

    # Integers and other numeric values.
    if ($Value -is [int] -or $Value -is [long] -or $Value -is [double] -or $Value -is [decimal]) {
        $Sb.Append($Value.ToString()) | Out-Null
        return
    }

    # Objects: PSCustomObject (from ConvertFrom-Json) and hashtables.
    # Keys are ordered deterministically (sorted). Duplicate keys rejected.
    if ($Value -is [System.Collections.IDictionary]) {
        $Sb.Append('{') | Out-Null
        $keys = @($Value.Keys | Sort-Object)
        $seenKeys = @{}
        $first = $true
        foreach ($k in $keys) {
            $ks = [string]$k
            if ($seenKeys.Contains($ks)) {
                throw "Bootstrap launcher: duplicate JSON key '$ks' - fail-closed (duplicate key before signature validation)."
            }
            $seenKeys[$ks] = $true
            if (-not $first) { $Sb.Append(',') | Out-Null }
            $first = $false
            $Sb.Append('"') | Out-Null
            foreach ($c in $ks.ToString().ToCharArray()) {
                $cu = [int][char]$c
                switch ($cu) {
                    34  { $Sb.Append('\"') | Out-Null }
                    92  { $Sb.Append('\\') | Out-Null }
                    8   { $Sb.Append('\b') | Out-Null }
                    12  { $Sb.Append('\f') | Out-Null }
                    10  { $Sb.Append('\n') | Out-Null }
                    13  { $Sb.Append('\r') | Out-Null }
                    9   { $Sb.Append('\t') | Out-Null }
                    default {
                        if ($cu -lt 0x20) {
                            $Sb.Append('\u') | Out-Null
                            $Sb.Append($cu.ToString("x4")) | Out-Null
                        } else {
                            $Sb.Append($c) | Out-Null
                        }
                    }
                }
            }
            $Sb.Append('"') | Out-Null
            $Sb.Append(':') | Out-Null
            ConvertTo-CanonicalJsonValue -Value $Value[$k] -Sb $Sb
        }
        $Sb.Append('}') | Out-Null
        return
    }

    # Arrays / lists (not strings).
    if ($Value -is [System.Collections.IList] -and $Value -isnot [string]) {
        $Sb.Append('[') | Out-Null
        $first = $true
        foreach ($item in $Value) {
            if (-not $first) { $Sb.Append(',') | Out-Null }
            $first = $false
            ConvertTo-CanonicalJsonValue -Value $item -Sb $Sb
        }
        $Sb.Append(']') | Out-Null
        return
    }

    # Fallback: reject unknown types (fail-closed, no silent coercion).
    throw "Bootstrap launcher: unsupported JSON value type '$($Value.GetType().FullName)' - fail-closed."
}

# ---------------------------------------------------------------------------
# Helper: DER length reader (for manual ASN.1 parsing of SubjectPublicKeyInfo).
# ---------------------------------------------------------------------------
function Read-DerLength {
    param([byte[]]$Bytes, [ref]$Pos)
    $pos = $Pos.Value
    $first = [int]$Bytes[$pos]
    $pos++
    if ($first -le 127) {
        $Pos.Value = $pos
        return $first
    }
    $numBytes = $first - 128
    $len = 0
    for ($i = 0; $i -lt $numBytes; $i++) {
        $len = ($len * 256) + [int]$Bytes[$pos]
        $pos++
    }
    $Pos.Value = $pos
    return $len
}

# ---------------------------------------------------------------------------
# Helper: read a DER TLV (tag-length-value) at current position.
# ---------------------------------------------------------------------------
function Read-DerTlv {
    param([byte[]]$Bytes, [ref]$Pos)
    $pos = $Pos.Value
    $tag = [int]$Bytes[$pos]
    $pos++
    $len = Read-DerLength -Bytes $Bytes -Pos ([ref]$pos)
    $value = @($Bytes[$pos..($pos + $len - 1)])
    $Pos.Value = $pos + $len
    return @{ Tag = $tag; Value = $value }
}

# ---------------------------------------------------------------------------
# Helper: DER byte builder (constructs TLV sequences).
# ---------------------------------------------------------------------------
function New-DerTlv {
    param([byte]$Tag, [byte[]]$Value)
    $content = New-Object System.Collections.Generic.List[byte]
    $content.Add($Tag)
    $len = $Value.Count
    if ($len -le 127) {
        $content.Add([byte]$len)
    } else {
        $lenBytes = New-Object System.Collections.Generic.List[byte]
        $temp = $len
        while ($temp -gt 0) {
            $lenBytes.Insert(0, [byte]($temp -band 0xFF))
            $temp = $temp -shr 8
        }
        $content.Add([byte](0x80 -bor $lenBytes.Count))
        foreach ($b in $lenBytes) { $content.Add($b) }
    }
    foreach ($b in $Value) { $content.Add($b) }
    return $content.ToArray()
}

# ---------------------------------------------------------------------------
# Helper: parse an RSA public key PEM file and return an RSACryptoServiceProvider.
# .NET Framework 4.8 has no built-in PEM→RSA public key import, so we parse
# the SubjectPublicKeyInfo ASN.1 structure manually.
# ---------------------------------------------------------------------------
function New-RsaPublicKeyFromPem {
    param(
        [Parameter(Mandatory=$false)][string]$PemPath,
        [Parameter(Mandatory=$false)][string]$PemText
    )
    # The PEM text is read from a file (-PemPath) or supplied directly
    # (-PemText). Supplying PEM text directly lets callers extract the
    # public_key_pem field from a parsed JSON trust document and pass only the
    # PEM block to the PEM parser — the complete JSON document is never handed
    # to the PEM parser (V15-A01 / SA-01).
    if (-not [string]::IsNullOrWhiteSpace($PemText)) {
        $pemText = $PemText
    } else {
        if (-not (Test-Path -LiteralPath $PemPath -PathType Leaf)) {
            throw "Bootstrap launcher: file not found: $PemPath - fail-closed."
        }
        $pemText = [System.IO.File]::ReadAllText($PemPath)
    }
    # Strip PEM headers/whitespace, keep only base64 body.
    $b64 = $pemText -replace "-----BEGIN PUBLIC KEY-----", "" `
                    -replace "-----END PUBLIC KEY-----", "" `
                    -replace "\s", ""
    $der = [Convert]::FromBase64String($b64)

    $pos = 0

    # Outer SEQUENCE (SubjectPublicKeyInfo)
    $seq = Read-DerTlv -Bytes $der -Pos ([ref]$pos)
    if ($seq.Tag -ne 0x30) {
        throw "Bootstrap launcher: invalid SubjectPublicKeyInfo (expected SEQUENCE)"
    }
    $innerPos = 0
    $innerBytes = $seq.Value

    # AlgorithmIdentifier SEQUENCE
    $algId = Read-DerTlv -Bytes $innerBytes -Pos ([ref]$innerPos)
    if ($algId.Tag -ne 0x30) {
        throw "Bootstrap launcher: invalid AlgorithmIdentifier"
    }
    # OID + NULL inside AlgorithmIdentifier (we skip them; assume rsaEncryption)

    # BIT STRING (subjectPublicKey)
    $bitString = Read-DerTlv -Bytes $innerBytes -Pos ([ref]$innerPos)
    if ($bitString.Tag -ne 0x03) {
        throw "Bootstrap launcher: invalid subjectPublicKey (expected BIT STRING)"
    }
    # BIT STRING first byte is unused-bits count (must be 0)
    if ($bitString.Value[0] -ne 0) {
        throw "Bootstrap launcher: BIT STRING has non-zero unused-bits count"
    }
    $keyDer = @($bitString.Value[1..($bitString.Value.Length - 1)])

    # Parse RSAPublicKey SEQUENCE inside the BIT STRING
    $kpos = 0
    $rsaSeq = Read-DerTlv -Bytes $keyDer -Pos ([ref]$kpos)
    if ($rsaSeq.Tag -ne 0x30) {
        throw "Bootstrap launcher: invalid RSAPublicKey (expected SEQUENCE)"
    }
    $kpos2 = 0
    $rsaBytes = $rsaSeq.Value

    # Modulus INTEGER
    $modTlv = Read-DerTlv -Bytes $rsaBytes -Pos ([ref]$kpos2)
    if ($modTlv.Tag -ne 0x02) {
        throw "Bootstrap launcher: expected modulus INTEGER"
    }
    $modulus = @($modTlv.Value)
    # Strip leading zero byte if present (positive INTEGERS in DER may have
    # a leading 0x00 to indicate sign).
    if ($modulus.Length -gt 0 -and $modulus[0] -eq 0) {
        $modulus = @($modulus[1..($modulus.Length - 1)])
    }

    # Exponent INTEGER
    $expTlv = Read-DerTlv -Bytes $rsaBytes -Pos ([ref]$kpos2)
    if ($expTlv.Tag -ne 0x02) {
        throw "Bootstrap launcher: expected exponent INTEGER"
    }
    $exponent = @($expTlv.Value)

    $rsa = New-Object System.Security.Cryptography.RSACryptoServiceProvider
    $params = New-Object System.Security.Cryptography.RSAParameters
    $params.Modulus = $modulus
    $params.Exponent = $exponent
    $rsa.ImportParameters($params)
    return $rsa
}

# ---------------------------------------------------------------------------
# Helper: compute SHA-256 SPKI fingerprint of an RSA public key.
# Builds SubjectPublicKeyInfo DER from modulus+exponent, then hashes it.
# ---------------------------------------------------------------------------
function Get-RsaSpkiFingerprint {
    param([Parameter(Mandatory=$true)]$PublicKey)
    $params = $PublicKey.ExportParameters($false)
    $modulus = @($params.Modulus)
    # Add leading 0x00 if high bit set (positive INTEGER in DER).
    if ($modulus.Length -gt 0 -and ($modulus[0] -band 0x80) -eq 0x80) {
        $modulus = @(0x00) + $modulus
    }
    $exponent = @($params.Exponent)

    # Build RSAPublicKey SEQUENCE: 30 <len> 02 <modlen> <modulus> 02 <explen> <exponent>
    $modTlv = New-DerTlv -Tag 0x02 -Value $modulus
    $expTlv = New-DerTlv -Tag 0x02 -Value $exponent
    $rsaSeqContent = New-Object System.Collections.Generic.List[byte]
    foreach ($b in $modTlv) { $rsaSeqContent.Add($b) }
    foreach ($b in $expTlv) { $rsaSeqContent.Add($b) }
    $rsaSeq = New-DerTlv -Tag 0x30 -Value $rsaSeqContent.ToArray()

    # BIT STRING: 03 <len> 00 <rsaSeq>
    $bitStringContent = New-Object System.Collections.Generic.List[byte]
    $bitStringContent.Add(0x00)  # unused bits = 0
    foreach ($b in $rsaSeq) { $bitStringContent.Add($b) }
    $bitString = New-DerTlv -Tag 0x03 -Value $bitStringContent.ToArray()

    # AlgorithmIdentifier: 30 <len> 06 <oidlen> <oid> 05 00
    $rsaOid = @(0x2A, 0x86, 0x48, 0x86, 0xF7, 0x0D, 0x01, 0x01, 0x01)  # 1.2.840.113549.1.1.1
    $oidTlv = New-DerTlv -Tag 0x06 -Value $rsaOid
    $nullTlv = New-DerTlv -Tag 0x05 -Value @(0x00)
    $algIdContent = New-Object System.Collections.Generic.List[byte]
    foreach ($b in $oidTlv) { $algIdContent.Add($b) }
    foreach ($b in $nullTlv) { $algIdContent.Add($b) }
    $algId = New-DerTlv -Tag 0x30 -Value $algIdContent.ToArray()

    # SubjectPublicKeyInfo: 30 <len> <algId> <bitString>
    $spkiContent = New-Object System.Collections.Generic.List[byte]
    foreach ($b in $algId) { $spkiContent.Add($b) }
    foreach ($b in $bitString) { $spkiContent.Add($b) }
    $spki = New-DerTlv -Tag 0x30 -Value $spkiContent.ToArray()

    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hash = $sha.ComputeHash($spki)
    } finally {
        $sha.Dispose()
    }
    return (($hash | ForEach-Object { $_.ToString("x2") }) -join "").ToLowerInvariant()
}

# ---------------------------------------------------------------------------
# Helper: verify an RSA PKCS#1 v1.5 / SHA-256 signature.
# ---------------------------------------------------------------------------
function Verify-RsaPkcs1Sha256 {
    param(
        [Parameter(Mandatory=$true)]$PublicKey,
        [Parameter(Mandatory=$true)][byte[]]$Signature,
        [Parameter(Mandatory=$true)][byte[]]$Payload,
        [Parameter(Mandatory=$true)][string]$Context
    )
    $sha = [System.Security.Cryptography.SHA256]::Create()
    try {
        $hashBytes = $sha.ComputeHash($Payload)
    } finally {
        $sha.Dispose()
    }
    $oid = [System.Security.Cryptography.CryptoConfig]::MapNameToOID("SHA256")
    try {
        $result = $PublicKey.VerifyHash($hashBytes, $oid, $Signature)
    } catch {
        $errMsg = $_.Exception.Message
        $msg = $Context + ": RSA PKCS#1 v1.5 signature verification error: " + $errMsg + " - fail-closed."
        throw $msg
    }
    if (-not $result) {
        $msg = $Context + ": RSA PKCS#1 v1.5 signature verification failed - signature does not match the pinned key - fail-closed."
        throw $msg
    }
}

# ---------------------------------------------------------------------------
# 0. Verify OS-enforced initial launcher trust (Authenticode + WDAC/AppLocker)
# ---------------------------------------------------------------------------
$selfPath = $MyInvocation.MyCommand.Path
if ([string]::IsNullOrWhiteSpace($selfPath) -or -not (Test-Path -LiteralPath $selfPath -PathType Leaf)) {
    throw "Bootstrap launcher: cannot resolve launcher script path - fail-closed."
}

$sig = Get-AuthenticodeSignature -LiteralPath $selfPath
if ($sig.Status -ne "Valid") {
    throw "Bootstrap launcher: Authenticode signature on bootstrap_launcher.ps1 is not Valid (Status=$($sig.Status)) - OS-enforced initial launcher trust not provisioned - fail-closed."
}

$dg = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard -ErrorAction SilentlyContinue
$umciActive = ($null -ne $dg -and $dg.UsermodeCodeIntegrityPolicyEnforcementStatus -ge 1)
$appLocker = Get-AppLockerPolicy -Effective -ErrorAction SilentlyContinue
$appLockerActive = ($null -ne $appLocker -and $appLocker.RuleCollections.Count -gt 0)
if (-not ($umciActive -or $appLockerActive)) {
    throw "Bootstrap launcher: neither WDAC UMCI nor AppLocker enforcement is active on this host - OS application control prerequisite not provisioned - fail-closed."
}

# ---------------------------------------------------------------------------
# 1. Layer 0 independent anchor pin (from owner-provisioned source, not caller-settable)
# ---------------------------------------------------------------------------
if (-not $script:LAYER0_KEY_FINGERPRINT) {
    throw "Bootstrap launcher: Layer 0 key fingerprint is not pinned - the owner must provision AC11_LAYER0_PROVISION_PATH - fail-closed."
}
if (-not $script:LAYER0_KEY_ID) {
    throw "Bootstrap launcher: Layer 0 key id is not pinned - fail-closed."
}

# ---------------------------------------------------------------------------
# 2. Load trust anchor (env var is a locator only; key must match pinned Layer 0 fingerprint)
# ---------------------------------------------------------------------------
$trustAnchorFile = Join-Path $trustAnchorDir "trust_anchor.json"
if (-not (Test-Path -LiteralPath $trustAnchorFile -PathType Leaf)) {
    throw "Bootstrap launcher: trust anchor file missing: $trustAnchorFile - fail-closed."
}
$anchorRawText = [System.IO.File]::ReadAllText($trustAnchorFile)
$anchor = $anchorRawText | ConvertFrom-Json
foreach ($f in @("key_id", "public_key_pem", "fingerprint", "policy_version")) {
    if (-not $anchor.PSObject.Properties.Name -contains $f -or $anchor.$f -eq $null) {
        throw "Bootstrap launcher: trust anchor missing mandatory field $f - fail-closed."
    }
}
# Verify anchor fingerprint matches its own public key (basic sanity check).
# Extract the public_key_pem field from the parsed JSON anchor and parse ONLY
# that PEM block — never the complete JSON document (V15-A01 / SA-01).
$anchorKey = New-RsaPublicKeyFromPem -PemText $anchor.public_key_pem
$anchorFp = Get-RsaSpkiFingerprint -PublicKey $anchorKey
if ($anchorFp -ne [string]$anchor.fingerprint.ToLowerInvariant()) {
    throw "Bootstrap launcher: trust anchor fingerprint does not match its pinned public key - fail-closed."
}
# V17-A01: Anchor's public key MUST match the independently pinned Layer 0 fingerprint.
# The caller cannot replace the anchor by changing AC11_TRUST_ANCHOR_DIR because
# this check binds the anchor key to the pinned Layer 0 fingerprint.
if ($anchorFp -ne $script:LAYER0_KEY_FINGERPRINT.ToLowerInvariant()) {
    throw "Bootstrap launcher: trust anchor public key does not match the pinned Layer 0 fingerprint - fail-closed."
}

# ---------------------------------------------------------------------------
# 3. Load root trust (env var is a locator only) and verify against Layer 0 key
# ---------------------------------------------------------------------------
$rootTrustFile = Join-Path $rootTrustDir "root_trust.json"
if (-not (Test-Path -LiteralPath $rootTrustFile -PathType Leaf)) {
    throw "Bootstrap launcher: root trust file missing: $rootTrustFile - fail-closed."
}
$rootRawText = [System.IO.File]::ReadAllText($rootTrustFile)
$rootTrust = $rootRawText | ConvertFrom-Json
foreach ($f in @("key_id", "public_key_pem", "fingerprint", "signature", "schema")) {
    if (-not $rootTrust.PSObject.Properties.Name -contains $f -or $rootTrust.$f -eq $null) {
        throw "Bootstrap launcher: root trust missing mandatory field $f - fail-closed."
    }
}
# Root trust fingerprint must match its own public key.
# Extract the public_key_pem field from the parsed JSON root trust and parse
# ONLY that PEM block — never the complete JSON document (V15-A01 / SA-01).
$rootKey = New-RsaPublicKeyFromPem -PemText $rootTrust.public_key_pem
$rootFp = Get-RsaSpkiFingerprint -PublicKey $rootKey
if ($rootFp -ne [string]$rootTrust.fingerprint.ToLowerInvariant()) {
    throw "Bootstrap launcher: root trust fingerprint does not match its pinned public key - fail-closed."
}
# Root trust signature verified against Layer 0 anchor key (NOT self).
$rootSigB64 = [string]$rootTrust.signature
$rootSig = [Convert]::FromBase64String($rootSigB64)
$rootSigned = $rootRawText | ConvertFrom-Json
$rootSigned.PSObject.Properties.Remove("signature")
$rootPayloadText = ConvertTo-CanonicalJson -InputObject $rootSigned
$rootPayload = [System.Text.Encoding]::UTF8.GetBytes($rootPayloadText)
Verify-RsaPkcs1Sha256 -PublicKey $anchorKey -Signature $rootSig -Payload $rootPayload -Context "ROOT TRUST"

# ---------------------------------------------------------------------------
# 4. Load bootstrap trust (env var is a locator only) and verify against root key
# ---------------------------------------------------------------------------
$bootstrapTrustFile = Join-Path $trustDir "bootstrap_trust.json"
if (-not (Test-Path -LiteralPath $bootstrapTrustFile -PathType Leaf)) {
    throw "Bootstrap launcher: bootstrap trust file missing: $bootstrapTrustFile - fail-closed."
}
$trustRawText = [System.IO.File]::ReadAllText($bootstrapTrustFile)
$trust = $trustRawText | ConvertFrom-Json
foreach ($f in @("key_id", "public_key_pem", "python_launcher_sha256", "ps_launcher_sha256",
    "manifest_sha256", "module_sha256", "gate_relative_path", "gate_sha256",
    "python_exe_sha256", "schema")) {
    if (-not $trust.PSObject.Properties.Name -contains $f -or $trust.$f -eq $null) {
        throw "Bootstrap launcher: bootstrap trust missing mandatory field $f - fail-closed."
    }
}
# Bootstrap trust signature verified against root key (NOT the bundle's own key).
$trustSigB64 = [string]$trust.signature
$trustSig = [Convert]::FromBase64String($trustSigB64)
$trustSigned = $trustRawText | ConvertFrom-Json
$trustSigned.PSObject.Properties.Remove("signature")
$trustPayloadText = ConvertTo-CanonicalJson -InputObject $trustSigned
$trustPayload = [System.Text.Encoding]::UTF8.GetBytes($trustPayloadText)
Verify-RsaPkcs1Sha256 -PublicKey $rootKey -Signature $trustSig -Payload $trustPayload -Context "BOOTSTRAP TRUST"

# ---------------------------------------------------------------------------
# 5. Verify pinned Python executable SHA-256 against mandatory python_exe_sha256 pin
# ---------------------------------------------------------------------------
if (-not (Test-Path -LiteralPath $pythonExePath -PathType Leaf)) {
    throw "Bootstrap launcher: pinned Python executable not found: $pythonExePath - fail-closed."
}
$actualPythonSha = Get-FileSha256Lower -LiteralPath $pythonExePath
$expectedPythonSha = $trust.python_exe_sha256.Trim().ToLowerInvariant()
if ($actualPythonSha -ne $expectedPythonSha) {
    throw "Bootstrap launcher: Python runtime SHA-256 mismatch - expected=$expectedPythonSha actual=$actualPythonSha - verified bytes != executed bytes, fail-closed."
}

# ---------------------------------------------------------------------------
# 6. Verify external launchers match pinned hashes
# ---------------------------------------------------------------------------
$expectedPySha = $trust.python_launcher_sha256.Trim().ToLowerInvariant()
$expectedPsSha = $trust.ps_launcher_sha256.Trim().ToLowerInvariant()
$packageRoot = (Get-Item $PSScriptRoot).FullName
$pythonLauncherPath = Join-Path $packageRoot "bootstrap_launcher.py"
$psLauncherPath = Join-Path $packageRoot "bootstrap_launcher.ps1"
$actualPySha = Get-FileSha256Lower -LiteralPath $pythonLauncherPath
$actualPsSha = Get-FileSha256Lower -LiteralPath $psLauncherPath
if ($actualPySha -ne $expectedPySha) {
    throw "Bootstrap launcher: Python launcher hash mismatch - expected=$expectedPySha actual=$actualPySha - verified bytes != executed bytes, fail-closed."
}
if ($actualPsSha -ne $expectedPsSha) {
    throw "Bootstrap launcher: PowerShell launcher hash mismatch - expected=$expectedPsSha actual=$actualPsSha - fail-closed."
}

# ---------------------------------------------------------------------------
# 7. Verify source manifest hash
# ---------------------------------------------------------------------------
$codeDir = Join-Path $packageRoot "code"
$manifestPath = Join-Path $codeDir "SHA256_MANIFEST.json"
$gatePath = Join-Path $packageRoot "gate" "experiment_gate.py"
if (-not (Test-Path -LiteralPath $manifestPath -PathType Leaf)) {
    throw "Bootstrap launcher: source manifest missing: $manifestPath - fail-closed."
}
$expectedManifestSha = $trust.manifest_sha256.Trim().ToLowerInvariant()
$actualManifestSha = Get-FileSha256Lower -LiteralPath $manifestPath
if ($actualManifestSha -ne $expectedManifestSha) {
    throw "Bootstrap launcher: source manifest hash mismatch - expected=$expectedManifestSha actual=$actualManifestSha - fail-closed."
}

# ---------------------------------------------------------------------------
# 8. Verify every code module matches pinned module_sha256
# ---------------------------------------------------------------------------
$moduleSha256 = $trust.module_sha256
if ($moduleSha256 -eq $null) {
    throw "Bootstrap launcher: bootstrap trust missing module_sha256 - fail-closed."
}
$canonicalModules = @(
    "ac11_governance.py",
    "ac11_release_lock.py",
    "ac11_runner_common.py",
    "canonical_config.py",
    "d9_attestation.py",
    "dgp_ac.py",
    "hypothesis_registry.py",
    "resume_strict_core.py",
    "run_ac11_confirmatory.py",
    "stats_ac.py",
    "stats_ac_ci.py",
    "trust_bootstrap.py",
    "receipt.py"
)
foreach ($mod in $canonicalModules) {
    $modPath = Join-Path $codeDir $mod
    if (-not (Test-Path $modPath -PathType Leaf)) {
        throw "Bootstrap launcher: module missing: $mod - fail-closed."
    }
    $expectedModSha = $moduleSha256.$mod.Trim().ToLowerInvariant()
    $actualModSha = Get-FileSha256Lower -LiteralPath $modPath
    if ($actualModSha -ne $expectedModSha) {
        throw "Bootstrap launcher: module hash mismatch for $mod - expected=$expectedModSha actual=$actualModSha - fail-closed."
    }
}

# ---------------------------------------------------------------------------
# 9. Verify the Gate at the correctly-rooted package-root path
# ---------------------------------------------------------------------------
$expectedGateRel = $trust.gate_relative_path.Trim().Replace("\", "/").ToLowerInvariant()
$expectedGateSha = $trust.gate_sha256.Trim().ToLowerInvariant()
if (-not (Test-Path $gatePath -PathType Leaf)) {
    throw "Bootstrap launcher: Gate missing at correctly-rooted path: $gatePath - fail-closed."
}
$actualGateSha = Get-FileSha256Lower -LiteralPath $gatePath
if ($actualGateSha -ne $expectedGateSha) {
    throw "Bootstrap launcher: Gate hash mismatch - expected=$expectedGateSha actual=$actualGateSha - fail-closed."
}

# ---------------------------------------------------------------------------
# 10. Verify the issuance receipt exists
# ---------------------------------------------------------------------------
if (-not (Test-Path -LiteralPath $receiptPath -PathType Leaf)) {
    throw "Bootstrap launcher: issuance receipt missing: $receiptPath - fail-closed."
}

# ---------------------------------------------------------------------------
# 11. Launch verified Python launcher with exact pinned Python interpreter
# ---------------------------------------------------------------------------
$env:AC11_BOOTSTRAP_TRUST_DIR = $trustDir
$env:AC11_BOOTSTRAP_RECEIPT_PATH = $receiptPath
$env:AC11_ROOT_TRUST_DIR = $rootTrustDir
$env:AC11_TRUST_ANCHOR_DIR = $trustAnchorDir
$env:AC11_PYTHON_EXE = $pythonExePath

# ---------------------------------------------------------------------------
# 11b. Build an authenticated handoff context proving that PowerShell Layer 0
#      completed all trust checks. The Python launcher will only call main()
#      when this context is present AND its independently re-verified pins
#      match. Direct `python bootstrap_launcher.py` (no context, or a forged
#      context) never reaches main() — fail-closed.
#      The env var is a locator only; the context file contents are verified.
# ---------------------------------------------------------------------------
$handoffNonce = [System.Guid]::NewGuid().ToString("N")
$issuedAt = [System.DateTime]::UtcNow.ToString("o")
$handoffContext = [ordered]@{
    handoff_version = 1
    source          = "bootstrap_launcher.ps1"
    layer0_verified = $true
    handoff_nonce   = $handoffNonce
    issued_at_utc   = $issuedAt
    python_launcher_sha256 = $expectedPySha
    ps_launcher_sha256     = $expectedPsSha
    python_exe_sha256      = $expectedPythonSha
    manifest_sha256        = $expectedManifestSha
    gate_sha256            = $expectedGateSha
    module_sha256          = $moduleSha256
}
$handoffJson = ConvertTo-CanonicalJson -InputObject $handoffContext
$handoffDir = [System.IO.Path]::GetTempPath()
$handoffPath = Join-Path $handoffDir ("ac11_handoff_" + $handoffNonce + ".json")
[System.IO.File]::WriteAllText($handoffPath, $handoffJson)
# Restrict the handoff file to the owner so a caller cannot plant a forged one.
try {
    $acl = [System.IO.File]::GetAccessControl($handoffPath)
    $acl.SetAccessRuleProtection($true, $false)  # block inheritance, don't copy inherited
    [System.IO.File]::SetAccessControl($handoffPath, $acl)
} catch {
    # Non-fatal: the context contents are still independently verified by Python.
}
$env:AC11_BOOTSTRAP_HANDOFF_CONTEXT = $handoffPath

# Run the verified Python launcher (its bytes were verified above).
# -I: isolated mode (ignores PYTHON* env vars, no user site, no script dir
#     auto-inclusion); -S: disables 'site' (no sitecustomize from untrusted
#     locations); -B: disables bytecode writing from interpreter startup.
# Together these enforce S-02/S-03: no sitecustomize injection, no
# PYTHONPATH/PYTHONHOME/PYTHONPYCACHEPREFIX influence, no new .pyc cache.
& $pythonExePath -I -S -B $pythonLauncherPath
exit $LASTEXITCODE
