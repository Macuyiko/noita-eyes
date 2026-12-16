param([string]$InputPath,[string]$OutputPath)
$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'Fit.cs')
$job=Get-Content -LiteralPath $InputPath -Raw | ConvertFrom-Json
$bytes=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'trigrams.bin'))
if(-not[BitConverter]::IsLittleEndian){throw 'Unsupported endian'}
$table=[double[]]::new($bytes.Length/8)
[Buffer]::BlockCopy($bytes,0,$table,0,$bytes.Length)
[CoordinateFit]::Run([int[]]$job.symbols,$table,[int[]]$job.reference_order,[int]$job.seed) | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $OutputPath -Encoding utf8
