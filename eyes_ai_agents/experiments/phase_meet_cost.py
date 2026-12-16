"""Cost of phase reunions with +1 ordinary and +2 marked reads from a common reset."""
from hashlib import sha256
from itertools import combinations,product
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent


def replay(rows,marks):
    occupied={}
    blocked={}
    for row,ts in zip(rows,marks):
        phase=0
        for i,c in enumerate(row):
            special=i in ts
            used=occupied.setdefault(phase,{})
            if c in blocked.get(phase,set()) or used.get(c,special)!=special:return False
            if special and any(y!=c and b for y,b in used.items()):return False
            used[c]=special
            phase+=1+special
            if i+1<len(row):
                blocked.setdefault(phase,set()).add(c)
                if c in occupied.get(phase,{}):return False
    return True


def main():
    source=HERE.parent/'data/corpus.json'
    obj=json.loads(source.read_bytes())
    rows=[p[1:] for p in obj['full'].values()]
    rng=random.Random(1857)
    sets=[rows]
    deck=rng.sample(range(83),83)
    plant=[];truth=[]
    for row in rows:
        phase=0;ct=[];marks=[]
        for i in range(len(row)):
            rare=rng.random()<.14
            head=0 if rare else rng.choice([82,*range(3,80,3)])
            ct.append(deck[(head+phase)%83])
            if rare:marks.append(i)
            phase+=1+rare
        plant.append(ct);truth.append(marks)
    assert replay(plant,truth)
    sets.append(plant)
    controls=[]
    for row in rows:
        order=rng.sample(range(83),83)
        controls.append([order[x] for x in row])
    sets.append(controls)
    jobs=[]
    for side,data in enumerate(sets):
        for size in (2,3):
            for ids in combinations(range(9),size):
                jobs.append(dict(rows=[data[p] for p in ids],ids=ids,side=side))
    tiny=[]
    for _ in range(24):
        sample=[]
        for j in range(3):
            line=[rng.randrange(5)]
            for t in range(2):line.append(rng.choice([x for x in range(5) if x!=line[-1]]))
            sample.append(line)
        cost=2**31-1
        for masks in product(range(8),repeat=3):
            marks=[[t for t in range(3) if v>>t&1] for v in masks]
            if sum(map(len,marks))<cost and replay(sample,marks):cost=sum(map(len,marks))
        tiny.append(cost)
        jobs.append(dict(rows=sample,ids=[],side=3))
    native=HERE/'PhaseMeets.cs'
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:PH_CODE -CompilerOptions /optimize+
$jobs=Get-Content $env:PH_INPUT -Raw | ConvertFrom-Json
$out=@(foreach($j in $jobs){[PhaseMeets]::Solve([int[][]]$j.rows,250000,$true)})
ConvertTo-Json -InputObject $out -Depth 6 -Compress
"""
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'jobs.json';path.write_text(json.dumps(jobs))
        res=json.loads(subprocess.check_output(['pwsh','-NoProfile','-Command',cmd],text=True,
                       env=dict(os.environ,PH_CODE=str(native),PH_INPUT=str(path))))
    groups=[{}, {}, {}]
    for j,r in zip(jobs,res,strict=True):
        if r['Exact'] and r['Lower']!=2**31-1:
            assert sum(map(len,r['Marks']))==r['Lower'] and replay(j['rows'],r['Marks'])
        if j['side']==3:continue
        if j['side']==1:assert r['Lower']<=sum(len(truth[p]) for p in j['ids'])
        groups[j['side']][tuple(j['ids'])]=r
    assert [r['Lower'] for r in res[-len(tiny):]]==tiny
    summaries=[]
    for by_ids in groups:
        triples=[ids for ids in by_ids if len(ids)==3]
        partitions=[(a,b,tuple(sorted(set(range(9))-set(a)-set(b)))) for a in triples for b in triples if a<b and not set(a)&set(b)]
        pick=max(partitions,key=lambda ps:sum(by_ids[g]['Lower'] for g in ps))
        summaries.append(dict(lower=sum(by_ids[g]['Lower'] for g in pick),partition=pick,
                              costs=[by_ids[g]['Lower'] for g in pick],
                              capped=sum(not r['Exact'] for r in by_ids.values()),
                              local={str(ids):r for ids,r in by_ids.items()}))
    return dict(results=summaries,plant_events=sum(map(len,truth)),tiny=len(tiny),seed=1857,
                plant_key_sha256=sha256(bytes(deck)).hexdigest(),control_sha256=sha256(bytes(x for row in controls for x in row)).hexdigest(),
                coordinates='raw[1:end); saved trigger indices zero-based within bodies',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),native)})


if __name__=='__main__':print(json.dumps(main(),separators=(',',':')))
