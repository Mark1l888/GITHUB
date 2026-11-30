$ref = Get-Content 'D:\ft_userdata\research_staging\PHASE17_FEASIBLE_GLS_AND_TOOLKIT_REPAIR\code\c06_feasible_variants.py' -Raw
$dev = Get-Content 'D:\ft_userdata\ac11_c06_dev_correction\c06_feasible_variants_dev.py' -Raw
$d = Compare-Object -ReferenceObject $ref -DifferenceObject $dev
$d | Select-Object SideIndicator, InputObject -First 100
