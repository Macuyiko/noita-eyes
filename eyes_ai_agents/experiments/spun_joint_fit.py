"""Unknown-root physical replay check. Fit eight panels; score E5 once per frozen fit."""
from hashlib import sha256
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile

from packet_class_returns import ROOT, physical_rows
from spun_packet_roots import spin


def decode(deck,ct,start,rows):
    root=deck[:]
    heads=[]
    for c in ct[start:]:
        h=root.index(c)
        if h>=60:
            break
        heads.append(h)
        move=rows[h//20]
        nxt=[0]*83
        for i,x in enumerate(root):
            nxt[move[i]]=x
        root=nxt
    return heads


def plant(data,start,rows,persistent=False):
    rng=random.Random(1839+start)
    root=rng.sample(range(83),83)
    tree={}
    panels=[]
    for p,r in enumerate(data):
        state=root[:]
        text=[]
        if not start:
            text.append(p)  # all headers in the same class
        n=tree
        for token in r[1:]:
            if token not in n:
                used={c for c,_ in n.values()}
                choices=sorted(set(range(60))-used)
                if persistent and text:
                    prior=[8 if x//20==text[-1]//20 else 1 for x in choices]
                    head=rng.choices(choices,weights=prior)[0]
                else:
                    head=rng.choice(choices)
                n[token]=(head,{})
            c,n=n[token]
            text.append(c)
        ct=[r[0]] if start else []
        for h in text:
            ct.append(state[h])
            nxt=[None]*83
            for i,j in enumerate(rows[h//20]):
                nxt[j]=state[i]
            state=nxt
        assert decode(root,ct,start,rows)==text
        panels.append(ct)
    return panels,root


def oracle(panels,rows):
    # Only the initial slots of the two emitted labels need assigning.
    for a in range(83):
        for b in range(83):
            if a==b:
                continue
            for panel in panels:
                slots=[a,b]
                for c in panel:
                    h=slots[c]
                    if h>=60:
                        break
                    slots=[rows[h//20][q] for q in slots]
                else:
                    continue
                break
            else:
                return True
    return False


def reuse(deck,data,start,rows,limit):
    seen=set()
    for panel in data[:8]:
        state=tuple(deck)
        for c in panel[start:start+limit]:
            h=state.index(c)
            if h>=60:
                break
            seen.add((state,c))
            state=advance(state,rows[h//20])
    state=tuple(deck)
    repeat=[]
    for c in data[8][start:]:
        h=state.index(c)
        if h>=60:
            break
        repeat.append((state,c) in seen)
        state=advance(state,rows[h//20])
    return repeat


def advance(state,row):
    result=[0]*83
    for i,x in enumerate(state):
        result[row[i]]=x
    return tuple(result)


def run():
    raw=(ROOT/'data/corpus.json').read_bytes()
    corpus=json.loads(raw)
    panels=[corpus['full'][p] for p in corpus['names']]
    fit=Path(__file__).with_name('packet_class_returns.json')
    rows=spin(physical_rows(*json.loads(fit.read_bytes())['selected_rules']),1)
    cases=[]
    roots={}
    inputs={}
    rng=random.Random(1840)
    for n in range(15):
        tiny=[[rng.randrange(2) for _ in range(rng.randrange(1,6))] for _ in range(3)]
        if n==0:
            tiny=[[0,1],[1,0]]
        cases.append(dict(name=f'tiny{n}',data=tiny,start=0,width=20,cap=30000,
                          truth=oracle(tiny,rows),seed=22))
    for start in (0,1):
        fresh,roots[f'plant{start}']=plant(panels,start,rows)
        sticky,roots[f'sticky{start}']=plant(panels,start,rows,True)
        for label,sample in [('plant',fresh),('eyes',panels),('sticky',sticky)]:
            name=f'{label}{start}'
            inputs[name]=sample
            for width in (() if label=='sticky' else (12,25,50,150)):
                cases.append(dict(name=name,data=sample[:8],start=start,width=width,
                                  cap=50000,seed=1839))
            for prior in (False,True):
                cases.append(dict(name=name,data=sample[:8],start=start,width=150,cap=100000,
                                  seed=18400,portfolio=True,prior=prior))
    src=Path(__file__).with_name('SpunJoint.cs').resolve()
    cmd="""
$ErrorActionPreference='Stop'
Add-Type -Path $env:FIT_CODE -CompilerOptions /optimize+
$d=Get-Content $env:FIT_DATA -Raw | ConvertFrom-Json
$rows=[int[][]]$d.rows
$out=@(foreach($c in $d.cases) {
    if ($c.portfolio) {
        [SpunJoint]::Portfolio($rows,[int[][]]$c.data,$c.start,$c.cap,$c.seed,[int[]](0,6,12,4),[bool]$c.prior)
    } else {
        [SpunJoint]::Solve($rows,[int[][]]$c.data,$c.start,$c.width,$c.cap,$c.seed)
    }
})
ConvertTo-Json -InputObject $out -Depth 5
"""
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'fit.json'
        p.write_text(json.dumps(dict(rows=rows,cases=cases)))
        output=json.loads(subprocess.check_output(['pwsh','-NoProfile','-NonInteractive','-Command',cmd],
                          text=True,env=dict(os.environ,FIT_DATA=str(p),FIT_CODE=str(src))))
    assert len(cases)==len(output)
    actual=[]
    for c,result in zip(cases,output):
        if c['name'].startswith('tiny'):
            assert result['Status']==('SAT' if c['truth'] else 'NO')
            continue
        sample=inputs[c['name']]
        d=result['Deck']
        assert sorted(d)==list(range(83))
        lengths=[len(decode(d,p,c['start'],rows)) for p in sample]
        assert [min(x,c['width']) for x in lengths[:8]]==result['Replay']
        if result['Status']=='SAT':
            assert all(x>=min(c['width'],len(p)-c['start']) for x,p in zip(lengths,c['data']))
        # Only the fitted prefix, not any training suffix, can force E5.
        n=c['start']
        copy=0
        for panel,fitted in zip(c['data'],lengths):
            t=0
            while t<min(fitted,c['width'],len(sample[8])-n) and panel[n+t]==sample[8][n+t]:
                t+=1
            copy=max(copy,t)
        novel=sum(not v for v in reuse(d,sample,c['start'],rows,c['width']))
        same=None
        pattern_prefix=None
        if c['name'] in roots:
            a=decode(roots[c['name']],sample[8],c['start'],rows)
            b=decode(d,sample[8],c['start'],rows)
            same=sum(x==y for x,y in zip(a,b))
            forward={}
            reverse={}
            pattern_prefix=0
            for x,y in zip(a,b):
                if forward.get(x,y)!=y or reverse.get(y,x)!=x:
                    break
                forward[x]=y
                reverse[y]=x
                pattern_prefix+=1
        actual.append(dict(name=c['name'],start=c['start'],width=c['width'],
                           persistence_prior=c.get('prior',False),
                           fitted_equal_class=sum(sum(a//20==b//20 for a,b in zip(pt,pt[1:]))
                               for pt in [decode(d,p,c['start'],rows)[:c['width']] for p in sample[:8]]),
                           portfolio=c.get('portfolio',False),
                           status=result['Status'],nodes=result['Visits'],deck=d,
                           deck_sha256=sha256(bytes(d)).hexdigest(),replayed=lengths,
                           e5_copied=copy,e5_beyond_copy=lengths[-1]-copy,
                           e5_new_state_reads=novel,plant_e5_exact_head_matches=same,
                           plant_e5_bijective_prefix=pattern_prefix))
    return dict(corpus_sha256=sha256(raw).hexdigest(),
                rows_sha256=sha256(bytes(x for r in rows for x in r)).hexdigest(),
                code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                native_sha256=sha256(src.read_bytes()).hexdigest(),
                plant_root_sha256={k:sha256(bytes(v)).hexdigest() for k,v in roots.items()},
                oracle_cases=15,coordinates='raw[start:end), first eight fitted; all data previously seen',
                cases=actual)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
