"""Complete-deck September 2019 and short-seed decisions for one frozen row triple."""
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from packet_class_returns import ROOT, physical_rows
from spun_packet_roots import spin


def orientations(seed):
    history=[seed or 1]
    for i in range(1,31):
        history.append(history[-1]*16807%2147483647)
    history.extend(history[:3])
    for i in range(34,344+82):
        history.append((history[i-31]+history[i-3])%2**32)
    deck=list(range(83))
    for i,v in zip(range(82,0,-1),history[344:]):
        j=(v>>1)%(i+1)
        deck[i],deck[j]=deck[j],deck[i]
    return deck,sorted(range(83),key=deck.__getitem__)


def depth(deck,panel,start,rows):
    d=deck.copy()
    for t in range(start,len(panel)):
        slot=d.index(panel[t])
        if slot>=60:
            return t-start
        step=rows[slot//20]
        nd=[0]*83
        for i,x in enumerate(d):
            nd[step[i]]=x
        d=nd
    return 200


def main():
    raw=(ROOT/'data/corpus.json').read_bytes()
    source=json.loads(raw)
    data=[source['full'][p] for p in source['names']]
    assert source['names'][-1]=='E5'
    fit=Path(__file__).with_name('packet_class_returns.json')
    rows=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    rng=random.Random(1838)
    plants=[]
    for m in range(4):
        panels=[]
        for panel in data:
            d=orientations(17)[m//2]
            row=[rng.randrange(83)] if m%2 else []
            while len(row)<len(panel):
                slot=rng.randrange(60)
                row.append(d[slot])
                step=rows[slot//20]
                nd=[0]*83
                for i,x in enumerate(d):
                    nd[step[i]]=x
                d=nd
            panels.append(row)
        plants.append(panels)
    begin,end=[int(datetime(2019,m,1,tzinfo=timezone.utc).timestamp()) for m in (9,10)]
    cs=Path(__file__).with_name('SpunSeed.cs').resolve()
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:SEED_CODE -CompilerOptions /optimize+
$d=Get-Content $env:SEED_INPUT -Raw | ConvertFrom-Json
$rows=[int[][]]$d.rows
$counts=@()
for($m=0;$m -lt 4;$m++){
  $r=[SpunSeed]::Scan([int[][]]$d.plants[$m],$rows,0,32)
  if($r.Nine[$m] -lt 1 -or $r.BestSeed[$m] -ne 17){throw "plant $m"}
  $counts+=$r.Nine[$m]
}
$a=[SpunSeed]::Scan([int[][]]$d.data,$rows,0,65536)
$b=[SpunSeed]::Scan([int[][]]$d.data,$rows,$d.begin,$d.end)
@{ short=$a; month=$b; plant_counts=$counts } | ConvertTo-Json -Depth 6
"""
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'input.json'
        p.write_text(json.dumps(dict(data=data,rows=rows,plants=plants,begin=begin,end=end)))
        result=json.loads(subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                          text=True,env=dict(os.environ,SEED_CODE=str(cs),SEED_INPUT=str(p))))
    for name in ('short','month'):
        for m,seed in enumerate(result[name]['BestSeed']):
            score=min(depth(orientations(seed)[m//2],panel,m%2,rows) for panel in data[:8])
            assert score==result[name]['MaxPrefix'][m]
    return dict(result=result,corpus_sha256=sha256(raw).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                native_sha256=sha256(cs.read_bytes()).hexdigest(),month=[begin,end],
                modes=['deck raw0','deck raw1','inverse raw0','inverse raw1'],
                split='first eight raw[start:end) fit; E5 check only on survivors. All previously exposed.')


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
