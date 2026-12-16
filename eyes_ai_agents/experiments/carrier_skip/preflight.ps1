$ErrorActionPreference='Stop'
Add-Type -Path (Join-Path $PSScriptRoot 'Search.cs')
$data=Get-Content (Join-Path $PSScriptRoot 'preflight.input.json') -Raw | ConvertFrom-Json
$tiny=@()
foreach($values in $data.cases) {
    $e=[CarrierSkip]::new(127,3,5,3)
    $tiny+=,$e.Search([int[]]$values,5,1000000,3000000)
}
$e=[CarrierSkip]::new(2147483647,16807,83,30)
$arithmetic=@()
foreach($state in $data.states){$arithmetic+=,@([int]$state,$e.Next([int]$state),$e.Digit([int]$state))}
$bins=@()
foreach($value in 0..83){$bins+=,$e.Boundary($value)}
@{tiny=$tiny;arithmetic=$arithmetic;bins=$bins;runtime=[Environment]::Version.ToString();powershell=$PSVersionTable.PSVersion.ToString()} | ConvertTo-Json -Depth 40 | Set-Content (Join-Path $PSScriptRoot 'preflight.output.json') -Encoding utf8
