# Check every DOI in src\*.bib against Crossref: title, first author's family name, year (+/- 1).
# Prints only problems. Sends DOIs only. Writes no files.
param([string]$Only = '*', [string]$Root = $PSScriptRoot)
Set-Location $Root
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
function Get-Plain([string]$s) {
    $d = ($s -replace '<[^>]+>', '').Normalize([Text.NormalizationForm]::FormD)
    return ($d.ToLowerInvariant() -replace '[^a-z0-9]', '')
}
$ok = 0; $bad = 0; $nodoi = @()
foreach ($f in Get-ChildItem src -Filter "$Only.bib") {
    foreach ($line in Get-Content $f.FullName -Encoding UTF8) {
        if ($line -notmatch '^@\w+\{([^,]+),') { continue }
        $key = $Matches[1]
        if ($line -notmatch 'doi=\{([^}]+)\}') { $nodoi += $key; continue }
        $doi = $Matches[1]
        $title  = [regex]::Match($line, 'title=\{((?:[^{}]|\{[^{}]*\})+)\}').Groups[1].Value -replace '[{}]', ''
        $author = [regex]::Match($line, 'author=\{((?:[^{}]|\{[^{}]*\})+)\}').Groups[1].Value -replace '[{}]', ''
        $year   = [int][regex]::Match($line, 'year=\{(\d{4})\}').Groups[1].Value
        $m = $null
        foreach ($try in 1..4) {
            try {
                $r = Invoke-WebRequest "https://api.crossref.org/works/$([uri]::EscapeDataString($doi))" -UseBasicParsing -TimeoutSec 30 -UserAgent 'bib-check'
                $m = ([Text.Encoding]::UTF8.GetString($r.RawContentStream.ToArray()) | ConvertFrom-Json).message
                break
            } catch {
                $err = $_.Exception.Message
                if ($err -match '404') { break }
                Start-Sleep -Seconds (5 * $try)   # rate limit or dropped connection
            }
        }
        if (-not $m) { "NOTFOUND $key $doi : $err"; $bad++; continue }
        $ct = Get-Plain (($m.title -join ' ') + ' ' + ($m.subtitle -join ' '))
        $mt = Get-Plain (@($m.title)[0])
        $bt = Get-Plain $title
        $why = @()
        if (-not ($ct.Contains($bt) -or $bt.Contains($mt))) { $why += "title: $($m.title -join ' ') | $($m.subtitle -join ' ')" }
        # every listed name must appear at its position; without "and others" the count must match too
        $listed = @($author -split ' and ' | Where-Object { $_ -ne 'others' })
        $real = @($m.author | ForEach-Object { $_.family })
        $wrong = $false
        for ($i = 0; $i -lt $listed.Count; $i++) {
            $fam = if ($listed[$i] -match ',') { ($listed[$i] -split ',')[0] } else { ($listed[$i] -split ' ')[-1] }
            if ($real.Count -le $i -or -not (Get-Plain $real[$i]).Contains((Get-Plain $fam))) { $wrong = $true }
        }
        if ($author -notmatch 'and others' -and $real.Count -ne $listed.Count) { $wrong = $true }
        if ($wrong -and $real.Count) { $why += "authors: $($real -join ', ')" }
        $cy = $m.issued.'date-parts'[0][0]
        if ([math]::Abs($cy - $year) -gt 1) { $why += "year: $cy" }
        if ($why) { "CHECK $key : " + ($why -join ' ; '); $bad++ } else { $ok++ }
        Start-Sleep -Milliseconds 150
    }
}
"matched $ok, problems $bad, no DOI (check by hand): $($nodoi -join ', ')"
