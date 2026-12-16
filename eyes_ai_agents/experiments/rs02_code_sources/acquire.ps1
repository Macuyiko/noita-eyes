$ErrorActionPreference = 'Stop'
$Root = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$Out = Join-Path $Root 'experiments/rs02_code_sources/cache'
$Receipt = Join-Path $Root 'results/rs02_code_sources_receipt.json'
if (Test-Path $Receipt) { throw 'Refusing receipt overwrite' }
New-Item -ItemType Directory -Path $Out -Force | Out-Null
$Records = [Collections.Generic.List[object]]::new()
$Repos = @(
    @{ name='CardCreator'; ref='9a141cc'; files=@('Source/deckviewer_app.cpp') },
    @{ name='MemoBinTester'; ref='f0b8570'; files=@('source/main.cpp') },
    @{ name='CardBackGenerator'; ref='02f7bf1'; files=@('Source/procedural_triangles.cpp') },
    @{ name='poro'; ref='70162ac'; files=@('source/utils/random/random.cpp','source/utils/random/random.h') }
)
function Acquire($Id, $Url, $Repo, $Ref, $Resolved, $Kind, $SourcePath) {
    if ($Records.Count -ge 9) { throw 'Explicit request budget exhausted' }
    $Dest = Join-Path $Out "$Id.body"
    if (Test-Path $Dest) { throw "Refusing body overwrite: $Id" }
    $Record = [ordered]@{ id=$Id; url=$Url; repo=$Repo; ref=$Ref; commit=$Resolved; kind=$Kind; source_path=$SourcePath;
        requested_at=[DateTime]::UtcNow.ToString('o'); status=$null; final_url=$null; headers=$null; error=$null; path=$null; sha256=$null; bytes=$null }
    try {
        $Response = Invoke-WebRequest -Uri $Url -Headers @{ 'User-Agent'='Noita-eyes-N72-source-audit'; 'Accept'='application/vnd.github+json' } -OutFile $Dest -PassThru -SkipHttpErrorCheck -TimeoutSec 60 -MaximumRedirection 5
        $Record.status = [int]$Response.StatusCode
        $Record.final_url = $Response.BaseResponse.RequestMessage.RequestUri.AbsoluteUri
        $Headers = [ordered]@{}
        foreach ($Pair in $Response.Headers.GetEnumerator()) { $Headers[$Pair.Key] = @($Pair.Value) }
        $Record.headers = $Headers
        $Record.path = 'experiments/rs02_code_sources/cache/' + "$Id.body"
        $Record.sha256 = (Get-FileHash -Algorithm SHA256 $Dest).Hash.ToLowerInvariant()
        $Record.bytes = (Get-Item $Dest).Length
    } catch {
        $Record.error = $_.Exception.Message
    }
    $Records.Add([pscustomobject]$Record)
    [IO.File]::WriteAllText($Receipt, (@{ status='RUNNING_SOURCE_ACQUISITION'; requests=@($Records.ToArray()) } | ConvertTo-Json -Depth 20))
    return [pscustomobject]$Record
}
$i = 0
foreach ($Repo in $Repos) {
    $i += 1
    $Metadata = Acquire "M$i" "https://api.github.com/repos/gummikana/$($Repo.name)/commits/$($Repo.ref)" $Repo.name $Repo.ref $null 'commit' $null
    if ($Metadata.status -ne 200) { continue }
    $Commit = (Get-Content (Join-Path $Root $Metadata.path) -Raw | ConvertFrom-Json).sha
    if ($Commit -notmatch '^[0-9a-f]{40}$' -or -not $Commit.StartsWith($Repo.ref)) { throw 'Commit resolution mismatch' }
    $j = 0
    foreach ($Source in $Repo.files) {
        $j += 1
        $null = Acquire "S$i-$j" "https://raw.githubusercontent.com/gummikana/$($Repo.name)/$Commit/$Source" $Repo.name $Repo.ref $Commit 'source' $Source
    }
}
[IO.File]::WriteAllText($Receipt, (@{ status='FINISHED_BOUNDED_SOURCE_ACQUISITION'; requests=@($Records.ToArray()) } | ConvertTo-Json -Depth 20))
Write-Output "N72 acquisition finished $($Records.Count) explicit requests"
