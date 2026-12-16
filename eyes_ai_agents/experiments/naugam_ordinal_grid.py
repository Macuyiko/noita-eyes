"""All ordered header spacings under structural no-doubles, with body inputs free."""
from hashlib import sha256
import itertools
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    source = HERE.parent/'data/corpus.json'
    obj = json.loads(source.read_bytes())
    panels = [obj['full'][s] for s in obj['names']]
    rotated = [[p[0],*p[1+len(p[1:])//2:],*p[1:1+len(p[1:])//2]] for p in panels]
    permutations = list(itertools.permutations(range(3)))[1:]
    rearranged = [[[panels[3*(j//3)+perm[j%3]][0],*p[1:]]
                   for j,p in enumerate(panels)] for perm in permutations]
    rng = random.Random(1846)
    plants = []
    for g in range(1,6):
        for delta in [1,37,82]:
            k = rng.randint(8*g+1,41)
            s = (k-delta)%83
            a = rng.randrange(k-8*g)
            root = rng.sample(range(83),83)
            ct = []
            for j,p in enumerate(panels):
                deck = root[:]
                row = []
                for t in range(len(p)):
                    h = a+j*g if t==0 else rng.randrange(k)
                    row.append(deck[h])
                    m = (h+delta)%83
                    deck[h],deck[m] = deck[m],deck[h]
                    deck = deck[-s:]+deck[:-s]
                ct.append(row)
            plants.append(dict(expected=[delta,s,k,a,g],panels=ct,
                               root_sha256=sha256(bytes(root)).hexdigest()))
    cmd = """
$ErrorActionPreference='Stop'
Add-Type -Path $env:ORD_SRC -CompilerOptions /optimize+
$x=Get-Content $env:ORD_DATA -Raw | ConvertFrom-Json
foreach($p in $x.plants){
 $v=[OrdinalScan]::Run([int[][]]$p.panels,$p.expected[0],$p.expected[1])
 if(($v.Live | Where-Object {($_ -join ',') -eq ($p.expected -join ',')}).Count -eq 0){throw 'plant lost'}
}
$r=@([OrdinalScan]::Grid([int[][]]$x.panels),[OrdinalScan]::Grid([int[][]]$x.rotated))
$summaries=@(foreach($c in $x.rearranged){
 $test=[OrdinalScan]::Grid([int[][]]$c)
 @{Count=$test.Count;Tagged=$test.Tagged;RootMatched=$test.RootMatched;Survived=$test.Live.Count}
})
@{original=$r;controls=$summaries}|ConvertTo-Json -Depth 7 -Compress
"""
    native = HERE/'OrdinalScan.cs'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'data.json'
        path.write_text(json.dumps(dict(plants=plants,panels=panels,rotated=rotated,rearranged=rearranged)))
        result = json.loads(subprocess.check_output(['pwsh','-NoProfile','-Command',cmd],text=True,
                            env=dict(os.environ,ORD_SRC=str(native),ORD_DATA=str(path))))
    expected_count = sum(max(0,min((d+s)%83,83-(d+s)%83)-8*g)
                         for d in range(1,83) for s in range(83) for g in range(1,6))
    assert all(r['Count']==expected_count for r in result['original']+result['controls'])
    return dict(target=result['original'][0],control=result['original'][1],
                header_controls=list(zip(permutations,result['controls'])),coords=obj['coordinates'],seed=1846,
                plants=[{k:v for k,v in p.items() if k!='panels'} for p in plants],
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,native,Path(__file__))})


if __name__ == '__main__':
    print(json.dumps(main(),separators=(',',':')))
