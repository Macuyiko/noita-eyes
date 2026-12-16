param([string]$InputPath,[string]$OutputPath)
$ErrorActionPreference = 'Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'Search.cs')
$job = Get-Content -LiteralPath $InputPath -Raw | ConvertFrom-Json
$engine = [CarrierSkip]::new([int]$job.modulus,[int]$job.multiplier,[int]$job.alphabet,[int]$job.cap)
$answer = $engine.Search([int[]]$job.values,[int]$job.seconds,[long]$job.nodes,[long]$job.transitions)
$answer | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $OutputPath -Encoding utf8
