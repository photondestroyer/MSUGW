# Rebuild the buffering review. Reuses the builder and the verified references of recharge_review.
# Citation keys must not repeat across the two reference sets.
$shared = Join-Path $PSScriptRoot '..\recharge_review'
$extra  = Get-ChildItem (Join-Path $shared 'src') -Filter *.bib | ForEach-Object { $_.FullName }
& (Join-Path $shared 'build.ps1') -Root $PSScriptRoot -Out 'GW_buffering_satellite_review.docx' -ExtraBib $extra
