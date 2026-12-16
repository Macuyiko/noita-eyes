$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
$audioUri = 'https://traffic.libsyn.com/secure/thespelunkyshowlike/SSepITD5.mp3?dest-id=790494'
$audioPath = Join-Path $taskRoot 'episode.mp3'
if (Test-Path -LiteralPath $audioPath) { throw 'Existing audio must not be overwritten' }
$startedAt = [DateTime]::UtcNow.ToString('o')
try {
    $response = Invoke-WebRequest -Uri $audioUri -OutFile $audioPath -PassThru -MaximumRedirection 5 -TimeoutSec 180
    $audioFile = Get-Item -LiteralPath $audioPath
    if ($audioFile.Length -gt 125829120) { throw '120MiB budget exceeded' }
    $record = [ordered]@{ status = 'DOWNLOADED'; requested_url = $audioUri; final_url = [string]$response.BaseResponse.RequestMessage.RequestUri; status_code = [int]$response.StatusCode; bytes = $audioFile.Length; sha256 = (Get-FileHash -LiteralPath $audioPath -Algorithm SHA256).Hash.ToLower(); content_type = [string]$response.Headers.'Content-Type'; started_utc = $startedAt; ended_utc = [DateTime]::UtcNow.ToString('o'); source = 'N64 cached original RSS selected episode14623841 enclosure'; downloader_sha256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLower() }
} catch {
    $record = [ordered]@{ status = 'UNKNOWN_DOWNLOAD_FAILURE'; requested_url = $audioUri; error = $_.Exception.Message; started_utc = $startedAt; ended_utc = [DateTime]::UtcNow.ToString('o') }
}
$record | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $taskRoot 'acquisition.json') -Encoding utf8
$record | ConvertTo-Json -Depth 5
