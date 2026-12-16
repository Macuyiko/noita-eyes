$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'JointClock60.cs'
$corpus = Join-Path $PSScriptRoot '../data/corpus.json'
Add-Type -Path $source -CompilerOptions /optimize+
$names = @('E3','W3','W4','E2','E4','E5','W1','W2','E1')
$data = (Get-Content $corpus -Raw | ConvertFrom-Json).full
$rows = [int[][]]::new(9)
for ($i=0; $i -lt 9; $i++) { $rows[$i]=$data.($names[$i]) }
$rng = [Random]::new(1834)
$deck = [int[]](0..82)
$rng.Shuffle($deck)
$plant = [int[][]]::new(9)
$phases = [int[]](0,24,7,67,13,31,53,4,43)
foreach ($i in 0..8) {
    $plant[$i]=[int[]]::new($rows[$i].Length)
    for ($t=0; $t -lt $plant[$i].Length; $t++) {
        $p=$rng.Next(60)
        if ($p -ge 23) { $p+=7 }
        $plant[$i][$t]=$deck[($p+11*($phases[$i]+$t))%83]
    }
}
$plantResult=[JointClock60]::Check($plant,23,7,11,10000)
if ($plantResult.Status -ne 'SAT') { throw "Plant: $($plantResult.Status)" }
$start=[Diagnostics.Stopwatch]::StartNew()
$results=[JointClock60]::Census($rows,10000,10,30)
$initialCaps=@($results | Where-Object Status -eq UNKNOWN)
foreach ($r in $initialCaps) {
    $retry=[JointClock60]::Check($rows,$r.A,$r.Gap,$r.Stride,250000)
    $r.Status=$retry.Status; $r.States=$retry.States; $r.Depth=$retry.Depth
    $r.Phases=$retry.Phases; $r.Deck=$retry.Deck
}
$summary=[ordered]@{
    corpus_sha256=(Get-FileHash $corpus).Hash
    code_sha256=(Get-FileHash $source).Hash
    driver_sha256=(Get-FileHash $PSCommandPath).Hash
    coordinates='body raw[1:end), raw time t; normalized +1 step and physical strides'
    panel_order=$names
    calibration=$plantResult
    planted_deck_sha256=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([byte[]]$deck))
    recovered_deck_sha256=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([byte[]]$plantResult.Deck))
    first_pass_caps=$initialCaps.Count
    normalized_layouts=$results.Count
    seconds=$start.Elapsed.TotalSeconds
    verdicts=@($results | Group-Object Status | Select-Object Name,Count)
    depths=@($results | Group-Object Depth | Select-Object Name,Count)
    candidate=@($results | Where-Object { $_.A -eq 0 -and $_.Stride -eq 7 })
    remaining=@($results | Where-Object Status -in SAT,UNKNOWN)
}
$summary | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $PSScriptRoot 'joint_clock_60.json') -Encoding utf8NoBOM
$summary.verdicts
