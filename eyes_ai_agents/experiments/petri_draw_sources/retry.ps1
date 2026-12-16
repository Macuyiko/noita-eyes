$ErrorActionPreference = 'Stop'
$taskDir = $PSScriptRoot
$retryDir = Join-Path $taskDir 'cache_escalated'
if (Test-Path -LiteralPath $retryDir) { throw 'Refusing to overwrite retry directory' }
New-Item -ItemType Directory -Path $retryDir | Out-Null
$paths = @('Source/main.cpp','Source/random/random.cpp','Source/random/random.h')
$records = @()
for ($index = 0; $index -lt $paths.Count; $index++) {
    $uri = 'https://raw.githubusercontent.com/gummikana/MonteCarlo_NoMoreMoney/18686cf/' + $paths[$index]
    $destination = Join-Path $retryDir ('source' + $index + '.body')
    try {
        $response = Invoke-WebRequest -Uri $uri -OutFile $destination -PassThru -TimeoutSec 30 -MaximumRedirection 0
        $records += [pscustomobject]@{source_path=$paths[$index];url=$uri;status=[int]$response.StatusCode;bytes=(Get-Item -LiteralPath $destination).Length;sha256=(Get-FileHash -LiteralPath $destination -Algorithm SHA256).Hash.ToLowerInvariant();file=('cache_escalated/source' + $index + '.body');error=$null}
    } catch {
        $records += [pscustomobject]@{source_path=$paths[$index];url=$uri;status=$null;bytes=$null;sha256=$null;file=$null;error=$_.Exception.Message}
    }
}
$receipt = [pscustomobject]@{records=$records;method='Escalated Windows Invoke-WebRequest default certificate validation; no redirects/login/build/execution';prior_requests=6;retry_requests=3;total_explicit_requests=9;failed_receipt_sha256=(Get-FileHash -LiteralPath (Join-Path $taskDir 'results/http_receipt.json') -Algorithm SHA256).Hash.ToLowerInvariant();commit_resolution='Abbreviated-ref served bytes only; full-commit metadata not recovered'}
$receipt | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $taskDir 'results/http_retry.json') -Encoding utf8
$records | Select-Object source_path,status,bytes,error | Format-Table -Wrap
if (@($records | Where-Object { $_.status -ne 200 }).Count -gt 0) { exit 2 }
