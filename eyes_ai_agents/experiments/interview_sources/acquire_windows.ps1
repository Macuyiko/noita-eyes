# N64 independent Windows/.NET default trust transport. No certificate override.
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$root = Split-Path (Split-Path $here -Parent) -Parent
$output = Join-Path $here 'receipt_2.json'
if (Test-Path $output) { throw 'Refusing receipt overwrite' }
$prior = @(Get-ChildItem $here -Filter 'receipt_*.json' | ForEach-Object {
    (Get-Content $_.FullName -Raw | ConvertFrom-Json).acquisitions
})
if ($prior.Count -ge 10) { throw 'Acquisition budget exhausted' }
$bodyPath = Join-Path $here 'resources/A06.body'
if (Test-Path $bodyPath) { throw 'Refusing body overwrite' }
$url = 'https://eggplant.show/into-the-depths-noita-part-5'
$entry = [ordered]@{
    id = 'A06'; url = $url
    selection = 'New explicit retry with Windows/.NET default certificate validation; no TLS/certificate bypass. A01/N51 failures preserved.'
    retrieved_utc = [DateTime]::UtcNow.ToString('o'); status = $null
    final_url = $null; headers = @{}; error = $null
    body = $null; body_sha256 = $null; body_bytes = 0; complete_body = $false
    redirects = @()
}
$handler = [System.Net.Http.HttpClientHandler]::new()
$handler.AllowAutoRedirect = $false
$client = [System.Net.Http.HttpClient]::new($handler)
$client.Timeout = [TimeSpan]::FromSeconds(60)
$client.DefaultRequestHeaders.UserAgent.ParseAdd('Mozilla/5.0 (compatible; NoitaSourceResearch/1.0)')
try {
    $current = $url
    for ($hop = 0; $hop -lt 11; $hop++) {
        $response = $client.GetAsync($current, [System.Net.Http.HttpCompletionOption]::ResponseHeadersRead).GetAwaiter().GetResult()
        $code = [int]$response.StatusCode
        if ($code -in @(301,302,303,307,308)) {
            $next = [Uri]::new([Uri]$current, $response.Headers.Location).AbsoluteUri
            if (-not $next.StartsWith('https://')) { throw 'Refusing HTTPS downgrade' }
            $entry.redirects += @{from=$current; to=$next; status=$code}
            $response.Dispose()
            $current = $next
            continue
        }
        $entry.status = $code
        $entry.final_url = $current
        foreach ($header in $response.Headers) { $entry.headers[$header.Key] = $header.Value -join ', ' }
        foreach ($header in $response.Content.Headers) { $entry.headers[$header.Key] = $header.Value -join ', ' }
        $type = $response.Content.Headers.ContentType.MediaType
        if (-not ($type.StartsWith('text/') -or $type -in @('application/json','application/xml','application/xhtml+xml','application/rss+xml'))) {
            throw "UNSUPPORTED_CONTENT_TYPE:$type"
        }
        $limit = 10 * 1024 * 1024
        if ($response.Content.Headers.ContentLength -gt $limit) { throw 'BODY_EXCEEDS_10_MIB_NOT_DOWNLOADED' }
        $stream = $response.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
        $memory = [System.IO.MemoryStream]::new()
        $buffer = [byte[]]::new(8192)
        while (($count = $stream.Read($buffer, 0, $buffer.Length)) -gt 0) {
            if ($memory.Length + $count -gt $limit) { throw 'BODY_EXCEEDS_10_MIB_NOT_SAVED' }
            $memory.Write($buffer, 0, $count)
        }
        [System.IO.File]::WriteAllBytes($bodyPath, $memory.ToArray())
        $entry.body = 'experiments/interview_sources/resources/A06.body'
        $entry.body_sha256 = (Get-FileHash -Algorithm SHA256 $bodyPath).Hash.ToLowerInvariant()
        $entry.body_bytes = $memory.Length
        $entry.complete_body = $true
        if ($code -ge 400) { $entry.error = "HTTP $code" }
        $memory.Dispose()
        $stream.Dispose()
        $response.Dispose()
        break
    }
    if (-not $entry.status) { throw 'Redirect limit exceeded' }
} catch {
    $entry.error = $_.Exception.ToString()
} finally {
    $client.Dispose()
    $handler.Dispose()
}
$hashes = @{}
foreach ($name in @('acquire_windows.ps1','PROTOCOL.md','discovery.json')) {
    $hashes["experiments/interview_sources/$name"] = (Get-FileHash -Algorithm SHA256 (Join-Path $here $name)).Hash.ToLowerInvariant()
}
$receipt = @{schema='eyes-interview-source-receipt-v1'; batch='2'; hashes=$hashes; acquisitions=@($entry)}
$receipt | ConvertTo-Json -Depth 12 | Set-Content -LiteralPath $output -Encoding utf8NoBOM
Write-Output "A06 status=$($entry.status) bytes=$($entry.body_bytes) error=$($entry.error)"
