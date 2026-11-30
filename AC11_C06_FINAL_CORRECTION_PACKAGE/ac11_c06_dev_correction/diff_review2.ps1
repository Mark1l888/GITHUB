$ref = Get-Content 'D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py'
$dev = Get-Content 'D:\ft_userdata\ac11_c06_dev_correction\c06_feasible_variants_dev.py'
$d = Compare-Object -ReferenceObject $ref -DifferenceObject $dev
Write-Output "Total differing lines: $($d.Count)"
$d | Select-Object SideIndicator, InputObject -First 120
