$ErrorActionPreference = 'Stop'
$taskDir = $PSScriptRoot
$cacheDir = Join-Path $taskDir 'cache'
if (Test-Path -LiteralPath $cacheDir) { throw 'Refusing to overwrite acquisition directory' }
New-Item -ItemType Directory -Path $cacheDir | Out-Null
$paths = @('Source/main.cpp','Source/random/random.cpp','Source/random/random.h')
$records = @()
for ($index = 0; $index -lt $paths.Count; $index++) {
    $uri = 'https://raw.githubusercontent.com/gummikana/MonteCarlo_NoMoreMoney/18686cf/' + $paths[$index]
    $destination = Join-Path $cacheDir ('source' + $index + '.body')
    try {
        $response = Invoke-WebRequest -Uri $uri -OutFile $destination -PassThru -TimeoutSec 30 -MaximumRedirection 0
        $records += [pscustomobject]@{source_path=$paths[$index];url=$uri;status=[int]$response.StatusCode;bytes=(Get-Item -LiteralPath $destination).Length;sha256=(Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant();file=('cache/source' + $index + '.body');error=$null}
    } catch {
        $records += [pscustomobject]@{source_path=$paths[$index];url=$uri;status=$null;bytes=$null;sha256=$null;file=$null;error=$_.Exception.Message}
    }
}
$receipt = [pscustomobject]@{records=$records;method='Windows Invoke-WebRequest default certificate validation; no redirects, login, build or execution';prior_web_requests=3;this_phase_requests=3;total_explicit_requests=6;commit_resolution='Web API request failed; abbreviated-ref served bytes only, not full commit/tree authentication'}
$receipt | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $taskDir 'results/http_receipt.json') -Encoding utf8
$records | Select-Object source_path,status,bytes,error | Format-Table -Wrap
if (@($records | Where-Object { $_.status -ne 200 }).Count -gt 0) { exit 2 }
