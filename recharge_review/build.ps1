# Rebuild the .docx from src\*.md and src\*.bib.  Fails if any citation key is missing.
# Other review folders reuse this script with -Root, -Out and -ExtraBib.
param([string]$Root = $PSScriptRoot, [string]$Out = 'GW_recharge_satellite_review.docx', [string[]]$ExtraBib = @())
$ErrorActionPreference = 'Stop'
Set-Location $Root
$md   = Get-ChildItem src -Filter *.md  | Sort-Object Name | ForEach-Object { "src/$($_.Name)" }
$bibs = @(Get-ChildItem src -Filter *.bib | Sort-Object Name | ForEach-Object { "--bibliography=src/$($_.Name)" })
$bibs += @($ExtraBib | ForEach-Object { "--bibliography=$_" })
$out  = $Out
pandoc $md $bibs --citeproc --toc --toc-depth=2 --fail-if-warnings -o $out
if ($LASTEXITCODE -ne 0) { throw "pandoc failed ($LASTEXITCODE); close $out in Word if it is open" }
# pandoc tables have no borders; add thin ones so they read well in Word
python -c "import sys, docx; from docx.oxml.ns import qn; from docx.oxml import parse_xml; from docx.oxml.ns import nsdecls; d = docx.Document(sys.argv[1]); x = '<w:tblBorders ' + nsdecls('w') + '>' + ''.join(f'<w:{s} w:val=\'single\' w:sz=\'4\' w:color=\'999999\'/>' for s in ('top','left','bottom','right','insideH','insideV')) + '</w:tblBorders>'; [t._tbl.tblPr.insert_element_before(parse_xml(x), 'w:shd', 'w:tblLayout', 'w:tblCellMar', 'w:tblLook', 'w:tblCaption', 'w:tblDescription') for t in d.tables]; d.save(sys.argv[1]); print(len(d.tables), 'tables bordered')" $out
if ($LASTEXITCODE -ne 0) { throw "table borders step failed" }
"built $out ($([math]::Round((Get-Item $out).Length/1kb)) KB)"
