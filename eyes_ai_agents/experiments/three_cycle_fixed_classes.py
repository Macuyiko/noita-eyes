"""Exact shared deck and binary head classes; copy wires except at three slot joins."""
import hashlib
import json
from pathlib import Path
import random
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType
from three_cycle_saturated import ROOT,expand

def encode(rows,case,solver,physical=True):
    p,q,w,H=case
    a,b=expand(p,q,w)
    n=len(a)
    A=[a.index(j) for j in range(n)]
    B=[b.index(j) for j in range(n)]
    joins=[i for i in range(n) if A[i]!=B[i]]
    def var():
        nonlocal top
        top+=1
        return top
    top=0
    def add(cl):solver.add_clause(cl)
    def one(opts):
        nonlocal top
        add(opts)
        enc=CardEnc.atmost(opts,1,top_id=top,encoding=EncType.seqcounter)
        top=max(top,enc.nv)
        for cl in enc.clauses:add(cl)
    flags=[var() for _ in range(n)]
    for h in range(n):
        if H>>h&1:
            if H>>a[h]&1:add([flags[h]])
            if H>>b[h]&1:add([-flags[h]])
    choices=[[var() for _ in r] for r in rows]
    labels=sorted(set(sum(rows,[])))
    root={c:[var() for _ in range(n)] for c in labels}
    for v in root.values():one(v)
    for h in range(n):
        column=[root[c][h] for c in labels]
        enc=CardEnc.atmost(column,1,top_id=top,encoding=EncType.seqcounter)
        top=max(top,enc.nv)
        solver.append_formula(enc.clauses)
    for c in labels:
        for i,row in enumerate(rows):
            if c not in row:continue
            last=len(row)-1-row[::-1].index(c)
            slots=root[c]
            for t in range(last+1):
                y=choices[i][t]
                if row[t]==c:
                    for h,v in enumerate(slots):
                        if not H>>h&1:add([-v])
                        elif physical:
                            add([-v,-y,flags[h]])
                            add([-v,y,-flags[h]])
                        else:
                            if H>>a[h]&1:add([-v,y])
                            if H>>b[h]&1:add([-v,-y])
                if t==last:break
                updated=[slots[j] for j in A]
                for h in joins:
                    u=updated[h];v=slots[B[h]];z=var()
                    add([y,-u,z]);add([y,u,-z])
                    add([-y,-v,z]);add([-y,v,-z])
                    updated[h]=z
                slots=updated
    return root,flags,a,b


def trial(rows,case,budget=30000,physical=True):
    with Solver(name='cadical195') as s:
        root,f,a,b=encode(rows,case,s,physical)
        s.conf_budget(budget)
        ok=s.solve_limited()
        res=dict(status=str(ok),stats=s.accum_stats(),variables=s.nof_vars())
        if ok and physical:
            vals=set(s.get_model())
            deck=[-1]*83
            for c,vs in root.items():deck[next(j for j,v in enumerate(vs) if v in vals)]=c
            spare=iter(sorted(set(range(83))-set(deck)))
            deck=[next(spare) if x<0 else x for x in deck]
            flag=[v in vals for v in f]
            for row in rows:
                d=deck[:]
                for c in row:
                    h=d.index(c);assert case[-1]>>h&1
                    m=b if flag[h] else a
                    assert not(case[-1]>>m[h]&1)
                    nxt=d[:]
                    for i,j in enumerate(m):nxt[j]=d[i]
                    d=nxt
            res['key_hash']=hashlib.sha256(bytes(deck+flag+list(a)+list(b))).hexdigest()
            res['deck']=deck;res['flags']=flag
        return res


def main():
    source=ROOT/'data/corpus.json';rows=list(json.loads(source.read_text())['full'].values())
    path=Path(__file__);res=path.with_name('three_cycle_card_paths.json');mt=path.with_name('three_cycle_card_matching.json')
    fits=[c for c,n in zip(json.loads(res.read_text())['survivors'][0],json.loads(mt.read_text())['match_sizes'][0]) if n==83]
    tests=[];controls=[]
    for i,case in enumerate(fits):
        p,q,w,H=case;a,b=expand(p,q,w);rng=random.Random(1920+i)
        head=[h for h in range(83) if H>>h&1]
        mv={h:rng.choice([m for m in (a,b) if not H>>m[h]&1]) for h in head}
        deck=rng.sample(range(83),83)
        plant=[]
        for _ in rows:
            d=deck[:];r=[]
            for _ in range(12):
                h=rng.choice(head);r.append(d[h]);nxt=d[:]
                for x,y in enumerate(mv[h]):nxt[y]=d[x]
                d=nxt
            plant.append(r)
        check=trial(plant,case,200000);assert check['status']=='True',check
        controls.append([hashlib.sha256(bytes(deck+head+[int(mv[h]==b) for h in head]+list(a)+list(b))).hexdigest(),check['key_hash']])
        tries={}
        for width in (8,16,32,64,137):
            r=trial([v[:width] for v in rows],case)
            tries[width]=r;print(i,width,r['status'],r['stats']['conflicts'],flush=True)
            if r['status']=='False':
                lo=max([0]+[k for k,v in tries.items() if v['status']=='True'])
                hi=width
                while hi-lo>1:
                    mid=(hi+lo)//2
                    z=trial([v[:mid] for v in rows],case,60000)
                    tries[mid]=z
                    if z['status']=='None':break
                    if z['status']=='True':lo=mid
                    else:hi=mid
                print('bound',lo,hi,flush=True)
                break
        tests.append(tries)
    path.with_suffix('.json').write_text(json.dumps(dict(tests=tests,controls=controls,cases=fits,frame='all nine raw[0,width), full available if width exceeds panel. Previously exposed.',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,source,res,mt,path.with_name('three_cycle_saturated.py'))})))
if __name__=='__main__':main()

