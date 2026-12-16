"""Exact single-interruption locations by rigid chart components and slot packing."""
import hashlib
import itertools
import json
from pathlib import Path
from pysat.card import CardEnc
from pysat.formula import IDPool
from pysat.solvers import Solver
from wheel_sparse_repeats import accepts,case,corpus,rows,source,wins

def fit(windows,links,b,events,origins):
    domain={};graph={};phases={}
    for j,(ct,origin) in enumerate(zip(windows,origins)):
        s=origin
        for i,c in enumerate(ct):
            phases[j,i]=s
            trigger=(j,i) in events
            ds={s} if trigger else {(s+k)%83 for k in range(1,42)}
            if c in domain:domain[c]&=ds
            else:domain[c]=ds
            if not domain[c]:return None
            graph[c]=[]
            s=(s+(b if trigger else 42))%83
    for a,z in links:
        c,d=windows[a[0]][a[1]],windows[z[0]][z[1]]
        delta=phases[z]-phases[a]
        graph[c].append((d,delta));graph[d].append((c,-delta))
    components=[];seen=set()
    for c in graph:
        if c in seen:continue
        offsets={c:0};todo=[c]
        while todo:
            x=todo.pop()
            for y,dist in graph[x]:
                off=(offsets[x]+dist)%83
                if y in offsets:
                    if offsets[y]!=off:return None
                else:offsets[y]=off;todo.append(y)
        seen.update(offsets)
        if len(set(offsets.values()))!=len(offsets):return None
        opts=set(range(83))
        for x,v in offsets.items():opts &= {(u-v)%83 for u in domain[x]}
        if not opts:return None
        components.append((offsets,opts))
    pool=IDPool();clauses=[];slots=[[] for _ in range(83)];assign={}
    for offsets,options in components:
        choices=[]
        for root in sorted(options):
            v=pool.id();choices.append(v)
            assign[v]={c:(root+x)%83 for c,x in offsets.items()}
            for h in assign[v].values():slots[h].append(v)
        clauses.append(choices)
        clauses.extend(CardEnc.atmost(choices,1,vpool=pool).clauses)
    for vs in slots:
        if len(vs)>1:clauses.extend(CardEnc.atmost(vs,1,vpool=pool).clauses)
    with Solver(name="cadical195",bootstrap_with=clauses) as solver:
        if not solver.solve():return None
        true=set(solver.get_model())
    key={c:x for v,part in assign.items() if v in true for c,x in part.items()}
    assert len(key)==len(set(key.values()))
    for j,ct in enumerate(windows):
        s=origins[j]
        for i,c in enumerate(ct):
            h=(key[c]-s)%83
            assert s==phases[j,i] and h<=41 and (h==0)==((j,i) in events)
            s=(s+(b if h==0 else 42))%83
    assert all((key[windows[j][i]]-phases[j,i])%83==(key[windows[l][k]]-phases[l,k])%83 for (j,i),(l,k) in links)
    return key

if __name__=="__main__":
    ct,ties=case(wins[6]);origin=wins[6][1]
    links=[((0,i),(0,j)) for i,j in ties]
    prior=Path(__file__).with_name("wheel_sparse_repeats.json")
    old=json.loads(prior.read_bytes())
    out={}
    for name,pairs in (("free",[]),("tied",links)):
        runs={}
        for b in range(1,42):
            sites=[]
            for t in range(54,68):
                if fit([ct],pairs,b,{(0,t-origin)},[0]) is not None:sites.append(t)
            assert bool(sites)==old["W1"+name+"1"][str(b)]["result"]
            runs[2*b]=sites
        out[name]=runs
    witness=None
    for t,u in itertools.combinations([t for t in range(34,90) if not 60<=t<64],2):
        if not (54<=t<68 or 54<=u<68):continue
        key=fit([ct],links,12,{(0,t-origin),(0,u-origin)},[0])
        if key is not None:
            witness=dict(q=24,events=[t,u],chart=key)
            break
    out["two_event_gap_bypass"]=witness
    out["scope"]="W1 raw[34,90), exactly one exceptional read; raw[54,68) exhausts possible sites by the parity switches of eye64. Enumerated all 41 rates and all 14 sites with and without repeated-offset ties. Every SAT placement replayed."
    out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,source,corpus,Path(__file__))}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
    print([(k,sum(map(len,out[k].values())),sorted(set().union(*out[k].values()))) for k in ("free","tied")])
