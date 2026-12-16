param([switch]$IncludeHeader)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$priorPath = Join-Path $root 'experiments/pair91_ranked_holes/fixed_deck.json'
$corpusPath = Join-Path $root 'data/corpus.json'
$sourcePath = Join-Path $PSScriptRoot 'RankedSearch.cs'
$prior = Get-Content -LiteralPath $priorPath -Raw | ConvertFrom-Json -AsHashtable
$data = Get-Content -LiteralPath $corpusPath -Raw | ConvertFrom-Json -AsHashtable
Add-Type -Path $sourcePath
$rows = [System.Collections.Generic.List[int[]]]::new()
foreach ($name in $data.names) {
    $rows.Add([int[]]($data.full[$name] | Select-Object -Skip $(if ($IncludeHeader) { 0 } else { 1 })))
}
$framing = if ($IncludeHeader) { 'ordinary' } else { 'external' }
$outName = if ($IncludeHeader) { 'fast_fixed_ordinary.json' } else { 'fast_fixed.json' }
$results = [ordered]@{}
$controls = [ordered]@{}
foreach ($mode in @('lex', 'colex')) {
    $planted = $prior.controls[$mode]
    $training = [System.Collections.Generic.List[int[]]]::new()
    foreach ($row in ($planted.panels | Select-Object -First 7)) {
        $training.Add([int[]]$row)
    }
    $plantStatus = [RankedSearch]::Search($training.ToArray(), [int[]](0..13), $mode, 20000000)
    $controls[$mode] = $plantStatus
    Write-Output "$mode plant $($plantStatus.Status) $($plantStatus.Nodes)"
    $cases = [System.Collections.Generic.List[object]]::new()
    foreach ($branch in 0..27) {
        $old = $prior.target[$mode][$branch]
        $found = [RankedSearch]::Search($rows.ToArray(), [int[]]$old.deck, $mode, 20000000)
        if (!$IncludeHeader -and $old.status -eq 'excluded' -and $found.Status -ne 'excluded') {
            throw "Old exclusion did not reproduce at $mode $branch"
        }
        $cases.Add(@{branch = $branch; deck = $old.deck; result = $found})
        Write-Output "$mode $branch $($found.Status) $($found.Nodes)"
    }
    $results[$mode] = $cases
    $json = [ordered]@{
        corpus_sha256 = (Get-FileHash -LiteralPath $corpusPath).Hash.ToLowerInvariant()
        prior_sha256 = (Get-FileHash -LiteralPath $priorPath).Hash.ToLowerInvariant()
        code_sha256 = (Get-FileHash -LiteralPath $sourcePath).Hash.ToLowerInvariant()
        driver_sha256 = (Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant()
        coordinates = 'zero-based, header-inclusive, half-open'
        framing = $framing
        prior_exposure = $true
        controls = $controls
        results = $results
    }
    $json | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath (Join-Path $PSScriptRoot $outName)
}
