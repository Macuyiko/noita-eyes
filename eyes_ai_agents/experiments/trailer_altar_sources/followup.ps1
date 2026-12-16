$ErrorActionPreference = 'Stop'
$Root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$Receipt = Join-Path $Root 'results/trailer_altar_sources_followup_receipt.json'
if (Test-Path $Receipt) { throw 'Refusing follow-up receipt overwrite' }
$Requests = @(
    @{ id='A03'; url='https://www.youtube.com/watch?v=ZBLoffoZLH8' },
    @{ id='A04'; url='https://www.youtube.com/watch?v=mFKpfpwgTDs' }
)
$Records = [Collections.Generic.List[object]]::new()
foreach ($Request in $Requests) {
    $Dest = Join-Path $PSScriptRoot "cache/$($Request.id).body"
    if (Test-Path $Dest) { throw 'Refusing source body overwrite' }
    $Record = [ordered]@{ id=$Request.id; url=$Request.url; requested_at=[DateTime]::UtcNow.ToString('o'); status=$null;
        final_url=$null; headers=$null; error=$null; path=$null; sha256=$null; bytes=$null }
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
}
[IO.File]::WriteAllText($Receipt, (@{ status='FINISHED_FROZEN_UPSTREAM_PAGE_ATTEMPTS'; requests=@($Records.ToArray()) } | ConvertTo-Json -Depth 20))
Write-Output "N74 follow-up finished $($Records.Count) explicit requests"
