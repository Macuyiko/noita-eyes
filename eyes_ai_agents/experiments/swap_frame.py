"""Check the same budget using absolute wire numbers and tied entry states."""
from swap_budget import base,src,data,plant
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc
from pathlib import Path
from hashlib import sha256
import json,time
P=Path(__file__)
def starts(e):
    edges=set(e);blocks=defaultdict(list)
    for (a,i),(b,j) in e:
        t=0
        while ((a,i-t-1),(b,j-t-1)) in edges:t+=1
        blocks[(a,i-t),(b,j-t)].append(((a,i),(b,j)))
    return blocks
def solve(d,budget,e,rows,cap,plant_key=None):
    pool=IDPool()
    def vec():return [pool.id() for _ in range(83)]
    root=[vec() for i in range(83)]
    classes,used=vec(),vec()
    blocks=starts(e)
    anchors={p for edge in blocks for p in edge}
    with Solver(name='cadical195') as s:
        add=s.add_clause
        for line in root+list(zip(*root)):
            add(list(line));s.append_formula(CardEnc.atmost(list(line),1,vpool=pool).clauses)
        paths={};sw={};states={}
        for k,row in rows.items():
            B=[z[:] for z in root]
            for i,c in enumerate(row):
                if (k,i) in anchors:states[k,i]=[line[:] for line in B]
                path=tuple(row[:i+1])
                if path not in paths:paths[path]=pool.id()
                bit=sw[k,i]=paths[path]
                for pos,v in enumerate(B[c]):
                    h=(pos-i)%83
                    add([-v,used[h]])
                    add([-v,-bit,classes[h]])
                    add([-v,bit,-classes[h]])
                if i+1==len(row):break
                a,b=i%83,(i+d)%83
                for z in B:
                    u,v=pool.id(),pool.id()
                    for x,y,w in [(u,z[a],z[b]),(v,z[b],z[a])]:
                        add([bit,-x,y]);add([bit,x,-y])
                        add([-bit,-x,w]);add([-bit,x,-w])
                    z[a],z[b]=u,v
        for (u,v),pairs in blocks.items():
            for (a,i),(b,j) in pairs:
                x,y=sw[a,i],sw[b,j]
                add([-x,y]);add([x,-y])
                for h in range(83):
                    l=states[u][rows[a][i]][(h+u[1])%83]
                    r=states[v][rows[b][j]][(h+v[1])%83]
                    add([l,-r]);add([-l,r])
        s.append_formula(CardEnc.atmost(used,budget,vpool=pool,encoding=3).clauses)
        if plant_key:
            deck,steps=plant_key
            for i,c in enumerate(deck):add([root[c][i]])
            for (k,i),bit in sw.items():add([bit if steps[k][i] else -bit])
        s.conf_budget(cap)
        ok=s.solve_limited()
        res=dict(status=str(ok),stats=s.accum_stats())
        if ok:
            truth=set(s.get_model())
            deck=[next(i for i,v in enumerate(root) if v[j] in truth) for j in range(83)]
            flags=[int(b in truth) for b in classes]
            reads={}
            for k,row in rows.items():
                state=deck[:]
                for i,c in enumerate(row):
                    h=reads[k,i]=state.index(c)
                    if flags[h]:state[0],state[d]=state[d],state[0]
                    state=state[1:]+state[:1]
            assert len(set(reads.values()))<=budget and all(reads[a]==reads[b] for a,b in e)
            res.update(deck=deck,classes=flags,support=len(set(reads.values())))
        return res
def run(args):
    d,budget,cap=args
    t=time.monotonic()
    deck,steps,rows=plant(d,base)
    assert solve(d,budget,base,rows,2000,(deck,steps))['status']=='True'
    res=solve(d,budget,base,data,cap)
    print(args,res['status'],res['stats'],time.monotonic()-t,flush=True)
    files=[src,P,P.with_name('swap_budget.py'),P.with_name('swap_wire_audit.json')]
    P.with_name(f'swap_frame_{d}_{budget}.json').write_text(json.dumps(dict(d=d,budget=budget,cap=cap,result=res,seed=2097+d,plant_sha256=sha256(json.dumps([deck,steps,rows]).encode()).hexdigest(),coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:
        list(ex.map(run,[(d,budget,300000 if budget==37 else 160000) for d in (2,4,8) for budget in (37,60)]))
