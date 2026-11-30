$ErrorActionPreference = 'Stop'
$live = "C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\v225_live"
$exe = "C:\Users\HYBRID_Research\AppData\Local\HYBRID\toolchain\opencode\node_modules\@opencode\cli\bin\opencode.exe"
$env:OPENCODE_CONFIG_DIR = Join-Path $live "config"
Remove-Item Env:\OPENCODE_CONFIG -ErrorAction SilentlyContinue
$env:AL_TEST_ID = "AL-V225-LIVE-PHASE4B-20261130"
$stdout = Join-Path $live "evidence\server-stdout.log"
$stderr = Join-Path $live "evidence\server-stderr.log"
Remove-Item $stdout, $stderr -Force -ErrorAction SilentlyContinue
$proc = Start-Process -FilePath $exe -ArgumentList @("serve","--port","29001","--log-level","debug","--print-logs") -WorkingDirectory $live -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru -WindowStyle Hidden
Set-Content -Path (Join-Path $live "evidence\server.pid") -Value $proc.Id
Write-Output "SERVER_PID=$($proc.Id)"




