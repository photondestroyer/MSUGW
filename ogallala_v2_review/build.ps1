# Rebuild the report on implementing the revision 2 Ogallala plan.
# Reuses the shared builder and the references of both earlier reports; citation keys must not repeat across the three sets.
$extra = foreach ($d in '..\recharge_review\src', '..\buffering_review\src') {
    Get-ChildItem (Join-Path $PSScriptRoot $d) -Filter *.bib | ForEach-Object { $_.FullName }
}
& (Join-Path $PSScriptRoot '..\recharge_review\build.ps1') -Root $PSScriptRoot -Out 'GW_buffering_Ogallala_v2_review.docx' -ExtraBib $extra
