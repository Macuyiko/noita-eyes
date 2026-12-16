$ErrorActionPreference = 'Stop'
$Root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$Out = Join-Path $PSScriptRoot 'cache'
$Receipt = Join-Path $Root 'results/trailer_altar_sources_receipt.json'
if (Test-Path $Receipt) { throw 'Refusing receipt overwrite' }
New-Item -ItemType Directory -Path $Out -Force | Out-Null
$Id = '1lgedHSpcqYHQOAu8TcWW8lGggkLkf9rM_T582i0PTUI'
$Requests = @(
    @{ id='A01'; url="https://docs.google.com/document/d/$Id/export?format=txt" },
    @{ id='A02'; url="https://docs.google.com/document/d/$Id/export?format=html" }
)
$Records = [Collections.Generic.List[object]]::new()
foreach ($Request in $Requests) {
    $Dest = Join-Path $Out "$($Request.id).body"
    if (Test-Path $Dest) { throw 'Refusing body overwrite' }
    $Record = [ordered]@{ id=$Request.id; url=$Request.url; requested_at=[DateTime]::UtcNow.ToString('o');
        status=$null; final_url=$null; headers=$null; error=$null; path=$null; sha256=$null; bytes=$null }
    try {
        $Response = Invoke-WebRequest -Uri $Request.url -OutFile $Dest -PassThru -SkipHttpErrorCheck -TimeoutSec 60 -MaximumRedirection 5
        $Record.status = [int]$Response.StatusCode
        $Record.final_url = $Response.BaseResponse.RequestMessage.RequestUri.AbsoluteUri
        $Headers = [ordered]@{}
        foreach ($Pair in $Response.Headers.GetEnumerator()) { $Headers[$Pair.Key] = @($Pair.Value) }
        $Record.headers = $Headers
        $Record.path = 'experiments/trailer_altar_sources/cache/' + "$($Request.id).body"
        $Record.sha256 = (Get-FileHash -Algorithm SHA256 $Dest).Hash.ToLowerInvariant()
        $Record.bytes = (Get-Item $Dest).Length
    } catch { $Record.error = $_.Exception.Message }
    $Records.Add([pscustomobject]$Record)
    [IO.File]::WriteAllText($Receipt, (@{ status='RUNNING_BOUNDED_DOCUMENT_ACQUISITION'; requests=@($Records.ToArray()) } | ConvertTo-Json -Depth 20))
}
[IO.File]::WriteAllText($Receipt, (@{ status='FINISHED_INITIAL_DOCUMENT_EXPORT_ACQUISITION'; requests=@($Records.ToArray()) } | ConvertTo-Json -Depth 20))
Write-Output "N74 initial acquisition finished $($Records.Count) explicit requests"
