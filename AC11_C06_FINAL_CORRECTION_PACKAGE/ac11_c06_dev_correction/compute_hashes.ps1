$files = @(
    "D:\ft_userdata\AC11_C06_SANDWICH_DEVELOPMENT_CORRECTION.md",
    "D:\ft_userdata\AC11_C06_HISTORICAL_EVIDENCE_IMPACT.md",
    "D:\ft_userdata\ac11_c06_dev_correction\test_sandwich_correction.py",
    "D:\ft_userdata\ac11_c06_dev_correction\test_output.txt",
    "D:\ft_userdata\ac11_c06_dev_correction\c06_feasible_variants_dev.py",
    "D:\ft_userdata\ac11_c06_dev_correction\check_syntax.py",
    "D:\ft_userdata\ac11_c06_dev_correction\run_check.ps1",
    "D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py",
    "D:\ft_userdata\ac11_sandwich_microtest.py",
    "D:\ft_userdata\research_staging\PHASE19_C06B_FINAL_QUALIFICATION\code\c06b_independent_reproduction.py"
)

foreach ($f in $files) {
    if (Test-Path $f) {
        $hash = (Get-FileHash $f -Algorithm SHA256).Hash
        $size = (Get-Item $f).Length
        $name = Split-Path $f -Leaf
        Write-Output "$name`t$hash`t$size"
    } else {
        Write-Output "NOT FOUND: $f"
    }
}
