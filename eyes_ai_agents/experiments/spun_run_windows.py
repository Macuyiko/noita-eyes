"""Minimum required class changes with freely refitted charts on pairs of runs."""
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import tempfile

from private_clock_two_blocks import matching
from spun_joint_fit import ROOT,advance,decode,physical_rows,plant,spin


def chart_ok(text,word,rows):
    root=list(range(83));domains={}
    for x,j in zip(text,word):
        mask=sum(1<<p for p in root[20*j:20*j+20])
        domains[x]=domains.get(x,(1<<83)-1)&mask
        root=advance(root,rows[j])
    return matching(domains,83) is not None


def tiny(text,rows):
    best=len(text)+1
    for word in product(range(3),repeat=len(text)):
        cuts=[0]+[i for i in range(1,len(text)) if word[i]!=word[i-1]]+[len(text)]
        if len(cuts)-2>=best:
            continue
        windows=list(zip(cuts,cuts[2:])) or [(0,len(text))]
        if all(chart_ok(text[a:b],word[a:b],rows) for a,b in windows):
            best=len(cuts)-2
    return best


def main():
    raw=(ROOT/'data/corpus.json').read_bytes()
    d=json.loads(raw);data=[d['full'][s] for s in d['names']]
    fit=Path(__file__).with_name('packet_class_returns.json')
    rows=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    planted,root=plant(data,1,rows,True)
    tiny_data=[[0,1,0,2,1,2],[0,1,2,0,1,3],[0,1,2,3,4,0],[1,1]]
    batches=tiny_data+[p[1:] for p in data+planted]
    cs=Path(__file__).with_name('SpunRunWindows.cs').resolve()
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:RUN_CODE -CompilerOptions /optimize+
$d=Get-Content $env:RUN_DATA -Raw | ConvertFrom-Json
$out=@(foreach($p in $d.batches){[SpunRunWindows]::Run([int[][]]$d.rows,[int[]]$p,0)})
ConvertTo-Json -InputObject $out -Depth 6
"""
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'run.json'
        p.write_text(json.dumps(dict(batches=batches,rows=rows)))
        output=json.loads(subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                          text=True,env=dict(os.environ,RUN_DATA=str(p),RUN_CODE=str(cs))))
    for p,result in zip(tiny_data,output):
        assert tiny(p,rows)==result['PairedSwitches']
    actual=output[len(tiny_data):len(tiny_data)+9]
    controls=output[-9:]
    true_switches=[]
    for p,result in zip(planted,controls):
        heads=decode(root,p,1,rows)
        changes=sum(x//20!=y//20 for x,y in zip(heads,heads[1:]))
        assert result['SingleSwitches']<=result['PairedSwitches']<=changes
        true_switches.append(changes)
    # Rank within a 20-card read bank advances by exactly one on arrival
    # at a readable slot; the two reserve packets preserve the rank.
    rank=list(range(20))*3+list(range(20))+[17,18,19]
    assert all(rank[nextpos]==(rank[pos]+(nextpos<60))%20
               for row in rows for pos,nextpos in enumerate(row))
    short=[(name,t,u) for name,p in zip(d['names'],data) for t in range(1,len(p))
           for u in range(t+1,min(t+21,len(p))) if p[t]==p[u]]
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                rows_sha256=sha256(bytes(x for row in rows for x in row)).hexdigest(),
                native_sha256=sha256(cs.read_bytes()).hexdigest(),code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                coordinates='raw[1:end); ConstantCaps[t-1] = longest feasible constant-class run from raw t',
                cases=dict(zip(d['names'],actual)),plant=dict(zip(d['names'],controls)),true_plant_switches=true_switches,
                forced_different_read_ranks=short)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
