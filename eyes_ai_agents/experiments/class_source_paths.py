"""Fold fixed-input return paths into deterministic reversible class transitions."""
from collections import defaultdict
import json
import hashlib
import random
from pathlib import Path
from class_source_returns import ROOT, constraints, solve


def obligations(raw,plain,cls):
    paths=[]
    for p,row in raw.items():
        last={}
        for j,c in enumerate(row):
            if c in last:
                i=last[c]
                word=tuple(cls[a] for a in plain[p][i:j])
                paths.append((plain[p][i],word,plain[p][j],p,i,j))
            last[c]=j
    return paths


def fold(paths,letters):
    parent=list(range(len(letters)))
    ids={a:i for i,a in enumerate(letters)}
    edges=[]
    def root(u):
        while u!=parent[u]:
            parent[u]=parent[parent[u]]
            u=parent[u]
        return u
    for x,w,y,*_ in paths:
        u=ids[x]
        for i,g in enumerate(w):
            v=ids[y] if i+1==len(w) else len(parent)
            if v==len(parent):
                parent.append(v)
            edges.append((u,g,v))
            u=v
    while True:
        ends={}
        merged=False
        for u,g,v in edges:
            for a,b,inv in ((u,v,False),(v,u,True)):
                key=(root(a),g,inv)
                if key in ends:
                    l,r=root(ends[key]),root(b)
                    if l!=r:
                        parent[max(l,r)]=min(l,r)
                        merged=True
                else:
                    ends[key]=b
        if not merged:
            break
    table={(root(u),g):root(v) for u,g,v in edges}
    return {c:root(v) for c,v in ids.items()},table


def inspect(raw,plain,cls):
    paths=obligations(raw,plain,cls)
    letters=sorted(cls)
    heads,table=fold(paths,letters)
    for i,c in enumerate(letters):
        for d in letters[i+1:]:
            if heads[c]==heads[d]:
                return dict(reason='distinct heads merged',letters=[c,d],positive_paths=len(paths))
    for p,row in raw.items():
        text=plain[p]
        for i in range(len(row)):
            v=heads[text[i]]
            for j in range(i+1,len(row)):
                v=table.get((v,cls[text[j-1]]))
                if v is None:
                    break
                if v==heads[text[j]] and row[i]!=row[j]:
                    return dict(reason='forced return absent',panel=p,raw=[i+2,j+2],positive_paths=len(paths))
    return dict(reason='no obstruction',positive_paths=len(paths))


if __name__=='__main__':
    rng=random.Random(1375)
    for _ in range(20):
        cls={i:i%3 for i in range(7)}
        perms=[rng.sample(range(12),12) for _ in range(3)]
        raw={}
        plain={}
        for p in range(5):
            state=rng.sample(range(12),12)
            plain[p]=rng.choices(range(7),k=40)
            raw[p]=[]
            for h in plain[p]:
                raw[p].append(state[h])
                state=[state[i] for i in perms[cls[h]]]
        assert inspect(raw,plain,cls)['reason']=='no obstruction'
    path=ROOT/'data/corpus.json'
    prior=ROOT/'experiments/inverse_successor_head/result.json'
    previous=Path(__file__).with_name('class_source_returns.json')
    control=ROOT/'experiments/omission_actual/inputs.json'
    real=json.loads(path.read_text())['full']
    cr=next(c['full'] for c in json.loads(control.read_text())['cases'] if c['name']=='control')
    cases=[]
    for case,short in zip(json.loads(prior.read_text(encoding='utf-8'))['cases'],json.loads(previous.read_text())['cases']):
        raw={p:r[2:] for p,r in (real if case['name']=='actual' else dict(zip(real,cr))).items()}
        plain={p:[None]*len(r) for p,r in raw.items()}
        for e in case['result']['events']:
            for j,c in enumerate(e['pair'],e['source_input_start']-1):
                plain[e['panel']][j]=c
        assert all(None not in r for r in plain.values())
        identity={c:c for r in plain.values() for c in r}
        result=dict(separate=inspect(raw,plain,identity))
        if 'assignment' in short['result']:
            result['short_fit']=inspect(raw,plain,short['result']['assignment'])
            extended=solve(constraints(raw,plain,2,9),plain)
            result['through_lag9']=extended
            if 'assignment' in extended:
                result['lag9_fit']=inspect(raw,plain,extended['assignment'])
        cases.append(dict(profile=case['profile'],name=case['name'],**result))
        print(cases[-1])
    output=dict(cases=cases,coordinates='raw2:end with raw coordinate pairs inclusive in failure certificates',
                hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [path,prior,control,previous,Path(__file__)]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
