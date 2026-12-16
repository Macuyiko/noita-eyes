param([string]$InputPath,[string]$OutputPath)
$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'Fit.cs')
$job=Get-Content -LiteralPath $InputPath -Raw | ConvertFrom-Json
$bytes=[IO.File]::ReadAllBytes((Join-Path $PSScriptRoot 'quadgrams.bin'))
if(-not[BitConverter]::IsLittleEndian){throw 'Unsupported endian'}
$table=[double[]]::new($bytes.Length/8)
[Buffer]::BlockCopy($bytes,0,$table,0,$bytes.Length)
$answer=[CoordinateFit]::Run([int[]]$job.symbols,$table,[int[]]$job.reference_order,[int]$job.seed)
$answer | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $OutputPath -Encoding utf8
