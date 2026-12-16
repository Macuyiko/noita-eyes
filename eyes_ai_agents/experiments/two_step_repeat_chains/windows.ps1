$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$corpusPath = Join-Path $root 'data/corpus.json'
$priorPath = Join-Path $PSScriptRoot 'result.json'
$sourcePath = Join-Path $PSScriptRoot 'Windows.cs'
Add-Type -Path $sourcePath
$payload = Get-Content -LiteralPath $corpusPath -Raw | ConvertFrom-Json -AsHashtable
$prior = Get-Content -LiteralPath $priorPath -Raw | ConvertFrom-Json -AsHashtable
$results = [ordered]@{}
$controlCount = 0
foreach ($plant in $prior.controls) {
    $width = $plant[1]
    $a, $b = $plant[2]
    $row = $plant[3]
    for ($i = 0; $i -le $row.Count - 12; $i++) {
        $mapping = @{}
        $word = [int[]]::new(12)
        for ($j = 0; $j -lt 12; $j++) {
            $label = $row[$i + $j]
            if (!$mapping.ContainsKey($label)) { $mapping[$label] = $mapping.Count }
            $word[$j] = $mapping[$label]
        }
        if (![Windows]::Compatible($word, $a, $b, $width)) {
            throw "Physical control rejected at offset $i"
        }
        $controlCount++
    }
}
foreach ($frame in @('ordinary', 'external')) {
    $skip = if ($frame -eq 'ordinary') { 0 } else { 1 }
    $bank = [ordered]@{}
    foreach ($panel in $payload.names) {
        $row = $payload.full[$panel]
        for ($i = $skip; $i -le $row.Count - 12; $i++) {
            $mapping = @{}
            $word = [int[]]::new(12)
            for ($j = 0; $j -lt 12; $j++) {
                $label = $row[$i + $j]
                if (!$mapping.ContainsKey($label)) { $mapping[$label] = $mapping.Count }
                $word[$j] = $mapping[$label]
            }
            $repeat = @()
            for ($j = 0; $j -lt 12; $j++) {
                for ($k = $j + 1; $k -lt 12; $k++) {
                    if ($word[$j] -eq $word[$k]) { $repeat += ,@($j, $k, $word[$j]) }
                }
            }
            $overlap = $false
            foreach ($first in $repeat) {
                foreach ($second in $repeat) {
                    if ($first[2] -ne $second[2] -and [Math]::Max($first[0], $second[0]) -lt [Math]::Min($first[1], $second[1])) {
                        $overlap = $true
                    }
                }
            }
            if ($overlap) {
                $encoding = $word -join ','
                if (!$bank.Contains($encoding)) {
                    $bank[$encoding] = @{panel = $panel; raw = $i; word = $word}
                }
            }
        }
    }
    $windows = @($bank.Values)
    $outcomes = [System.Collections.Generic.List[object]]::new()
    foreach ($entry in $prior.frames[$frame].retained) {
        $a, $b, $old, $high, $low = $entry[0..4]
        $width = $low
        $lastFailure = $null
        for ($i = 0; $i -lt $windows.Count -and $width -le $high; $i++) {
            while ($width -le $high -and ![Windows]::Compatible($windows[$i].word, $a, $b, $width)) {
                $lastFailure = @{window = $i; width = $width}
                $width++
            }
        }
        $outcomes.Add(@{pair = @($a, $b); minimum = $width; maximum = $high; failure = $lastFailure})
    }
    $results[$frame] = @{windows = $windows; outcomes = $outcomes}
    $count = @($outcomes | Where-Object { $_.minimum -gt $_.maximum }).Count
    Write-Output "$frame $($windows.Count) windows, $count further excluded"
}
$result = [ordered]@{
    corpus_sha256 = (Get-FileHash -LiteralPath $corpusPath).Hash.ToLowerInvariant()
    prior_sha256 = (Get-FileHash -LiteralPath $priorPath).Hash.ToLowerInvariant()
    code_sha256 = (Get-FileHash -LiteralPath $sourcePath).Hash.ToLowerInvariant()
    driver_sha256 = (Get-FileHash -LiteralPath $PSCommandPath).Hash.ToLowerInvariant()
    coordinates = 'zero-based, header-inclusive, half-open'
    prior_exposure = $true
    physical_control_windows = $controlCount
    frames = $results
}
$result | ConvertTo-Json -Depth 20 | Set-Content -LiteralPath (Join-Path $PSScriptRoot 'windows.json')
