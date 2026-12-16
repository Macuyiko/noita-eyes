"""Class and transition support from all tagged-card traces on a shared prefix trie."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile

from spun_joint_fit import ROOT,decode,physical_rows,plant,spin


def describe(paths,start):
    hist=Counter()
    changed=[]
    fixed=[]
    for p,masks in paths.items():
        for i,m in enumerate(masks):
            classes=(m | (m>>3) | (m>>6)) & 7
            if classes.bit_count()==1:
                fixed.append([p,i+start,classes.bit_length()-1])
            if i:
                hist[m.bit_count()]+=1
                if m & 273==0:
                    changed.append([p,i+start])
    return dict(passes_by_transition_count=hist,fixed=fixed,changes=changed)


def main():
    raw=(ROOT/'data/corpus.json').read_bytes()
    d=json.loads(raw);names=d['names'];data=[d['full'][s] for s in names]
    source=Path(__file__).with_name('packet_class_returns.json')
    r=spin(physical_rows(*json.loads(source.read_bytes())['selected_rules']),1)
    jobs=[dict(name='ABA',data=[[8,4,8]],start=0),dict(name='AA',data=[[8,8]],start=0)]
    plants={}
    for start in (0,1):
        pp,key=plant(data,start,r,True)
        plants[start]=(pp,key)
        for name,panels in [('plant',pp),('train',data[:8]),('full',data)]:
            jobs.append(dict(name=name+str(start),data=panels,start=start))
    src=Path(__file__).with_name('SpunClassFlow.cs').resolve()
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:FLOW_CODE -CompilerOptions /optimize+
$d=Get-Content $env:FLOW_DATA -Raw | ConvertFrom-Json
$out=@(foreach($c in $d.jobs){[SpunClassFlow]::Run([int[][]]$d.rows,[int[][]]$c.data,$c.start)})
ConvertTo-Json -InputObject $out -Depth 6
"""
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'flow.json'
        p.write_text(json.dumps(dict(jobs=jobs,rows=r)))
        results=json.loads(subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                           text=True,env=dict(os.environ,FLOW_DATA=str(p),FLOW_CODE=str(src))))
    # Exact two-card enumeration for the return at the third cell.
    pairs=0
    for x in range(60):
        for y in range(83):
            if y==x:continue
            second=r[x//20][y]
            if second>=60:continue
            third=r[second//20][r[x//20][x]]
            if third<60:pairs |= 1<<(3*(second//20)+third//20)
    assert results[0]['Masks'][0][2]==pairs and not results[1]['Consistent']
    summaries={}
    paths={};headsets={}
    for job,result in zip(jobs[2:],results[2:]):
        assert result['Consistent']
        label=job['name'];start=job['start']
        masks=dict(zip(names,result['Masks']))
        heads={p:list(map(int,v)) for p,v in zip(names,result['HeadsAtRead'])}
        if label.startswith('plant'):
            pp,key=plants[start]
            for name,panel in zip(names,pp):
                prev=0
                for m,v,h in zip(masks[name],heads[name],decode(key,panel,start,r)):
                    assert m & (1<<(3*prev+h//20))
                    assert v & (1<<h)
                    prev=h//20
        if label.startswith('train'):
            paths[label]=masks
            headsets[label]=result['HeadsAtRead']
        summaries[label]=dict(**describe(masks,start),rounds=result['Passes'],
                              head_sizes=Counter(v.bit_count() for seq in heads.values() for v in seq),
                              root_sizes=Counter(result['RootSizes']))
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                rows_sha256=sha256(bytes(x for row in r for x in row)).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                native_sha256=sha256(src.read_bytes()).hexdigest(),
                coordinates='raw[start:end), positions are final cell of transition; bit 3*previous+current',
                cases=summaries,training_masks=paths,training_heads=headsets)


if __name__=='__main__':
    print(json.dumps(main(),indent=2))
